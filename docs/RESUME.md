<!--
GUIDE: Handoff between sessions. Rewrite it at the end of every session or step; the next session starts
here. Keep it under one screen. Facts and numbers come from report/PROCESS.md, not from memory.
Keep guide comment in place after editing.
-->

# RESUME (2026-12-16)

## State
- Steps 1-7 approved. Step 8: all five test runs are finished, graded and written up. **The test split is spent: never run it again, and change no config, criterion or prompt because of it.**
- Final system: `configs/001-k10.yaml` (k 10), test 0.800, dev 0.811. Baseline 0.683, rule graph 0.743, decomposition 0.830 (within noise of k 10), closed-book 0.513.
- Primary comparison, by the rule fixed in card 007 §3: the rule graph lowers the answer score, -0.057, 95% CI [-0.109, -0.004], 6 better / 16 worse. Borderline: the upper end is close to 0 and most of the gap comes from 6 questions. Tying U032 (identical answers, different grades) does not change the verdict; the earlier claim that it does was resampling noise and is corrected (`report/EVALUATION.md` §4.1). Report it with that sentence, never as "the graph clearly hurts".
- Cause found: in 6 questions the graph's chunks displaced the search ranks 8-10 that k 10 cited; no answer cited a chunk only the graph brought (`scripts/test_changes.py`).
- LLM-extracted graph: not built (precision below the criteria, `report/PILOT_EXTRACT.md` §7.7).
- Spent: $4.11 of the $30 stop line (ledger §10). Commit only when the owner asks; no `Co-Authored-By` line. No remote yet.

## Next
1. Judge check done 2026-12-17 (owner's instruction): a Claude subagent graded `scratch/judge_check/sheet.md` blind, 9 of 10 the same as the judge; the owner settled the one that differed (qa_324_2hop_515: 0, as the judge). The owner then read all 10 grades and notes and agreed. Describe it that way: graded blind by Claude, confirmed by the owner.
2. Written into `report/EVALUATION.md` §7 and `report/PROCESS.md` §8.3. Criterion 3 of step 8 is claimed. Committed.
3. The owner approves step 8. Never approve a step yourself.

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
- Card 007 is the only exception to the gate rule (owner, PROCESS §0). Card 005 keeps `Gates passed? no`.
- Card 005 ran before out-of-corpus nodes were excluded from graph expansion; a replay gives the same recall.
- Extraction prompts v2 and v3, `ontology/v2.yaml`, `v3.yaml` and the four pilot configs were used by the pilots: frozen. The first pilot (`pilot_*_v1`) had a prompt flaw and is not labeled.
- An LLM-extracted graph needs `patterns` on every range class (template `docs/DESIGN.md` section 9).

## Open
- Template `C:/work/graphrag-ontology-ko`: the code copied here is its commit `2dbce5e` (then `f2fccb0` for `eval_by_type`). `docs/DESIGN.md` there holds the owner's uncommitted edit, and its section 8 key list does not name `seed_rest` yet.
- An extracted graph's article node holds the chunks that cite it, and its own chunks only if a relation was extracted there: settle before a full build.

## Blocked
- None.
