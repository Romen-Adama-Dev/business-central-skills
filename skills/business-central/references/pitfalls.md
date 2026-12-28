# Field-tested pitfalls

Each item compiled cleanly and failed later in a real per-tenant extension. Read the section that matches the change, then test the named case. Items marked *docs* restate Microsoft Learn; the rest are field observations, so reproduce them on your version before relying on them.

## Transactions and background work

- **A write before `CurrReport.Quit()` is lost.** Quit leaves the report without committing its changes and skips `OnPostReport` (*docs*), so a flag set from the request page disappears. Do the write when the request page closes, or after the run.
- **Where a posting subscriber runs depends on the event and the caller.** Read [transactions](transactions.md) before adding an effect to posting: position relative to the commit, preview, suppressed commit and duplicates are four separate checks.
- **Work that depends on posting belongs after the commit.** Record the intent with the posting and deliver it from a task or job. Give `TaskScheduler.CreateTask` a failure codeunit and persist an error a user can see, because a failed task is only written to telemetry.
- **`[TryFunction]` does not roll back database writes** (*docs*). Keep writes out of try methods. For isolation use `if Codeunit.Run`, which must start outside a write transaction, and log the swallowed error.
- **Job queue entries carry hidden context** (*docs*). An entry runs as the user who set it to Ready. Entries that share a category run one at a time. Copying an environment stops every scheduled task until it is restarted. Leave another user's entry alone from an interactive session.
- **Output that depends on `GuiAllowed` differs between a user session and a background one.** A condition such as `(not GuiAllowed()) or ShowOption` prints a different document from the job queue. Pass the option explicitly.

## Records

- **A reused record variable keeps its filters.** After a filtered search, call `Reset()` before `Init`, `Insert` or a new lookup, or the code reports that a row it just created does not exist.
- **`FindLast()` plus one is a race.** Two sessions take the same number. `AutoIncrement` gives unique numbers with gaps, a number series gives continuous ones. See the table in [transactions](transactions.md).
- **Standard "create next" routines trust the number series.** In a copied sandbox the series lags behind the data, the insert fails with "already exists" and the rollback also undoes the parent record. Search for an existing record first and fail with a clear message when the series is behind.
- **The first related record is rarely the right one.** A customer can be linked to a Person contact as well as a Company contact. Filter by type and refuse to guess between several candidates.
- **Making an order from a quote deletes the quote.** The order keeps `"Quote No."`. Locate documents by number, never through a filter left open while a dialog was showing.
- **Custom fields travel with the document.** Fields with the same number flow from the sales header to the posted header through `TransferFields`, and Copy Document carries them too. Reset the ones that must not be inherited.
- **`ModifyAll` and `DeleteAll` run row by row** when the table has trigger code, modify or delete subscribers, security filters, Media fields or table extension fields (*docs*). Measure before assuming a set-based update.
- **`Modify(true)` inside a posting subscriber runs other extensions' triggers.** Decide whether the trigger must run and test with the other installed apps.

## Pages

- **Keep expressions out of `Visible`, `Enabled` and `StyleExpr`.** An enum comparison written inside the property broke a FactBox at run time. Compute a Boolean or Text variable in `OnAfterGetRecord` or `OnAfterGetCurrRecord`.
- **The web client loads page parts lazily.** A key pushed into a part by a procedure call can be lost, and a provisional filter can stick. Pass context through `SubPageLink`.
- **`ApplicationArea` is inherited from the page, except in page and report extensions** (*docs*, PTE0008). Set it on every control and action an extension adds. Online, a control without it is not displayed. Confirm in the client, because the build stays green.
- **Promoted actions use one model per page.** `actionref` in `area(Promoted)` and the legacy `Promoted` properties cannot be mixed in the same page or page extension (*docs*).

## Reports and layouts

- **Request pages remember values, and `Report.SaveAs` reuses them without a dialog.** Tell an interactive run from a programmatic one with a flag set in `OnOpenPage`, and reset per-document options.
- **A report ID does not identify a layout.** One report can ship several layouts, and layouts added by a report extension are not used automatically (*docs*). Select the layout for that run, confirm it exists by name and app, and leave the company default unchanged.
- **The compiler rewrites layouts whose dataset changed.** `alc` enables `/generatereportlayout` by default. The compiler helper builds a copy with that option off; after an in-place build, inspect every changed layout before committing.
- **Embedded images multiply package size.** Base64 images repeated in each RDLC layout took one package from 266 KB to 5 MB.

## APIs and permissions

- **Other apps' subscribers also run in API sessions.** Login validators, synchronization and change logging execute for the service identity. Reads succeed and the first write returns 403. Grant read on the tables those subscribers touch and execute on their codeunits, one error at a time. A service-to-service application cannot hold SUPER (*docs*).
- **A permission error inside a bound action reaches the caller as an empty 403.** Run the action through `Codeunit.Run` and raise `GetLastErrorText()` so the caller gets a readable 400.
- **A POST that upserts by replacing the record blanks every omitted field.** Merge the incoming fields or document the contract.
- **Licence checks are not permissions.** A Team Member user cannot post or create most sales documents whatever the permission set says. Check the licence of the real users before designing a flow that posts.
- **Read entities leak what they expose.** Keep claim tokens, signing links and similar values out of readable API fields.
- **API pages cannot be extended** (*docs*). Publish a new version to change a contract.

## Schema, packaging and release

- **Extension fields share one number space per base table across every installed app.** `idRanges` constrains object IDs; keep field numbers inside your range anyway, and above 49,999 in a table extension (*docs*, PTE0002).
- **`ForceSync` and `Recreate` are for disposable data** (*docs*). Replace a published field by adding the new one, marking the old one `ObsoleteState = Pending` and moving data in an upgrade codeunit.
- **A test codeunit inside the main app ships to production.** Keep tests in a separate app whose ID range does not overlap the main one.
- **A stale `runtime` hides newer syntax and misleads the reader.** Compare it with the application version and the dependencies before choosing a language feature. See the [toolchain](toolchain.md) table.
- **Table extension and report extension names are limited to 30 characters** (*docs*). A permission set name is limited to 20 when it is assignable and 30 otherwise.
- **An extension published from VS Code is a development install.** It is uninstalled when the sandbox is upgraded or relocated, data kept (*docs*). Online, uploading through Extension Management is deprecated from 2026 wave 1 in favor of the admin center (*docs*).

## Ready to publish from VS Code

A repository that compiles from the command line can still be impossible to publish from the editor. Before handing over a new or moved app, check these four.

- **VS Code must open the folder that holds `app.json`.** With the app in `app/`, opening the repository root leaves the AL extension without a project. Commit a `.code-workspace` with relative paths to `app` and `test` and tell the user to open that file. [Multi-root workspaces](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-multiroot-workspaces) are supported (*docs*).
- **A new app needs its own launch configuration.** Put `launch.json` in the `.vscode` folder beside `app.json`, or a `launch` property in the workspace file; the local file wins (*docs*). When copying it from another app, review the environment, `startupObjectId` and `schemaUpdateMode`: `Synchronize` is the default (*docs*), and an inherited `ForceSync` carries its data loss risk into the new app.
- **"Cannot install the extension ... because a newer version ... was already installed" usually means the wrong branch.** Compare `version` in app.json with the installed one, then check the current branch and how far it is behind. Switch to the up-to-date branch instead of raising the version of old code, which would publish a regression.
- **When a module moves to its own app, publish the old app without it first.** Otherwise both copies run together and can create the same document twice. The new tables start empty, so plan the setup data before the user opens the page.

## Handoff

For a new app, include the file or folder to open, the target environment and the publishing order. Report four states separately: what compiled, what was published and where, which tests were executed with their result, and what remains unverified. Label any cause deduced from reading code that was never reproduced with data.

Sources: [performance for developers](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/performance/performance-developer), [try methods](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-handling-errors-using-try-methods), [ApplicationArea](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/properties/devenv-applicationarea-property), [promoted actions](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-promoted-actions), [report extensions](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-report-ext-object), [retaining data](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-retaining-data-after-publishing), [deploying a tenant customization](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-deploy-tenant-customization).
