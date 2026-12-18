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
- **Card 008 is done** (`experiments/008-linked-questions.md`, 50 new questions that need linked articles, H7). Verdict by its own rule: no difference confirmed. k 13 0.630, graph 10 + 3 0.710, +0.080, 95% CI [-0.020, +0.180], 9 better / 2 worse. Never report it as "the graph helps" or as "the graph has no effect". Decomposition scored 0.720, so nothing is credited to the graph. Only 2 of the 9 gains come from an article the graph brought (`report/EVALUATION.md` §8).
- **The 50 linked questions are spent too: no rerun, whatever the reason** (card 008 §3).
- Spent: $5.31 of the $30 stop line, 33,180 calls (ledger §10). Commit only when the owner asks; no `Co-Authored-By` line.

## Next
1. **No more experiments** (owner, 2026-12-17). The reports are tidied: `README.md` (English; Korean in `docs/README.ko.md`, change both together) rewritten with the results, the top of `report/EVALUATION.md` shortened, `report/SYSTEM_DESIGN.md` §5 added for card 008.
2. The owner reads `README.md` and `report/EVALUATION.md`, then decides on publishing. Checked on 2026-12-17 over the whole git history: no key, no KoBLEX file, golden file, statute text or run log; quotes from KoBLEX or the statutes are at most one short sentence. `LICENSE` is MIT. The GitHub repository `MumuKim0212/graphrag-labkit-law` (renamed 2026-12-19; the local folder keeps its old name) exists, private and empty, as `origin`: **do not push until the owner says so.** Open before the push: the commits carry the owner's Gmail address, while the owner's public repositories use GitHub's noreply address. Rewriting the history changes every commit hash, and the documents cite hashes.
3. Left as future work: choosing links by the question (`report/EVALUATION.md` §6, §8).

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
- `ontology/v4.yaml` and index `9c324ec746` (made from card 005's vectors, $0) were used by card 008: frozen, like the `configs/008-*.yaml` files and `golden/linked.jsonl`.
- Card 005 ran before out-of-corpus nodes were excluded from graph expansion; a replay gives the same recall.
- Extraction prompts v2 and v3, `ontology/v2.yaml`, `v3.yaml` and the four pilot configs were used by the pilots: frozen. The first pilot (`pilot_*_v1`) had a prompt flaw and is not labeled.
- An LLM-extracted graph needs `patterns` on every range class (template `docs/DESIGN.md` section 9).

## Open
- Template `graphrag-labkit-ko` (public on GitHub): the code copied here is its commit `201811a` (`c5544c1` before the template's history was rewritten).
- An extracted graph's article node holds the chunks that cite it, and its own chunks only if a relation was extracted there: settle before a full build.

## Blocked
- None.
