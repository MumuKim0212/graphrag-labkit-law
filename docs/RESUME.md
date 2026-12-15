<!--
GUIDE: Handoff between sessions. Rewrite it at the end of every session or step; the next session starts
here. Keep it under one screen. Facts and numbers come from report/PROCESS.md, not from memory.
Keep guide comment in place after editing.
-->

# RESUME (2026-12-15)

## State
- Steps 1 and 2 approved by the owner (2026-12-15). Step 3 (noise) is current. Commit only when the owner asks; no `Co-Authored-By` line. No remote yet.
- Branch: `main`. Template code at `7b15de5` (template `c245969`); data and prompts after it. The baseline ran on `e5571f1` (clean).
- Data (git-ignored outputs): `corpus/pages.jsonl` 8,250 article pages; `golden/golden.jsonl` 194 KoBLEX + `golden/unanswerable.jsonl` 40 self-written. Dev 119 (art1 40, art2 42, art3 16, unanswerable 21) / test 115. Details in `report/PROCESS.md` §1.
- Index: `out/index/229d294c8f/default`, 12,954 chunks, $0.4706 (build.json).
- Baseline `dev_000_baseline` (`report/PROCESS.md` §2):
  - correctness_mean 0.685, fully_correct 63.9%, target_recall 0.808;
  - by set: art1 0.825 / art2 0.560 / art3 0.250 / unanswerable 1.000;
  - 30 of 98 answerable questions abstained, 25 of them with a target article missing from the context. Multi-article retrieval is the main loss (a guess until step 5);
  - $0.000626 per question; the run and grading cost $0.21.
- Spent so far: $0.68 of the $30 cap (ledger §10).
- `results/dev_000_baseline/runs.jsonl` is left uncommitted: it holds KoBLEX question text and statute text (the pool), which `.gitignore` keeps out of git. The owner decides.

## Next (3)
1. Step 3 (noise): repeat the unchanged baseline config (allowed without a card) as `docs/steps/03-noise.md` says; the index is reused.
2. The `k` card the owner asked for (2026-12-15), then the closed-book control card.
3. Step 5 later: sort the 30 false abstentions (25 missing a target, 5 with all targets present) and the art2/art3 losses.

## Rules that bite
- `scratch/koblex_raw/` holds KoBLEX (CC BY-NC 4.0). Never commit it or the golden files, and never index the QA files.
- Count hops by `contexts`, not by `n_hops`. The `train` file equals `test`.
- For multi-hop questions use `target_recall` and `all_targets_hit` (measure `all_targets`), not `page_hit`.
- `set` is `art<n>` by distinct articles. The answer's `출처: [1] 민법 p.284` shows a position in the law, not an article number (`corpus/page_map.tsv` maps it).
- The unanswerable questions (test half included) are written out in `scripts/make_unanswerable.py`. Their test results stay locked until step 8.
- `results/<exp>/runs.jsonl` includes the smoke row (`config.smoke: true`); it is not scored.
- Fix code in the template, then copy it here. This folder has its own `.venv`: `.venv/Scripts/labkit.exe`; run `python -m graphrag_ko.*` with `PYTHONPATH=src` and `python -I`.
- An LLM-extracted graph needs `patterns` on every range class (template `docs/DESIGN.md` section 9).
- The sentence rule splits dates like `2010. 1. 25.` (2 pages, 19 places). Minor.

## Open
- None.

## Blocked
- None.
