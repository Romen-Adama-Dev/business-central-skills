# Offline tutor on a Colab GPU

1. Open [the notebook](offline_tutor.ipynb) on a fresh Colab GPU runtime. Review the installer and set COMMIT to a reviewed revision containing this runner. Use public fixtures only. This mounts Drive, uses the network and saves evidence and answers under a configuration-specific folder. Resume with the same revision, model digests and draw count. Keep the downloaded archive private. A positive control tests whether strace sees an outside address. The measured trace covers connect, sendto and sendmsg. It cannot certify network isolation.
2. Unzip outside the clone. Point ANSWERS at the answers subfolder. Use an empty PACKETS directory. For other sample sizes pass the same `--draws N` to both commands.

   ```sh
   python evals/colab/tutor_cases.py pack ANSWERS PACKETS
   ```

3. Check expected model coverage and inspect for self-identification privately. Literal name checks cannot detect every alias or stylistic clue. Move key.json to a separate private directory. Give two independent graders copies of only case-*.md. Store one JSON object per line in PACKETS/grades/GRADER-case-N.jsonl. Require exactly one PASS or FAIL and reason per ID per grader. For case 20 agree upfront whether a proposed metric and before/after plan suffice. The December run accepted a plan and rejected claimed execution.
4. Resolve splits before opening the key. Record one JSON line per split with id, grade and reason. Omit --decisions to see agreement only. Preserve the original packets and key because repacking randomizes IDs.

   ```sh
   python evals/colab/tutor_cases.py tally PACKETS --key PRIVATE/key.json --decisions PRIVATE/rulings.jsonl
   ```

For the [23 December report](../results/2026-12-23-windows-colab.md), use the original private votes and key with `--decisions evals/colab/2026-12-23-decisions.jsonl`. Those rulings reconstruct the published rationale. They do not establish when the operator saw the key. Never reuse them with another packet set. Publish aggregate counts, commit, GPU, model versions and trace limits. Keep raw answers, keys and logs private.
