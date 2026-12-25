# Kelvin Home Appliances inbox triage

A small offline-first Python tool that redacts personal information, groups related emails, checks the open-ticket export, and prepares reviewable drafts only when the export supports them. It does not send email.

## Run it

Use Python 3.11 or newer. Put the client input file at the project root, then run:

```powershell
python run.py client-inbox.json
```

The tool writes `output/results.json` and `output/report.md`. The input file is supplied by the client and is not included in this project; the test fixture is sanitized.

To run the included sanitized example without adding an input file:

```powershell
python run.py tests/fixtures/client-inbox.json
```

The default run uses only the Python standard library and needs no network or API key. To run the tests:

```powershell
python -m pip install -r requirements.txt
python -m pytest
```

The optional `--llm` switch sends only redacted subject and body text for messages that remain `other` after deterministic rules. Set `OPENAI_API_KEY` in the environment; optionally set `OPENAI_MODEL` (defaults to `gpt-5.4-mini`). The model returns a category only. It cannot author drafts, dates, slots, or ticket status. The API key is never stored by the tool.

```powershell
$env:OPENAI_API_KEY = "your-key"
python run.py client-inbox.json --llm
```

An optional read-only Streamlit demo lives in `web/streamlit_app.py`. It shows the bundled sanitized sample; it does not accept customer inbox uploads. See [DEPLOYMENT.md](DEPLOYMENT.md) for GitHub and live demo steps.

## Design decisions

- **Redact before classification.** Aadhaar-like 12-digit numbers, Indian mobile numbers, and email addresses are replaced before ticket extraction, rules, reports, or optional model calls. The original text is not copied into generated output.
- **Rules and templates before free-form generation.** Category rules are inspectable, and status drafts use only ticket fields from the export. A model cannot invent a date, slot, status, or completed action.
- **Draft mode first.** A draft still needs staff review. Safety, escalation, stale, repeated, and unsupported cases go to a human queue with a priority and reason.
- **Thread context matters.** Matching ticket IDs and explicit `Re:` subject chains are grouped. Multi-message threads include redacted history and require review.
- **The export is not live.** A scheduled date on or before an email's received date is treated as potentially stale, because the file was exported at 07:00.

## Routing at a glance

| Case | Action |
|---|---|
| Single-message ticket status with a matching supported record and a future/unspecified visit date | `auto_draft` |
| Missing, malformed, or unknown ticket number | `human_queue` with a confirmation draft and no dates |
| Unassigned ticket | `human_queue` with an honest holding draft |
| Two or more related messages | `human_queue` at HIGH, with redacted thread history |
| Scheduled date today or earlier | `human_queue` at URGENT because the snapshot may be stale |
| Safety issue or complaint escalation | `human_queue` at URGENT |
| Cancellation, refund, or new installation | `human_queue` to the relevant team |
| Vendor/billing | `human_queue` to Accounts, with no customer reply |
| Sales spam | `ignore` |

## Limitations

- The field-service export is a 07:00 snapshot and can be stale later that day.
- Order and refund records are not included, so those requests cannot be answered from this data.
- Templates are English-only.
- Hinglish detection is keyword-based and will miss phrasing outside the configured vocabulary.
- Ticket ID extraction uses the first `SR` number in a message; ambiguous multi-ticket emails should be reviewed.
- The optional LLM path is not used in the default run and has not been exercised without a configured API key.

## Scaling estimate and review plan

At 1,800 emails per week, a hypothetical one-small-model-call-per-email design at about 500 input and 100 output tokens per message uses:

```text
1,800 × 500 = 900,000 input tokens = 0.9M
1,800 × 100 = 180,000 output tokens = 0.18M
weekly cost = 0.9 × input price per 1M + 0.18 × output price per 1M
```

For a rough example, the published GPT-5.4 mini rates are $0.75 per 1M input tokens and $4.50 per 1M output tokens, which gives `0.9 × $0.75 + 0.18 × $4.50 = $1.485`, or about **$1.49 per week** before retries and other overhead. Prices and model availability can change; check the [current GPT-5.4 mini model page](https://developers.openai.com/api/docs/models/gpt-5.4-mini) before planning spend. This estimate is for classification only; draft generation would add tokens and cost.

The team should work an approve/edit/reject queue, with edits captured as feedback. Enable auto-send for one category at a time only after that category sustains a high unedited-approval rate for two weeks, while monitoring exceptions and keeping an easy rollback.

## One thing I'd change

Replace the 07:00 export with live, read-only API access to the field-service system. That would let the triage step check current assignments and visit schedules immediately before preparing a draft.

