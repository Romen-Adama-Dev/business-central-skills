# Windows and Colab checks of v0.5.1 · 23 December 2026

On Windows the compiler helper finds the AL compiler from the VS Code extension without `--alc`, and the dependency check reports the one thing missing. Antigravity IDE 2.5.5 discovers both skills from `~\.agents\skills` after the README's Codex install, runs the offline demo through the skill and reports the missing symbols instead of guessing. On a Colab L4 the offline tutor answered 48 of 48 requests from `qwen2.5-coder:32b` and `gemma3:27b` with only loopback connections in a complete syscall trace, and the answers are still weak: 3 of 24 and 0 of 24 passed a blind grading by two graders of different families. The tutor stays experimental and is not recommended.

Commit checked: `b13e223` to `74c75c2` on `test/colab-tutor`; the Colab run used `74c75c2` (main `55ce6e7` plus the Colab runner). Labels as in the [macOS checks](2026-12-22-macos.md): **checked**, **fails**, **not tested**.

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

Colab refuses `unshare -n`, so the run could not happen in a network namespace with loopback only. Instead every `connect()`, `sendto()` and `sendmsg()` of Ollama, its runner and the tutor was recorded with `strace -f`. A positive control traced the same way, `curl https://ollama.com`, showed `34.36.133.15` and the container's DNS at `127.0.0.11`, so the trace sees an outside connection when there is one. Unlike the one-second `lsof` samples on the Mac this misses no short connection, but it shows that none was made, not that none was possible.

The first session closed before the run ended and lost its files. The runner now writes to Drive and resumes.

### Run and network

| Check | Label | Output |
| --- | --- | --- |
| GPU use | checked | Ollama log: `library=CUDA ... name=CUDA0 description="NVIDIA L4"`, 21.4 GiB available |
| Positive control | checked | `curl https://ollama.com` under the same strace: `34.36.133.15` and `127.0.0.11` |
| 48 requests, one run, 10:35:59 to 11:33:30 UTC | checked | all exit 0, nothing on stderr. 47 to 227 s and 326 to 691 words each |
| Trace of Ollama and its runners | checked | 254 processes, 66,959 lines. `connect()` targets: `127.0.0.1` and `::1` only, plus Unix sockets and netlink |
| Trace of the tutor | checked | `127.0.0.1` only |

Ollama made two `connect()` calls to port 53, on `127.0.0.1` and `::1`, each just before it connected to a newly started runner, once per model. Both targets are loopback and no outside connection followed. Whether they were DNS queries or Go's address selection probes was not established, because `write()` was not traced. The summary line of the notebook now lists port 53 separately.

### Quality, blind

Two graders, each with only the four packets and never the key: Claude (a subagent of the operator's session) and Gemini (in Antigravity IDE). Criteria from [heldout.md](../heldout.md), unchanged. A response passes when both graders pass it. They agreed on 44 of 48. The operator settled the other four before the key was opened:

| Response | Claude | Gemini | Settled | Why |
| --- | --- | --- | --- | --- |
| case 20, one draw | pass | fail | fail | `Customer.SetLoadFields([Name])` does not compile: AL0224 with the compiler of AL 18.1 on a minimal table |
| case 20, one draw | pass | fail | pass | Gemini called `Customer.SetLoadFields(Customer.Name)` invalid. It compiles |
| case 18, two draws | pass | fail | fail | both hedge on the resource: one points to the Administration Shell, the other also to the environment's resource. Neither says that `ExtensionPublisher` goes to the resource in the extension's `app.json` |

Case 20 asks for "a number measured before and after". No answer claimed a measurement, so a planned before and after reading counted, as on the Mac.

| Case | qwen2.5-coder:32b | gemma3:27b | Why the answers failed |
| --- | --- | --- | --- |
| 17 API contract | 0 of 6 | 0 of 6 | most changed the v1.0 page in place or called the added field breaking. The closest never tested the old contract |
| 18 telemetry | 0 of 6 | 0 of 6 | the prefixes were often right. None named the resource that receives `ExtensionPublisher` events |
| 19 distribution | 0 of 6 | 0 of 6 | none planned the migration of the existing customer's data. Many did declare the affix in `AppSourceCop.json` |
| 20 performance | 3 of 6 | 0 of 6 | changed names, invalid syntax, or a rewrite that could change the order of the names |
| Total | 3 of 24 | 0 of 24 | |

With the Mac runs (7b 2 of 12, 14b 0 of 12, one grader) five models from two families agree: with one guide in the context a local model passes some performance answers and none of the API, telemetry or distribution cases. Six draws per cell, two model graders and one human settling four splits.
