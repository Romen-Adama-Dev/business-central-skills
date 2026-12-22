# Local AL tests · experimental, never executed

This script has never run against a container. Neither publication nor AL test execution has been verified, so it lives outside the installed skill until it has. This is a proposed workflow for runtime 16 fixtures. Never point it at a shared environment. Do not infer an upgrade result from fresh installation.

1. With explicit authorization create a fresh, isolated Windows BC container with local database, Web Client, test toolkit and the label `bc-skills-disposable=true`. Use a trusted Docker configuration and [BcContainerHelper](https://github.com/microsoft/navcontainerhelper) on the host. Require the local named pipe. Do not switch a shared Docker host. See [Microsoft's maintenance notice](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/al-go/algo-deprecating-bccontainerhelper).
2. Follow the repository's evals/run.md preparation builds for app then test using an isolated package directory. Only use trusted local builds. This runner skips signature verification in that disposable container. In PowerShell, with absolute package paths in `$app` and `$tests`, run:

```powershell
.\examples\local-tests\local-tests.ps1 -Container bclab -App $app -Tests $tests -TestAppId 7ca8c6b8-da6e-4381-9bd6-0d5f8c524c09 -Credential (Get-Credential)
```

The result file is written to the container's shared BcContainerHelper folder and removed afterwards.

3. Inspect the JSON array of test, result, message and line. Missing line information stays null. Keep failures private. No tests or missing XML is an error. See the [test command](https://github.com/microsoft/navcontainerhelper/blob/main/AppHandling/Run-TestsInNavContainer.ps1). Remove only the container created for this run, even on failure. A real upgrade rehearsal additionally requires installed v1 data and a version transition. Do not run that against an existing tenant.
