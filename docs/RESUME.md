<!--
GUIDE: Handoff between sessions. Rewrite it at the end of every session or step; the next session starts
here. Keep it under one screen. Facts and numbers come from report/PROCESS.md, not from memory.
Keep guide comment in place after editing.
-->

# RESUME (2026-12-15)

## State
- Steps 1 and 2 approved. Step 3 (noise): 3 of 3 criteria claimed, waiting for the owner. Commit only when the owner asks; no `Co-Authored-By` line. No remote yet.
- Working tree is on branch `MumuKim0212/001-k10`, nothing committed there. Uncommitted: step 3 (PROCESS §3, `report/state.yaml`, `results/dev_000_baseline_r2/`, `grades__regrade1.jsonl`) belongs on `main`; card 001 (card, config, `results/dev_001_k10*`) belongs on the branch. PROCESS, RESUME and `results/SUMMARY.md` hold both.
- Data and index unchanged: `report/PROCESS.md` §1 and §2. Index `out/index/229d294c8f/default`.
- Noise: (a) 7 of 119, (b) 3 of 119; use `--noise 7`. The unchanged rerun scored +0.021.
- Proxy: `target_recall` (r 0.707). The card 001 direction check has 0 opposite.
- Card 001 (k 5 to 10, run before steps 4 and 5 at the owner's request, PROCESS §0): 0.685 to 0.811, +22/-2, 1.497x cost, 21/21 abstentions kept. All criteria met; the owner has not decided.
- Spent: $1.28 of the $30 stop line (ledger §10).
- `results/*/runs.jsonl` is not committed: it holds KoBLEX questions and statute text. The owner decides.

## Next (3)
1. Owner: approve step 3; adopt or reject card 001 (then PROCESS §6.2 and the next `base:` change); say whether the 1.5x cost cap stays relative to the first baseline, since k 10 already uses it up.
2. Closed-book control card (planned in PLAN §3.1 and ONTOLOGY §1, not run yet): an answer-step card, gates `n/a`; adapt `configs/examples/closed-book.yaml` and read `prompts/closed_book_v1.md` first.
3. Finish step 4 (the numbers are in PROCESS §4) and step 5 (read the failures; only a code-based split exists).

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
