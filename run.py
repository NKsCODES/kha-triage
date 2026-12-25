from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from triage.classify import classify
from triage.decide import decide
from triage.redact import redact_text
from triage.threads import group_threads
from triage.tickets import build_ticket_index, extract_ticket_id


def process_inbox(data: dict[str, Any], *, use_llm: bool = False) -> list[dict[str, Any]]:
    """Redact first, then classify, look up tickets, group threads, and route."""
    safe_messages: list[dict[str, Any]] = []
    for source in data.get("inbox", []):
        subject_redaction = redact_text(str(source.get("subject", "")))
        body_redaction = redact_text(str(source.get("body", "")))
        subject, body = subject_redaction.text, body_redaction.text
        pii_found = tuple(dict.fromkeys(subject_redaction.found + body_redaction.found))
        ticket_id, ticket_id_valid = extract_ticket_id(f"{subject}\n{body}")
        safe_messages.append({
            "id": str(source["id"]),
            "received": str(source["received"]),
            "subject": subject,
            "body": body,
            "pii_found": pii_found,
            "ticket_id": ticket_id,
            "ticket_id_valid": ticket_id_valid,
        })

    for message in safe_messages:
        category = classify(message["subject"], message["body"])
        if use_llm and category == "other":
            from triage.llm import classify_with_llm
            category = classify_with_llm(message["subject"], message["body"])
        message["category"] = category

    ticket_index = build_ticket_index(data.get("open_tickets_export", {}))
    for message in safe_messages:
        ticket_id = message["ticket_id"] if message["ticket_id_valid"] else None
        message["ticket"] = ticket_index.get(ticket_id) if ticket_id else None

    threads = group_threads(safe_messages)
    results: list[dict[str, Any]] = []
    for message in safe_messages:
        ticket = message["ticket"]
        thread = threads[message["id"]]
        decision = decide(
            category=message["category"],
            ticket_id=message["ticket_id"],
            ticket_id_valid=message["ticket_id_valid"],
            ticket=ticket,
            received=message["received"],
            thread=thread,
            pii_found=message["pii_found"],
        )
        result = {
            "id": message["id"],
            "received": message["received"],
            "subject": message["subject"],
            "body": message["body"],
            "category": message["category"],
            "ticket_id": message["ticket_id"],
            "ticket_id_valid": message["ticket_id_valid"],
            "ticket_found": ticket is not None,
            "ticket_status": ticket.get("status") if ticket else None,
            "thread_id": thread["thread_id"],
            "thread_message_count": thread["count"],
            "action": decision["action"],
            "priority": decision["priority"],
            "reason": decision["reason"],
            "draft_reply": decision["draft_reply"],
        }
        if "agent_note" in decision:
            result["agent_note"] = decision["agent_note"]
        if "thread_history" in decision:
            result["thread_history"] = decision["thread_history"]
        results.append(result)
    return results


def write_report(results: list[dict[str, Any]], path: Path) -> None:
    actions = Counter(item["action"] for item in results)
    categories = Counter(item["category"] for item in results)
    auto_count = actions.get("auto_draft", 0)
    lines = [
        "# Kelvin Home Appliances inbox triage",
        "",
        f"Processed **{len(results)}** messages. **{auto_count}** have drafts supported by the open-ticket data.",
        "",
        "## Summary by action",
        "",
    ]
    for action in ("auto_draft", "human_queue", "ignore"):
        lines.append(f"- **{action}:** {actions.get(action, 0)}")
    lines.extend(["", "## Summary by category", ""])
    for category in sorted(categories):
        lines.append(f"- **{category}:** {categories[category]}")
    lines.extend([
        "",
        "## Message queue",
        "",
        "| ID | Received | Category | Ticket | Action | Priority | Reason |",
        "|---|---|---|---|---|---|---|",
    ])
    for item in results:
        safe_reason = item["reason"].replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| {item['id']} | {item['received']} | {item['category']} | "
            f"{item['ticket_id'] or '—'} | {item['action']} | {item['priority']} | {safe_reason} |"
        )
    lines.extend([
        "",
        "## Review notes",
        "",
        "- Every human queue item has a routing reason in the table.",
        "- Thread histories and draft text are in `results.json`; PII is redacted before either is written.",
        "- Auto-drafts are reviewable drafts and are never sent by this tool.",
        "",
    ])
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Redact, classify, and safely triage Kelvin Home Appliances inbox messages.")
    parser.add_argument("input", type=Path, help="Path to client-inbox.json")
    parser.add_argument("--llm", action="store_true", help="Use optional LLM category classification for rule-ambiguous messages")
    args = parser.parse_args(argv)

    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        results = process_inbox(data, use_llm=args.llm)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    output_dir = Path(__file__).resolve().parent / "output"
    output_dir.mkdir(exist_ok=True)
    (output_dir / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_report(results, output_dir / "report.md")

    actions = Counter(item["action"] for item in results)
    categories = Counter(item["category"] for item in results)
    print(f"Processed {len(results)} messages")
    print(f"Actions: auto_draft={actions.get('auto_draft', 0)}, human_queue={actions.get('human_queue', 0)}, ignore={actions.get('ignore', 0)}")
    print(f"Drafts supported by ticket data: {actions.get('auto_draft', 0)}")
    print("Categories: " + ", ".join(f"{name}={categories[name]}" for name in sorted(categories)))
    print(f"Wrote {output_dir / 'results.json'} and {output_dir / 'report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

