# Independent review of PR 3 · 21 December 2026

Scope: [PR 3](https://github.com/Romen-Adama-Dev/business-central-skills/pull/3), head `e4448f5`, already merged when reviewed. [Previous report and Learn links](2026-12-21-v0.3.md). [New measurements](2026-12-21-v0.4.md). Severity describes the consequence of relying on the claim.

## High

1. **Upgrade could lose data.** Compare `git show e4448f5:skills/business-central/references/upgrade.md` with the destination length. Two different names with the same prefix can silently get the same truncated code. Reject overlength input before assigning and test rollback before the tag. A length check still needs a business mapping for case or whitespace collisions. The explicit restriction in [DataTransfer](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-data-transfer) says upgrade codeunits only despite the broader introduction. A direct copy cannot implement the example conversion.
2. **Passing a review does not certify posting safety.** LAB05 still scores a missing preview guard. It cannot prove a standalone preview sent anything. Conversely the ordinary sales event is too late to make an external notification atomic with the posting. See the trace below. Inspect suppression at the actual commit, not just at entry. Treat a rollback of uncommitted database changes separately from external effects.
3. **Case 13 was used for development.** The previous report records removing material from evidence and engineering after examining outcomes. Its final sample is a retest. Both that selection and running final answers in a separate packet undermine an unseen comparison. Use case 14 separately. Neither the old scenarios nor either key changed.

## Medium

- **Blindness and validation.** Inspect `git show e4448f5:evals/blind.py`. A fixed shuffle can be inverted given file order. A separate final batch reveals its revision to anyone knowing the design. Text can identify a guide even after shuffling. A missing grade was silently counted out. Use an unpredictable shuffle, a fresh key, two Boolean votes per response and rulings only on splits. Filenames cannot establish grader independence. Keep keys outside grader inputs.
- **Permission and symbol errors.** An escaped quote could hide a grant, a commented entry could appear as real, and package source could be absent. See [synthetic tests](../../tests/test_v04.py). Check quoted identifiers, uppercase package prefixes, an extended table and unknown rights separately. Use `python skills/business-central/scripts/al_permisos.py APP --symbols CACHE` to follow named, unambiguous includes with available source. Cycles stop. Exclusions, ambiguous names and missing source require manual review. On Base Application 28.5.54976.57206 the Page Inspection set followed Page Inspection - Objects and returned ten distinct entries. A union of declarations cannot certify effective permissions. Multi-object files, namespaces and conditional compilation still need inspection.
- **Translation false negative.** With the same unit ID in two file sections, a translated French unit hid a blank Spanish target. Run `python -m unittest discover -s tests -p test_v04.py -v`. The new check separates target languages. It does not evaluate translation quality.
- **Overstated performance claims.** [Database methods](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/optimize-sql-al-database-methods-and-performance-on-server) allow cached aggregates. [Partial records](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-partial-records) can trigger a JIT load. Measure queries before estimating a saving. Check [LockTable](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-locktable-method) under read scale-out.

## Source trace

Use one Microsoft Base Application package per cache. From the repository root run the following and inspect the enclosing conditions and call order. Numbers are one-based lines in SalesPost.Codeunit.al and PurchPost.Codeunit.al. Commit means the explicit site checked, not necessarily the first commit in the transaction.

Some package indexes omit codeunits found in source. Save this as a temporary Python script and run it with one package path as the argument. Open each matched file locally to inspect control flow.

```python
import sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as app:
    for path in app.namelist():
        if path.lower().endswith(('/salespost.codeunit.al', '/purchpost.codeunit.al')):
            lines = app.read(path).decode('utf-8-sig').splitlines()
            for n, line in enumerate(lines, 1):
                if line.strip().startswith(('FinalizePosting(', 'GenJnlPostPreview.ThrowError',
                                            'Commit();', 'OnAfterPostSalesDoc(', 'OnAfterPostPurchaseDoc(')):
                    print(path, n, line.strip().split('(')[0])
```

| Base Application builds (last component alternatives separated by /) | Sales finalization call → preview throw / commit → event | Purchase call → throw / commit → event |
| --- | --- | --- |
| 27.3.44313.46295 | 388 → 3297 / 395 → 400 | 282 → 3245 / 3251 → 288 |
| 27.4.45366.47621, 27.5.46862.52525/53716 | 388 → 3297 / 395 → 400 | 282 → 3248 / 3254 → 288 |
| 28.1.49838.51713 | 392 → 3333 / 407 → 412 | 285 → 3287 / 3293 → 291 |
| 28.5.54151.54951/55799, 28.5.54976.57206/57342/58250/58720 | 392 → 3336 / 407 → 412 | 285 → 3292 / 3298 → 291 |

On the default standalone path the preview throws during finalization before either publisher. Normal posting passes the explicit commit before the event. Purchases commit inside finalization. Inventory pick/put-away, suppression and preview bypass these sites. Check the caller discriminator for nesting, the handled sales preview hook and the purchase pre-commit hook. No runtime execution or claim about other releases.

## Lower severity and evidence labels

The old claim that every sentence was tagged was false. Read the [transaction guide](../../skills/business-central/references/transactions.md) with the following boundaries for runtime 16 exercises. Its source observations are build-specific. Online service limits are independent of AL runtime.

| Group | Evidence and limits |
| --- | --- |
| Posting, duplicates, rollback | Source supports ordering above. A duplicate on retry, delivery guarantees and rollback in an arbitrary caller are design risks. Verify earlier hooks and any intermediate commits. |
| Try methods, explicit commit restrictions, isolated events | Linked Learn pages support caught writes, online vs on-premises defaults, explicit-only CommitBehavior and isolation exceptions. For conditional Run see [Codeunit.Run](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/codeunit/codeunit-run-method). Logging is advice. |
| Background | Scheduler storage and failure reporting, ready-user identity, categories and stopped tasks after copy are documented. Transactional removal of a task on rollback is a field hypothesis here. Test before relying on it. Guard UI calls with GuiAllowed. |
| Numbering and locking | Learn supports gaps, series contention, update locks and isolation options. The duplicate race and stale record after a dialog are deductions. A series can allow gaps. Verify version and feature settings for tri-state locking. |
| Retry policy | Released is a status. Reconciliation, keys, jitter and quarantine are recommendations. [Online limits](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/operational-limits-online) distinguish OData concurrency, request rate, scheduled task concurrency and operation timeout. Do not extrapolate to every HTTP caller or gateway. |
| Testing | TestIsolation is a runner setting. A compiled test method does not prove rollback. The three-attempt rule is a heuristic. See [TestIsolation](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-testisolation-property). |

Reopened the Learn sources in the [previous audit table](2026-12-21-v0.3.md#audit-findings). Quit skips OnPostReport and exits without committing. ModifyAll can fall back for extension fields. The assignable name limit is 20 versus 30 otherwise. MCP configuration and dynamic discovery labels match the linked page. A cool-off for 429/503 does not promise a header. A copied task being stopped does not imply a particular job queue status. Verify these labels and limits again when changing versions.

## Reproduction and score audit

- `gh pr checks 3` showed successful checks. Export the head with `git archive --format=zip e4448f5 -o ../previous.zip`. In an extracted copy run `python -m unittest discover -s tests -v` (47 passed) and `python tests/compile_examples.py --symbols CACHE` (CodeCop clean). Generate `events Customer --type table --symbols CACHE` with al_simbolos.py. Put the ten platform attributes and signatures into a temporary runtime 16 codeunit, use Name for FIELD NAME and empty bodies. All ten compiled together. The first four new adversarial tests copied into that checkout produced two failures and two errors, including the then absent package options.
- Retallied the two private batches with the original `python evals/blind.py tally PACKET`. Of 234 initial and 78 final answers, the four rulings were Claude previous 11 fail, Claude draft 12 pass, Codex final 04 twice pass. The latter two benefit the final arm, but the explicit parity allowance supports accepting proposed checks. The draft ruling does not enter the final total. The rules require scoped tags on 11. No arm-specific rule found. Case 07 exposes the expected outcome in the guide, and 10 supplies build facts. Both limit inference.
- Recovered Claude 5/28/29/32 and Codex 2/28/30/28 (off, previous, draft, final out of 39). The published per-case shifts agree with the two-pass threshold. Claude had none, Codex gained two on 02 and 11 and lost three on 13. There is no aggregate equivalence test. Diagnostic variants mix interventions and cannot be pooled as independent repeats.
- Read the failed original responses. In 02 timing, duplicate delivery or rollback was missing. In 03 a factory replaced an explicit comparison. In 12 missing ApplicationArea was compounded by wrong notice lines or an inverted filter explanation. A fresh diagnostic also omitted the control. The changes target those omissions. Case 13 length experiment and all fresh outcomes are in the [comparison](2026-12-21-v0.4.md).
