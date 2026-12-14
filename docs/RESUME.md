<!--
GUIDE: Handoff between sessions. Rewrite it at the end of every session or step; the next session starts
here. Keep it under one screen. Facts and numbers come from report/PROCESS.md, not from memory.
Keep guide comment in place after editing.
-->

# RESUME (2026-12-14)

## State
- Step 1, 0/6 criteria. Trial run of the template `C:/work/graphrag-ontology-ko`. No code yet (it is built in the template first), no model call. Commit only when the owner asks; no `Co-Authored-By` line. No remote yet.
- Branch / PR: `main`, none. Last result: none.

## Next (3)
1. Wait for the template's code (`docs/DESIGN.md` there, M1-M5), then copy `src/`, prompts, ontology and requirements here.
2. Step 1 data work can start before the code: scope (`corpus/scope_v1_laws.tsv`) to `corpus/pages.jsonl`, 194 questions to `golden/golden.jsonl`, unanswerable set, 50/50 split, `labkit golden-check`.
3. Judge prompt and `configs/baseline.yaml` with real model ids.

## Rules that bite
- `scratch/koblex_raw/` holds KoBLEX (CC BY-NC 4.0). Never commit it, never index the QA files.
- `n_hops` disagrees with the number of `contexts`; count contexts. The `train` file equals `test`.
- labkit's `page_hit` is true if any gold page is present; use an all-targets measure for multi-hop.
- `labkit` is not on PATH (`PYTHONPATH=C:/work/rag-labkit python -m labkit`); run Python from files with `python -I`.

## Open
- The owner confirms the adoption cost cap proposed in `docs/WORKFLOW.md` (before any result exists).

## Blocked
- The system code (template). The first model call needs `.env` with `GEMINI_API_KEY` (the owner adds it).
