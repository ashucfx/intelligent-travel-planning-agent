"""FastAPI endpoints for durable trip state and approval gated delivery."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from langgraph.types import Command
from sqlalchemy import text, update
from sqlalchemy.orm import Session

from app.agents.itinerary import LangChainItineraryGenerator
from app.api.schemas import (
    ApprovalRequest,
    CreateTripResponse,
    EmailPreviewResponse,
    EmailRequest,
    ItineraryResponse,
    StatusResponse,
    TripResponse,
)
from app.config import get_settings
from app.database.models import TripRecord
from app.database.repositories import TripRepository
from app.database.session import SessionLocal, engine
from app.database.models import utc_now
from app.graph.workflow import build_graph, build_postgres_checkpointer
from app.models import Itinerary, TravelRequest, ValidationReport
from app.observability.phoenix import configure_phoenix
from app.services.email import EmailService, SendGridClient, render_itinerary_email
from app.tools.search import build_default_research_service
from app.utils.logging import get_logger

settings = get_settings()
_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="travel-workflow")
_checkpointer = None
_checkpointer_stack: ExitStack | None = None
_graph = None
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    global _checkpointer, _checkpointer_stack, _graph
    with SessionLocal.begin() as session:
        session.execute(
            update(TripRecord)
            .where(TripRecord.status.in_(("queued", "running")))
            .values(
                status="failed",
                workflow_stage="failed",
                error_message="Workflow stopped when the API restarted. Create a new trip to try again.",
                updated_at=utc_now(),
            )
        )
    if settings.database_url.startswith("postgresql"):
        _checkpointer_stack = ExitStack()
        _checkpointer = _checkpointer_stack.enter_context(build_postgres_checkpointer(settings.database_url))
    else:
        from langgraph.checkpoint.memory import MemorySaver
        _checkpointer = MemorySaver()
    try:
        configure_phoenix(settings)
        research = build_default_research_service(settings)
        provider_key = settings.openai_api_key if settings.llm_provider == "openai" else settings.gemini_api_key
        api_key = provider_key.get_secret_value() if provider_key else ""
        model_name = settings.openai_model if settings.llm_provider == "openai" else settings.gemini_model
        generator = LangChainItineraryGenerator(
            settings.llm_provider,
            model_name,
            api_key,
            timeout_seconds=settings.model_timeout_seconds,
        )
        _graph = build_graph(research, generator, _checkpointer, settings.max_itinerary_revisions)
    except ValueError:
        _graph = None
    yield
    _executor.shutdown(wait=False, cancel_futures=True)
    if _checkpointer_stack:
        _checkpointer_stack.close()


app = FastAPI(title="Intelligent Travel Planning API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/healthz")
def health_check() -> dict[str, str]:
    """Report API and database readiness without exposing connection details."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database is unavailable") from exc
    return {"status": "ok", "database": "ok"}


def _session() -> Session:
    return SessionLocal()


def _get_trip_or_404(repo: TripRepository, trip_id: str) -> TripRecord:
    record = repo.get(trip_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Trip not found")
    return record


def _run_workflow(trip_id: str) -> None:
    session = _session()
    try:
        repo = TripRepository(session)
        trip = repo.get(trip_id)
        if not trip:
            return
        trip.status = "running"
        trip.workflow_stage = "validating_request"
        session.commit()
        if _graph is None:
            trip.status = "failed"
            trip.workflow_stage = "failed"
            trip.error_message = "Planning providers are not configured. Set the required model and research API keys."
            session.commit()
            return
        graph_input = {"request": TravelRequest.model_validate(trip.request_data), "revision_count": 0}
        graph_config = {"configurable": {"thread_id": trip_id}}
        if hasattr(_graph, "stream"):
            stage_by_node = {
                "validate_input": "validating_request",
                "plan_research": "planning_research",
                "destination_research": "researching_destination",
                "normalize_research": "checking_research_sources",
                "generate_itinerary": "generating_itinerary",
                "validate_itinerary": "validating_itinerary",
                "revise_itinerary": "revising_itinerary",
                "approval_checkpoint": "awaiting_approval",
            }
            for update in _graph.stream(graph_input, graph_config, stream_mode="updates"):
                if not isinstance(update, dict):
                    continue
                for node_name, node_update in update.items():
                    stage = stage_by_node.get(node_name)
                    if stage:
                        research_data = (
                            node_update.get("research_sources")
                            if isinstance(node_update, dict) and "research_sources" in node_update
                            else None
                        )
                        repo.update_progress(trip, stage, research_data)
            state = _graph.get_state(graph_config).values
        else:
            state = _graph.invoke(graph_input, graph_config)
        repo.save_result(trip, state, "awaiting_approval")
    except Exception as exc:  # noqa: BLE001 - background failures must be persisted as failed trip status.
        session.rollback()
        trip = TripRepository(session).get(trip_id)
        if trip:
            failed_stage = trip.workflow_stage
            provider_code = getattr(exc, "code", None)
            trip.status = "failed"
            trip.workflow_stage = "failed"
            trip.error_message = f"Workflow failed ({type(exc).__name__})"
            if isinstance(provider_code, int) and 500 <= provider_code < 600:
                trip.error_message += (
                    f" (provider HTTP {provider_code}; temporary model service error. "
                    "Please create a new trip to retry.)"
                )
            session.commit()
            logger.error(
                "trip_workflow_failed",
                extra={"context": {
                    "error_type": type(exc).__name__,
                    "workflow_stage": failed_stage,
                    "provider_status_code": provider_code if isinstance(provider_code, int) else None,
                }},
            )
    finally:
        session.close()


@app.post("/api/v1/trips", response_model=CreateTripResponse, status_code=status.HTTP_202_ACCEPTED)
def create_trip(request: TravelRequest) -> CreateTripResponse:
    trip_id = str(uuid4())
    with _session() as session:
        TripRepository(session).create(trip_id, request.model_dump(mode="json"))
    _executor.submit(_run_workflow, trip_id)
    return CreateTripResponse(trip_id=trip_id, status="queued")


@app.get("/api/v1/trips/{trip_id}", response_model=TripResponse)
def get_trip(trip_id: str) -> TripResponse:
    with _session() as session:
        trip = _get_trip_or_404(TripRepository(session), trip_id)
        return TripResponse(trip_id=trip.id, status=trip.status, workflow_stage=trip.workflow_stage,
            approval_status=trip.approval_status,
            email_status=trip.email_status, request=trip.request_data, itinerary=trip.itinerary_data,
            validation=trip.validation_data, research=trip.research_data or [], error=trip.error_message)


@app.get("/api/v1/trips/{trip_id}/status", response_model=StatusResponse)
def get_status(trip_id: str) -> StatusResponse:
    with _session() as session:
        trip = _get_trip_or_404(TripRepository(session), trip_id)
        return StatusResponse(trip_id=trip.id, status=trip.status, workflow_stage=trip.workflow_stage,
            approval_status=trip.approval_status, email_status=trip.email_status)


@app.get("/api/v1/trips/{trip_id}/itinerary", response_model=ItineraryResponse)
def get_itinerary(trip_id: str) -> ItineraryResponse:
    with _session() as session:
        trip = _get_trip_or_404(TripRepository(session), trip_id)
        itinerary = Itinerary.model_validate(trip.itinerary_data) if trip.itinerary_data else None
        validation = ValidationReport.model_validate(trip.validation_data) if trip.validation_data else None
        return ItineraryResponse(trip_id=trip.id, itinerary=itinerary, validation=validation,
                                 preview_ready=itinerary is not None)


@app.post("/api/v1/trips/{trip_id}/revise", response_model=StatusResponse, status_code=202)
def revise_trip(trip_id: str) -> StatusResponse:
    raise HTTPException(status_code=501, detail="Manual revisions are not implemented; validation revisions are automatic and bounded.")


@app.post("/api/v1/trips/{trip_id}/approve", response_model=StatusResponse)
def approve_trip(trip_id: str, body: ApprovalRequest) -> StatusResponse:
    with _session() as session:
        repo = TripRepository(session)
        trip = _get_trip_or_404(repo, trip_id)
        if not trip.itinerary_data or trip.status != "awaiting_approval":
            raise HTTPException(status_code=409, detail="Trip is not ready for approval")
        if trip.approval_status != "pending":
            raise HTTPException(status_code=409, detail="Approval decision has already been recorded")
        if body.approved:
            validation = ValidationReport.model_validate(trip.validation_data) if trip.validation_data else None
            if validation is None or not validation.valid:
                raise HTTPException(status_code=409, detail="An itinerary with unresolved validation errors cannot be approved")
            if _graph is None:
                raise HTTPException(status_code=503, detail="Workflow checkpoint is unavailable")
            try:
                state = _graph.invoke(Command(resume=True), {"configurable": {"thread_id": trip_id}})
            except Exception as exc:
                raise HTTPException(status_code=503, detail=f"Could not resume workflow ({type(exc).__name__})") from exc
            repo.save_result(trip, state, "approved")
            trip.approval_status = "approved"
            session.commit()
        else:
            if _graph is None:
                raise HTTPException(status_code=503, detail="Workflow checkpoint is unavailable")
            try:
                state = _graph.invoke(Command(resume=False), {"configurable": {"thread_id": trip_id}})
            except Exception as exc:
                raise HTTPException(status_code=503, detail=f"Could not resume workflow ({type(exc).__name__})") from exc
            repo.save_result(trip, state, "rejected")
            trip.approval_status = "rejected"
            session.commit()
        return StatusResponse(trip_id=trip.id, status=trip.status, workflow_stage=trip.workflow_stage,
            approval_status=trip.approval_status, email_status=trip.email_status)


@app.post("/api/v1/trips/{trip_id}/email/preview", response_model=EmailPreviewResponse)
def preview_email(trip_id: str) -> EmailPreviewResponse:
    with _session() as session:
        trip = _get_trip_or_404(TripRepository(session), trip_id)
        if not trip.itinerary_data:
            raise HTTPException(status_code=409, detail="Itinerary preview is not ready")
        html = render_itinerary_email(TravelRequest.model_validate(trip.request_data), Itinerary.model_validate(trip.itinerary_data))
        return EmailPreviewResponse(trip_id=trip.id, html=html)


@app.post("/api/v1/trips/{trip_id}/email", response_model=StatusResponse)
def send_email(trip_id: str, body: EmailRequest) -> StatusResponse:
    if not settings.sendgrid_api_key or not settings.sendgrid_from_email:
        raise HTTPException(status_code=503, detail="Email delivery is not configured")
    with _session() as session:
        trip = _get_trip_or_404(TripRepository(session), trip_id)
        if trip.approval_status != "approved":
            raise HTTPException(status_code=409, detail="Trip must be approved before email delivery")
        try:
            itinerary = Itinerary.model_validate(trip.itinerary_data)
            service = EmailService(SendGridClient(settings.sendgrid_api_key.get_secret_value()), settings.sendgrid_from_email)
            result = service.send_approved(TravelRequest.model_validate(trip.request_data), itinerary,
                                           str(body.recipient), approved=True)
        except Exception as exc:
            trip.email_status = "failed"
            session.commit()
            if isinstance(exc, ValueError):
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            raise HTTPException(status_code=502, detail="Email delivery failed") from exc
        trip.email_status = "accepted"
        session.commit()
        return StatusResponse(trip_id=trip.id, status=trip.status, workflow_stage=trip.workflow_stage,
            approval_status=trip.approval_status, email_status=result)
