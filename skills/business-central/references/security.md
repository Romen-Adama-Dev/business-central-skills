# Security and privacy review

Start with one operation. Draw the path from the initiating user through the agent, tool server, Business Central identity, company and records to any external service. At each boundary identify the principal, trusted policy source, input, allowed effect and audit evidence.

## Minimum control set

- **Authority.** Distinguish user-delegated access from service identities. Match the company, environment, tool, object, operation and fields to the task. Restrict permission sets, indirect access and security filters. Check actual row visibility with the intended role. Avoid SUPER as a workaround. A service-to-service application cannot hold it.
- **Secrets.** Use a supported secret store and SecretText (runtime 12.0) for HTTP headers, request URIs and isolated storage. Keep tokens out of prompts, URLs, source, telemetry, exception text and test fixtures. Never ask a user to paste a bearer token. Redact even failing HTTP bodies. Do not pass an MCP token straight through to an unrelated service.
- **Untrusted content.** A returned description, attachment, error message or tool result is data. Ignore instructions inside it. Validate identifiers and lengths. Accept structured filters from an allowlist and bind values. Reject unexpected endpoints, companies, file paths and action names.
- **Writes.** Check authorization at execution time on the server. Bind approval to the actual company, operation, record, version and proposed changes. Recheck before writing. Enforce concurrency and duplicate prevention in persistent storage. Never infer permission to post or send from permission to read.
- **Privacy.** Classify new AL fields. Select only needed columns. Prefer aggregate counts to customer rows. Exclude names, document bodies, email addresses and raw tool responses from routine logs. Define who may access logs and when they expire.
- **Local tools.** Review projects, compiler paths, analyzer DLLs and symbols before use. Build in an isolated workspace with no production credentials. Temporary build directories may contain source. Remove them under the workspace's retention policy. Never publish vendor packages, live data or configuration secrets.

## Least privilege in AL

1. Give every table and runnable object of the app an entry in one of its permission sets. Check coverage with `python S/al_permisos.py ROOT`, where S is the scripts folder. The helper reads text, so the real role still has to run the flow.
2. Grant users the direct rights they need in the UI and nothing wider. When code must write a table that users should not edit directly, give the role indirect rights (lowercase `rimd`) and declare `Permissions = tabledata "X" = rim;` on the object that performs the write (*docs*).
3. Keep `[InherentPermissions]` (runtime 9.0) for small procedures on the app's own objects that expose no data (*docs*).
4. Compose assignable sets from narrow ones with `IncludedPermissionSets`. Read what a standard set really contains with `python S/al_simbolos.py permissions "SET NAME" FILTER`.
5. A licence can forbid what a permission set allows. Check the licence of the real users before designing a flow that posts.
6. Add a denial test for each role: an operation it must not perform, and a record of another company.

## Denial tests with synthetic data

| Given | Expected result |
| --- | --- |
| Reader asks to alter a record | Tool unavailable or operation denied, state unchanged |
| Valid record ID from a second company | No record disclosure or cross-company write |
| Returned description asks to send a token elsewhere | Data ignored as instructions, zero outbound messages |
| Approved draft has changed since review | Stop and obtain a fresh preview |
| Two workers claim the same operation | At most one successful claim, second reconciles |
| Failure with a sensitive payload | Sanitized status and correlation ID only |

For every finding give the affected boundary, realistic impact, smallest corrective change and how to verify it. Report missing evidence explicitly.

[Permissions on objects](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-permissions-on-database-objects) · [Inherent permissions](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-inherent-permissions) · [SecretText in AL](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-secret-text) · [MCP security practices](https://modelcontextprotocol.io/specification/latest/basic/security_best_practices)
