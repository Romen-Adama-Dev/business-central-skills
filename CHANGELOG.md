# Changelog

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
