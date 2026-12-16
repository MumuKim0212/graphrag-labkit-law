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
- Spent: $2.98 of the $30 stop line (ledger §10).

## Next (3)
1. Stage 1 is scored (`report/PILOT_EXTRACT.md` §7.5): not settled, so sheet 2 (`golden/pilot_audit_v2_2.csv`, 115 relations) is needed. Its labels came from Sonnet and Opus, settled by Claude (§4.2), kappa 0.16; with Sonnet's labels alone stage 1 would pass. The owner settled the 25 disputed rows, all as Opus had them (§7.6): the score stands. Sheet 2 is labeled by Opus and checked by the owner as §4.4 says (Opus is done; the owner fills `scratch/audit_v2_2/check_owner.csv`; which rows came from where: `check_selection.json` there); no scoring and no talk of Opus's verdicts before the owner is done. Then `python scripts/pilot_audit.py score --audit golden/pilot_audit_v2_1.csv golden/pilot_audit_v2_2.csv`.
2. Record the verdict in §7 and PROCESS §6.0 (criteria §3, H4 separately), and the label date in `golden/review_log.md`. A full build needs the owner's approval; below the criteria there is none. Standard price already misses criterion 4 (USD 22.89 > 21), the Batch price meets it (11.45): ask about Batch only if the precision criteria pass.
3. After the pilot: the graph setting for the final test (owner); tick the step 6 criteria on `main` when no more cards are planned.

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
- Card 005 ran before out-of-corpus nodes were excluded from graph expansion; a replay gives the same recall.
- Extraction prompts v2 and v3, `ontology/v2.yaml`, `v3.yaml` and the four pilot configs were used by the pilots: frozen. The first pilot (`pilot_*_v1`) had a prompt flaw and is not labeled.
- An LLM-extracted graph needs `patterns` on every range class (template `docs/DESIGN.md` section 9).

## Open
- Template `C:/work/graphrag-ontology-ko`: the code copied here is its commit `d51746b` plus `subparts` (`ontology.py`, `graph_extract.py`, tests), not committed there yet. `docs/DESIGN.md` there holds the owner's uncommitted edit, and its section 8 key list does not name `seed_rest` yet.
- An extracted graph's article node holds the chunks that cite it, and its own chunks only if a relation was extracted there: settle before a full build.

## Blocked
- None.
