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

# 007: 규칙 기반 그래프의 답변 비교 (보고용)

Status: decided
Date: 2026-12-16
Branch: `MumuKim0212/007-graph-rules-answer` · Config: `configs/007-graph-rules-answer.yaml`

## 1. Hypothesis

- Change (one variable): 카드 005와 같은 설정이다. 답변 단계에 넘기는 10개 청크 중 검색 8~10위 3개를, 검색된 조문과 명시적 참조로 이어진 조문의 청크 3개로 바꾼다. 답변 모델, 프롬프트, 청크 수는 k 10과 같다.
- 온톨로지와 구축: `ontology/v1.yaml`, `builder: rules`(모델 호출 없음). 인덱스는 카드 005가 만든 `157140d574`를 그대로 쓴다. 엔티티 정규화 none.
- 목적: 채택이 아니라 보고다. 프로젝트의 질문 "그래프가 답변에 도움이 되는가"에 test의 답변 점수로 답한다. 카드 005는 dev 게이트에서 멈춰 검색 결과만 있다.
- 예외: 이 설정은 카드 005의 게이트를 통과하지 못했다(순증 −2, headroom −1). 소유자(henry)가 2026-12-16에 이 카드에 한해 답변 실행을 승인했다(`report/PROCESS.md` §0, `docs/WORKFLOW.md` Project deviations).
- Failure it targets: 카드 005와 같다(`report/PROCESS.md` §5 "Link not followed").
- Expected effect: 차이를 확인하지 못할 가능성이 높다. dev에서 target_recall이 k 10보다 높지 않았고(0.896 대 0.905), 링크 하나로 닿는 문항이 98개 중 7개였다(H2의 예측과 같은 방향).
- 이미 본 것: dev의 모든 결과. test의 수치는 어떤 것도 계산하거나 보지 않았다.

## 2. Measurement

- **주 비교: test 115문항에서 규칙 기반 그래프(`test_007_graph_rules_answer`) 대 k 10(`test_001_k10`)의 답변 점수.** judge 점수 0~2를 2로 나눈 값의 문항별 차이를 쌍으로 비교한다(`labkit compare test_001_k10 test_007_graph_rules_answer --noise 7 --final`).
- 함께 보고할 것(주 비교의 판정을 바꾸지 않음): 아래 1~5. 여러 비교를 하므로 여기서 나온 차이는 탐색적 결과로만 쓴다.
- 보조 1, 검색이 필요한 문항: `test_002_closed_book`이 완전히 맞힌(2점) 문항을 유형과 상관없이 뺀 나머지에서 같은 비교(`eval_by_type --without-correct test_002_closed_book`). 빼는 문항은 closed-book 실행 한 번으로 정해지고 모든 시스템에 같다. closed-book 자신과의 비교에는 쓰지 않는다(그 문항을 골라낸 기준이 자기 점수라 항상 나빠 보인다).
- 보조 2, 유형별(art1, art2, art3, unanswerable): H5.
- 보조 3, 그래프 대 질문 분해(`test_006_decompose`), 질문 분해 대 k 10: H6. 그래프가 k 10보다 나아도 질문 분해가 같거나 더 나으면 그래프 덕분이라고 말하지 않는다.
- 보조 4, k 10 대 베이스라인(조정의 효과), k 10 대 closed-book(검색의 효과).
- 보조 5, 시스템별 target_recall, all_targets_hit, 인용, 답변 불가 문항의 거절, 질문당 USD, p90 지연, 그래프 구축 비용.
- Proxy metric (step 4): `target_recall`
- Split: test, 한 번. dev에서는 smoke 1문항만 실행한다(카드 005 뒤에 코퍼스 밖 조문 노드를 확장에서 빼도록 코드가 바뀌었으므로 동작을 확인한다).
- Noise (step 3): 7문항. dev 119문항에서 잰 값을 test 115문항에 그대로 쓴다.

## 3. Go/no-go criteria (written before results)

- LLM-free gate: n/a: 카드 005에서 이미 쟀고 미통과였다. 소유자가 승인한 예외로 답변을 실행한다
- Headroom gate: n/a: 같은 이유
- 주 비교의 판정: 문항 수의 순증 = 그래프가 나은 문항 − k 10이 나은 문항
- "그래프가 답변 점수를 올린다": 순증 ≥ 8이고 평균 차이의 95% CI 하한 > 0
- "그래프가 답변 점수를 낮춘다": 순증 ≤ −8이고 95% CI 상한 < 0
- "차이를 확인하지 못했다": 그 밖의 모든 경우. "효과가 없다"고 쓰지 않고, 구간을 함께 적어 어느 정도의 차이까지 배제할 수 있는지 밝힌다
- 주 비교와 보조 1의 방향이 다르면 둘 다 적되, 결론은 주 비교로 낸다
- Cost cap: 해당 없음(채택하지 않음). 비용과 지연은 보고한다
- Adopt if (answer run): 채택하지 않는다. 최종 시스템은 test 결과와 상관없이 `configs/001-k10.yaml`이다

## 4. LLM budget

- 이 카드: test 답변 115 + judge 115, 질의 임베딩, dev smoke 1. 약 $0.25
- test 전체(시스템 5개: 베이스라인, k 10, 그래프, 질문 분해, closed-book): dev의 실제 비용으로 약 $1.15
- 인덱스 구축: 0(카드 005의 인덱스 재사용)
- Calls so far in the project: 29,498, $2.98 (see the ledger in report/PROCESS.md §10)

## 5. LLM-free results

dev의 검색 결과는 카드 005 §5에 있다(target_recall 0.896 대 k 10의 0.905, +3 / −5). 다시 실행하지 않는다.

- dev smoke 1문항(qa_0_2hop_1_rand, 2026-12-16): 검색 7 + 그래프 3 = 청크 10개로 정상 동작. 인덱스를 다시 만들지 않았다.
- Gates passed? n/a: 소유자가 승인한 보고용 예외(§1). 같은 설정은 카드 005의 게이트를 통과하지 못했다

## 6. Answer run (only if the gates passed)

test 115문항, 2026-12-16, 한 번(`test_007_graph_rules_answer` 대 `test_001_k10`). 오류 0, 모두 채점.

| | k 10 | 그래프 | 차이 | 95% CI | 나아짐 / 나빠짐 |
|---|---|---|---|---|---|
| **주 비교: 답변 점수** | 0.800 | 0.743 | −0.057 | [−0.109, −0.004] | 6 / 16 (순증 −10) |
| 보조 1: closed-book이 맞힌 41문항 제외 (74) | 0.838 | 0.757 | −0.081 | [−0.149, −0.014] | 3 / 12 |
| target_recall (96) | 0.915 | 0.872 | −0.043 | [−0.076, −0.017] | 0 / 9 |
| all_targets_hit (96) | 0.833 | 0.771 | −0.062 | [−0.115, −0.021] | 0 / 6 |

- 보조 2, 유형별: art1 −0.064 (0 / 4), art2 −0.036 (6 / 8), art3 −0.133 (0 / 3), 답변 불가 −0.026 (0 / 1).
- 보조 3: 질문 분해가 그래프보다 +0.087 [+0.030, +0.143], 19 / 5. 질문 분해 대 k 10은 +0.030 [−0.022, +0.083], 12 / 6으로 노이즈 안이다.
- 보조 4: k 10 대 베이스라인 +0.117 [+0.061, +0.178], k 10 대 closed-book +0.287 [+0.174, +0.396].
- 보조 5: 질문당 $0.00093(k 10의 0.96배), p90 1.84초. 상태 일치 84.3%(k 10 90.4%), 답할 수 있는 문항의 거절 17(k 10 10). 그래프 인덱스는 LLM 호출 0, 임베딩 $0.47.

## 7. Decision and notes

- Decision: 채택하지 않음(§3에서 미리 정함). 주 비교의 판정은 순증 −10 ≤ −8이고 CI 상한 −0.004 < 0이므로 **"그래프가 답변 점수를 낮춘다"**. 보조 1도 같은 방향이다.
- 예상과 달랐다: §1에서는 "차이를 확인하지 못할 가능성이 높다"고 적었다.
- 판정은 경계선이다. 두 시스템이 글자까지 같은 답을 낸 U032에 judge가 2점과 1점을 줬다. 같게 놓아도 순증 −9, −0.052 [−0.104, −0.004](재표집 100,000회)로 판정은 같다(결과를 본 뒤의 민감도 분석). 앞서 상한을 0.000으로 적고 판정이 바뀐다고 쓴 것은 재표집 5,000회의 흔들림이었다(2026-12-17 고침). 경계선인 까닭은 상한이 0에 가깝고 차이의 대부분이 아래 6문항에서 나왔기 때문이다.
- Why, with question IDs: 나빠진 16문항 중 6문항(qa_105_1hop_183, qa_209_2hop_798_rand, qa_423_2hop_656, qa_460_3hop_730, qa_148_3hop_273, qa_608_2hop_918)은 k 10이 인용한 8~10위 청크를 그래프 청크가 밀어낸 것이다. 이 문항을 빼면 −0.014 [−0.050, +0.028]이다. 그래프가 정답 조문을 더 찾은 문항은 0개, 그래프만 가져온 청크를 인용한 답도 0개다. 나머지 원인은 `report/EVALUATION.md` §4.1.
- H5: 지지되지 않음(이득이 보인 유형이 없음). H6: 질문 분해가 더 나으므로 그래프에 돌릴 이득이 없다.
- What the criteria missed, if anything: 판정 규칙이 judge의 흔들림과 재표집 횟수를 정하지 않았다. 답이 같은 문항은 동점으로 세고 재표집을 충분히 늘리도록 미리 정했어야 한다.
- If `main` moved while this branch was open: 해당 없음.
