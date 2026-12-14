"""Approval-gated itinerary email preview and SendGrid delivery."""

from __future__ import annotations

from html import escape
from typing import Protocol

from app.models import Itinerary, TravelRequest


class EmailDeliveryError(RuntimeError):
    """Email could not be delivered."""


class EmailClient(Protocol):
    """Minimal injectable email transport."""

    def send(self, sender: str, recipient: str, subject: str, html: str) -> int: ...


class SendGridClient:
    """SendGrid transport adapter."""

    def __init__(self, api_key: str) -> None:
        if not api_key:
            raise ValueError("SENDGRID_API_KEY is required for email delivery")
        self.api_key = api_key

    def send(self, sender: str, recipient: str, subject: str, html: str) -> int:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail

        response = SendGridAPIClient(self.api_key).send(Mail(
            from_email=sender, to_emails=recipient, subject=subject, html_content=html
        ))
        return int(response.status_code)


def validate_email_address(address: str) -> str:
    """Validate and normalize a recipient address."""
    try:
        from email_validator import EmailNotValidError, validate_email

        return validate_email(address, check_deliverability=False).normalized
    except ImportError:
        import re

        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", address):
            raise ValueError("A valid recipient email address is required")
        return address
    except EmailNotValidError as exc:
        raise ValueError("A valid recipient email address is required") from exc


def render_itinerary_email(request: TravelRequest, itinerary: Itinerary) -> str:
    """Render a safe HTML preview from a pending or approved itinerary."""
    rows: list[str] = []
    for day in itinerary.days:
        activities = "".join(
            "<li><strong>" + escape(activity.time_window) + " — " + escape(activity.name) +
            "</strong><br>" + escape(activity.location) + "<br>" + escape(activity.description) +
            ("<br><small>Suggested: " + escape(activity.recommendation_rationale) + "</small>" if activity.recommendation_rationale else "") +
            "</li>"
            for activity in day.activities
        )
        rows.append(f"<h3>{day.date.isoformat()}</h3><ul>{activities}</ul>")
    warnings = "".join(f"<li>{escape(item)}</li>" for item in itinerary.practical_warnings)
    return (
        "<!doctype html><html><body><h1>Suggested trip: " + escape(request.destination) + "</h1>"
        "<p>" + escape(itinerary.overview) + "</p>" + "".join(rows)
        + ("<h2>Practical warnings</h2><ul>" + warnings + "</ul>" if warnings else "")
        + "<p>Suggested itinerary only. Confirm current details with providers before travel.</p>"
        "</body></html>"
    )


class EmailService:
    """Preview and send an itinerary only after explicit approval."""

    def __init__(self, client: EmailClient, sender: str) -> None:
        self.client = client
        self.sender = validate_email_address(sender)

    def preview(self, request: TravelRequest, itinerary: Itinerary) -> str:
        return render_itinerary_email(request, itinerary)

    def send_approved(
        self, request: TravelRequest, itinerary: Itinerary, recipient: str, approved: bool
    ) -> str:
        if not approved or itinerary.approval_status != "approved":
            raise PermissionError("The itinerary must be explicitly approved before email delivery")
        safe_recipient = validate_email_address(recipient)
        subject = f"Suggested travel itinerary: {request.destination}"
        html = self.preview(request, itinerary)
        try:
            status = self.client.send(self.sender, safe_recipient, subject, html)
        except Exception as exc:
            raise EmailDeliveryError(f"SendGrid delivery failed ({type(exc).__name__})") from exc
        if not 200 <= status < 300:
            raise EmailDeliveryError(f"SendGrid returned non-success HTTP status {status}")
        return f"Email accepted by SendGrid (HTTP {status})"
