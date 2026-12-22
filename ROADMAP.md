# Roadmap

This started as a study project: how far can a single, lightweight skill take an assistant on real Business Central work? The plan below is ordered by what makes the skill more trustworthy first and broader second. Items are proposals, not commitments. Open an issue to discuss any of them.

## Now: v0.2, prove it works

- [x] Run every [behavior check](evals/scenarios.md) with and without the written skill context on Claude Code and Codex. See the [results and limitations](evals/results/2026-12-21.md).
- [x] Add an original AL fixture and [six scored findings](evals/fixtures/expected.json).
- [x] Package a Claude Code plugin and marketplace entry. Verify local CLI installation and skills CLI discovery.
- [x] Give the AL helpers English output and help text, keeping the Spanish aliases.
- [x] Run the compiler helper on Linux in CI against a [standalone sample](examples/standalone/Packing.Codeunit.al) with the NuGet compiler package.
- [x] Add a [changelog](CHANGELOG.md).
- [ ] Tag the release after review.

## Next: v0.3, deeper AL coverage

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
- [ ] Local-only container test runner with demonstrated test and upgrade results.
- [x] Retest every weak v0.4 case after an isolated change.
- [x] Compile examples for reports, Spain, distribution, telemetry and APIs.
- [x] Compare guide dependencies on two Business Central versions.

## Proposed next releases · keep the default skill small

Keep optional material behind a single route. Do not bundle models, course copies, compilers or symbols.

- [ ] **v0.6 · Learn by building.** Map [MB-820 study objectives](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-820) to short original AL labs. Pick one objective, attempt a failing example, ask for a hint and prove the fix on a new input. Record progress locally by objective. Begin with records, page extensions and permission checks. Test transfer to a second unseen project after one week.
- [ ] **v0.6 · Local review before model review.** Generate a file inventory with operation lines, flag likely omitted ApplicationArea and FlowField reads, then ask for counterexamples. Measure false positives on clean controls alongside cases 12 and 13.
- [ ] **v0.7 · Optional offline tutor.** Load one short lesson and one synthetic example through [Ollama](https://docs.ollama.com/faq). Preload the model, disable cloud features, bind to loopback, block external traffic and disable remote tools and fallback. Require an offline smoke test with a synthetic marker and network trace before claiming privacy. Test small context budgets against the same rubric.
- [ ] **v0.8 · [Antigravity](https://antigravity.google/docs/skills/) compatibility.** Try native discovery first. Keep a single source for the skill and add a thin adapter only if needed. Verify installation, the offline demo, symbol lookup and refusal of a cloud target.
- [ ] **Cross-platform development.** Expand the Linux and macOS standalone compiler smoke test to a real dependency cache supplied outside Git. Verify IDE completion and debugging separately from compilation. Keep Windows container tests distinct.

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
