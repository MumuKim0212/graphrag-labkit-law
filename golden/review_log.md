<!--
GUIDE: The golden set's review log. Every fix to a question, answer, evidence quote, target page, or split goes
here with the reason, so a reader can follow why the yardstick changed. Add rows; do not rewrite old ones.
Keep guide comment in place after editing.
-->

# Golden set review log

## Split

- Seed and method: seed 20261215. `golden.jsonl` is stratified by `set` (art1/art2/art3: the number of distinct articles among the gold provisions), `unanswerable.jsonl` by `kind`; each group is sorted by qid, shuffled with `random.Random(20261215)` (one generator per script, groups in sorted order), and the first half (rounded up) is dev. Scripts: `scripts/make_golden.py`, `scripts/make_unanswerable.py`.
- Date split fixed: 2026-12-15 (before any system run). dev 119 / test 115 (art1 40/39, art2 42/42, art3 16/15, unanswerable 21/19).

## Changes

| Date | qid | What changed | Why | By |
|---|---|---|---|---|
| 2026-12-15 | qa_503_2hop_790 | evidence: dropped 9 lines (items 1-9 of 폐기물관리법 제2조(정의)) from the 2조의2 context | KoBLEX appended 제2조's definitions to its 2조의2 context; the answer uses only 2조의2's sentence and 제4조; `labkit golden-check` found them on no target page | MumuKim0212 (agent) |
| 2026-12-15 | qa_148_3hop_273 | evidence: removed a stray period after `<개정 2022.1.18>` in 14조의3 ① | KoBLEX's text differs from the corpus by that period; golden-check | MumuKim0212 (agent) |
| 2026-12-15 | all 194 `golden.jsonl` items | `set` changed from `hop<n_contexts>` to `art<n_articles>` and the split redrawn with the same seed (97 items changed split); question, answer, evidence and targets are unchanged | a page is an article, so two paragraphs of one article are one target page; with the old labels 13 of 53 dev `hop2` and 2 of 20 dev `hop3` items needed no cross-article link and would have blurred the per-type results. Done before any run; the first split (dev 118 / test 116) was never used | MumuKim0212 (agent) |
| 2026-12-15 | U026, U033, U037, U038 | replaced before the file was written (draft questions on 선거비용제한액, 장해배상, 농지 이행강제금, 세무사 교육시간) | the corpus answers or gives the formula for them (공직선거법 121조, 국가배상법 3조, 농지법 63조, 세무사법 12조의6) | MumuKim0212 (agent) |
| 2026-12-15 | qa_74_3hop_116 | not changed; found in step 5 triage | the reference gives 50조's "1년 이하 징역 또는 500만원 이하 벌금" for not reporting a stay abroad; in the corpus that duty (43조의2) is punished by 52조 ① "300만원 이하의 과태료". Fix in a new golden version if the owner agrees (the file is frozen) | MumuKim0212 (agent) |
| 2026-12-15 | qa_145_2hop_559_rand | not changed; found in step 5 triage | the question asks about the board of a generic 주식회사; the gold is 신용보증기금법 15조의2 (the fund's board), and 상법 is not in the corpus, so abstaining is defensible | MumuKim0212 (agent) |
| 2026-12-15 | qa_14_3hop_58_rand | not changed; noted | the reference cites "산지관리법 시행령 제6항" and "시행령 제26조제1항" where the law's article is meant (judged by meaning, the judge did not penalise it) | MumuKim0212 (agent) |
| 2026-12-15 | qa_74_3hop_116, qa_145_2hop_559_rand | decided: not corrected | found only among dev's wrong answers, so correcting them would favor dev and break earlier comparisons; reported as a limitation with scores that leave both out (`report/EVALUATION.md` §7) | owner (henry) |
| 2026-12-16 | `pilot_audit_v2_1.csv` (extraction pilot, 121 relations; not a golden item) | labeled: 93 correct, 28 wrong (F 10, N 18), none undecided | labeled by Claude Sonnet and Claude Opus separately, then every row reread and settled by Claude; not by the owner as planned. 25 disagreements, all settled as Opus had them; Cohen's kappa 0.16. Method and limits: `report/PILOT_EXTRACT.md` §4.2, §6. Both models' labels: `scratch/audit_v2_1/` (not committed) | Claude, on the owner's decision (henry) |
| 2026-12-16 | `pilot_audit_v2_1.csv`, the 25 disputed relations | confirmed wrong, all 25 (N 16, F 9); no label changed | the owner settled them seeing Sonnet's, Opus's and a proposed label side by side (not blind); all equal Opus's. `report/PILOT_EXTRACT.md` §4.3, §7.6 | owner (henry) |
| 2026-12-16 | `pilot_audit_v2_2.csv` (extraction pilot, 115 relations) | labeled: 79 correct, 36 wrong (F 13, N 23), none undecided | labeled by a Claude Opus subagent that saw neither the arms nor stage 1's result; the owner agreed with all its verdicts instead of filling the blind check sheet (74 relations), so this is not an independent check. `report/PILOT_EXTRACT.md` §4.4 | Claude Opus, agreed by the owner (henry) |
| 2026-12-17 | `linked.jsonl`, 50 new items (card 008; listed in `labkit.yaml` since 2026-12-17, on the owner's approval; sha256 `c9d41a3d…`) | written by `scripts/make_linked.py`; before the file was made, 20 of the drafts were corrected (question narrowed or the reference completed) and one more (R3) got the wording "조문 번호로 들어" | 40 drafts were checked against the statute text by a Claude subagent (20 fine, 13 minor, 7 to fix); the reverse lists were completed by searching the whole corpus text. `labkit golden-check`: 0 problems | Claude, checked by the owner (henry) |

Not yet reviewed by a person: KoBLEX `target_answer` against the statute text (a sample), whether each question stands alone, and the 40 unanswerable questions (truly unanswerable, hard enough). Record that review here.

## Archived files

Files that are no longer listed under `golden.files` but that earlier results used.

| File | Replaced by | Date | Why |
|---|---|---|---|
| | | | |
