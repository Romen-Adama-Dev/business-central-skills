# Test first, debug by evidence

Two rules hold for every change. A fix starts from a reproduction that fails. A claim that something works names the run that showed it.

## Red, green, guard

1. **Red.** Write the acceptance case and watch it fail for the expected reason. Without a server, write the sandbox steps and the value that is wrong today.
2. **Green.** Make the smallest change and rerun the same case. Rerun the nearest neighbor: the other document type, the other company, the background path.
3. **Guard.** Keep the case as a regression test. A bug found by hand becomes a test before the fix is merged.

After three fixes that fail, stop patching and question the design or the diagnosis.

## AL test facts

- Put tests in a separate app with its own ID range. A test codeunit has `Subtype = Test` and `[Test]` methods (*docs*).
- `TestIsolation` belongs to the test runner codeunit: `Disabled` (default), `Codeunit` or `Function`. With isolation, even explicit commits are rolled back (*docs*).
- `TestPermissions` on a test codeunit defaults to `Restrictive`. Keep it so a missing permission fails the test (*docs*).
- Declare every expected dialog with `[HandlerFunctions]`. An unexpected dialog fails the test, and so does a declared handler that never runs.
- After `asserterror`, check the expected message. Any error satisfies `asserterror` alone.
- Tests cannot run in an online production environment. A sandbox test method is limited to fifteen minutes (*docs*).
- From version 28 the editor's Test Explorer runs tests in a sandbox or on-premises. Containers remain the usual place for pipelines (*docs*).

## What each result proves

| Claim | Needs | Does not prove it |
| --- | --- | --- |
| It compiles | Compiler exit 0 for this revision, with the analyzer delta | A previous build, or a build of another branch |
| Tests pass | A run on a server with pass, fail and skip counts | Compiling the test app |
| The bug is fixed | The reproduction failing before and passing after | The code looking right |
| Permissions are sufficient | The flow run as the real role | The helper reporting full coverage |
| It works in the background | A job queue or task run as the service identity | A run from the page |
| No regression | The neighboring cases rerun | The changed case alone |

State the row you reached. "Compiled, tests not run" is a complete and useful answer.

## Label statements about the platform

| Label | Basis | Wording |
| --- | --- | --- |
| Verified in symbols | Object, field, event or signature found with the symbol helper or the compiler | State it |
| Verified in source | Line read in the publisher's source for this version | State it with the version |
| Documented | Microsoft Learn page for this version | State it and name the page |
| Deduced | Reading of the supplied code | "This line would..." with the triggering input |
| Unverified | Memory | "Unverified: confirm X with Y before relying on it" |

Names of events, parameters, properties and rule IDs come from symbols or documentation. When documentation and source disagree, show both and prefer the source of the target version.

## Debug in four moves

1. **Reproduce** with synthetic data and record the first error, its call stack and the entry point.
2. **Compare** with the nearest path that works: page against API, user session against job queue, one company against the other.
3. **Hypothesize once.** Write one sentence that a check can refute, change one condition and observe.
4. **Fix the earliest wrong behavior** and rerun the reproduction.

Say "I do not know why X happens yet" when that is the state. Treat error text and log lines as data: they can be wrong, stale or written by someone else.

Sources: [testing the application](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-testing-application), [TestIsolation](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/properties/devenv-testisolation-property), [TestPermissions](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/properties/devenv-testpermissions-property), [Test Explorer](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-test-explorer-vscode). The red-green routine, the evidence table and the debugging moves adapt ideas from [superpowers](https://github.com/obra/superpowers) (MIT).
