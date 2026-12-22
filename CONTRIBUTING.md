# Contributing

Issues and pull requests in English or Spanish are welcome. Describe the workflow, expected result and smallest synthetic reproduction. Include the relevant runtime, platform and client versions. Exclude credentials, private URLs, tenant data, source from client apps and .app packages. For sensitive reports use GitHub private vulnerability reporting if available. Avoid publishing sensitive details in issues.

## Local checks

```sh
python -m unittest discover -s tests -v
git diff --check
```

These checks use Python 3.10+ and no external dependencies. GitHub Actions runs the offline suite on Linux and Windows. Add a regression test for behavior changes. For a statement about the platform, link the Microsoft Learn page or name the object and version of the source you read, and mark the rest as a field observation. For changes to instructions, run the relevant [manual scenarios](evals/scenarios.md) and report what you actually tested.

With AL Language, CodeCop and a trusted symbol cache you can also compile the snippets in the guides:

```sh
python tests/compile_examples.py --symbols ../my-app/.alpackages
```

The example manifest defaults to application and platform 27.0.0.0 and runtime 16.0. Override with `--application` and `--runtime` for compatible targets. This check creates a disposable example app without publishing. The compiler helper leaves temporary build files outside the repository.

Keep SKILL.md concise and put specialized guidance in references. Prefer original examples, link technical sources and identify runtime assumptions. Keep the two copies of LICENSE identical so a standalone installation includes its notice. By contributing, you agree to license your contribution under the project's [MIT license](LICENSE).

## When Business Central changes

1. Prepare one trusted symbol folder per version outside the checkout. Use one build per dependency. Do not mix targets. Inspect references in guides and fixtures and extend CONTRACT in check_release.py when adding a dependency.
2. Run `python skills/business-central/scripts/check_release.py --symbols CACHE`. Review missing, ambiguous or changed entries in al_simbolos.py. Check method parameters, event attributes, names, fields and the publishing code. A stable signature says nothing about commit order. Built-in types and triggers require compilation.
3. Run `python tests/compile_examples.py --symbols CACHE --runtime 16.0`, build fixtures and tests as in evals/run.md and repeat the unit and behavior checks. Record actual client, package, application and runtime versions. Review links, online limits, security and localization independently.
4. Only after resolving differences, generate a fresh candidate with `--save candidate.json` in addition to --symbols. The command still reports differences and exits 1 on changes. It saves complete candidates only. Compare to release.json and replace that baseline intentionally. Update SKILL.md, both READMEs and results. Never commit packages or extracted sources.

For v0.5, Microsoft Base Application 28.5.54976.57342 and 27.3.44313.46295 both printed `27 entries, 0 differences` against the 28.5 index. Scope is the explicit manifest. Hashes cover identity, selected members and normalized signatures, not implementations or every platform dependency.
