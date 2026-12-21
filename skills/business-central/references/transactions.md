# Transactions, preview, concurrency and retries

Untagged review steps are recommendations, not platform guarantees. *docs* restates Microsoft Learn. *source* was read in the Base Application 28.5 source shipped inside the symbol package. *field* is an observation to reproduce on your version. Publishers move between releases, so re-read the one you depend on before trusting a *source* item:

```sh
python S/al_simbolos.py source "Sales-Post" --find "OnAfterPostSalesDoc("
python S/al_simbolos.py source "Sales-Post" --find "GenJnlPostPreview.ThrowError"
```

## Where a posting subscriber runs

For `Sales-Post` in 28.5 (*source*):

| Run | What happens around `OnAfterPostSalesDoc` | Consequence for the subscriber |
| --- | --- | --- |
| Normal post (no inventory pick/put-away, suppression or preview) | The posting commits, then the event is raised | It runs after the explicit commit. Its error reaches the user and the document stays posted. |
| Caller suppressed the commit | The event is raised inside the caller's open transaction | Its error undoes the posting. A later error in the caller undoes its writes, and leaves any message, HTTP call or file it already produced. |
| Standalone preview | The preview error is raised during finalization, before the event | It does not run. `PreviewMode` arrives true only when posting is nested in another routine or an extension handled the preview error. |

Events raised before finalization, such as `OnBeforePostSalesDoc` and `OnAfterFinalizePostingOnBeforeCommit`, do run in a preview and their writes are rolled back afterwards. Learn has no technical page on posting preview, so read the publisher.

Review a posting subscriber with four separate questions, each cited on the line of the effect:

1. **Position.** Is the event raised before or after the commit in this version? Before the commit an error blocks posting. After it the posting is already final.
2. **Preview.** Exit first when a `PreviewMode` parameter is true. The guard is one line, covers nested callers and is essential for effects in events that run before the preview error.
3. **Rollback.** When `CommitIsSuppressed` is true, or the event precedes the commit, a later failure undoes the posting. Record the intent in a table in the same transaction and let a worker deliver it after the commit.
4. **Duplicates.** Shipping and invoicing separately raise the event twice for one order. A retry may repeat the effect. Check the original outcome first. Key the effect by the posted document number and check the key before sending.

Keep `Commit()` out of subscribers. A publisher can protect itself with `[CommitBehavior(CommitBehavior::Error)]` or `Ignore` for the method scope, from runtime 6.0. It covers explicit commits only, and `Codeunit.Run` still commits implicitly (*docs*).

## Errors and isolation

- **`[TryFunction]` keeps database writes** when it catches an error (*docs*). Online there is no restriction on writing inside one. On-premises the write fails by default. A call whose return value is unused is an ordinary call.
- **`if Codeunit.Run(...)` rolls back that codeunit's writes** on error and commits on success. It needs to start outside a write transaction. Log `GetLastErrorText()` before continuing (*field*).
- **A normal event subscriber's error fails the whole operation.** An isolated event (`Isolated = true`, runtime 9.0) gives each subscriber its own transaction and continues after a failure. It behaves as a normal event when a write transaction is open and during install or upgrade. Only table changes are rolled back (*docs*).

## Background work

- **`TaskScheduler.CreateTask`** records the task in the Scheduled Task table (*docs*). Creating it inside the posting transaction means a rollback removes it (*field*: Learn does not state this, so confirm in a sandbox). A failed task with no failure codeunit is written to telemetry and the session event log, which an operator can monitor. Pass a failure codeunit and persist a visible error. Online allows five concurrent scheduled tasks per user (*docs*).
- **Job queue.** An entry runs as the user who set it to Ready. Entries in one category run one at a time. Copying an environment stops every scheduled task until someone restarts it (*docs*).
- **Background sessions have no UI.** Test with the real identity and pass options explicitly in place of reading `GuiAllowed`.

## Concurrency

- **`FindLast()` plus one** lets two sessions read the same last row and insert the same number. Cite the range from the read to the assignment. Choose by the business rule:

| Need | Use | Cost |
| --- | --- | --- |
| Unique technical key | `AutoIncrement` | Gaps appear, a rolled-back number is never reused, one per table and it disables bulk inserts (*docs*) |
| Continuous numbering | Number series | Locks the series line, so sessions queue (*docs*) |
| Unique, gaps allowed, no blocking | Number series with gaps allowed, or `NumberSequence` | Not transactional (*docs*) |
| Read then write in the same table | `LockTable()` immediately before the read | Check affected rows and read scale-out before assuming blocking |

- **Locks.** `FindSet(true)` reads with an update lock and suits a loop that modifies every row. `Rec.ReadIsolation` (runtime 11.0) sets the level for one record variable. `LockTable()` affects every later read of that table in the transaction, so call it as late as possible. From version 23, tri-state locking lets reads after a write use read committed unless `LockTable` was called (*docs*).
- **A record read before a dialog is stale after it.** Read it again and compare before writing.

## Retries

Decide from the outcome of the first attempt:

| Outcome | Evidence | Action |
| --- | --- | --- |
| Failed before the commit | The error and no posted document for the key | Fix the cause, then run once more |
| Committed | Posted document or ledger entry matching the key | Stop. Report success. |
| Unknown | Timeout or dropped connection | Look up the result by a key derived from the intent, such as the external document number. Replay only after it is proven absent. If it cannot be proven, hand over to a person. |

`Released` means ready for the next stage and is not evidence of posting (*docs*). Derive the key from the intent, so every attempt carries the same one. Bound the attempts and quarantine what remains.

For HTTP callers, answer 429 and 503 with a cool-off that grows and is randomized. Online limits are per user: 6,000 requests in five minutes and five concurrent requests. An OData call ends at eight minutes with 408 and the gateway at ten with 504 (*docs*). Retry reads automatically. Reconcile writes first. For conditional updates also check the ETag.

Sources: [try methods](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-handling-errors-using-try-methods), [CommitBehavior](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/attributes/devenv-commitbehavior-attribute), [isolated events](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-events-isolated), [task scheduler](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-task-scheduler), [job queue](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-job-queue), [environment copy](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/administration/tenant-admin-center-environments-copy), [AutoIncrement](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/properties/devenv-autoincrement-property), [number sequences](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-number-sequences), [read isolation](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-read-isolation), [tri-state locking](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-tri-state-locking), [document status](https://learn.microsoft.com/dynamics365/business-central/ui-document-status), [operational limits](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/administration/operational-limits-online), [performance for developers](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/performance/performance-developer).
