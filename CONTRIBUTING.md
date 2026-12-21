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
