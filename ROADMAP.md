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

- [ ] Symbol lookup: page controls and actions, enum values, permission set contents and report datasets.
- [ ] Symbol lookup: implicit table events (insert, modify, delete, rename, validate) with ready-to-paste subscribers.
- [ ] ID inventory: read ranges reserved by other apps from their packages, not only from local source.
- [ ] Permission helper: list the tables an app touches and compare them with its permission sets.
- [ ] Translation helper: report labels missing from each XLIFF target file.
- [ ] Upgrade guide: worked example with an upgrade tag, a data transfer and a rerun test.
- [ ] Report guide: worked example that adds a layout with a report extension and selects it for one run.
- [ ] Spanish localization notes: SII, VeriFactu, IGIC and electronic invoicing touchpoints an extension must respect.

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
