# Choose a report layout and verify a single run

Start with the dataset. Check the grain of each dataitem and totals with zero, one and several detail rows before changing presentation. Choose a [layout format](https://learn.microsoft.com/en-us/dynamics365/business-central/ui-manage-report-layouts) by the user's editing workflow.

| Format | Good fit | Check before handing over |
| --- | --- | --- |
| Word | Editable letters and invoices | Map content controls to the report XML, repeat detail lines and test page breaks with long text. |
| Excel | Analysis and pivot tables | Preserve the dataset table and column names. Refresh pivots and compare totals against exported rows. |
| RDLC | Grouped output with precise pagination | Check group scope, repeated headers, totals and PDF page width. |

For a report extension, add a named layout in rendering with Type and LayoutFile. Check the target dataset and select the new layout explicitly. Keep the existing default intact for a one-off request. The compiled example covers RDLC. Word and Excel require separate templates and rendering tests.

## Select a layout for just one run

The repository sample in `examples/report` targets runtime 16.0 and application 27.0. It defines a single-row report with a Standard RDLC layout and a report extension that adds Compact. Both templates are original. Compile from the repository root:

```sh
python skills/business-central/scripts/al_compilar.py examples/report --symbols CACHE
```

With a copy already installed in an authorized test environment, open Layout Lab. Record the current default. In the request page's **Report Layout** field select **Compact run**, then preview. Expect “Compact 1”. Run the report a second time without choosing a layout and confirm it prints with the original default. Do not edit the persistent report layout selection. Compilation alone does not verify rendering.

For an AL caller, the [Report Layout Selection API](https://learn.microsoft.com/en-us/dynamics365/business-central/application/base-application/table/microsoft.foundation.reporting.report-layout-selection) offers temporary selection by layout name and app ID. Check cleanup on cancellation and error before using it. The example uses the [documented one-run UI path](https://learn.microsoft.com/en-gb/dynamics365/business-central/ui-set-report-layout) and [report extension rendering](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-report-ext-object).
