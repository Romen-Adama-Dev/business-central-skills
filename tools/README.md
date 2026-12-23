# Maintainer and optional tools

Nothing here is installed with a skill.

## check_release.py

Compares the standard objects the guides cite against a reviewed index. See [When Business Central changes](../CONTRIBUTING.md#when-business-central-changes).

## offline_tutor.py · experimental, not recommended

Sends a [compact core](core.md), one guide and your question to an [Ollama](https://docs.ollama.com/faq) server on this computer. On macOS it answered from `qwen2.5-coder:7b` on Ollama 0.40.15 with only loopback connections in the trace, and 2 of 12 answers passed the held-out criteria in a non-blind grading by one person. The 14b model passed 0 of 12. See the [macOS checks](../evals/results/2026-12-22-macos.md). On a Colab GPU, `qwen2.5-coder:32b` passed 2 of 24 by agreement and 3 after adjudication. `gemma3:27b` passed 0 of 24 either way. Only loopback IPs appeared in decoded addresses from three traced calls during inference. See [Windows and Colab checks](../evals/results/2026-12-23-windows-colab.md). Every pass was a performance answer. The unit tests use a mock server.

```sh
OLLAMA_NO_CLOUD=1 ollama serve          # in another terminal, with a model already pulled
python tools/offline_tutor.py --guide transactions --dry-run "Where does my subscriber run?"
python tools/offline_tutor.py --guide transactions --model NAME "Where does my subscriber run?"
python tools/offline_tutor.py --skill bc-learn --guide 03-objects --model NAME "Give me lab 3.1"
```

What the script does:

- It talks only to `127.0.0.1` or `[::1]`, written as literals. A host name is refused because it can resolve anywhere.
- It ignores proxy settings and refuses any redirect.
- It reads guides only from the references folder of the chosen skill.
- It refuses a model that is not already on the computer or that Ollama marks as remote.
- It stops before sending when a rough estimate (three characters per token) says the prompt will not fit `--num-ctx`. The estimate can be wrong, so after the answer it reads the server's own token count and exits with 1 when the context was filled. On the one model tried the estimate was half again the real count.
- It limits the answer to the context left after the estimated prompt, and exits with 1 when the answer was cut there.

The script asks for a context of 8,192 tokens in every request. [Ollama's own default](https://docs.ollama.com/context-length) depends on the memory of the computer, and a model may support less than what is asked.

What it cannot guarantee: that the Ollama server itself stays offline. Set `OLLAMA_NO_CLOUD=1`, keep the default bind address and check with your own network tools before treating a session as private. A small local model has no tools and will be weaker than the measured clients. Treat every answer as unverified.
