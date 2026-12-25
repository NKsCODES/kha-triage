"""Optional category-only classifier using the OpenAI Responses API."""

from __future__ import annotations

import json
import os
import urllib.request

from .classify import CATEGORIES


def classify_with_llm(subject: str, body: str) -> str:
    """Classify already-redacted text. This function never drafts a reply."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("--llm requires OPENAI_API_KEY in the environment")
    model = os.environ.get("OPENAI_MODEL", "gpt-5.4-mini")
    labels = ", ".join(CATEGORIES)
    prompt = (
        "Choose exactly one support category from this list: " + labels + ".\n"
        "Return only the category label. Do not write a reply or invent ticket information.\n"
        f"Subject: {subject}\nBody: {body}"
    )
    payload = json.dumps({"model": model, "input": prompt, "max_output_tokens": 40}).encode("utf-8")
    request = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=payload,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))
    text = data.get("output_text")
    if not text:
        pieces = []
        for item in data.get("output", []):
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    pieces.append(content.get("text", ""))
        text = "".join(pieces)
    category = (text or "").strip().lower()
    return category if category in CATEGORIES else "other"

