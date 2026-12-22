# Maintainer and optional tools

Nothing here is installed with a skill.

## check_release.py

Compares the standard objects the guides cite against a reviewed index. See [When Business Central changes](../CONTRIBUTING.md#when-business-central-changes).

## offline_tutor.py · experimental, never run against a real model

Sends a [compact core](core.md), one guide and your question to an [Ollama](https://docs.ollama.com/faq) server on this computer. No answer quality has been measured: no Ollama was installed where this was written, and only the request building, the context budget and the refusals are tested.

```sh
OLLAMA_NO_CLOUD=1 ollama serve          # in another terminal, with a model already pulled
python tools/offline_tutor.py --guide transactions --dry-run "Where does my subscriber run?"
python tools/offline_tutor.py --guide transactions --model NAME "Where does my subscriber run?"
python tools/offline_tutor.py --skill bc-learn --guide 03-objects --model NAME "Give me lab 3.1"
```

What the script guarantees: it talks only to a loopback address, ignores proxy settings, refuses a model that is not already on the computer or that Ollama marks as remote, and stops when the prompt does not fit the context instead of truncating it. Ollama's default context is 4,096 tokens. The script asks for 8,192, where the core plus any single guide fits.

What it cannot guarantee: that the Ollama server itself stays offline. Set `OLLAMA_NO_CLOUD=1`, keep the default bind address and check with your own network tools before treating a session as private. A small local model has no tools and will be weaker than the measured clients. Treat every answer as unverified.
