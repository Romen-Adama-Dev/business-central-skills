# From a request to a reviewable change

## Scope the feature

Write one sentence naming the actor, triggering event and observable outcome. Add one example of a case to exclude. Note whether the work touches persisted data, permissions, a remote system or a posted document. When ambiguity would change a business rule or irreversible effect, clarify that decision before implementing it.

Example: a warehouse reviewer wants a list of unhandled orders due before the current business date. A due date equal to today is excluded. Creating tasks or notifying customers is outside the preview.

## Map the code before changing it

Follow one record through the actual objects. Start with the page action, API, job or event publisher. Record which codeunit owns the invariant, which table stores the result, who can write it and which other apps subscribe. Inspect tests and one similar implementation. Mark uncertain edges as hypotheses.

For the follow-up example the path could be:

```text
Read-only API -> normalized order fields -> eligibility rule -> preview
                                                 |
                                        approval boundary
                                                 |
                              recheck version -> outbox -> worker
```

Only implement the part authorized by the request. A preview should have no route to a write tool.

## Plan a small vertical slice

1. Define one acceptance test from input to visible outcome and a negative test that would reveal an unintended effect.
2. Identify the existing extension point or explain why a new public contract is necessary.
3. List object changes, dependencies, permissions and upgrade implications. Estimate which changes can be rolled back independently.
4. Implement the smallest working path. Compare actual results against the acceptance examples before generalizing.

## Challenge the result

Review the diff once as a business user, once as the developer maintaining the next version and once as an operator recovering from failure. Try to disprove correctness with a different company, boundary date, concurrent edit, interrupted run and duplicate delivery. Apply the relevant checks in [engineering](engineering.md) and [security](security.md).

For a review request, give actionable findings first. Avoid reporting a possible defect as confirmed without a reproducible path. For a release, include this table with actual observations.

| Claim | Evidence | If missing |
| --- | --- | --- |
| Correct behavior | Example input, output and negative case | Identify the untested path |
| Compatible build | Runtime, packages, compiler, analyzer delta | Name the missing dependency |
| Safe permissions | Role, allowed operation and denied operation | Require sandbox verification before rollout |
| Recoverable execution | Rerun result, pause control, reconciliation | Keep unattended execution disabled |
| Data preserved | Upgrade fixture, record counts and sample values | Escalate migration decision |

A green build does not verify a business workflow. Identify exactly which claims were tested.
