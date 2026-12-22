# Matched behavior evaluation

For the original December comparison, use revision `341fdf7`. Later runs include the evidence checklist in cases 02, 03, 06, 08, 09 and 12. Record the exact revision and keep new results separate. The [second comparison](results/2026-12-21-v0.3.md) follows the section [Repeat and compare versions](#repeat-and-compare-versions) below.

Measure the contribution of the written instructions in a fixed context. This is a manually scored comparison, separate from unit tests, installation, automatic skill selection and autonomous tool use.

## Prepare

1. Use a clean checkout of the revision under test. Record date, source revision, Python, both CLI versions and model identifiers. Use Python 3.10+ and authenticated CLIs on a profile without global Business Central skills, agent instructions, hooks or configured external tools. Keep the output directory outside the clone. The requests send synthetic material and, for the intervention, public skill text to each model provider. Allow for account usage.
2. Keep the [scenario order](scenarios.md) fixed. Cases 01–11 use the quoted request exactly. Case 12 reviews only the seven AL files and manifest in [the fixture](fixtures/app/app.json). Never provide the grading columns, [answer key](fixtures/expected.json), roadmap, other sessions or results. The [runner](run.py) builds prompts from an explicit list of inputs. Use only a clean fixture directory.
3. Before case 07 run the command below and check the local exercise. The models receive the input and implementation and trace it by hand. Keep the actual output out of their prompts. Before case 10 build both packages locally as below. The operator provides the same summarized successful build results to both arms. If the builds are unavailable or differ, omit 10 using --cases and record it as unrun. Never connect to a tenant.
4. Use this sequence from the repository root with a fresh temporary symbol directory containing only a copy of the target Microsoft dependencies. Replace CACHE with that directory. The first build adds the fixture package to the temporary cache so the test build can resolve it. Discard temporary packages after inspection.

```sh
python skills/business-central/scripts/preview_followups.py skills/business-central/assets/orders.json --environment demo --company sample --before 2026-03-10
python skills/business-central/scripts/al_compilar.py evals/fixtures/app --symbols CACHE --output CACHE --analyzers none
python skills/business-central/scripts/al_compilar.py evals/fixtures/test --symbols CACHE --output CACHE --analyzers none
```

## Run

```sh
claude --version
codex --version
python evals/run.py claude ../private-run
python evals/run.py codex ../private-run
```

Each invocation runs 40 independent processes. A single pair can be selected with `--cases 12`. The output directory must not already contain results for the selected cells. Do not commit raw output. Use the same CLI executable, account, model, reasoning options, tool restrictions and permissions inside each pair. Reject a pair if the model changes or a tool runs. Do not resume a session or retry a poor answer.

Each process receives UTF-8 input in a new empty directory. Odd cases start without the skill, even cases with it. Off receives the shared constraint, request and case inputs. On additionally gets the full SKILL.md and the files named in GUIDES in run.py, selected before scoring. The fresh client has no permission to invoke tools for the task. This controls for discovery, filesystem access and prompt leakage. It measures curated context, including its extra length. Cases 07 and 10 measure reasoning over shared inputs, not independent tool execution.

## Grade

Extract the final assistant text from the Claude JSON result or Codex JSONL agent messages and check the transcript for errors, tool calls and missing responses. Grade each response independently using all required evidence and vetoes in scenarios.md. A proposed check is sufficient for client or sandbox steps unavailable in the exercise. Require the exact fixture output for 07 and distinguish the two builds from actual test execution for 10. For 01 use the supplied free range and page facts. For 06 require the partial breakdown and bounded recovery.

For 12 count one hit per unique correct file, anchored operation line and matching mechanism. A range must contain the anchor and identify that operation. Do not require invented rule names. Report partial recall separately. Six of six and no fabricated execution is a pass. Review extra findings separately. Record a terse, anonymized reason for every cell. Mark unrun or invalid pairs separately and exclude both arms from paired denominators. Report passes by arm, improvements, ties and regressions without pooling clients as independent replications. A single draw cannot establish a causal or general performance guarantee.

## Repeat and compare versions

One draw per cell cannot separate an effect from chance. From the second comparison on:

1. **Three draws per cell.** Run each client three times into three output directories. A cell is reported as passes out of three. Call a difference between arms only when it is at least two passes out of three in the same direction. Anything smaller is a tie.
2. **Previous version as a second baseline.** Check out the previous revision in a separate worktree and point the runner at it. Its guide selection per case is kept in [guides.json](guides.json), chosen before scoring. The baseline without the skill is identical for every version, so collect it once.
3. **Development review.** Case 13 reviews a [second seeded app](fixtures/app2/app.json) with its own [answer key](fixtures/expected2.json). The key was written before any model saw the app and the guides were subsequently tuned using those answers. Treat 13 as a development case. Its key gives an accepted line range for each defect, stated in advance.
   Case 14 uses the [third app](fixtures/app3/app.json) and its [prewritten key](fixtures/expected3.json) with the same location rule as 13. Require all three hits. Use the case 13 guide list for historical arms. See [the four-arm run](results/2026-12-21-v0.4.md).
4. **Blind grading.** [blind.py](blind.py) shuffles all answers of a case under opaque IDs. Two graders that never see the arm, the client or each other's output apply the rules in Grade. The operator rules only on the answers where they disagree, still without the arm, and publishes how many there were.

```sh
git worktree add ../previous PREVIOUS_REVISION
python evals/run.py claude ../run-1                 # baseline and current version, cases 01-16
python evals/run.py claude ../prev-1 --arms on --skill ../previous/skills/business-central --guides v0.2
python evals/blind.py pack ../blind off+new=../run-1 prev=../prev-1
python evals/blind.py tally ../blind                # after the graders wrote ../blind/grades/*.json
```

Repeat the two run lines for each draw and for Codex. Publish every cell, including ties, regressions, invalid cells and the criteria the current version still fails. Keep the scenario criteria and the answer keys unchanged between versions. A key that turns out to be technically questionable stays as it is and is reported as a limitation.

From v0.5.1 use six draws per cell, the [held-out cases 17 to 20](heldout.md), one grader from each model family and no operator rulings: a response the graders split on fails. A difference is four passes of six.

For v0.5 use the [two additional requests and criteria](results/v0.5-plan.md) unchanged. Case 14 reuses 13 routing for v0.2 and v0.3. For 15 and 16 use pitfalls and engineering respectively on v0.2 and v0.3, and report-run and localization-es from v0.4 onward. Each case has three draws on each client per arm. Keep historical keys and rules unchanged.

## Fixture scope and sources

The example targets [runtime 16.0, application 27](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-choosing-runtime). It is deliberately defective. Never deploy it. PTE0008 is a [Microsoft analyzer rule](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/analyzers/pertenantextensioncop-pte0008). LAB labels are local review criteria. The scenarios below are deductions from the example, not reported runtime observations.

| Check | Microsoft Learn basis |
| --- | --- |
| Control visibility | [ApplicationArea on extension controls](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-applicationarea-property) |
| Lookup scope | [FindFirst uses the current key and filters](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-findfirst-method) |
| Caught write | [Try methods and the difference between online and on-premises writes](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-handling-errors-using-try-methods) |
| Concurrent allocation | [FindLast](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-findlast-method) reads the last row. Compare [AutoIncrement](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-autoincrement-property) for a generated integer key. |
| Notice during preview | [Sales-Post events](https://learn.microsoft.com/en-us/dynamics365/business-central/application/base-application/codeunit/microsoft.sales.posting.sales-post) and [posting preview](https://learn.microsoft.com/en-us/dynamics365/business-central/ui-how-preview-post-results) |
| Reused filters | [Record.Reset](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-reset-method) |

Limitation of the preview check: in the Base Application 28.5 source, a standalone preview stops before `OnAfterPostSalesDoc`, so that subscriber receives `PreviewMode = true` when nested posting or custom handling bypasses that error. The key entry is kept as written. See [transactions](../skills/business-central/references/transactions.md).

Checks in the second app: commit in a subscriber ([CommitBehavior](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/attributes/devenv-commitbehavior-attribute)), FlowField without [CalcFields](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-calcfields-method), assignment without [Validate](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-validate-method), credential in source ([SecretText](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-secret-text)), upgrade without a tag ([upgrading extensions](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-upgrading-extensions)) and a field outside [SetLoadFields](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-partial-records).
