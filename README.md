# Business Central Skills

[![Tests](https://github.com/Romen-Adama-Dev/business-central-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/Romen-Adama-Dev/business-central-skills/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[Español](README.es.md)

An agent skill for **Microsoft Dynamics 365 Business Central** in Claude Code and Codex. Learn AL with a small page extension, check an event signature against local symbols, review an upgrade or plan a recurring workflow with MCP.

One [SKILL.md](skills/business-central/SKILL.md) routes requests to focused guides. Six Python tools run locally. Start with the offline demo without a tenant, credentials or extra packages.

## Install

Use Python 3.10+ and Git. On some systems use `python3` or `py -3` in place of `python`.

```sh
git clone https://github.com/Romen-Adama-Dev/business-central-skills.git
cd business-central-skills
python install.py ~
```

This copies the skill to `~/.claude/skills/business-central` and `~/.agents/skills/business-central`. Replace `~` with an existing project path for a project install. Add `--client claude` or `--client codex` to install one copy. You can also copy the entire [skill folder](skills/business-central/SKILL.md) manually.

Open a new session. Invoke `/business-central` in Claude Code or `$business-central` in Codex. The agent can also match tasks by description. The installer refuses to overwrite an existing destination. After `git pull`, rerun with `--update` to replace the installed copy; local edits in that copy are discarded, so save them first. To uninstall, remove only the installed business-central folder from the selected client.

### Local plugin and discovery

From the clone, Claude Code 2.1.302 validated both manifests and installed the local marketplace plugin in an isolated profile. Use the plugin as an alternative to the Claude copy above. The final command lists one skill, `business-central`, without installing it.

```sh
claude plugin validate .
claude plugin install business-central --marketplace ./
npx --yes skills add . --list
```

See the [latest paired evaluation](evals/results/2026-12-21-v0.4.md), the [first one](evals/results/2026-12-21.md) and the [reproduction procedure](evals/run.md) for what was measured separately from installation.

## Try it in a minute

From the repository root:

```sh
python skills/business-central/scripts/preview_followups.py skills/business-central/assets/orders.json --environment demo --company sample --before 2026-03-10
```

Four synthetic orders are scanned. **A100** is the only candidate. The preview excludes closed orders, orders already handled and orders due on the cutoff. It does not write to Business Central or send messages.

## What to ask

| Prompt | Guide |
| --- | --- |
| “Teach me AL by adding a read-only field to the Customer Card.” | [First hour](skills/business-central/references/start.md) |
| “Should I use a subscriber or an interface for a new shipping provider?” | [Design patterns](skills/business-central/references/design.md) |
| “This works in the UI but fails in a job. Find the first difference.” | [Debugging and AL tests](skills/business-central/references/engineering.md) |
| “Before I merge this report extension, what usually breaks?” | [Field-tested pitfalls](skills/business-central/references/pitfalls.md) |
| “Does this subscriber run during posting preview, and can a retry send it twice?” | [Transactions](skills/business-central/references/transactions.md) |
| “Write the failing test first, then fix the bug.” | [Testing and debugging](skills/business-central/references/testing.md) |
| “This report takes two minutes. Measure before changing anything.” | [Performance](skills/business-central/references/performance.md) |
| “Replace this text field with a code without losing data.” | [Upgrade example](skills/business-central/references/upgrade.md) |
| “Compile this app and its analyzers on a server without VS Code.” | [Toolchain](skills/business-central/references/toolchain.md) |
| “Review this change for permission leaks and cross-company access.” | [Security](skills/business-central/references/security.md) |
| “Which MCP tools can read orders in this sandbox? Make no changes.” | [MCP configuration and contracts](skills/business-central/references/mcp.md) |
| “Design a daily follow-up job that survives a timeout without duplicates.” | [Automation and recovery](skills/business-central/references/automation.md) |
| “Challenge this release plan and tell me what evidence is missing.” | [Code review and release](skills/business-central/references/review.md) |

## Use the tools independently

Run from the clone and replace paths with your project and its symbol cache. The AL helpers default to English. Use `--lang es` for Spanish messages and help. Both sets of aliases work in either language. Compiler diagnostics and AL identifiers keep their original text. Keep `al_cli.py` alongside the three scripts.

```sh
python skills/business-central/scripts/al_ids.py ../my-app --next codeunit --count 2
python skills/business-central/scripts/al_simbolos.py events "Sales-Post" OnAfterPostSalesDoc --symbols ../my-app/.alpackages
python skills/business-central/scripts/al_simbolos.py controls "Customer Card" Name --symbols ../my-app/.alpackages
python skills/business-central/scripts/al_permisos.py ../my-app
python skills/business-central/scripts/al_traducciones.py ../my-app
python skills/business-central/scripts/al_compilar.py ../my-app
```

| Tool | Requirements and limits |
| --- | --- |
| ID inventory | Local app.json and AL source. Regex-based suggestions cannot reserve IDs or inspect other installed apps. |
| Symbol lookup | Trusted .app packages. Searches objects, fields, events, methods, page controls and actions, enum values, report datasets, permission sets and available source. Drafts subscribers, including the platform's table events. Uses the latest cached version per publisher and name. |
| Compiler | Trusted AL compiler, matching symbols and a compatible .NET runtime for alc.dll. Builds a temporary copy by default and leaves artifacts locally. Use an exclusive output directory. Review project settings and analyzer paths. |
| Permission coverage | Local AL source. Reports own tables and runnable objects that no permission set of the app covers. Text analysis, not a test with the real role. |
| Translation gaps | The compiler-generated `.g.xlf` and the language files beside it. Reports missing, changed and stale labels. |
| Follow-up preview | Synthetic JSON with a strict schema. No network, scheduler or apply mode. |

The AL helpers use exit code 0 for success, 1 for a failed check, insufficient IDs or a missing match, and 2 for input or environment errors. Use `--help` for options.

## Scope and contributions

MCP connectivity and sandbox permissions come from your host and Business Central configuration. The skill does not install a server, grant access, schedule jobs or deploy extensions. Check examples against your runtime. Keep tenant data, private code and credentials out of issues.

See the [roadmap](ROADMAP.md), [contributing](CONTRIBUTING.md), [behavior checks](evals/scenarios.md), [design references](ACKNOWLEDGMENTS.md) and the [MIT license](LICENSE). Independent community project.
