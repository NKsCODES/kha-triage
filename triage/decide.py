"""Routing decisions and explanations."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from .templates import confirm_ticket_reply, status_reply, unassigned_reply


def _received_date(value: str) -> date:
    return datetime.fromisoformat(value).date()


def decide(
    *,
    category: str,
    ticket_id: str | None,
    ticket_id_valid: bool,
    ticket: dict[str, Any] | None,
    received: str,
    thread: dict[str, Any],
    pii_found: tuple[str, ...],
) -> dict[str, Any]:
    result: dict[str, Any] = {"action": "human_queue", "priority": "NORMAL", "reason": "Manual review is needed."}
    draft: str | None = None

    if category == "safety_issue":
        result.update(priority="URGENT", reason="Safety concern requires specialist review; no automated safety advice is sent.")
    elif category == "complaint_escalation":
        result.update(priority="URGENT", reason="Escalated complaint or conduct concern needs a human response.")
    elif category == "sales_spam":
        result.update(action="ignore", priority="LOW", reason="Unsolicited sales or partnership pitch; no customer reply is needed.")
    elif category == "vendor_or_billing":
        result.update(reason="Route to Accounts for supplier or invoice handling; no customer reply.")
    elif category == "cancellation_request":
        result.update(reason="Route to the cancellation team; the request must be handled by a person.")
    elif category == "refund":
        result.update(reason="Route to the refunds team; order and refund records are not available here.")
    elif category == "new_installation":
        result.update(reason="Route to installation booking; no booking data is available here.")
    elif category != "ticket_status":
        result.update(reason="No supported workflow matched this message; human review is needed.")
    elif ticket_id and not ticket_id_valid:
        draft = confirm_ticket_reply(malformed=True)
        result.update(reason="Ticket number is malformed; ask the customer to confirm it without giving a date.")
    elif not ticket_id:
        draft = confirm_ticket_reply(malformed=False)
        result.update(reason="No ticket number was found; ask the customer to confirm it without giving a date.")
    elif ticket is None:
        draft = confirm_ticket_reply(malformed=False)
        result.update(reason="Ticket was not found in the open-ticket export; ask the customer to confirm it without giving a date.")
    elif ticket.get("status") == "unassigned":
        draft = unassigned_reply(ticket)
        result.update(reason="No technician is assigned, so a visit date cannot be promised; suggested holding reply is ready.")
    else:
        status = ticket.get("status")
        visit_date = ticket.get("visit_date")
        # The 07:00 snapshot is unsafe to repeat after the visit day has begun.
        if status == "scheduled" and visit_date and date.fromisoformat(visit_date) <= _received_date(received):
            result.update(priority="URGENT", reason="The scheduled visit date is today or has passed, so the 07:00 export may be stale.")
        elif thread["count"] >= 2:
            if status in {"scheduled", "awaiting_part", "awaiting_documents"}:
                draft = status_reply(ticket)
            result.update(priority="HIGH", reason=f"This is a {thread['count']}-message thread; review its history before replying.")
        elif status not in {"scheduled", "awaiting_part", "awaiting_documents"}:
            result.update(reason=f"Ticket status '{status}' is not supported for an automatic draft.")
        else:
            draft = status_reply(ticket)
            if draft is None:
                result.update(reason="The ticket does not contain enough schedule data for a reliable draft.")
            else:
                result.update(action="auto_draft", reason="Single-message status request matches a supported ticket record.")

    if pii_found:
        result["agent_note"] = "PII was redacted; remind the customer not to email ID numbers or other personal details."
        if draft and "do not send Aadhaar or other ID numbers by email" not in draft:
            draft += " Please do not email Aadhaar or other ID numbers."
    result["draft_reply"] = draft

    if result["action"] == "human_queue" and thread["count"] >= 2:
        result["thread_history"] = [
            {"id": message["id"], "received": message["received"], "subject": message["subject"], "body": message["body"]}
            for message in thread["messages"]
        ]
    return result

