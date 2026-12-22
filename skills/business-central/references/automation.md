# Automate a workflow without losing control of its effects

Define the trigger, business timezone, company, identity, record criteria, exclusions, maximum batch, intended effect, approval rule, evidence of completion and operator who can pause the job. Identify how reruns should behave. Separate a recurring business rule from a one-off user request.

## Select the execution mechanism

| Need | Starting point | Boundary to test |
| --- | --- | --- |
| One-time explanation or preview | Read-only MCP or local analysis | Partial results and missing permissions |
| User-approved action | Scoped tool with preview and server-side authorization | Stale record between preview and apply |
| Recurring internal process | Job Queue Entry and a worker codeunit | Session identity, locks, retries and no UI |
| Delayed background execution from AL | Task scheduler where supported | Company context, failure path and duplicate scheduling |
| Cross-system handoff | Transactional outbox plus worker or approved orchestrator | Lost acknowledgment, external limits and reconciliation |

An interactive MCP session is not a durable scheduler. For unattended work use an approved service identity, explicit policy and durable run state. Keep irreversible operations such as posting outside generic retry loops.

## Offline lab: overdue order follow-ups

A reviewer wants a list of open orders whose due date is strictly before the business date. Create at most one follow-up per order and due date within a company and environment. The teaching fixture is a normalized projection, not a standard BC API response. Map real fields and statuses explicitly before adapting it.

From the skill folder run:

```sh
python scripts/preview_followups.py assets/orders.json --environment demo --company sample --before 2026-03-10 --limit 5
```

Expect one candidate, A100. A101 is due exactly on the cutoff, A102 is closed and A103 was already handled. Change the date to 2026-03-11 and expect A101 as well. A limit of one then rejects the entire oversized preview. No record is changed, message sent or job scheduled. Reject inconsistent scope and duplicate input instead of selecting a convenient version.

The demo reads synthetic JSON only. A production adapter must bind the tenant through the authenticated session, use immutable IDs, verify the record version and enforce a unique operation key in durable storage. A preview is never approval.

## Implementation outline

1. **Capture intent.** Normalize the approved company and source key. For event-driven work save the intent in the same transaction as the business change, without a new COMMIT. Avoid enqueueing during posting preview. [Transactions](transactions.md) shows which events run in a preview. For scheduled scans use stable ordering and resume from a durable cursor with overlap and deduplication.
2. **Claim.** Persist a unique key based on tenant, environment, company, source SystemId, operation and business occurrence. Claim a bounded batch atomically. Use a short lease and worker identifier. Keep long network calls outside database locks and posting transactions.
3. **Revalidate.** Re-read status, version, due date, approval and current access. Skip invalidated candidates. Verify an expired lease against the destination before allowing another worker to take over.
4. **Execute.** Pass the same operation key to a destination that supports deduplication. Record a sanitized correlation ID. Prevent overlapping runs from creating a second effect.
5. **Reconcile.** Persist completed, skipped, retryable, unknown and terminal outcomes. A timeout after sending leaves an unknown outcome. Query the destination by key before replay. If reliable reconciliation is impossible, stop for manual review.
6. **Operate.** Track age of oldest pending item, attempted, completed, skipped, failed and unknown counts. Alert on a growing backlog or repeated failures. Document the job owner, pause switch, restart point and business-approved compensation.

## Failure drill

| Condition | Handling | Evidence |
| --- | --- | --- |
| Validation or permission failure | Stop affected work and surface a sanitized reason | No repeated calls under elevated rights |
| Rate limit (429) or unavailable (503) on a safe read | Bounded backoff that grows and is randomized. Honor Retry-After when the response carries it | Attempt count and next scheduled time |
| Version conflict | Refresh and preview again | No overwrite |
| Destination succeeded, worker crashed | Reconcile by operation key | Single external effect |
| Exhausted retry budget | Quarantine for operator review | Replay only after diagnosis |
| Schedule crosses daylight saving change | Use an explicit business date and occurrence key | One intended run per occurrence |

Before enabling a job, test as the actual background identity with dialogs unavailable. Move prompts out of business logic, guard optional UI with GuiAllowed and provide actionable errors in the job log. Coordinate platform retries and application retries to avoid multiplying attempts. Start with one sandbox record and verify a second run is harmless.

[Job queue](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-job-queue) · [Task scheduler](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-task-scheduler)

After preview output, state explicitly whether any records, messages or jobs changed, even when the JSON has a mode field.
