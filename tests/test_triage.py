from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from run import process_inbox, write_report
from triage.redact import redact_text
from triage.tickets import extract_ticket_id


PROJECT = Path(__file__).resolve().parents[1]
FIXTURE = PROJECT / "tests" / "fixtures" / "client-inbox.json"


@pytest.fixture(scope="module")
def data():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def results(data):
    return process_inbox(data)


def by_id(results):
    return {item["id"]: item for item in results}


def test_all_expected_actions(results):
    expected = {
        "m01": "human_queue", "m02": "human_queue", "m03": "human_queue", "m04": "human_queue",
        "m05": "auto_draft", "m06": "human_queue", "m07": "human_queue", "m08": "auto_draft",
        "m09": "auto_draft", "m10": "auto_draft", "m11": "human_queue", "m12": "human_queue",
        "m13": "human_queue", "m14": "human_queue", "m15": "human_queue", "m16": "ignore",
        "m17": "auto_draft", "m18": "human_queue", "m19": "auto_draft", "m20": "human_queue",
        "m21": "human_queue", "m22": "human_queue", "m23": "human_queue", "m24": "auto_draft",
    }
    assert {item["id"]: item["action"] for item in results} == expected


def test_high_risk_categories_and_routing(results):
    items = by_id(results)
    assert items["m03"]["category"] == "complaint_escalation"
    assert items["m11"]["category"] == "safety_issue"
    assert items["m20"]["category"] == "complaint_escalation"
    assert items["m06"]["category"] == "vendor_or_billing"
    assert items["m16"]["category"] == "sales_spam"
    for message_id in ("m03", "m11", "m20"):
        assert items[message_id]["priority"] == "URGENT"
        assert items[message_id]["action"] != "auto_draft"
    assert items["m06"]["action"] != "auto_draft"
    assert items["m16"]["action"] == "ignore"


def test_ticket_normalization_and_malformed_id(results):
    items = by_id(results)
    assert extract_ticket_id("sr 40133 kab hoga please batao") == ("SR-40133", True)
    assert items["m24"]["ticket_id"] == "SR-40133"
    assert items["m24"]["draft_reply"] and "14 December" in items["m24"]["draft_reply"]
    assert "14:00–17:00" in items["m24"]["draft_reply"]
    assert extract_ticket_id("SR-4011 status please") == ("SR-4011", False)
    assert items["m14"]["ticket_id_valid"] is False


def test_thread_counts_priority_history_and_suggested_reply(results):
    items = by_id(results)
    assert items["m01"]["thread_message_count"] == 3
    assert items["m01"]["priority"] == "URGENT"
    assert items["m01"]["action"] == "human_queue"
    assert len(items["m01"]["thread_history"]) == 3
    assert items["m12"]["thread_message_count"] == 2
    assert items["m12"]["priority"] == "HIGH"
    assert items["m12"]["action"] == "human_queue"
    assert items["m12"]["draft_reply"]
    assert "Saturday, 12 December" in items["m12"]["draft_reply"]
    assert "10:00–13:00" in items["m12"]["draft_reply"]
    assert items["m12"]["thread_id"] == items["m22"]["thread_id"]


def test_unassigned_and_unknown_ticket_drafts_have_no_dates(results):
    items = by_id(results)
    for message_id in ("m04", "m14", "m21"):
        draft = items[message_id]["draft_reply"]
        assert draft
        assert not re.search(r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\b", draft)
        assert not re.search(r"\b\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2}\b", draft)
    assert "not yet been assigned" in items["m04"]["draft_reply"]
    assert items["m21"]["ticket_found"] is False
    assert items["m14"]["ticket_found"] is False


def test_aadhaar_is_redacted_and_customer_notice_is_added(results):
    item = by_id(results)["m08"]
    assert "[AADHAAR]" in item["body"]
    assert "4521" not in item["body"]
    assert item["agent_note"]
    assert "do not send Aadhaar or other ID numbers by email" in item["draft_reply"]


def test_redaction_happens_before_llm_and_outputs_are_redacted(data, monkeypatch, tmp_path):
    digits = "".join(str(n) for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1, 2))
    aadhaar = f"{digits[:4]} {digits[4:8]} {digits[8:]}"
    phone = "".join(str(n) for n in (9, 8, 7, 6, 5, 4, 3, 2, 1, 0))
    email = "person@example.invalid"
    sample = {
        "inbox": [{
            "id": "privacy-check", "received": "2026-12-11T08:00:00+05:30",
            "subject": "Unclear question", "body": f"Please call {phone}, ID {aadhaar}, or email {email}.",
        }],
        "open_tickets_export": {"tickets": []},
    }
    captured = []

    def fake_llm(subject, body):
        captured.append(subject + "\n" + body)
        return "other"

    monkeypatch.setattr("triage.llm.classify_with_llm", fake_llm)
    output = process_inbox(sample, use_llm=True)
    encoded = json.dumps(output, ensure_ascii=False)
    report_path = tmp_path / "report.md"
    write_report(output, report_path)
    report = report_path.read_text(encoding="utf-8")
    for raw in (aadhaar, phone, email):
        assert raw not in encoded
        assert raw not in report
        assert all(raw not in prompt for prompt in captured)
    assert "[AADHAAR]" in captured[0]
    assert "[PHONE]" in captured[0]
    assert "[EMAIL]" in captured[0]


def test_every_routed_item_has_one_line_reason(results):
    for item in results:
        if item["action"] == "human_queue":
            assert item["reason"].strip()
            assert "\n" not in item["reason"]

