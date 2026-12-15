<!--
GUIDE: Handoff between sessions. Rewrite it at the end of every session or step; the next session starts
here. Keep it under one screen. Facts and numbers come from report/PROCESS.md, not from memory.
Keep guide comment in place after editing.
-->

# RESUME (2026-12-15)

## State
- Steps 1-3 approved (2026-12-15). Step 4 (proxy) is current. Commit only when the owner asks; no `Co-Authored-By` line. No remote yet.
- Branch `main`. Card 001 merged from `MumuKim0212/001-k10`.
- Adopted chain: baseline, then card 001 `retrieval.k` 10 (`configs/001-k10.yaml`, `dev_001_k10`, score 0.811). New cards: `base: 001-k10.yaml`, `compare_to: dev_001_k10`.
- Cost cap stays relative to `dev_000_baseline` (USD/question ≤ 0.000939, p90 ≤ 4.04 s); k 10 is at 1.497x. A card that adds context keeps 10 chunks for the answer step (e.g. k 7 + `expansion.max_units` 3; decompose `max_units` 10). PROCESS §0.
- Noise 7 of 119 (`--noise 7`); proxy `target_recall` (r 0.707; card 001: 13 same direction, 0 opposite).
- Data and index unchanged (PROCESS §1, §2); index `out/index/229d294c8f/default` serves k 10 too (k is not an index key).
- `results/*/runs.jsonl` is git-ignored (owner, PROCESS §0); answers live in `out/runs.db` only.
- Spent: $1.28 of the $30 stop line (ledger §10).

## Next (3)
1. Step 4: tick its criterion (the numbers and the direction check are in PROCESS §4); the owner approves.
2. Step 5: triage the 28 dev questions `dev_001_k10` does not answer fully (the adopted chain, not the baseline); read each with `labkit show dev_001_k10 --qid ...`, add the graph buckets of `docs/ONTOLOGY.md`.
3. Closed-book control card (PLAN §3.1, ONTOLOGY §1): an answer-step card, gates `n/a`; adapt `configs/examples/closed-book.yaml` (`base: 001-k10.yaml`), read `prompts/closed_book_v1.md` first. Its parametric-answer bucket feeds step 5.

## Rules that bite
- `scratch/koblex_raw/` holds KoBLEX (CC BY-NC 4.0). Never commit it or the golden files, and never index the QA files.
- Count hops by `contexts`, not by `n_hops`. The `train` file equals `test`.
- For multi-hop questions use `target_recall` and `all_targets_hit` (measure `all_targets`), not `page_hit`.
- `set` is `art<n>` by distinct articles. The answer's `출처: [1] 민법 p.284` shows a position in the law, not an article number (`corpus/page_map.tsv` maps it).
- The unanswerable questions (test half included) are written out in `scripts/make_unanswerable.py`. Their test results stay locked until step 8.
- `results/<exp>/runs.jsonl` (git-ignored) includes the smoke row (`config.smoke: true`); it is not scored.
- Fix code in the template, then copy it here. This folder has its own `.venv`: `.venv/Scripts/labkit.exe`; run `python -m graphrag_ko.*` with `PYTHONPATH=src` and `python -I`.
- An LLM-extracted graph needs `patterns` on every range class (template `docs/DESIGN.md` section 9).
- The sentence rule splits dates like `2010. 1. 25.` (2 pages, 19 places). Minor.

## Open
- None.

## Blocked
- None.
