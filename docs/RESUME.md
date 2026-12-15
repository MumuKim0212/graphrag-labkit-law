<!--
GUIDE: Handoff between sessions. Rewrite it at the end of every session or step; the next session starts
here. Keep it under one screen. Facts and numbers come from report/PROCESS.md, not from memory.
Keep guide comment in place after editing.
-->

# RESUME (2026-12-15)

## State
- Step 1: 5 of 6 criteria hold. 1 and 2 are claimed with evidence; 3, 4 and 5 pass by code. Criterion 6 is open: the owner confirms PLAN and the cost cap. No model call yet. Commit only when the owner asks; no `Co-Authored-By` line. No remote yet.
- Branch: `main`. Template code is at `7b15de5` (template commit `c245969`); the step 1 data work and prompts are committed after it.
- Pages (`scripts/make_pages.py`, git-ignored outputs):
  - `corpus/pages.jsonl`: one page per article, 8,250 pages, 3.0M characters;
  - `corpus/page_map.tsv`: page to article (`43조의2`).
  - Four laws appear twice or three times in the raw corpus; the first block is kept.
- Golden set (git-ignored outputs):
  - `golden/golden.jsonl` (`scripts/make_golden.py`): 194 KoBLEX questions. `set` is `art1` 79 / `art2` 84 / `art3` 31 (distinct gold articles; the first labels counted KoBLEX contexts and were replaced before any run);
  - `golden/unanswerable.jsonl` (`scripts/make_unanswerable.py`): 40 self-written questions (out_of_scope_law 16 / deleted_article 7 / missing_fact 17).
  - Split: seed 20261215, stratified; dev 119 (art1 40, art2 42, art3 16, unanswerable 21) / test 115 (39, 42, 15, 19).
  - `labkit golden-check`: 0 problems. Two KoBLEX evidence errors are fixed in code and logged in `golden/review_log.md`.
- Prompts adapted to statutes before any run: `prompts/answer_v1.md`, `prompts/judge_v1.md` (reasons in `report/PROCESS.md` §1.3: the judge penalises a contradiction only, not an unsupported extra statement; the answer prompt has no rule about referrals to a decree or deleted articles on purpose: those are probed by the self-written unanswerable questions, so a baseline failure there is a step 5 finding and a later card).
- `configs/baseline.yaml`: `hybrid`, max_chars 400, k 5, pool 20, gemini-embedding-2 768, answer gemini-3.5-flash-lite, judge gemini-3.6-flash. The system builds; the index is not built yet.

## Next (3)
1. Owner:
   - review the golden set: sample KoBLEX answers against the statutes; check that questions stand alone; check that the 40 unanswerable questions are truly unanswerable and hard enough;
   - read the two adapted prompts and `report/PROCESS.md` §1.3 (the judge no longer penalises extra statements that contradict nothing; the answer prompt is deliberately plain, so the baseline may answer some `missing_fact` questions);
   - confirm PLAN and the cost cap, then approve step 1.
2. Step 2:
   - add `.env` with `GEMINI_API_KEY`;
   - build the index with `PYTHONPATH=src python -m graphrag_ko.index --config configs/baseline.yaml` (embedding calls, about 3M characters; the cost goes to build.json);
   - run `labkit run --split dev --limit 1`, then `labkit show`, then the batch.
3. Settle chunk size and k in step 2, before the baseline run.

## Rules that bite
- `scratch/koblex_raw/` holds KoBLEX (CC BY-NC 4.0). Never commit it or the golden files, and never index the QA files.
- Count hops by `contexts`, not by `n_hops`. The `train` file equals `test`.
- For multi-hop questions use `target_recall` and `all_targets_hit` (measure `all_targets`), not `page_hit`.
- `set` is `art<n>` by distinct articles; `n_contexts` keeps KoBLEX's count. The answer's `출처: [1] 민법 p.284` shows a position in the law, not an article number (template `format_context`).
- The unanswerable questions (test half included) are written out in `scripts/make_unanswerable.py`. Their results stay locked until step 8.
- Fix code in the template, then copy it here. There is no `.venv` here yet; use `C:/work/graphrag-ontology-ko/.venv/Scripts/labkit.exe` (same pins). Run `python -m graphrag_ko.*` with `PYTHONPATH=src` and `python -I`.
- An LLM-extracted graph needs `patterns` on every range class (template `docs/DESIGN.md` section 9).
- The sentence rule splits dates like `2010. 1. 25.` (2 pages, 19 places). Minor; noted for step 2.

## Open
- The owner confirms the adoption cost cap proposed in `docs/WORKFLOW.md` (before any result exists).

## Blocked
- The first model call needs `.env` with `GEMINI_API_KEY` (the owner adds it).
