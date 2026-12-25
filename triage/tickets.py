"""Ticket ID extraction and ticket export lookup."""

from __future__ import annotations

import re
from typing import Any


_TICKET_PATTERN = re.compile(r"(?i)\bSR[\s-]*(\d+)\b")


def extract_ticket_id(text: str) -> tuple[str | None, bool]:
    """Return (canonical ID, valid). A malformed ID is retained for review."""
    match = _TICKET_PATTERN.search(text)
    if not match:
        return None, False
    digits = match.group(1)
    return f"SR-{digits}", len(digits) == 5


def build_ticket_index(export: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(item["ticket"]).upper(): item for item in export.get("tickets", [])}

