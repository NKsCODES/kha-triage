"""Group emails by ticket ID and explicit reply subject chains."""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Any


def _subject_key(subject: str) -> tuple[str, bool]:
    had_reply_prefix = bool(re.match(r"^\s*(?:(?:re|fw|fwd)\s*:\s*)+", subject, re.I))
    clean = re.sub(r"^\s*(?:(?:re|fw|fwd)\s*:\s*)+", "", subject, flags=re.I)
    clean = re.sub(r"[^a-z0-9]+", " ", clean.lower()).strip()
    return clean, had_reply_prefix


def group_threads(messages: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    parent = list(range(len(messages)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    by_ticket: dict[str, int] = {}
    by_subject: dict[str, list[int]] = defaultdict(list)
    for i, message in enumerate(messages):
        ticket_id = message.get("ticket_id") if message.get("ticket_id_valid") else None
        if ticket_id:
            if ticket_id in by_ticket:
                union(i, by_ticket[ticket_id])
            else:
                by_ticket[ticket_id] = i
        subject_key, is_reply = _subject_key(message.get("subject", ""))
        if subject_key and is_reply:
            by_subject[subject_key].append(i)

    # Connect reply mails to other replies and to a matching original subject.
    for key, indices in by_subject.items():
        candidates = [i for i, message in enumerate(messages) if _subject_key(message.get("subject", ""))[0] == key]
        for i in candidates[1:]:
            union(candidates[0], i)

    members: dict[int, list[int]] = defaultdict(list)
    for i in range(len(messages)):
        members[find(i)].append(i)

    result: dict[str, dict[str, Any]] = {}
    for indices in members.values():
        indices.sort(key=lambda i: (messages[i].get("received", ""), messages[i].get("id", "")))
        first = messages[indices[0]]
        tid = first.get("ticket_id") if first.get("ticket_id_valid") else None
        thread_id = f"thread-{tid}" if tid else f"thread-{first['id']}"
        info = {
            "thread_id": thread_id,
            "message_ids": [messages[i]["id"] for i in indices],
            "messages": [messages[i] for i in indices],
            "count": len(indices),
        }
        for i in indices:
            result[messages[i]["id"]] = info
    return result

