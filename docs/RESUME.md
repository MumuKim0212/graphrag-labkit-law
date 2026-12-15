<!--
GUIDE: Handoff between sessions. Rewrite it at the end of every session or step; the next session starts
here. Keep it under one screen. Facts and numbers come from report/PROCESS.md, not from memory.
Keep guide comment in place after editing.
-->

# RESUME (2026-12-15)

## State
- Step 1, 0/6 criteria. The template code has been copied (from template commit `c245969`); no model call yet. Commit only when the owner asks; no `Co-Authored-By` line. No remote yet.
- Branch / PR: `main`, none. Last result: none.
- What was copied:
  - `src/graphrag_ko/` without `demo.py`, which reads the template's `tests/`;
  - `third_party/autorag/`, `prompts/` (6 starting versions), `configs/examples/`;
  - `labkit.yaml`: modules, measures `all_targets` and `expansion`, index_keys with `graph`, behaviors, `golden.pages`;
  - `requirements.txt`, `docs/ONTOLOGY.md`, and the READMEs of configs, golden, results and ontology.
- The tests stay in the template. All copied modules import here, and `labkit status` / `check` run here.

## Next (3)
1. Step 1 data work:
   - convert the scope (`corpus/scope_v1_laws.tsv`) to `corpus/pages.jsonl`;
   - convert the 194 questions to `golden/golden.jsonl` and add the unanswerable set;
   - make the 50/50 split, then run `labkit golden-check`.
2. Write the judge prompt (adapt `prompts/judge_v1.md`, then commit it: check 5 needs it tracked by git) and `configs/baseline.yaml` (system `hybrid`; start from the template's `configs/baseline.yaml`; real model ids from Project facts).
3. A `.venv` for this folder (`python -m venv .venv`, then `pip install -r requirements.txt`). Until then, the template's `.venv` has the same pins: `C:/work/graphrag-ontology-ko/.venv/Scripts/labkit.exe`, and `python -m graphrag_ko.*` with `PYTHONPATH=src`.

## Rules that bite
- `scratch/koblex_raw/` holds KoBLEX (CC BY-NC 4.0). Never commit it, never index the QA files.
- `n_hops` disagrees with the number of `contexts`; count the contexts. The `train` file equals `test`.
- labkit's `page_hit` is true if any gold page is present. For multi-hop, use `target_recall` and `all_targets_hit` (measure `all_targets`, already in `labkit.yaml`).
- Fix code in the template, then copy it here. Run Python from files with `python -I`.
- An LLM-extracted graph needs `patterns` on every range class: the ontology format has no extract-only mode (template `docs/DESIGN.md` section 9).

## Open
- The owner confirms the adoption cost cap proposed in `docs/WORKFLOW.md` (before any result exists).

## Blocked
- The first model call needs `.env` with `GEMINI_API_KEY` (the owner adds it).
