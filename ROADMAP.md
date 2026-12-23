# Roadmap

This started as a study project: how far can a single, lightweight skill take an assistant on real Business Central work? The plan below is ordered by what makes the skill more trustworthy first and broader second. Items are proposals, not commitments. Open an issue to discuss any of them.

## v0.2, prove it works

- [x] Run every [behavior check](evals/scenarios.md) with and without the written skill context on Claude Code and Codex. See the [results and limitations](evals/results/2026-12-21.md).
- [x] Add an original AL fixture and [six scored findings](evals/fixtures/expected.json).
- [x] Package a Claude Code plugin and marketplace entry. Verify local CLI installation and skills CLI discovery.
- [x] Give the AL helpers English output and help text, keeping the Spanish aliases.
- [x] Run the compiler helper on Linux in CI against a [standalone sample](examples/standalone/Packing.Codeunit.al) with the NuGet compiler package.
- [x] Add a [changelog](CHANGELOG.md).
- Historical note — v0.2 has no release tag. The next published tag after v0.1.0 was v0.5.1.

## v0.3, deeper AL coverage

- [x] Audit the earlier guides against Microsoft Learn and the Base Application source. See the [findings and the second evaluation](evals/results/2026-12-21-v0.3.md).
- [x] Symbol lookup: page controls and actions, enum values, permission set contents and report datasets.
- [x] Symbol lookup: platform table events (insert, modify, delete, rename, validate) with ready-to-paste subscribers.
- [x] Permission helper: compare the objects an app declares with its permission sets and list the other tables it uses.
- [x] Translation helper: report labels missing from each XLIFF target file.
- [x] Upgrade guide: [worked example](skills/business-central/references/upgrade.md) with an upgrade tag and rerun cases. It compiles. The rerun was not executed on a server.
- [x] Guides for [transactions](skills/business-central/references/transactions.md), [testing](skills/business-central/references/testing.md) and [performance](skills/business-central/references/performance.md).
- [x] Repeat the evaluation with three draws per cell, blind grading and a second seeded app. Case 13 informed later guide edits.

## v0.4 review

- [x] [Independent audit](evals/results/audit-v0.3.md) and [four-arm comparison](evals/results/2026-12-21-v0.4.md) with a new third fixture.
- [x] ID inventory: read ranges reserved by other apps from their packages, not only from local source.
- [x] Permission helper: resolve what the included standard sets grant.
- [ ] Run the upgrade example and the AL test facts in a container, and publish the output.
- [x] Report guide: worked example that adds a layout with a report extension and selects it for one run.
- [x] Spanish localization notes: SII, VeriFactu, IGIC and electronic invoicing touchpoints an extension must respect.

## v0.5, uso diario

- [x] One-command marketplace and Codex installs from a clean directory.
- [x] Dependency diagnosis, recovery commands and explicit verification limits.
- [ ] Local-only container test runner with demonstrated test and upgrade results. The script is in examples/local-tests and has never run.
- [x] Retest every weak v0.4 case after an isolated change.
- [x] Compile examples for reports, Spain, distribution, telemetry and APIs.
- [x] Compare guide dependencies on two Business Central versions.

## Proposed next releases · keep the default skill small

Keep optional material behind a single route. Do not bundle models, course copies, compilers or symbols.

- [x] **Learn by building.** The optional [bc-learn](skills/bc-learn/SKILL.md) skill has eleven original labs, ten of them with a compiled AL starter, across the six [MB-820 areas](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-820) and a local progress record.
- [ ] **Learn by building, measured.** Test with real learners and check transfer to an unseen project after one week. Nothing about learning has been measured yet.
- [ ] **v0.6 · Local review before model review.** Generate a file inventory with operation lines, flag likely omitted ApplicationArea and FlowField reads, then ask for counterexamples. Measure false positives on clean controls alongside cases 12 and 13.
- [x] **Offline tutor, request side.** [tools/offline_tutor.py](tools/README.md) sends a compact core and one guide to a loopback Ollama server and refuses remote hosts and remote models.
- [x] **Offline tutor, measured.** Four models from two families, up to 32B. On Colab Qwen passed 2 of 24 by agreement and 3 after adjudication. Gemma passed 0 of 24. See the [grading details](evals/results/2026-12-23-windows-colab.md#3-offline-tutor-on-a-colab-gpu). All passes were on performance. Not recommended.
- [ ] **Offline tutor, decide.** Either narrow it to tasks a local model can check, such as finding the guide section and the exact check to run, and measure that, or remove it in v0.6. Do not tune guides to these answers.
- [x] **[Antigravity](https://antigravity.google/docs/skills/).** Antigravity IDE 2.5.5 on Windows found both skills in `~/.agents/skills`, ran the offline demo and reported the missing symbols. [One session](evals/results/2026-12-23-windows-colab.md#2-antigravity).
- [ ] **Used for real.** Two weeks of real Business Central tasks with one line each: task, client, whether the skill or a helper helped, got in the way or made no difference. Synthetic cases are all that is measured so far.
- [ ] **Claude directory.** Validate with `claude plugin validate --profile directory --strict` and submit the plugins to the claude.ai directory after a tagged release.
- [ ] **Local container run.** Run `examples/local-tests` and the upgrade example in a disposable Windows container with Hyper-V isolation.
- [ ] **CLI-Anything, maybe.** An experiment, not a commitment: compare a generated CLI for BcContainerHelper or the Business Central API with the current helpers.
- [ ] **Cross-platform development.** Expand the Linux and macOS standalone compiler smoke test to a real dependency cache supplied outside Git. Verify IDE completion and debugging separately from compilation. Keep Windows container tests distinct. The guide examples compiled on a Mac against 27.3 and 28.1 caches, [by hand](evals/results/2026-12-22-macos.md), not in CI.

## Later: v1.0, beyond one skill

- [ ] A review-only companion skill that returns findings in a fixed schema, suitable for pull request checks.
- [ ] A GitHub Action that runs the ID inventory and the compiler helper on pull requests and comments the analyzer delta.
- [ ] A reference MCP server for the read-only preview pattern in the [MCP playbook](skills/business-central/references/mcp.md), with a container to try it.
- [ ] Guides for telemetry queries, performance profiling and page scripting tests.
- [ ] A second skill for functional consultants: setup, posting groups, dimensions and month-end questions answered against a sandbox.
- [ ] Explore the same approach for other ERPs once the Business Central skill has measured results.

## Learning track

Topics worth studying alongside the roadmap, each ending in something published here.

| Topic | Output |
| --- | --- |
| Agent skill authoring and evaluation | The scored fixtures and published results above |
| Model Context Protocol servers and authorization | The reference read-only server |
| AL-Go for GitHub and pipelines | The pull request action |
| Business Central telemetry and KQL | The telemetry guide |
| Microsoft Learn paths for Business Central developers (MB-820) | Corrections and runtime notes in the guides |

## Not planned

- Bundling Microsoft compilers, symbols or application source.
- Publishing, posting or changing schemas without explicit approval in the session.
- Tenant-specific conventions. Keep those in the project's own instructions.
