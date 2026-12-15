<!--
GUIDE: One card per experiment. Copy to experiments/NNN-slug.md (NNN = 001, 002, ...).
Fill sections 1–4 BEFORE computing anything the experiment is judged by. Do not edit sections 1–4
after results are seen; if the criteria turn out to be wrong, say so in section 7 instead. That is
what makes the decision trustworthy.
Sections 1–4 are read from the lines that start with `- `: other lines are ignored, a section with no such line
counts as empty, and a line that still holds a template placeholder (an italic span or a blank like two underscores)
stops `labkit run`. To quote a blank in the text, put it in backticks or double quotes, or in a fenced block: those
are not read as placeholders.
Fill sections 5–7 as results arrive. Section 6 stays empty if the gates in section 5 fail: `labkit run` refuses an
answer run (not a smoke test) until the `Gates passed?` line says `yes`, or `n/a` for an answer-step change.
Keep guide comment in place after filling in.
-->

# 004: 이웃 청크 확장 (비그래프 대조군)

Status: decided
Date: 2026-12-15
Branch: `MumuKim0212/004-neighbors` · Config: `configs/004-neighbors.yaml`

## 1. Hypothesis

- Change (one variable): 답변 단계에 넘기는 10개 청크 중 검색 8~10위 3개를, 상위 청크의 앞뒤 청크 3개로 바꾼다(`retrieval.k` 7 + `expansion.max_units` 3, `window` 1, 시스템 `hybrid-neighbors`). 설정 키는 셋이 바뀌지만 "10개 중 3개를 이웃으로 채움" 하나의 변경이다(`report/PROCESS.md` §0). 이웃은 조문이 아니라 같은 법령의 앞뒤 청크이고, 상위 청크부터 채우므로 보통 1~2위 청크의 이웃에서 3개가 다 찬다.
- Failure it targets: `report/PROCESS.md` §5의 검색 누락 중, 빠진 정답 조문이 들어온 정답 조문의 바로 옆(조 번호 순서로 1 차이)인 4문항: qa_102_3hop_175, qa_209_3hop_360, qa_352_3hop_554, qa_493_3hop_773. 같은 조문의 다른 청크가 필요한 qa_14_3hop_58_rand와 qa_215_2hop_820_rand도 이웃에 있으면 도움이 된다.
- Expected effect: 겨냥하는 문항이 4~6개로 노이즈 7보다 작아, 아래 게이트를 통과하지 못할 가능성이 높다. 8~10위 청크를 버리므로 k 5 → 10에서 얻은 문항 일부를 잃을 수 있다(qa_215_2hop_820_rand, qa_104_3hop_182, qa_493_3hop_773은 정답 조문이 9~10위에 있다). 그래도 실행하는 이유는 그래프 카드가 같은 청크 수에서 이겨야 할 대조군이기 때문이다(H1, `docs/ONTOLOGY.md` §1).

## 2. Measurement

- Compared against (reused, not rerun): `dev_001_k10` (같은 10개 청크)
- Proxy metric (step 4): `target_recall` (점수와의 상관 0.707, 카드 001에서 반대 방향 0)
- 함께 기록: `targets_via_expansion`, `expansion_noise`, 컨텍스트 글자 수, 세트별 값
- Split: dev
- Noise (step 3): (a) 7 of 119, (b) 3 of 119

## 3. Go/no-go criteria (written before results)

- LLM-free gate: target_recall이 오른 문항 − 내린 문항 ≥ 8 (노이즈 7보다 큼)
- Headroom gate: upside − risk ≥ 8 questions (`python -m labkit.eval.headroom`, `--noise 7`)
- Cost cap: 질문당 답변 USD ≤ 0.001252 (`dev_000_baseline`의 2배), p90 지연 ≤ 4.04초
- Adopt if (answer run): 쌍체 순증 ≥ 8, 95% CI가 0을 포함하지 않음, 비용 상한 충족, 답변 불가 21문항 중 거절 ≥ 19
- 게이트에서 멈추면 답변은 실행하지 않고, 이 LLM-free 결과를 그래프 카드의 대조군으로 쓴다.

## 4. LLM budget

- Planned calls if the gates pass: answers 119 + judge 119, 질의 임베딩 240, smoke 1. 약 $0.26. 게이트에서 멈추면 smoke와 임베딩만 약 $0.005
- Calls so far in the project: 14,865 (see the ledger in report/PROCESS.md §10)

## 5. LLM-free results

`dev_004_neighbors_retrieval` (2026-12-15), 답할 수 있는 98문항.

| Config | target_recall (dev) | Net vs `dev_001_k10` (+/−) | all_targets_hit | Context chars |
|---|---|---|---|---|
| `dev_001_k10` (검색 10) | 0.905 | – | 80.6% | 2,480 |
| 004 (검색 7 + 이웃 3) | 0.896 | +2 / −4 (차이 −0.009, 95% CI [−0.031, 0.012]) | 78.6% | 2,306 |

| 세트 | target_recall | all_targets_hit | 이웃으로만 들어온 정답 조문(문항당) | 더한 청크 중 정답 조문이 아닌 비율 |
|---|---|---|---|---|
| art1 (40) | 0.975 → 0.975 | 97.5% → 97.5% | 0 | 0.967 |
| art2 (42) | 0.881 → 0.869 | 78.6% → 76.2% | 0.024 | 0.905 |
| art3 (16) | 0.792 → 0.771 | 43.8% → 37.5% | 0.188 | 0.896 |

- 오른 문항 2: qa_102_3hop_175, qa_202_2hop_350. 내린 문항 4: qa_104_3hop_182, qa_215_2hop_820_rand, qa_242_3hop_399, qa_450_2hop_717(정답 조문이 검색 8~10위에 있어 빠짐).
- Headroom: upside 1 (qa_102_3hop_175), already correct among improved 1 (qa_202_2hop_350), risk 3 (qa_215_2hop_820_rand, qa_242_3hop_399, qa_450_2hop_717). upside − risk = −2.
- Gates passed? no (순증 −2 < 8, headroom −2 < 8)

## 6. Answer run (only if the gates passed)

게이트에서 멈춰 답변을 실행하지 않았다(smoke 1문항 제외).

- LLM calls used: answers 1 (smoke) + judge 0, 질의 임베딩 120, 약 $0.005

## 7. Decision and notes

- Decision: reject (게이트 미통과) · Approved by: §3의 게이트 규칙에 따른 중단. 소유자(henry)가 2026-12-15에 이 순서와 "게이트에서 멈추면 결과로 기록"에 동의했다(`report/PROCESS.md` §0).
- Why, with question IDs: 겨냥한 4문항 중 정답 조문이 모두 들어온 것은 qa_102_3hop_175 하나다. qa_493_3hop_773은 이웃으로 하나를 얻고 9위 조문을 잃어 그대로이고, qa_209_3hop_360과 qa_352_3hop_554는 이웃 3개가 더 높은 순위 청크에서 다 차서 닿지 못했다. 더한 청크의 93%는 정답 조문이 아니었다.
- 읽기: 같은 10개 안에서는 검색 8~10위가 상위 청크의 이웃보다 낫다. H1의 "이웃 조문 확장만으로 포함률이 오른다"는 이 설정(청크 10개, 상위 청크부터 채움)에서는 지지되지 않는다. 컨텍스트를 늘려서 더하는 경우나 여러 상위 청크에 하나씩 나눠 주는 방식은 시험하지 않았다.
- 그래프 카드가 이겨야 할 값: 채택 설정 `dev_001_k10`의 target_recall 0.905, 이 대조군의 0.896. 이웃으로만 들어온 정답 조문은 4문항(qa_202_2hop_350, qa_102_3hop_175, qa_493_3hop_773, qa_67_2hop_261_rand), 잡음 0.93.
- Config kept: 그래프 카드의 대조군이므로 `configs/004-neighbors.yaml`을 남긴다(카드 002와 같은 이유).
- If `main` moved while this branch was open: 해당 없음.
