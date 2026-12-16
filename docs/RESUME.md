<!--
GUIDE: Handoff between sessions. Rewrite it at the end of every session or step; the next session starts
here. Keep it under one screen. Facts and numbers come from report/PROCESS.md, not from memory.
Keep guide comment in place after editing.
-->

# RESUME (2026-12-16)

## State
- Steps 1-5 approved. Step 6 (experiments) is current; its exit criteria are not ticked yet. Commit only when the owner asks; no `Co-Authored-By` line. No remote yet. All card branches are merged into `main`.
- Adopted chain: baseline (0.685), then card 001 `retrieval.k` 10 (`dev_001_k10`, 0.811). New cards: `base: 001-k10.yaml`, `compare_to: dev_001_k10`.
- Cost cap since card 004: answer USD/question ≤ 0.001252 (2x baseline), p90 ≤ 4.04 s. The answer step always gets 10 chunks (PROCESS §0).
- Cards since: 002 closed-book (control, 0.496), 003 answer_v2 (rejected, +13/-8), 004 neighbors, 005 rule graph, 006 decomposition. The order the owner set (004, 005, 006) is finished.
- Filling the same 3 of 10 slots, target_recall on 98 answerable dev questions: search ranks 8-10 0.905, neighbors 0.896, rule graph 0.896 (PPR 0.898), sub-questions 0.934. Decomposition beats the graph +8/-0 (more than noise 7).
- Card 005: stopped at the gate. Even with perfect link choice only 7 questions are one link away from a missing target (gate 8).
- Card 006: score 0.824 (+10/-8, within noise), USD 1.73x, p90 4.68 s (over the cap). Of its 27 failures, 16 have every target page in the context.
- Extraction pilot: finished, below the precision criteria, no full build (`report/PILOT_EXTRACT.md` §7.7). Precision 0.676 without a schema, 0.809 with the ontology (H4's precision part supported, not without the citations). Labels are Claude Opus's, agreed by the owner.
- Spent: $2.98 of the $30 stop line (ledger §10).

## Next
1. Owner: approve step 6 (criteria claimed 2026-12-16 for cards 001-006; card 007 is the test comparison, its sections 6-7 follow the test). Then claim step 7 (card 006, PROCESS §7) for the owner's approval.
2. Step 8, when the owner starts it: five systems once each from `main` (PROCESS §8.1). Primary comparison: rule graph (card 007) against k 10 by answer score; verdict rule in card 007 §3, fixed before the run. Never add `--final` on your own.
3. Report every comparison also without the questions closed-book got fully right: `python -m graphrag_ko.eval_by_type --a .. --b .. --without-correct test_002_closed_book --final`. Not for comparisons with closed-book itself.

## Rules that bite
- `scratch/koblex_raw/` holds KoBLEX (CC BY-NC 4.0). Never commit it or the golden files, and never index the QA files.
- Count hops by `contexts`, not by `n_hops`. The `train` file equals `test`.
- For multi-hop questions use `target_recall` and `all_targets_hit` (measure `all_targets`), not `page_hit`.
- `set` is `art<n>` by distinct articles. The answer's `출처: [1] 민법 p.284` shows a position in the law, not an article number (`corpus/page_map.tsv` maps it).
- The unanswerable questions (test half included) are written out in `scripts/make_unanswerable.py`. Their test results stay locked until step 8.
- `results/<exp>/runs.jsonl` (git-ignored) includes the smoke row (`config.smoke: true`); it is not scored.
- Fix code in the template, then copy it here. This folder has its own `.venv`: `.venv/Scripts/labkit.exe`; run `python -m graphrag_ko.*` with `PYTHONPATH=src`.
- `git checkout` turns working files into CRLF: normalize before a scripted edit.
- `ontology/v1.yaml` is used by a run: frozen. A graph config has its own index, so a build embeds all chunks again ($0.47, about 12 minutes).
- The golden set is not corrected (owner): report dev scores also without qa_74_3hop_116 and qa_145_2hop_559_rand (`report/EVALUATION.md` §7).
- Card 007 is the only exception to the gate rule (owner, PROCESS §0). Card 005 keeps `Gates passed? no`.
- Card 005 ran before out-of-corpus nodes were excluded from graph expansion; a replay gives the same recall.
- Extraction prompts v2 and v3, `ontology/v2.yaml`, `v3.yaml` and the four pilot configs were used by the pilots: frozen. The first pilot (`pilot_*_v1`) had a prompt flaw and is not labeled.
- An LLM-extracted graph needs `patterns` on every range class (template `docs/DESIGN.md` section 9).

## Open
- Template `C:/work/graphrag-ontology-ko`: the code copied here is its commit `2dbce5e` plus `eval_by_type --without-correct` (and its test), not committed there yet. `docs/DESIGN.md` there holds the owner's uncommitted edit, and its section 8 key list does not name `seed_rest` yet.
- An extracted graph's article node holds the chunks that cite it, and its own chunks only if a relation was extracted there: settle before a full build.

## Blocked
- None.
