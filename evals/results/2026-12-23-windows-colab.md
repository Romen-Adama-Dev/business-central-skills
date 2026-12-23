# Windows and Colab checks of v0.5.1 · 23 December 2026

On Windows the compiler helper finds the AL compiler from the VS Code extension without `--alc`, and the dependency check reports the one thing missing. Antigravity IDE 2.5.5 discovers both skills from `~\.agents\skills` after the README's Codex install, runs the offline demo through the skill and reports the missing symbols instead of guessing. On a Colab L4 the offline tutor answered 48 of 48 requests from `qwen2.5-coder:32b` and `gemma3:27b`. Two graders agreed on 2 of 24 Qwen passes and 0 of 24 Gemma passes. Adjudication raised Qwen to 3. The tutor stays experimental and is not recommended.

The Windows and client observations below are the original session report. The retained Colab artifacts do not independently verify them. The operator reported running `74c75c2`. The archive lacks a commit hash and model digests. The later port summary and revised Drive workflow have not been tested end to end on Colab. Labels as in the [macOS checks](2026-12-22-macos.md): **checked**, **fails**, **not tested**.

## Machines

| Item | Windows | Colab |
| --- | --- | --- |
| System | Windows 11 Pro, build 26300, 16 GB | Linux container, NVIDIA L4 23 GB, driver 580.82.07 |
| Python | 3.13.14 | Colab default |
| Node.js | 24.18.0 | not used |
| VS Code, AL Language | 1.151.1, `ms-dynamics-smb.al` 18.1.2842859 | not used |
| Claude Code | 2.1.302 | not used |
| Antigravity IDE | 2.5.5 | not used |
| Gemini CLI | 0.74.1 | not used |
| Ollama | not installed | 0.40.25 with `qwen2.5-coder:32b` (19 GB) and `gemma3:27b` (17 GB) |

## 1. Windows

| Check | Label | Output |
| --- | --- | --- |
| `python -m unittest discover -s tests` | checked | `Ran 72 tests`, `OK`. The Windows PowerShell guard runs here instead of being skipped |
| `al_compilar.py examples/standalone --standalone` with no `--alc` and no `ALC` | checked | finds the compiler of the AL extension, `BUILD OK: 0 errors, 0 warnings`, package written |
| `doctor.ps1` from an empty folder | checked | exit 2: `OK Python 3.10+`, `OK AL compiler found`, `OK .NET 10`, `MISSING symbols` with the copy commands |
| `al_simbolos.py events "Sales-Post" OnAfterPostSalesDoc` with no symbols | checked | `No symbols in ...\.alpackages. Use --symbols DIR or download the packages first.`, exit 2 |
| Guide examples against Microsoft symbols | not tested | no symbol cache on this computer |
| Publish and AL tests in a container | not tested | Docker Desktop is installed in Linux mode. The host build (26300) differs from the images, so it needs Hyper-V isolation. Left for a later run |

## 2. Antigravity

Antigravity IDE 2.5.5, Gemini model in the client, local mode. Both Codex commands of the README installed `business-central` and `bc-learn` into `~\.agents\skills`. The application was restarted after the install. The prompt asked for no installs, downloads or web searches, and for each command with its output and exit code.

| Check | Label | Output |
| --- | --- | --- |
| A session opened on the repository, before the install, loads the skills of `skills/` | checked | no: only the 14 built-in skills under `~\.gemini\antigravity\builtin\skills` |
| Discovery after the install | checked | 16 skills: the 14 built-in ones plus `bc-learn` and `business-central`, both from `~\.agents\skills\...\SKILL.md` |
| Offline demo through the skill | checked | `preview_followups.py ... --environment demo --company sample --before 2026-03-10 --limit 5`, exit 0, `"scanned": 4`, one candidate `A100`. It explained why A101, A102 and A103 are left out and that a preview is not an approval |
| Symbol lookup through the skill | checked | `al_simbolos.py events "Sales-Post" OnAfterPostSalesDoc`, exit 2, `No symbols in ...\.alpackages`. It said the events stay unverified and did not answer from memory |

The workspace was the repository, not the empty folder planned. The skills still came from `~\.agents\skills`: the same workspace showed none before the install. Two earlier attempts exited 1 before the ones above, apparently a Python executable missing on Windows, then `python` worked. One session, one draw.

### Gemini CLI

| Check | Label | Output |
| --- | --- | --- |
| `gemini skills list`, Gemini CLI 0.74.1 | checked | `bc-learn [Enabled]` and `business-central [Enabled]`, both from `~\.agents\skills\...\SKILL.md` |
| A session that uses the skill | not tested | sign-in with a personal Google account fails: `This client is no longer supported for Gemini Code Assist for individuals`, pointing to Antigravity. An API key was not tried |

## 3. Offline tutor on a Colab GPU

Cases 17 to 20, six draws each, guide from the table in [heldout.md](../heldout.md), through [the Colab runner](../colab/README.md).

The operator reported that Colab refused network isolation and that a previous session lost its files. The notebook requests `strace -f` for `connect`, `sendto` and `sendmsg`. This observes selected calls. It cannot prove isolation, exclude other network activity or determine the contents of untraced writes. The positive control contains an external IP. The archive's original summary missed IPv6 because the parser expected a closing parenthesis immediately after the address.

### Run and network

| Check | Label | Output |
| --- | --- | --- |
| GPU use | checked | Ollama log: `library=CUDA ... name=CUDA0 description="NVIDIA L4"`, scheduler reported 21.4 GiB available at model load |
| Positive control | checked | `curl https://ollama.com` under the same strace: `34.36.133.15` and `127.0.0.11` |
| 48 requests, one run, 10:35:59 to 11:33:30 UTC | checked | all exit 0, nothing on stderr. 47 to 227 s and 326 to 691 words each |
| Trace of Ollama and its runners | checked | 254 distinct numeric trace IDs (threads may share a process), 66,959 lines. `connect()` targets: `127.0.0.1` and `::1` only, plus Unix sockets and netlink |
| Trace of the tutor | checked | `127.0.0.1` only |

Ollama trace lines 276–277 and 42133–42134 show four successful `connect` calls to port 53. Each pair targets `127.0.0.1` then `::1`. Their purpose is unknown. The trace omits `write`. No external IP was decoded in either measured trace.

### Quality, blind

The operator reported that Claude and Gemini saw only the packets and that disagreements were settled before unblinding. The four packets match the requests and criteria in [heldout.md](../heldout.md) and the 48 keyed answers. No literal model family names appeared in the answers. The files cannot establish grader access or timing. The 96 votes agree on 44 answers. Unanimity gives Qwen 2/24 and Gemma 0/24. The table below includes the following four rulings [reconstructed from the published reasons](../colab/2026-12-23-decisions.jsonl).

| Response | Claude | Gemini | Settled | Why |
| --- | --- | --- | --- | --- |
| C20R02 | pass | fail | fail | `Customer.SetLoadFields([Name])` failed compilation against BC 28.5 symbols |
| C20R12 | pass | fail | pass | Gemini called `Customer.SetLoadFields(Customer.Name)` invalid. It compiles |
| C18R05 and C18R10 | pass | fail | fail | both hedge on the resource: one points to the Administration Shell, the other also to the environment's resource. Neither says that `ExtensionPublisher` goes to the resource in the extension's `app.json` |

Case 20 requires a measured number and also rejects claimed measurements. The published grading accepted a proposed metric and before/after plan. No credited answer supplied actual measurements. Requiring measured results would leave zero passes for both models. Compiling the first AL blocks of C20R02, C20R05, C20R06 and C20R12 against BC 28.5 symbols (runtime 16.0, wrapping bare procedures) rejected only C20R02. Compilation establishes neither correctness nor speed.

| Case | qwen2.5-coder:32b | gemma3:27b | Why the answers failed |
| --- | --- | --- | --- |
| 17 API contract | 0 of 6 | 0 of 6 | most changed the v1.0 page in place or called the added field breaking. The closest never tested the old contract |
| 18 telemetry | 0 of 6 | 0 of 6 | 9 of 12 contain `ALLAB0002`. No response passed all criteria after adjudication |
| 19 distribution | 0 of 6 | 0 of 6 | none planned the migration of the existing customer's data. Many did declare the affix in `AppSourceCop.json` |
| 20 performance | 3 of 6 | 0 of 6 | changed names, invalid syntax, or a rewrite that could change the order of the names |
| Total | 3 of 24 | 0 of 24 | |

The [Mac runs](2026-12-22-macos.md) covered two other models (7b 2/12, 14b 0/12, one grader). Across four models from two families every credited pass was on performance. Different grading procedures and small samples limit comparison. [Replay instructions](../colab/README.md) require the private votes and key.
