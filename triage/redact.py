"""PII redaction helpers. Call these before classification or model access."""

from __future__ import annotations

import re
from dataclasses import dataclass


# Aadhaar first so its digit groups are never partially treated as phone numbers.
_AADHAAR = re.compile(r"(?<!\d)(?:\d ?){11}\d(?!\d)")
_PHONE = re.compile(r"(?<![A-Za-z0-9])(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)")
_EMAIL = re.compile(r"(?i)(?<![\w.+-])[\w.+-]+@(?:[A-Z0-9-]+\.)+[A-Z]{2,}(?![\w-])")


@dataclass(frozen=True)
class Redaction:
    text: str
    found: tuple[str, ...]


def redact_text(value: str) -> Redaction:
    """Redact Aadhaar, Indian mobile numbers, and email addresses."""
    found: list[str] = []
    # Preserve the signal when an already-redacted fixture is processed again.
    for kind, token in (("aadhaar", "[AADHAAR]"), ("phone", "[PHONE]"), ("email", "[EMAIL]")):
        if token in value:
            found.append(kind)

    def replace_aadhaar(match: re.Match[str]) -> str:
        found.append("aadhaar")
        return "[AADHAAR]"

    def replace_phone(match: re.Match[str]) -> str:
        found.append("phone")
        return "[PHONE]"

    def replace_email(match: re.Match[str]) -> str:
        found.append("email")
        return "[EMAIL]"

    text = _AADHAAR.sub(replace_aadhaar, value)
    text = _PHONE.sub(replace_phone, text)
    text = _EMAIL.sub(replace_email, text)
    return Redaction(text=text, found=tuple(dict.fromkeys(found)))

