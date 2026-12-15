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

# 006: 질문 분해 (그래프의 비교 대상)

Status: decided
Date: 2026-12-15
Branch: `MumuKim0212/006-decompose` · Config: `configs/006-decompose.yaml`

## 1. Hypothesis

- Change (one variable): 답변 단계에 넘기는 10개 청크 중 검색 8~10위 3개를, 질문을 나눈 하위 질문(최대 3개)의 검색 결과로 바꾼다(시스템 `decompose`, `k_per_query` 7, `max_units` 10). 카드 004(이웃), 005(그래프)와 같은 7 + 3이고 3개를 고르는 방법만 다르다. 질문마다 모델 호출이 하나 늘어난다.
- Failure it targets: `report/PROCESS.md` §5의 검색 누락 중, 정답 조문이 다른 법령에 있는 복합 질문 4문항(qa_244_2hop_400, qa_653_2hop_987, qa_550_3hop_837, qa_608_3hop_919). 넓게 보면 정답 조문이 컨텍스트에 빠진 검색 누락 14문항(16문항에서 조문은 있고 청크만 빠진 qa_14, qa_215 제외)이 상한이다.
- Expected effect: 하위 질문이 각 법령의 조문을 직접 찾으면 art2와 art3의 target_recall이 오른다. 8~10위를 버리므로 카드 004와 005에서 잃은 문항(qa_104_3hop_182, qa_215_2hop_820_rand, qa_242_3hop_399, qa_450_2hop_717)을 잃을 수 있다. 질문당 비용은 호출이 하나 늘어 상한(2배) 근처로 예상한다.
- 목적: H6의 비교 대상. 그래프(카드 005)가 게이트에서 멈췄으므로 "그래프의 이득이 질문 분해보다 나은가"는 이미 답할 수 없고, 이 카드는 그래프가 못 찾은 조문을 비그래프 방법이 같은 자리 수로 찾는지를 본다.
- 추가한 단계의 출력을 읽는 곳: 하위 질문은 검색에만 쓰고 답변 단계에는 넘기지 않는다. 답변 단계는 원래 질문과 청크 10개만 본다.

## 2. Measurement

- Compared against (reused, not rerun): `dev_001_k10`(같은 10개 청크). 같은 모양의 `dev_004_neighbors_retrieval`, `dev_005_graph_rules_retrieval`과는 target_recall로 비교한다.
- Proxy metric (step 4): `target_recall`. 검색 중에 모델을 부르므로 LLM-free가 아니고, 답변 실행의 컨텍스트에서 함께 계산한다(검색만 따로 실행하면 같은 호출을 두 번 사게 된다).
- 귀속(7단계): 원래 질문의 상위 7개(`first_*`)와 최종 10개의 차이, 하위 질문으로만 들어온 정답 조문과 그것을 찾은 하위 질문, 분해가 실패해 원래 질문만 쓴 문항 수
- Split: dev
- Noise (step 3): (a) 7 of 119, (b) 3 of 119

## 3. Go/no-go criteria (written before results)

- LLM-free gate: n/a: 검색 중에 모델을 부르는 7단계 비교 카드이며 항상 답변을 실행한다(`report/PLAN.md` §3.2, §3.3; 소유자가 2026-12-15에 비용이 상한을 넘더라도 실행하기로 함, `report/PROCESS.md` §0)
- Headroom gate: n/a: 같은 이유. 답변 실행 뒤 같은 방식으로 계산해 §5에 적는다
- Cost cap: 질문당 답변 USD ≤ 0.001252 (`dev_000_baseline`의 2배), p90 지연 ≤ 4.04초
- Adopt if (answer run): 쌍체 순증 ≥ 8, 95% CI가 0을 포함하지 않음, 비용 상한 충족, 답변 불가 21문항 중 거절 ≥ 19. 점수 기준만 충족하고 비용 상한을 넘으면 채택하지 않고 비교 결과로 기록한 뒤 소유자에게 묻는다.

## 4. LLM budget

- Planned calls: 분해 119 + answers 119 + judge 119, 질의 임베딩 약 480(질문마다 최대 4), smoke 1. 약 $0.30
- Calls so far in the project: 28,180 (see the ledger in report/PROCESS.md §10)

## 5. LLM-free results

검색 중에 모델을 부르므로 LLM-free가 아니다. 아래는 답변 실행 `dev_006_decompose`(2026-12-15)의 컨텍스트로 계산했다. 답할 수 있는 98문항. 원래 질문의 상위 7개는 119문항 모두 `dev_001_k10`과 같으므로, 차이는 더한 3개에서만 나온다.

| Config (모두 청크 최대 10개) | target_recall | Net vs `dev_001_k10` (+/−) | all_targets_hit | art1 (40) / art2 (42) / art3 (16) |
|---|---|---|---|---|
| `dev_001_k10` (검색 10) | 0.905 | – | 80.6% | 0.975 / 0.881 / 0.792 |
| `dev_004_neighbors_retrieval` (7 + 이웃 3) | 0.896 | +2 / −4 | 78.6% | 0.975 / 0.869 / 0.771 |
| `dev_005_graph_rules_retrieval` (7 + 그래프 3) | 0.896 | +3 / −5 | 79.6% | 0.975 / 0.869 / 0.771 |
| 006 (7 + 하위 질문 3) | 0.934 | +9 / −2 (차이 +0.029, 95% CI [0.003, 0.056]) | 85.7% | 0.975 / 0.917 / 0.875 |

- 그래프 005와 비교: +8 / −0, 차이 +0.037, 95% CI [0.014, 0.065], 노이즈 7보다 큼. 이웃 004와 비교: +9 / −0, 차이 +0.037, 95% CI [0.015, 0.063], 노이즈 7보다 큼.
- `dev_001_k10`보다 오른 문항 9: qa_102_3hop_175, qa_125_2hop_226, qa_202_2hop_350, qa_209_3hop_360, qa_244_2hop_400, qa_421_2hop_650, qa_493_3hop_773, qa_550_3hop_837, qa_608_3hop_919. 내린 문항 2: qa_104_3hop_182, qa_450_2hop_717.
- 귀속: 하위 질문으로만 들어온 정답 조문이 12문항에 있다. 조문을 찾은 하위 질문에서 그 조문의 가장 높은 순위는 1위 7문항, 2위 2문항, 3위 이하 3문항이다. 하위 질문 수는 1개 17, 2개 90, 3개 12문항이고 분해 실패는 0이다. 더한 청크 281개 중 정답 조문이 아닌 비율 0.925.
- Headroom(참고): upside 8, already correct among improved 1, risk 1 (qa_450_2hop_717). upside − risk = 7로, 게이트가 있었다면(≥ 8) 하나 차이로 미통과다.
- Gates passed? n/a (검색 중 모델을 부르는 7단계 비교 카드, §3)

## 6. Answer run (only if the gates passed)

- Experiment name: `dev_006_decompose` (dev 119)
- Paired vs `dev_001_k10`: 006 better 10 / `dev_001_k10` better 8 / same 101, 0.811 → 0.824 (차이 +0.013, 95% CI [−0.038, 0.063]). 순증 2 < 노이즈 7
- 세트별 점수: art1 0.887 → 0.875 (+2/−3), art2 0.798 → 0.821 (+6/−4), art3 0.406 → 0.469 (+2/−1), 답변 불가 21/21 거절 유지
- Tokens / latency vs `dev_001_k10`: 질문당 $0.000937 → $0.00108 (`dev_000_baseline`의 1.73배, 상한 안), 토큰 2,409 → 2,616, p50 1.48 → 3.85초, p90 1.96 → 4.68초 (상한 4.04초 초과)
- LLM calls used: 분해 120 + answers 120 (smoke 1 포함) + judge 119, 질의 임베딩 355, $0.267

## 7. Decision and notes

- Decision: below criteria, reject (채택 설정은 `dev_001_k10` 그대로) · Approved by: §3의 기준에 따른 판정(순증 2 < 8, CI가 0을 포함, p90 초과). 소유자(henry)가 이 카드를 비교용으로 실행하는 데 2026-12-15에 동의했다(`report/PROCESS.md` §0). 미채택에는 2026-12-15에 동의했다.
- H6: 같은 자리 수에서 질문 분해가 규칙 기반 그래프보다 정답 조문을 더 많이 찾는다(+8/−0). 그래프가 찾은 정답 조문 중 분해가 놓친 것은 없다. 이 코퍼스와 질문에서는 빠진 조문을 찾는 데 명시적 참조보다 질문을 나누는 것이 낫다. LLM 추출 그래프(H3, H4)와는 비교하지 않았다.
- 검색은 나아졌는데 점수가 오르지 않은 이유, with question IDs: 정답 조문이 더 들어온 9문항 중 점수가 오른 것은 3문항(qa_125_2hop_226, qa_421_2hop_650, qa_493_3hop_773)이다. 1문항(qa_202_2hop_350)은 이미 만점이었고, 4문항은 여전히 거절이거나 새로 거절했다(qa_102_3hop_175와 qa_209_3hop_360은 정답 조문이 모두 있는데 거절, qa_244_2hop_400과 qa_550_3hop_837은 일부만 있음). qa_608_3hop_919는 평균임금의 정의를 조문 번호로만 답해 1점 그대로다.
- 점수가 바뀐 18문항 중 13문항은 들어온 정답 조문 수가 그대로다(좋아짐 7, 나빠짐 6). 더한 청크 3개가 달라지거나 답변이 흔들려 생긴 변화로 보이며(추정), 검색에서 얻은 차이를 가린다.
- 남은 실패 27문항 중 16문항은 정답 조문 페이지가 모두 컨텍스트에 있다(`dev_001_k10`은 28문항 중 13). 그중 6문항이 거절이다. 검색을 더 고쳐도 답변 단계가 그대로면 점수에 다 나타나지 않는다.
- What the criteria missed, if anything: 지연 상한. 검색을 차례로 하므로 하위 질문마다 임베딩 약 0.6초가 더해진다. 하위 질문 검색을 동시에 하면 줄겠지만 시험하지 않았고, 줄어도 순증 2로는 채택 기준에 못 미친다.
- 시험하지 않은 것: 분해와 완화 답변 프롬프트(`prompts/answer_v2.md`, 카드 003)의 결합. 003은 qa_102_3hop_175와 qa_550_3hop_837에서 1점, qa_608_3hop_919에서 2점을 받았다.
- Config: 비교 대상이므로 `configs/006-decompose.yaml`을 남긴다.
- If `main` moved while this branch was open: 해당 없음.
