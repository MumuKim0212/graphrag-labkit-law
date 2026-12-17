<!--
GUIDE: Handoff between sessions. Rewrite it at the end of every session or step; the next session starts
here. Keep it under one screen. Facts and numbers come from report/PROCESS.md, not from memory.
Keep guide comment in place after editing.
-->

# RESUME (2026-12-17)

## State
- All eight steps are approved (step 8 on 2026-12-17). **The first test's 115 questions are spent: never run them again, and change no config, criterion or prompt because of them.**
- Final system: `configs/001-k10.yaml` (k 10), test 0.800, dev 0.811. Baseline 0.683, rule graph 0.743, decomposition 0.830 (within noise of k 10), closed-book 0.513.
- First test's primary comparison (card 007 §3): the rule graph lowers the answer score, -0.057, 95% CI [-0.109, -0.004], 6 better / 16 worse. Borderline: the upper end is close to 0 and most of the gap comes from 6 questions where the graph's chunks displaced search ranks 8-10. Never report it as "the graph clearly hurts" (`report/EVALUATION.md` §4.1).
- Judge check: 10 answers graded blind by a Claude subagent, 9 the same as the judge, all confirmed by the owner (`report/EVALUATION.md` §7).
- LLM-extracted graph: not built (precision below the criteria, `report/PILOT_EXTRACT.md` §7.7).
- **Now: card 008** (`experiments/008-linked-questions.md`), a reporting comparison on 50 new questions that need linked articles (H7). The owner approved the answer runs on 2026-12-17 (PROCESS §0). Primary: `test_008_graph_10_3` against `test_008_k13`; the rule is in card §3. It cannot change the final system or the first test's conclusions.
- Spent before card 008: $4.11 of the $30 stop line (ledger §10). Commit only when the owner asks; no `Co-Authored-By` line. No remote yet.

## Next
1. Card 008 §2: a dev smoke question per config, then six systems once each on the new questions from `main`, always with `--final --sets linked_apply,linked_penalty,linked_reverse,linked_exception`, and `dev_008_k13`, `dev_008_graph_10_3` on dev. If a run stopped midway, the same command skips finished questions.
2. Judge by card §3, fill card §6-7, the ledger, PROCESS §6.1 and the reports. No question, reference answer, config or criterion changes after a result is seen.

## Rules that bite
- `scratch/koblex_raw/` holds KoBLEX (CC BY-NC 4.0). Never commit it or the golden files, and never index the QA files.
- Count hops by `contexts`, not by `n_hops`. The `train` file equals `test`.
- For multi-hop questions use `target_recall` and `all_targets_hit` (measure `all_targets`), not `page_hit`.
- `set` is `art<n>` by distinct articles. The answer's `출처: [1] 민법 p.284` shows a position in the law, not an article number (`corpus/page_map.tsv` maps it).
- The unanswerable questions (test half included) are written out in `scripts/make_unanswerable.py`.
- `results/<exp>/runs.jsonl` (git-ignored) includes the smoke row (`config.smoke: true`); it is not scored.
- Fix code in the template, then copy it here. This folder has its own `.venv`: `.venv/Scripts/labkit.exe`; run `python -m graphrag_ko.*` with `PYTHONPATH=src`.
- `git checkout` turns working files into CRLF: normalize before a scripted edit.
- `ontology/v1.yaml` is used by a run: frozen. A graph config has its own index, so a build embeds all chunks again ($0.47, about 12 minutes).
- The golden set is not corrected (owner): report dev scores also without qa_74_3hop_116 and qa_145_2hop_559_rand (`report/EVALUATION.md` §7).
- Cards 007 and 008 are the only exceptions to the gate rule (owner, PROCESS §0). Card 005 keeps `Gates passed? no`.
- `labkit.yaml` now loads `linked.jsonl` (`split: test`): a test command without `--sets` would also run the first test's questions. Do not do it.
- `ontology/v4.yaml` and index `9c324ec746` (made from card 005's vectors, $0) belong to card 008: frozen once its runs are evaluated.
- Card 005 ran before out-of-corpus nodes were excluded from graph expansion; a replay gives the same recall.
- Extraction prompts v2 and v3, `ontology/v2.yaml`, `v3.yaml` and the four pilot configs were used by the pilots: frozen. The first pilot (`pilot_*_v1`) had a prompt flaw and is not labeled.
- An LLM-extracted graph needs `patterns` on every range class (template `docs/DESIGN.md` section 9).

## Open
- Template `C:/work/graphrag-ontology-ko`: the code copied here is its commit `c5544c1`. `docs/DESIGN.md` there holds the owner's uncommitted edit, and its section 8 key list does not name `seed_rest` yet.
- An extracted graph's article node holds the chunks that cite it, and its own chunks only if a relation was extracted there: settle before a full build.

## Blocked
- None.
