# Packing sample

This synthetic runtime 16.0 app contains one arithmetic procedure. It deliberately omits application, platform and dependency references. From the repository root, with a compatible AL compiler available, run:

```sh
python skills/business-central/scripts/al_compilar.py examples/standalone --standalone --analyzers none
```

The helper creates an empty symbol cache. Normal builds still check for packages. Linux CI extracts the compiler from the [pinned NuGet package](https://www.nuget.org/packages/Microsoft.Dynamics.BusinessCentral.Development.Tools/18.1.43.24897) after verifying the archive digest. See [Microsoft Learn on AL development tools](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-al-tool).

This check only proves packaging. For a separate functional test, expect zero boxes for zero units, two for six units at capacity three and three for seven. Reject negative quantities and nonpositive capacity.
