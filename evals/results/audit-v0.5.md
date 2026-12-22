# Audit of v0.5 · 22 December 2026

An independent review of commit `5cbd393` before merging. Each finding says whether it was checked by running something, by reading a source, or is still a hypothesis. The fixes are in the 0.5.1 changes and the [v0.5.1 results](2026-12-22-v0.5.1.md).

## Findings, most severe first

| # | Finding | How it was checked | Status |
| --- | --- | --- | --- |
| 1 | The reported gain of v0.5 over v0.4 (33 to 37 and 33 to 38 of 48) is inside the run-to-run noise. The same v0.3 skill scored 26/39 with Codex in the v0.4 comparison and 33/39 in the v0.5 comparison; with Claude Code 27 and 32. | Arithmetic on the tables published in this folder | Addressed with six draws and held-out cases |
| 2 | Neither Claude Code gain is independent of the tuning. For case 11 the pre-measurement record names the missing criterion and the upgrade guide gained a sentence that states it. Case 12 kept no sentence of its own (its pilot paragraph was discarded), but its prompt includes the engineering guide, which gained a sentence written from the failing answers of case 13. | Read [the record](v0.5-plan.md) and the diff | All five sentences removed and measured; two restored |
| 3 | The Codex gain on case 16 matches the no-skill score (3/3). Earlier versions scored 0/3 with an unrelated guide. | Read the published table | Reported as a tie with no skill |
| 4 | The published command did not send v0.4 the guides the report names. With `--guides v0.4`, cases 15 and 16 received pitfalls and engineering. | Ran `run.prompt` for each version | Guide list fixed, both cases rerun |
| 5 | The container test runner wrote its result to the user's temp folder. `Run-TestsInBcContainer` throws when that path is not shared with the container. | Read the [BcContainerHelper source](https://github.com/microsoft/navcontainerhelper/blob/main/AppHandling/Run-TestsInNavContainer.ps1). Not executed. | Path fixed, script moved out of the skill, still never run |
| 6 | The telemetry query returned nothing. Business Central emits `LAB0001` as `ALLAB0001` and the key `stage` as `alstage`. | Read [Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-instrument-application-for-telemetry-app-insights) | Fixed |
| 7 | The report guide told the reader to reopen the request page, which the grading of case 15 did not accept as a second run. | Read the guide and the results | Fixed. Case 15 is no longer unseen for that guide |
| 8 | The new guides had no measured benefit: reports and Spain scored 0/6 with Claude Code, and API, telemetry and distribution had no case. | Read the published tables | Cases 17 to 19 added |
| 9 | `doctor.ps1` does not start under the `Restricted` execution policy, the effective default on Windows clients. | Ran it with `-ExecutionPolicy Restricted`; read [about_Execution_Policies](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies) | Documented command passes the policy |
| 10 | The Claude Code plugin installed the whole repository, including the answer keys. | Installed into a temporary profile and listed the cache | Each plugin installs its skill folder |
| 11 | The Codex command ran an unpinned third-party installer. | Read the command; `npm view skills version` | Version pinned |
| 12 | Both graders belonged to the model family of one evaluated client, and the author of the guides ruled the 17 split decisions. | Read the results | One grader per family in v0.5.1. Whether the earlier rulings were biased cannot be checked: the answers are private |

Smaller points: the README no longer said what the project is, any usage error suggested the dependency check, and the release contract covers 27 hand-picked entries of which two only prove that an object exists.

## What held

| Check | Result |
| --- | --- |
| Unit tests on Windows, Python 3.13 | 57 passed |
| Unit tests on Ubuntu under WSL, Python 3.14 | 57 passed, 1 skipped (Windows only) |
| Claude Code plugin install into a clean profile | Installed; SKILL.md identical to the commit |
| Codex install into a clean profile | Installed; folder identical |
| `doctor.sh` and the offline demo on Ubuntu | Ran; the diagnostic exits 2 when something is missing |
| Release contract against BC 28.5 symbols | `27 entries, 0 differences` |
| API page rules, object ranges and AS0054 | Match Microsoft Learn |

## Not checked

macOS beyond the CI run. Skill discovery inside a live Codex session. Anything against a container or a tenant. The release contract against BC 27.3.
