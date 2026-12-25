"""Constrained reply templates populated only from ticket records."""

from __future__ import annotations

from datetime import date
from typing import Any


def format_visit_date(value: str) -> str:
    parsed = date.fromisoformat(value)
    return f"{parsed.strftime('%A')}, {parsed.day} {parsed.strftime('%B')}"


def format_slot(value: str | None) -> str | None:
    if not value:
        return None
    return value.replace("-", "–")


def status_reply(ticket: dict[str, Any]) -> str | None:
    product = ticket.get("product", "service")
    status = ticket.get("status")
    if status == "scheduled":
        visit_date = ticket.get("visit_date")
        slot = format_slot(ticket.get("slot"))
        if not visit_date or not slot:
            return None
        return f"Our record shows your {product} service visit is scheduled for {format_visit_date(visit_date)}, {slot}."
    if status == "awaiting_part":
        return f"For your {product} service request, our record shows that a required part is awaited. We will share a visit schedule when one is available."
    if status == "awaiting_documents":
        return f"For your {product} service request, our record shows that documents are awaited. Please do not send Aadhaar or other ID numbers by email."
    return None


def unassigned_reply(ticket: dict[str, Any]) -> str:
    product = ticket.get("product", "service")
    return (
        f"We have your {product} service request. A technician has not yet been assigned, "
        "so we cannot confirm a visit date. Our team will review the assignment and follow up."
    )


def confirm_ticket_reply(malformed: bool) -> str:
    if malformed:
        return "Could you please confirm the service request number? The number in your message does not match the expected format."
    return "Could you please confirm your service request number? We could not match it to an open service ticket."

