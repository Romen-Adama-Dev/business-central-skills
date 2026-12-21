# Evidence checklist for reviews and design decisions

Use this routine in any language. Adapt the checks to the cost of a wrong result.

## Verify the finding

1. Read the actual revision. Locate the operation that causes the effect, the state that reaches it and the smallest input that triggers it.
2. Before reporting, reopen the numbered source. Match the filename, exact line and expression. For a missing guard, cite the affected operation. For a stale filter, cite the wrong read. For a race, cite the entire read-to-allocation range. Separate unrelated findings even in the same function.
3. Try to disprove the finding. Check the caller, a protective condition, the version and the observed build. Do not predict a compiler failure contradicted by that build. If the necessary evidence is absent, mark it as a question.
4. Give one failing example, a minimal correction and a regression check. Label simulated, compiled and executed results separately. Never invent locations when only a synopsis was supplied.

## Earn the abstraction

| Constraint | Smallest useful option | When to introduce a pattern |
| --- | --- | --- |
| One calculation | Pure procedure with boundary tests | Strategy when two implementations really vary or a test seam is necessary |
| External data contract | Explicit mapping and validation | Adapter when the external schema changes independently |
| Several callers sharing rules | One domain procedure | Facade when coordinating multiple internal operations |
| External effect after a write | Record intent and verify outcome | Transactional outbox when delivery must survive crashes |

For each proposed pattern name one failure it prevents, the new maintenance cost and a test of the simpler alternative. Test absent configuration and the second implementation before claiming interchangeability.

## Challenge recovery logic

Read the proposed code as critically as the explanation. Trace the first success, duplicate request, concurrent worker, timeout after acceptance and restart. Require evidence tied to the same operation key before marking work complete. If the outcome is unknown, reconcile it before replay. Stop for review when reconciliation is unavailable.

For a Business Central runtime 16.0 example, [Released](https://learn.microsoft.com/dynamics365/business-central/ui-document-status) is a workflow state before posting. Check the actual posted result and matching intent. Reject a snippet that marks a released order complete or blindly posts on the other branch. Check preview, rollback and duplicate delivery independently.

## Calibrate the handoff

For each claim state the observed evidence and what remains uncertain. A review can recommend a sandbox check without claiming it ran. For a UI change include a visible client check. For a paginated read state the cutoff, retry budget and how to resume without duplicate counts.
