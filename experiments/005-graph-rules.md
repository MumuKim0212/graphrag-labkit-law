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

# 005: 규칙 기반 참조 그래프 확장

Status: decided
Date: 2026-12-15
Branch: `MumuKim0212/005-graph-rules` · Config: `configs/005-graph-rules.yaml`

## 1. Hypothesis

- Change (one variable): 답변 단계에 넘기는 10개 청크 중 검색 8~10위 3개를, 검색된 조문과 명시적 참조로 이어진 조문의 청크 3개로 바꾼다(`retrieval.k` 7 + `expansion.max_units` 3, 시스템 `graph`). 카드 004와 같은 모양의 변경이고, 더하는 청크를 고르는 방법만 다르다.
- 온톨로지와 구축: `ontology/v1.yaml`(v1), `builder: rules`. 추출 모델과 프롬프트 none, 엔티티 정규화 none(본문이 정의한 약칭 "법", "영"만 원래 이름으로 바꿈).
- 확장 한도: 상위 검색 청크의 조문부터 조문마다 링크 하나(`fan_out` 1, `hops` 1), 양방향, 관계 순서는 에도 불구하고 → 준용 → 참조, 이어진 조문마다 첫 청크 하나, 최대 3개. 시드 조문의 나머지 청크는 더하지 않는다(`seed_rest: false`, 이유는 `report/PROCESS.md` §6.0). 컨텍스트는 10개 청크가 상한이다.
- Failure it targets: `report/PROCESS.md` §5의 "Link not followed" 4문항: qa_26_2hop_104_rand, qa_102_3hop_175, qa_352_3hop_554(역방향 참조), qa_608_3hop_919(다른 법령으로 가는 참조).
- Expected effect: 겨냥하는 문항이 4개로 노이즈 7보다 작아 게이트를 통과하지 못할 가능성이 높다(H2의 예측과 같은 방향). 8~10위를 버리므로 카드 004에서 잃은 4문항(qa_104_3hop_182, qa_215_2hop_820_rand, qa_242_3hop_399, qa_450_2hop_717)을 여기서도 잃을 수 있다.
- 설계 때 이미 본 것: 카드 004의 결과와 5단계 triage. 확장 방식별 target_recall은 계산해 보지 않았다.

## 2. Measurement

- Compared against (reused, not rerun): `dev_001_k10`(같은 10개 청크). 비그래프 대조군은 `dev_004_neighbors_retrieval`(같은 7 + 3)이며, 그래프의 효과라고 말하려면 이 대조군보다도 나아야 한다.
- Proxy metric (step 4): `target_recall` (점수와의 상관 0.707, 카드 001에서 반대 방향 0)
- 함께 기록: `targets_via_expansion`, `expansion_noise`, 링크를 하나도 못 따라간 문항 수, 컨텍스트 글자 수, 세트별 값
- 참고 실행(판정에 쓰지 않음): `configs/005-graph-rules-ppr.yaml`. 같은 그래프에서 BFS 대신 PPR로 청크 3개를 고른다(HippoRAG 2의 기본값, 조정 안 함). BFS는 링크가 여럿일 때 조문 이름 순서로 고르므로, 결과가 고르는 방식 때문인지 보려는 것이다. 이쪽이 더 좋아도 채택하려면 새 카드가 필요하다.
- Split: dev
- Noise (step 3): (a) 7 of 119, (b) 3 of 119. 규칙 기반 구축은 같은 입력에 같은 그래프가 나오므로 구축 노이즈는 없다. 청크를 다시 임베딩하므로 상위 7개가 `dev_001_k10`의 상위 7개와 같은지 확인해 §5에 적는다.

## 3. Go/no-go criteria (written before results)

- LLM-free gate: target_recall이 오른 문항 − 내린 문항 ≥ 8 (노이즈 7보다 큼)
- Headroom gate: upside − risk ≥ 8 questions (`python -m labkit.eval.headroom`, `--noise 7`)
- Cost cap: 질문당 답변 USD ≤ 0.001252 (`dev_000_baseline`의 2배), p90 지연 ≤ 4.04초
- Adopt if (answer run): 쌍체 순증 ≥ 8, 95% CI가 0을 포함하지 않음, 비용 상한 충족, 답변 불가 21문항 중 거절 ≥ 19
- 게이트에서 멈추면 답변은 실행하지 않고 그 결과를 H2의 결과로 기록한다. 설정과 그래프는 질문 분해(7단계)의 비교 대상으로 남긴다.

## 4. LLM budget

- 인덱스 구축: LLM 호출 0, 청크 12,954개 임베딩 약 $0.47 (그래프 설정은 인덱스 키가 다르다)
- Planned calls if the gates pass: answers 119 + judge 119, 질의 임베딩 360, smoke 1. 약 $0.26. 게이트에서 멈추면 smoke와 질의 임베딩만 약 $0.005
- Calls so far in the project: 14,986 (see the ledger in report/PROCESS.md §10)

## 5. LLM-free results

인덱스 `157140d574` (2026-12-15): 조 8,250개, 조 사이 링크 11,272개(참조 10,534, 준용 671, 에도 불구하고 67), 스키마 오류 0. 임베딩 $0.4706. 다시 임베딩했지만 119문항 모두 상위 7개가 `dev_001_k10`의 상위 7개와 같으므로, 아래 차이는 더한 3개에서만 나온다.

답할 수 있는 98문항:

| Config | target_recall (dev) | Net vs `dev_001_k10` (+/−) | all_targets_hit | Context chars |
|---|---|---|---|---|
| `dev_001_k10` (검색 10) | 0.905 | – | 80.6% | 2,491 |
| `dev_004_neighbors_retrieval` (검색 7 + 이웃 3) | 0.896 | +2 / −4 | 78.6% | 2,320 |
| 005 `dev_005_graph_rules_retrieval` (검색 7 + 그래프 3) | 0.896 | +3 / −5 (차이 −0.009, 95% CI [−0.032, 0.014]) | 79.6% | 2,438 |
| 참고: `dev_005_graph_rules_ppr_retrieval` (PPR) | 0.898 | +3 / −5 (차이 −0.007, 95% CI [−0.032, 0.017]) | 79.6% | 2,375 |

글자 수는 답변 불가 문항을 포함한 119문항 평균이다(카드 004의 2,480과 2,306은 98문항 평균).

| 세트 (target_recall) | `dev_001_k10` | 이웃 004 | 그래프 005 | PPR 참고 |
|---|---|---|---|---|
| art1 (40) | 0.975 | 0.975 | 0.975 | 0.975 |
| art2 (42) | 0.881 | 0.869 | 0.869 | 0.881 |
| art3 (16) | 0.792 | 0.771 | 0.771 | 0.750 |

- 오른 문항 3: qa_102_3hop_175, qa_202_2hop_350, qa_608_3hop_919. 내린 문항 5: qa_104_3hop_182, qa_215_2hop_820_rand, qa_242_3hop_399, qa_450_2hop_717, qa_493_3hop_773(정답 조문이 검색 8~10위에 있어 빠짐).
- 이웃 대조군 004와 비교: +1(qa_608_3hop_919) / −1(qa_493_3hop_773), 차이 0.000, 95% CI [−0.010, 0.010]. PPR과 비교하면 qa_608_3hop_919를 잃고 qa_26_2hop_104_rand를 얻는다.
- 확장으로만 들어온 정답 조문: 4문항(qa_102_3hop_175, qa_202_2hop_350, qa_608_3hop_919, qa_67_2hop_261_rand). 더한 청크 266개 중 정답 조문이 아닌 비율 0.985(이웃 0.929, PPR 0.982). 링크를 하나도 못 따라간 문항 2(119 중), 3개를 다 채운 문항 98.
- Headroom: upside 2 (qa_102_3hop_175, qa_608_3hop_919), already correct among improved 1 (qa_202_2hop_350), risk 3 (qa_215_2hop_820_rand, qa_242_3hop_399, qa_450_2hop_717). upside − risk = −1. PPR도 −1.
- Gates passed? no (순증 −2 < 8, headroom −1 < 8)

## 6. Answer run (only if the gates passed)

게이트에서 멈춰 답변을 실행하지 않았다(smoke 1문항 제외).

- LLM calls used: answers 1 (smoke) + judge 0, 질의 임베딩 239, 인덱스 임베딩 12,954, 약 $0.479

## 7. Decision and notes

- Decision: reject (게이트 미통과) · Approved by: §3의 게이트 규칙에 따른 중단. 소유자(henry)가 2026-12-15에 미채택에 동의했다(`report/PROCESS.md` §0).
- Why, with question IDs: 겨냥한 4문항 중 2문항에서 빠진 조문을 찾았다(qa_102_3hop_175의 형법 229조, qa_608_3hop_919의 근로기준법 2조). 나머지 2문항은 그래프에 맞는 링크가 있지만 다른 링크가 먼저 뽑혔다. qa_26_2hop_104_rand는 177조를 가리키는 조문이 135조와 185조 둘인데 이름 순서로 135조가 뽑혔고(PPR은 185조를 찾음), qa_352_3hop_554는 26조에 이어진 링크 5개 중 45조의2가 뽑혔다(PPR도 47조를 못 찾음).
- 고르는 방식이 완벽해도 게이트를 통과할 수 없다(결과를 본 뒤의 분석). 상위 7개에서 정답 조문이 빠진 24문항 중, 빠진 조문이 상위 7개 조문과 링크 하나로 이어진 문항은 7개다(qa_202_2hop_350, qa_26_2hop_104_rand, qa_102_3hop_175, qa_352_3hop_554, qa_608_3hop_919, qa_67_2hop_261_rand, qa_74_3hop_116). 7은 게이트 8보다 작고, 8~10위를 버려서 잃는 문항도 있다.
- 한계(소유자 지적, 2026-12-15): **"링크 하나로 닿는 문항 7개"는 온톨로지 v1 그래프에서의 상한이다.** v1은 범위 인용의 중간 조문("제225조 내지 제228조"의 226조, 227조)과 "같은 법 제N조"를 연결하지 않는다. 대기환경보전법 시행령이 모법을 "법 제N조"로 인용한 것도 연결하지 않는다(약칭 정의가 없음). 링크가 더 많은 그래프의 상한은 다를 수 있다.
- 이 세 가지를 정규식으로 어림해 더해 보면(범위 중간 1,142개, "같은 법" 18개, 시행령의 모법 169개, 모두 중복 제외) dev에서 링크 하나로 닿는 문항은 그대로 7개다. "같은 법"은 바로 앞에 나온 법령 이름으로 어림했으므로 모든 인용을 잡은 것은 아니다.
- H2: "이득은 정답 조문끼리 명시적으로 인용하는 질문에 한정되고 dev에서는 노이즈에 묻힌다"는 예측과 맞는다. 검색 단계의 결과이며 답변 점수는 재지 않았다.
- 그래프와 이웃의 차이: 같은 자리 수에서 포함률이 같다(0.896). 이 조건에서 참조 그래프가 앞뒤 청크보다 낫다는 증거는 없다. 다만 qa_608_3hop_919처럼 다른 법령으로 가는 링크는 이웃 확장으로는 닿을 수 없다.
- 구현에서 본 한계: 더한 청크 325개(119문항) 중 53개는 코퍼스에 없는 조문을 거쳐 왔다. 예를 들어 qa_352_3hop_554에서는 같은 외부 법령을 인용한다는 이유로 공직선거법 82조의4가 자리를 차지했다. 이후 템플릿에서 이런 노드를 확장에서 뺐다(시드로도, 닿는 노드로도, PPR에서도). 기록된 상위 7개로 확장을 다시 계산하면(API 호출 없음) BFS 46문항, PPR 38문항의 더한 청크가 바뀌지만, target_recall이 바뀐 문항은 없다(0.896, 0.898). 위 결과는 고치기 전 코드로 얻은 것이다.
- 시험하지 않은 것: 컨텍스트를 10개보다 늘리는 경우, 2홉, 질문 내용으로 링크를 고르는 방식, LLM이 추출한 관계(H3, H4).
- Config: 그래프 쪽 비교 대상으로 `configs/005-graph-rules.yaml`과 참고 설정 `configs/005-graph-rules-ppr.yaml`을 남긴다(카드 §3).
- If `main` moved while this branch was open: 해당 없음.
