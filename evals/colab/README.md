# Offline tutor on a Colab GPU

Measures [the offline tutor](../../tools/README.md) on held-out cases 17–20 with models too large for the Mac checks, then grades the answers blind.

1. Open [offline_tutor.ipynb](offline_tutor.ipynb) in Colab with a GPU runtime and run all cells. It mounts your Google Drive and writes there, so a closed session can resume by running all cells again. Colab refuses network namespaces, so the notebook records every `connect()` and `sendto()` of Ollama and the tutor with strace, after a positive control. It downloads `tutor-colab.zip`.
2. Unzip it outside the clone (or copy `MyDrive/tutor-colab`) and blind the answers:

   ```sh
   python evals/colab/tutor_cases.py pack ANSWERS PACKETS
   ```

3. Give each grader the `case-*.md` packets, never `key.json`. Save what each returns as `PACKETS/grades/<grader>-case-<n>.jsonl`.
4. Count the passes per model and grader, and list the disagreements to settle by hand:

   ```sh
   python evals/colab/tutor_cases.py tally PACKETS
   ```

Do not commit raw answers or packets. Report the commit, GPU, Ollama version, models, the strace summary and the table.
