# Build, inspect and test without the editor

Use this when no VS Code window is available: an agent session, a server or CI. Confirm each tool on the machine before promising a result. Versions below were read in December 2026; check the linked pages for later releases.

## Runtime decides the syntax

`runtime` in app.json must be supported by every environment the app is deployed to. Read it before using a language feature.

| runtime | Business Central | First available |
| --- | --- | --- |
| 11.0 | 22 (2023 wave 1) | `ReadIsolation`, `ErrorInfo` actions, event name as identifier |
| 12.0 | 23 (2023 wave 2) | Namespaces, `SecretText` |
| 13.0 | 24 (2024 wave 1) | ToolTip on table fields |
| 14.0 | 25 (2024 wave 2) | Ternary operator, `this`, interface `extends`, `is` and `as` |
| 15.0 | 26 (2025 wave 1) | `continue`, multiline strings, typed JSON getters |
| 16.0 | 27 (2025 wave 2) | `Record.Truncate`, `RequiredTestIsolation` |
| 17.0 | 28 (2026 wave 1) | Fully qualified names, Test Explorer |
| 18.0 | 29 (2026 wave 2) | Default interface methods, `al runtests` |

Earlier: `SetLoadFields` 6.0, report extensions and permission set objects 7.0, `rendering` layouts 9.0, `actionref` and `DataTransfer` 10.0. Source: [choosing a runtime](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-choosing-runtime).

## Find a compiler

| Source | Where | Notes |
| --- | --- | --- |
| AL Language extension | `ms-dynamics-smb.al-*/bin` under the editor's extensions folder | Ships `alc`, `altool` and the analyzers |
| NuGet tool | `dotnet tool install --global Microsoft.Dynamics.BusinessCentral.Development.Tools` | Adds the `al` command; platform packages end in `.Win`, `.Linux`, `.Osx` |

`alc.dll` needs the .NET major named in `alc.runtimeconfig.json`. Compiler 18.1 asks for .NET 10 while many machines only have .NET 8 system-wide; the runtime that the editor's .NET Install Tool downloads for itself works. `altool` and the MCP server additionally need the ASP.NET Core runtime of that major. The compiler helper searches those locations; pass `--alc PATH` when detection fails.

Options read from `alc /?` in compiler 18.1:

| Option | Use |
| --- | --- |
| `/project:DIR` `/packagecachepath:DIR` | Source and symbols |
| `/out:FILE` or `/outfolder:DIR` | One or the other |
| `/analyzer:DLL[,DLL]` `/ruleset:FILE` | Analyzers and severity overrides |
| `/errorlog:FILE` `/nowarn:LIST` `/warnaserror` | Diagnostics |
| `/generatereportlayout-` | Stop the compiler from rewriting layouts (enabled by default) |

## Analyzers

CodeCop covers the coding guidelines, UICop the web client, PerTenantExtensionCop per-tenant rules and AppSourceCop marketplace rules. Enable only one of the last two. Compare warnings against a baseline and report the delta for touched files. Rules that usually signal a real defect:

| Rule | Meaning |
| --- | --- |
| AA0175, AA0181, AA0233 | A find whose result is unused, or the wrong find for the loop |
| AA0139 | Text assigned to a shorter target |
| AA0205, AA0206 | Variable read before assignment, or assigned and never used |
| AA0216, AA0217, AA0231 | Message text built by concatenation or `StrSubstNo` instead of a label |
| AA0240 | Email address or phone number in source |
| PTE0001, PTE0002 | Object or field ID outside the per-tenant range |
| PTE0004 | Table missing from every permission set |
| PTE0008 | Missing `ApplicationArea` |

Sources: [code analysis](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-using-code-analysis-tool), [CodeCop rules](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/analyzers/codecop).

## AL development MCP server

This server exposes the compiler and symbols to an agent. It is separate from the data server described in the [MCP playbook](mcp.md).

```sh
altool launchmcpserver "PROJECT_DIR" --transport stdio
```

| Tool | Purpose | Gate |
| --- | --- | --- |
| `al_symbolsearch`, `al_getpackagedependencies`, `al_getdiagnostics` | Read symbols and diagnostics | None |
| `al_getnextobjectid` | Suggest a free object ID | Check other installed apps |
| `al_compile`, `al_build` | Validate, or build the package | None |
| `al_downloadsymbols` | Fill the package cache; `globalSourcesOnly` uses public feeds without signing in | Network access |
| `al_auth_login`, `al_publish`, `al_run_tests` | Sign in, deploy, execute tests on a server | Explicit user approval each time |

Call `al_addproject` when the server answers that no projects are loaded. Inspect the tool list the server actually returns; names and availability change between tool versions. Source: [AL MCP server](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/al-agent-tools/al-mcp-server).

## Run tests honestly

| Situation | Action |
| --- | --- |
| Authorized sandbox or container is reachable | Run the test codeunits there (`al runtests`, the MCP test tool, a container runner or the in-client test tool) and report pass, fail and skip counts |
| Only a compiler is available | Compile the test app against the freshly built package and report the tests as not run |
| No symbols or compiler | Report the review as static and list what could not be checked |

Tests cannot run in an online production environment. An HTTP handler for outbound calls exists from runtime 15.0 and is limited to on-premises servers, so wrap outbound calls behind an interface when tests must run online. Source: [testing the application](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-testing-application).

## Related knowledge

[BCQuality](https://github.com/microsoft/BCQuality) holds Microsoft's review knowledge for AL by domain, and [alguidelines.dev](https://alguidelines.dev/docs/agentic-coding/) publishes community rules for agents. Use them for depth on a domain; this skill supplies the workflow, the local tools and the pitfalls.

## When a dependency is missing

From the project, run the installed skill's diagnostic. It only reads.

```sh
powershell -NoProfile -ExecutionPolicy Bypass -File S/doctor.ps1   # Windows
sh S/doctor.sh                                                     # Linux or macOS
```

Without Python, review the text by hand. Without symbols, inspect local declarations and flag external signatures as unverified. Without a compiler, review or draft the change and state that compilation is unverified. The offline demo needs only Python 3.10+: `python S/preview_followups.py S/../assets/orders.json --environment demo --company sample --before 2026-03-10`.
