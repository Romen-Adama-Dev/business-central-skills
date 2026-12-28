# Changelog

## Unreleased

- Separate unanimous and adjudicated tutor results, validate packets and correct the trace report.
- Add a guide for missing events and extensibility requests.
- Add the checks for an app that is ready to publish from VS Code: folder to open, launch configuration, version conflict and order when splitting an app.

## 0.5.1 — 2026-12-23

- Measured the offline tutor on a Colab GPU with two larger models, a trace of selected calls and two graders. Both passed 2 of 24 and 0 of 24. Adjudication gave 3 and 0. It stays experimental and is not recommended. See the [Windows and Colab checks](evals/results/2026-12-23-windows-colab.md).
- Verified on Windows the compiler discovery from the AL extension and `doctor.ps1`, and in Antigravity IDE the discovery of both skills from `~/.agents/skills`, the offline demo and the symbol lookup. Gemini CLI discovers both skills.
- Added the Colab runner, blind packing and tally in [evals/colab](evals/colab/README.md).

- Fixed the telemetry query, which filtered on an event ID Business Central never emits, and the report check, which did not show the layout of the next run.
- Fixed the container test runner's result path and moved the runner out of the installed skill. It has still never run against a container.
- Removed three guide sentences written from the failing answers of evaluation cases. Two others, in design and upgrade, were removed, measured and restored.
- Each plugin now installs only its skill folder, with its manifest in the marketplace file so Codex keeps the short skill name. The Codex command pins the installer version.
- Moved the setup paragraph out of SKILL.md and the release checker to tools/.
- Added the optional `bc-learn` skill with eleven labs and a local progress record. Ten labs have an AL starter, and those compile.
- Added an offline tutor script for a local Ollama server. It refuses redirects, names that are not loopback literals and guides outside the references folder. Unit tests use a mock server.
- Ran the tools, both installs and the AL builds on a real Mac: [macOS checks](evals/results/2026-12-22-macos.md). Documented the two-step install for Claude Code versions without `--marketplace`.
- The offline tutor now limits the answer length. Against a real model a full context kept it writing for minutes. It has run against two local models: 2 and 0 of 12 held-out answers passed a non-blind grading.
- Added four held-out cases, six draws per cell and the [v0.5.1 results](evals/results/2026-12-22-v0.5.1.md), including the [audit of v0.5](evals/results/audit-v0.5.md).

## 0.5.0 — Unreleased

- Added one-command marketplace and Codex instructions, environment diagnostics and an offline symbol contract check.
- Added examples for API contracts, distribution, telemetry and Spanish reporting. The guide compilation now includes the report extension.
- Added a Windows container runner. Only its rejection paths have been tested. Publication and server tests remain unverified.
- Added two behavior cases and [isolated trials](evals/results/v0.5-plan.md). Added macOS to the offline and standalone build matrix.

## 0.4.0 — Unreleased

- [Audited v0.3](evals/results/audit-v0.3.md) and [compared four arms](evals/results/2026-12-21-v0.4.md) with a third review app.
- Added package ranges and recursive included permission sets via `--symbols`. Separated XLIFF languages and tightened blind vote checks.
- Added a one-run [report example](examples/report/LayoutLabExtra.ReportExt.al) and [Spanish localization notes](skills/business-central/references/localization-es.md).

## 0.3.0 — Unreleased

- Corrected statements that Microsoft Learn or the Base Application source do not support: where `OnAfterPostSalesDoc` runs in a preview and against the commit, `CurrReport.Quit`, scheduled task failures, job queue entries after an environment copy, `ModifyAll` conditions, permission set name length and the MCP configuration names. See the [audit](evals/results/2026-12-21-v0.3.md).
- Added guides for [transactions](skills/business-central/references/transactions.md), [testing and debugging](skills/business-central/references/testing.md), [performance](skills/business-central/references/performance.md) and a compiled [upgrade example](skills/business-central/references/upgrade.md). Added least privilege to the security guide and claim labels to the testing guide.
- Symbol lookup: `controls`, `values`, `dataset`, `permissions`, and platform table events in `events`.
- New helpers: `al_permisos.py` for permission coverage and `al_traducciones.py` for translation gaps.
- Evaluation: three draws per cell, blind grading by two graders, the previous version as a second baseline and a second seeded app. Negative results are in the report.

## 0.2.0 — Unreleased

- Added [Parcel Lab](evals/fixtures/app/app.json), a deliberately flawed runtime 16.0 AL extension, a separate test app and [six review targets](evals/fixtures/expected.json).
- Added a [paired evaluation runner](evals/run.md) and [48 scored responses](evals/results/2026-12-21.md). The single-run comparison includes negative results and a regression in exact source locations.
- Added a Claude Code plugin manifest and local marketplace entry. Verified local discovery with the skills CLI.
- Changed default AL helper messages and help to English. Use `--lang es` for Spanish. Existing Spanish commands and flags remain available. Standalone script users must copy the shared `al_cli.py` module as well.
- Added the [pitfalls checklist](skills/business-central/references/pitfalls.md), [toolchain guide](skills/business-central/references/toolchain.md) and the installer update option.

## 0.1.0

- Initial [public release](https://github.com/Romen-Adama-Dev/business-central-skills/releases/tag/v0.1.0) with a shared Claude Code and Codex skill and a Python installer.
- Included AL symbol lookup, ID inventory, local compilation and an offline follow-up demonstration.
- Included design, development, review, security, MCP and automation guides, manual scenarios and offline CI checks.
