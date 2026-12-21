# Select a layout for just one run

The repository sample in `examples/report` targets runtime 16.0 and application 27.0. It defines a single-row report with a Standard RDLC layout and a report extension that adds Compact. Both templates are original. Compile from the repository root:

```sh
python skills/business-central/scripts/al_compilar.py examples/report --symbols CACHE
```

With a copy already installed in an authorized test environment, open Layout Lab. Record the current default. In the request page's **Report Layout** field select **Compact run**, then preview. Expect “Compact 1”. Close and reopen the request page and confirm the default did not change. Do not edit the persistent report layout selection. Compilation alone does not verify rendering.

For an AL caller, the [Report Layout Selection API](https://learn.microsoft.com/en-us/dynamics365/business-central/application/base-application/table/microsoft.foundation.reporting.report-layout-selection) offers temporary selection by layout name and app ID. Check cleanup on cancellation and error before using it. The example uses the [documented one-run UI path](https://learn.microsoft.com/en-gb/dynamics365/business-central/ui-set-report-layout) and [report extension rendering](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-report-ext-object).
