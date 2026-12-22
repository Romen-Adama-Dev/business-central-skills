# Maintainer and optional tools

Nothing here is installed with a skill.

## check_release.py

Compares the standard objects the guides cite against a reviewed index. See [When Business Central changes](../CONTRIBUTING.md#when-business-central-changes).

## offline_tutor.py · experimental, never run against a real model

Sends a [compact core](core.md), one guide and your question to an [Ollama](https://docs.ollama.com/faq) server on this computer. No answer quality has been measured: no Ollama was installed where this was written, and only the request building, the context budget and the refusals are tested. On macOS a real Ollama 0.40.15 server with no model pulled bound to `127.0.0.1:11434` only and the script refused the missing model. See the [macOS checks](../evals/results/2026-12-22-macos.md).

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
- It stops before sending when a rough estimate (three characters per token) says the prompt will not fit `--num-ctx`. The estimate can be wrong, so after the answer it reads the server's own token count and exits with 1 when the context was filled.

The script asks for a context of 8,192 tokens in every request. [Ollama's own default](https://docs.ollama.com/context-length) depends on the memory of the computer, and a model may support less than what is asked.

What it cannot guarantee: that the Ollama server itself stays offline. Set `OLLAMA_NO_CLOUD=1`, keep the default bind address and check with your own network tools before treating a session as private. A small local model has no tools and will be weaker than the measured clients. Treat every answer as unverified.
