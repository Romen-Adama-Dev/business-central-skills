# Diagnose and review an AL extension

## From symptom to regression test

1. Capture the smallest reproduction with synthetic input, app versions, role and entry point. Separate design-time diagnostics, server exceptions and wrong results. Record the first error code and the relevant call stack without tenant data.
2. Trace the value from input through validation, subscriber, database write and output. Compare the nearest working path. Change one condition at a time. If the same document fails only in background, look for dialogs, identity, company and setup dependencies.
3. State a falsifiable hypothesis. For example, if the API bypasses a page trigger, a UI edit will populate the field and the API edit will leave it empty. Check persisted state after both operations.
4. Add a failing test or document a repeatable sandbox check. Fix the earliest incorrect behavior. Verify both paths and a negative case. Avoid broad refactors during fault isolation.

## Review a diff in five passes

Inventory every changed object first. Check each extension control for explicit ApplicationArea, even when the page sets it. For posting, cover timing, preview, rollback and repeated delivery separately.

| Pass | Evidence to collect |
| --- | --- |
| Correctness | Preconditions, field validation order, rounding, date boundaries, blank values, filters and record state after errors |
| Transaction integrity | PreviewMode, CommitIsSuppressed where present, nested commits, concurrent sessions, duplicate subscribers and external side effects |
| Compatibility | Published IDs, API versions, dependency versions, permissions, upgrade tags, translations and layouts |
| Privacy and access | Minimum permission set, denied company, malicious text in returned data, redacted errors and logs |
| Operational cost | Generated database calls, locks, pagination, retries, correlation, support path and rollback |

Report severity, path and line, trigger, impact, fix and test. Separate confirmed defects from open questions. If no issue can be reproduced, state the remaining coverage gap.

## AL-specific checks

**Posting.** Inspect the publisher's source and symbols. Use the actual signature and var parameters. Test shipment only, invoicing, partial quantities and preview where relevant. Avoid a new COMMIT inside a subscriber. Use IsHandled only if the replacement owns the omitted behavior. A later error must roll back related writes.

**Reads and writes.** Apply filters first. Use FindFirst for one row, FindSet for traversal and FindSet(true) when updating the set. Decide when triggers must run and call Validate where field logic is required. Calculate needed FlowFields before reading them in AL. Profile before adding keys. For SetLoadFields, check for extra loads when later code touches additional fields.

**API.** Preserve entity names, keys and versioned contracts. Evaluate SystemId for ODataKeyFields on new API pages. Handle pagination, stale ETags and timeouts. Review a new endpoint with its consumer. Verify behavior using a non-admin identity.

**Upgrade or NAV migration.** Inventory custom fields, modified base objects, reports, automation dependencies and interfaces. Map each customization to a supported extension point. Preserve published IDs, types and data. Stage replacements using new fields and obsolescence metadata. Use an upgrade codeunit with an appropriately scoped upgrade tag, marked only after success. Test clean install, upgrade from a previous version with data, second company, rerun and failure recovery. Reconcile counts and representative values. Avoid destructive schema synchronization.

**Reports.** Check the selected layout and exported dataset separately. For incorrect data, inspect DataItemLink, filters and cardinality. For display issues, check RDLC scopes, group breaks and image sources, or Word content controls and XML mapping. Inspect PDF output with empty, single-line and multipage fixtures in the target language.

**AL tests.** Use a separate test app and the project's test libraries. In a Test codeunit, arrange isolated records, invoke the public use case, then read the result again. With asserterror, verify the expected cause. Register and check required handlers. Compile against the newly built app in an isolated cache. Run in an authorized test environment and distinguish execution results from packaging.

## Release evidence

List the target runtime, manifest and dependency changes, baseline versus new warnings, functional checks, permission changes and any data conversion. Describe how to pause jobs and recover persisted data. Reinstalling an older package may not undo schema changes. Stop before deployment unless authorized for that environment.

Before reporting a missing Get result, check the field type and calculation on the next line. Scan outgoing request arguments for credentials on every review.
