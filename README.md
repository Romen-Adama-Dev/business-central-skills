# Business Central Skills

Claude Code · [marketplace](https://code.claude.com/docs/en/discover-plugins)

```sh
claude plugin install business-central --marketplace Romen-Adama-Dev/business-central-skills
```

[Codex](https://developers.openai.com/codex/skills/) · [skills CLI](https://github.com/vercel-labs/skills)

```sh
npx --yes skills add Romen-Adama-Dev/business-central-skills --skill business-central --agent codex --global --yes
```

Pick one. Install Git and the client first, plus Node.js with npx for Codex. PowerShell users can use `npx.cmd`. Both install from main for your user. Avoid duplicating an existing manual install. [Español](README.es.md) · [MIT](LICENSE)

In a fresh session try `/business-central:business-central` in Claude or `$business-central` in Codex and ask “Run the bundled local orders demo and explain what would change without sending anything.” The agent should locate the installed skill directory. Expect four scanned orders, only A100 eligible and zero changes.

Update Claude Code with these commands:

```sh
claude plugin marketplace update business-central-skills
claude plugin update business-central@business-central-skills
```

The terminal examples below use an optional checkout and Python 3.10+.

See the [latest paired evaluation](evals/results/2026-12-22-v0.5.md), the [first one](evals/results/2026-12-21.md) and the [reproduction procedure](evals/run.md) for what was measured separately from installation.

## Local preflight

Examples compiled for runtime 16.0 with BC 28.5 symbols. Also compared 27 contract entries on BC 27.3. From the project use the installed skill path. For Codex run `& "$HOME/.agents/skills/business-central/scripts/doctor.ps1"` in PowerShell or `sh "$HOME/.agents/skills/business-central/scripts/doctor.sh"` on Linux or macOS. For Claude ask the agent to run the active plugin's doctor. [Outputs and recovery](evals/results/v0.5-doctor.md). The experimental container runner can publish to a specially marked local lab.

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

MCP connectivity and sandbox permissions come from your host and Business Central configuration. The skill does not install a server, grant access, schedule jobs or deploy to cloud environments. Check examples against your runtime. Keep tenant data, private code and credentials out of issues.

See the [roadmap](ROADMAP.md), [contributing](CONTRIBUTING.md), [behavior checks](evals/scenarios.md), [design references](ACKNOWLEDGMENTS.md) and the [MIT license](LICENSE). Independent community project.
