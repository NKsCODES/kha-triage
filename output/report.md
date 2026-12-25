# Kelvin Home Appliances inbox triage

Processed **24** messages. **7** have drafts supported by the open-ticket data.

## Summary by action

- **auto_draft:** 7
- **human_queue:** 16
- **ignore:** 1

## Summary by category

- **cancellation_request:** 1
- **complaint_escalation:** 3
- **new_installation:** 1
- **refund:** 2
- **safety_issue:** 1
- **sales_spam:** 1
- **ticket_status:** 14
- **vendor_or_billing:** 1

## Message queue

| ID | Received | Category | Ticket | Action | Priority | Reason |
|---|---|---|---|---|---|---|
| m01 | 2026-12-11T08:02:00+05:30 | ticket_status | SR-40112 | human_queue | URGENT | The scheduled visit date is today or has passed, so the 07:00 export may be stale. |
| m02 | 2026-12-11T08:15:00+05:30 | refund | — | human_queue | NORMAL | Route to the refunds team; order and refund records are not available here. |
| m03 | 2026-12-11T08:31:00+05:30 | complaint_escalation | SR-39877 | human_queue | URGENT | Escalated complaint or conduct concern needs a human response. |
| m04 | 2026-12-11T08:47:00+05:30 | ticket_status | SR-40130 | human_queue | NORMAL | No technician is assigned, so a visit date cannot be promised; suggested holding reply is ready. |
| m05 | 2026-12-11T09:05:00+05:30 | ticket_status | SR-40087 | auto_draft | NORMAL | Single-message status request matches a supported ticket record. |
| m06 | 2026-12-11T09:20:00+05:30 | vendor_or_billing | — | human_queue | NORMAL | Route to Accounts for supplier or invoice handling; no customer reply. |
| m07 | 2026-12-11T09:41:00+05:30 | ticket_status | SR-40112 | human_queue | URGENT | The scheduled visit date is today or has passed, so the 07:00 export may be stale. |
| m08 | 2026-12-11T10:02:00+05:30 | ticket_status | SR-40141 | auto_draft | NORMAL | Single-message status request matches a supported ticket record. |
| m09 | 2026-12-11T10:18:00+05:30 | ticket_status | SR-40155 | auto_draft | NORMAL | Single-message status request matches a supported ticket record. |
| m10 | 2026-12-11T10:33:00+05:30 | ticket_status | SR-40102 | auto_draft | NORMAL | Single-message status request matches a supported ticket record. |
| m11 | 2026-12-11T10:59:00+05:30 | safety_issue | — | human_queue | URGENT | Safety concern requires specialist review; no automated safety advice is sent. |
| m12 | 2026-12-11T11:14:00+05:30 | ticket_status | SR-40099 | human_queue | HIGH | This is a 2-message thread; review its history before replying. |
| m13 | 2026-12-11T11:40:00+05:30 | cancellation_request | SR-40126 | human_queue | NORMAL | Route to the cancellation team; the request must be handled by a person. |
| m14 | 2026-12-11T12:05:00+05:30 | ticket_status | SR-4011 | human_queue | NORMAL | Ticket number is malformed; ask the customer to confirm it without giving a date. |
| m15 | 2026-12-11T12:22:00+05:30 | ticket_status | SR-40112 | human_queue | URGENT | The scheduled visit date is today or has passed, so the 07:00 export may be stale. |
| m16 | 2026-12-11T12:48:00+05:30 | sales_spam | — | ignore | LOW | Unsolicited sales or partnership pitch; no customer reply is needed. |
| m17 | 2026-12-11T13:10:00+05:30 | ticket_status | SR-40144 | auto_draft | NORMAL | Single-message status request matches a supported ticket record. |
| m18 | 2026-12-11T13:36:00+05:30 | refund | — | human_queue | NORMAL | Route to the refunds team; order and refund records are not available here. |
| m19 | 2026-12-11T14:02:00+05:30 | ticket_status | SR-40118 | auto_draft | NORMAL | Single-message status request matches a supported ticket record. |
| m20 | 2026-12-11T14:25:00+05:30 | complaint_escalation | SR-40093 | human_queue | URGENT | Escalated complaint or conduct concern needs a human response. |
| m21 | 2026-12-11T15:01:00+05:30 | ticket_status | SR-40160 | human_queue | NORMAL | Ticket was not found in the open-ticket export; ask the customer to confirm it without giving a date. |
| m22 | 2026-12-11T15:30:00+05:30 | complaint_escalation | SR-40099 | human_queue | URGENT | Escalated complaint or conduct concern needs a human response. |
| m23 | 2026-12-11T16:12:00+05:30 | new_installation | — | human_queue | NORMAL | Route to installation booking; no booking data is available here. |
| m24 | 2026-12-11T16:40:00+05:30 | ticket_status | SR-40133 | auto_draft | NORMAL | Single-message status request matches a supported ticket record. |

## Review notes

- Every human queue item has a routing reason in the table.
- Thread histories and draft text are in `results.json`; PII is redacted before either is written.
- Auto-drafts are reviewable drafts and are never sent by this tool.
