"""Deterministic email category rules."""

from __future__ import annotations

import re

from .tickets import extract_ticket_id


CATEGORIES = (
    "ticket_status",
    "cancellation_request",
    "refund",
    "new_installation",
    "safety_issue",
    "complaint_escalation",
    "vendor_or_billing",
    "sales_spam",
    "other",
)


def _has(pattern: str, text: str) -> bool:
    return re.search(pattern, text, flags=re.IGNORECASE) is not None


def classify(subject: str, body: str) -> str:
    text = f"{subject}\n{body}"

    # Partner/vendor and sales mail should not be handled as customer support.
    if _has(r"\b(supplier|vendor|accounts payable|payment reminder|arrange payment|overdue by|pvt\.?\s*ltd)\b", text) or (
        _has(r"\binvoice\b", text) and _has(r"\b(overdue|payment|spares|supplier|accounts)\b", text)
    ):
        return "vendor_or_billing"
    if _has(r"\b(partnership|partnership pitch|demo|platform used by|show you how|brands)\b", text):
        return "sales_spam"

    if _has(r"\b(cancel|cancellation|stop the service request)\b", text):
        return "cancellation_request"
    if _has(r"\b(refund|money back|reimburse|reimbursement)\b", text):
        return "refund"
    if _has(r"\b(installation|install|book an? installation|geyser)\b", text):
        return "new_installation"
    if _has(r"\b(burning smell|smoke|sparks?|electric shock|fire|burning plastic|unsafe to use)\b", text):
        return "safety_issue"
    if _has(
        r"\b(consumer forum|legal action|third visit|third time|repeat(?:ed)? failure|again|rude|misconduct|cash demand|asked for.{0,25}cash|extra in cash|bribe)\b",
        text,
    ):
        return "complaint_escalation"

    ticket_id, _valid = extract_ticket_id(text)
    if ticket_id or _has(
        r"\b(status|update|where is my technician|when will|when is|kab|aayega|hoga|batao|service request|visit date|scheduled|confirmed)\b",
        text,
    ):
        return "ticket_status"
    return "other"

