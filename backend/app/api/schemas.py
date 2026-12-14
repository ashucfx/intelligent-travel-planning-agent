"""API request and response models."""

from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field

from app.models import Itinerary, ValidationReport


class CreateTripResponse(BaseModel):
    trip_id: str
    status: str


class TripResponse(BaseModel):
    trip_id: str
    status: str
    workflow_stage: str
    approval_status: str
    email_status: str
    request: dict[str, Any]
    itinerary: dict[str, Any] | None = None
    validation: dict[str, Any] | None = None
    research: list[dict[str, Any]] = Field(default_factory=list)
    error: str | None = None


class ApprovalRequest(BaseModel):
    approved: bool


class EmailRequest(BaseModel):
    recipient: EmailStr


class StatusResponse(BaseModel):
    trip_id: str
    status: str
    workflow_stage: str
    approval_status: str
    email_status: str


class ItineraryResponse(BaseModel):
    trip_id: str
    itinerary: Itinerary | None
    validation: ValidationReport | None
    preview_ready: bool


class EmailPreviewResponse(BaseModel):
    trip_id: str
    html: str
    delivery_status: Literal["preview"] = "preview"
