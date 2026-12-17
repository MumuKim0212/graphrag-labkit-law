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

# 008: 조문을 이어야 하는 질문에서 그래프와 기본 RAG 비교 (보고용)

Status: decided
Date: 2026-12-17
Branch: `main`(소유자 결정, 2026-12-17) · Config: `configs/008-k13.yaml`, `configs/008-graph-10-3.yaml`, `configs/008-k10.yaml`, `configs/008-graph-7-3.yaml`, `configs/008-decompose.yaml`

## 1. Hypothesis

- 질문: 어떤 질문에 어떤 RAG 구성이 맞는가. 첫 test(카드 007)는 필요한 단서가 질문에 들어 있는 질문이 대부분이었다(조문이 둘 이상 필요한 57문항 중 정답 조문끼리 링크로 이어진 문항이 10개). 이 카드는 조문 사이의 참조를 따라가야 답이 완성되는 질문에서 같은 비교를 한다.
- 가설 H7: 참조를 따라가야 근거에 닿는 질문에서는, 청크 수가 같을 때 규칙 기반 그래프가 기본 RAG보다 답변 점수가 높다. 단서가 질문에 다 있는 질문(dev)에서는 그 이점이 없다.
- Change (one variable): 답변 단계에 넘기는 13개 청크 중 검색 11~13위 3개를, 검색된 조문과 명시적 참조로 이어진 조문의 청크 3개로 바꾼다. 답변 모델, 프롬프트, 청크 수, 조문 번호 표시는 두 시스템이 같다.
- 첫 test와 달라진 것: 온톨로지 v4(다른 법의 조문 나열, 범위, 대기환경보전법 시행령의 "법 제N조"를 연결한다. 다른 법으로 가는 링크 416 → 919, `ontology/CHANGELOG.md`)와 `answer.source_labels`(답변이 조문의 순번 대신 실제 조문 번호를 본다). 조문 번호 표시는 closed-book을 뺀 모든 시스템에 똑같이 켠다.
- Failure it targets: 검색된 조문이 다른 조문을 가리키기만 하고 답의 내용은 그 조문에 있는데, 질문의 말로는 그 조문이 검색되지 않는 경우(`report/PROCESS.md` §5 "Link not followed")
- Expected effect: 준용과 벌칙 유형에서 그래프가 낫다. 역방향 유형은 조문 번호가 질문에 있어 키워드 검색으로도 찾을 수 있으므로 차이가 작다.
- 목적은 채택이 아니라 보고다. 최종 시스템과 첫 test의 결론은 이 카드의 결과로 바꾸지 않는다.

## 2. Measurement

- 질문: `golden/linked.jsonl` 50문항(`scripts/make_linked.py`), 모두 `split: test`. `linked_apply`(준용) 25, `linked_penalty`(의무와 벌칙) 10, `linked_reverse`(어떤 조문을 준용하거나 배제하는 조문 모두 찾기) 10, `linked_exception`(에도 불구하고) 5. 모두 답할 수 있는 질문이다.
- **주 비교: 50문항 전체에서 `test_008_graph_10_3` 대 `test_008_k13`의 답변 점수.** judge 점수 0~2를 2로 나눈 값의 문항별 차이를 쌍으로 비교한다.
- 실행(50문항, 시스템마다 한 번): `test_008_k13`, `test_008_graph_10_3`, `test_008_k10`, `test_008_graph_7_3`, `test_008_decompose`, `test_008_closed_book`(설정은 `configs/002-closed-book.yaml` 그대로, `--name`으로 이름만 바꾼다)
- 실행(dev 119문항, 일반 질문 쪽의 같은 비교): `dev_008_k13`, `dev_008_graph_10_3`
- 보조 1, 일반 질문: dev에서 같은 두 설정의 비교. dev는 설정을 고르는 데 쓴 질문이라 방향을 보는 용도로만 쓴다.
- 보조 2, 청크 10개: `test_008_graph_7_3` 대 `test_008_k10`. 첫 test의 주 비교와 같은 모양이다.
- 보조 3, 그래프 대 질문 분해(둘 다 청크 13개): `test_008_graph_10_3` 대 `test_008_decompose`(H6)
- 보조 4, 검색이 필요한 문항: `test_008_closed_book`이 완전히 맞힌 문항을 뺀 주 비교(`eval_by_type --without-correct`)
- 보조 5, 유형별 점수와 시스템별 target_recall, all_targets_hit, 거절 수, 질문당 USD, p90 지연. 유형별 문항은 5~25개라 경향으로만 적는다.
- 보조 비교는 여러 개이므로 거기서 나온 차이는 탐색적 결과로만 쓰고, 주 비교의 판정을 바꾸지 않는다.
- Compared against (reused, not rerun): 없음. 조문 번호 표시가 바뀌어 첫 test의 결과와 점수를 직접 빼지 않는다. 두 질문 묶음은 각자의 쌍 비교 결과로만 나란히 놓는다.
- Proxy metric (step 4): `target_recall`, 함께 `all_targets_hit`
- Split: test의 `linked_*` 네 묶음만(`--sets linked_apply,linked_penalty,linked_reverse,linked_exception`)과 dev. 첫 test의 115문항은 다시 실행하지 않는다.
- Noise (step 3): dev 119문항에서 7문항. 50문항으로 환산하면 3문항(7 / 119 × 50 = 2.9)

## 3. Go/no-go criteria (written before results)

- LLM-free gate: n/a: 채택하지 않는 보고용 비교다. 답변 실행은 소유자의 승인으로 시작한다(카드 007과 같은 예외)
- Headroom gate: n/a: 같은 이유
- 주 비교의 순증 = 그래프가 나은 문항 − k 13이 나은 문항. 두 시스템의 답이 글자까지 같은데 점수만 다른 문항은 동점으로 센다(`python -m graphrag_ko.pairs`의 answer-changed net)
- 주 비교의 구간 = 평균 차이의 95% CI, `python -m labkit.eval.paired --max-score 2 --n-boot 100000`
- "이 유형의 질문에서는 그래프가 답변 점수를 올린다": 순증 ≥ 4이고 CI 하한 > 0
- "이 유형의 질문에서도 그래프가 답변 점수를 낮춘다": 순증 ≤ −4이고 CI 상한 < 0
- "차이를 확인하지 못했다": 그 밖의 모든 경우. 구간을 함께 적고 "효과가 없다"고 쓰지 않는다
- 그래프 덕분이라고 말하려면 보조 3에서 그래프의 평균 점수가 질문 분해보다 높아야 한다. 같거나 낮으면 "조문을 더 찾아오면 좋아지지만 그래프가 아니어도 된다"고 쓴다
- "질문의 종류에 따라 맞는 구성이 다르다"고 쓰려면 주 비교가 "올린다"이고, 보조 1(dev)의 순증이 +7 이하여야 한다. dev에서도 순증이 8 이상이면 "두 종류 모두에서 그래프가 낫다"고 쓴다
- 어느 결과가 나와도 질문, 정답, 설정, 이 기준을 고쳐 다시 실행하지 않는다
- Cost cap: 해당 없음(채택하지 않음). 비용과 지연은 보고한다
- Adopt if (answer run): 채택하지 않는다. 최종 시스템은 `configs/001-k10.yaml` 그대로다

## 4. LLM budget

- 50문항 × 6개 시스템: 답변 300, 질문 분해 50, judge 300. 약 $0.65
- dev 119문항 × 2개 시스템: 답변 238, judge 238. 약 $0.55
- smoke: 설정 5개 × dev 1문항, 답변 5와 질문 분해 1. 질의 임베딩 약 500회
- 합계 약 $1.2. 누적은 약 $5.3으로 멈춤선 $30 안이다
- 그래프 인덱스: v4 인덱스(`9c324ec746`)는 청크와 임베딩 설정이 카드 005의 인덱스(`157140d574`)와 같아 그 벡터를 그대로 썼다. 추가 비용은 0이고, 새로 만들면 $0.47이다. 구축 비용은 $0.47로 보고한다
- Calls so far in the project: 31,454회, $4.11(`report/PROCESS.md` §10).

## 5. LLM-free results

| Config | target_recall (dev 98) | all_targets_hit (dev 98) |
|---|---|---|
| k 10 | 0.905 | 79 |
| 그래프 7 + 3 (v4) | 0.896 | 78 |
| k 13 | 0.937 | 84 |
| 그래프 10 + 3 (v4) | 0.923 | 84 |

2026-12-17에 labkit 밖에서 잰 참고값이다(조문 번호 표시는 검색에 영향을 주지 않는다). 채택 판단에 쓰지 않는다.

- Gates passed? n/a: 소유자가 승인한 보고용 비교 (henry, 2026-12-17, `report/PROCESS.md` §0)

## 6. Answer run (only if the gates passed)

- 실행: 2026-12-17, `main`. 여섯 시스템 각 50문항과 dev 두 설정 각 119문항, 모두 끝났고 오류 0, 전부 채점했다. 첫 test의 115문항은 실행하지 않았다.
- 주 비교: k 13 0.630 → 그래프 10 + 3 0.710. 차이 +0.080, 95% CI [−0.020, +0.180], 나아짐 9 / 나빠짐 2 / 같음 39, 순증 +7(답이 글자까지 같은데 점수만 다른 문항 0개)
- 보조 1(dev 119): 0.815 → 0.811, −0.004 [−0.050, +0.042], 6 / 6, 순증 0
- 보조 2(청크 10개): k 10 0.650 → 그래프 7 + 3 0.660, +0.010 [−0.080, +0.110], 7 / 7
- 보조 3: 질문 분해 0.720 → 그래프 0.710, −0.010 [−0.110, +0.090], 7 / 6. 참고로 k 13 → 질문 분해는 +0.090 [−0.020, +0.200], 8 / 4
- 보조 4(closed-book이 맞힌 15문항을 뺀 35문항): 0.586 → 0.657, +0.071 [−0.057, +0.200], 7 / 2
- 보조 5: 아래 두 표

| 시스템 | 점수 | 완전 정답 | 0점 | 거절 | target_recall | all_targets_hit | USD/질문 | p90 s |
|---|---|---|---|---|---|---|---|---|
| k 13 | 0.630 | 28 | 15 | 11 | 0.872 | 37 | 0.00111 | 1.95 |
| 그래프 10 + 3 | 0.710 | 30 | 9 | 7 | 0.919 | 41 | 0.00111 | 1.91 |
| k 10 | 0.650 | 27 | 12 | 11 | 0.838 | 34 | 0.00093 | 1.94 |
| 그래프 7 + 3 | 0.660 | 28 | 12 | 9 | 0.895 | 40 | 0.00095 | 1.96 |
| 질문 분해 10 + 3 | 0.720 | 30 | 8 | 8 | 0.892 | 39 | 0.00128 | 3.86 |
| closed-book | 0.430 | 15 | 22 | 2 | – | – | 0.00036 | 1.40 |

| 유형별 점수 (문항 수) | k 13 | 그래프 10 + 3 | k 10 | 그래프 7 + 3 | 질문 분해 | closed-book |
|---|---|---|---|---|---|---|
| 준용 (25) | 0.64 | 0.76 | 0.72 | 0.76 | 0.82 | 0.56 |
| 의무와 벌칙 (10) | 0.40 | 0.40 | 0.30 | 0.30 | 0.40 | 0.40 |
| 역방향 (10) | 0.65 | 0.75 | 0.65 | 0.60 | 0.65 | 0.00 |
| 에도 불구하고 (5) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.70 |

- LLM calls used: 1,726회(답변과 분해 594, judge 538, 질의 임베딩 594), $1.19. smoke 5문항 포함

## 7. Decision and notes

- 판정(§3의 규칙): **차이를 확인하지 못했다.** 순증은 +7로 4 이상이지만 CI 하한이 −0.020으로 0보다 크지 않다. H7은 확인되지 않았다. 그래프가 효과가 없다는 뜻은 아니다: 구간은 −0.020부터 +0.180까지다.
- 그래프 덕분이라고 말하지 않는다(보조 3): 그래프의 평균이 질문 분해보다 높지 않다. 주 비교도 확인되지 않았으므로 "조문을 더 찾아오면 좋아진다"도 확인된 것은 아니다.
- "질문의 종류에 따라 맞는 구성이 다르다"고 쓰지 않는다: 주 비교가 "올린다"가 아니다.
- 최종 시스템(`configs/001-k10.yaml`)과 첫 test의 결론은 그대로다.
- Why, with question IDs(결과를 본 뒤의 분석, 판정에 쓰지 않음. `scripts/linked_changes.py`와 바뀐 11문항의 답을 모두 읽음. Claude가 한 번 분류함):
  - 그래프가 가져온 조문 덕분에 오른 문항은 9개 중 **2개**다. linked_F4는 민법 756조를 준용 링크로 찾아 거절이 완전 정답이 됐고, linked_R7은 소송촉진법 31조를 더해 1점이 2점이 됐다.
  - 5개는 컨텍스트에 든 정답 조문이 두 시스템에서 같고 그래프만 가져온 청크를 인용하지도 않았는데 답이 달라졌다: 거절이 답으로 바뀐 linked_F10, linked_F25, linked_P5와 linked_F17, linked_P2.
  - 2개는 두 답의 내용이 사실상 같고 judge의 점수만 다르다: linked_F18, linked_R3.
  - 나빠진 2개(linked_F3, linked_P3)는 모두 k 13이 인용한 검색 11~13위 청크를 그래프가 밀어낸 문항이다. 첫 test에서 본 손해와 같은 종류다.
  - 첫 test와 달리 그래프만 가져온 청크가 답에 인용됐다: 4문항(linked_F2, linked_F4, linked_R6, linked_R7). 첫 test는 0개였다.
  - 의무와 벌칙 유형에서는 그래프가 일을 하지 못했다. 상위 10개에 없는 벌칙 조문이 6문항 모두 링크 하나 거리에 있었지만 하나도 가져오지 못했다(linked_P1, P2, P5, P6, P7, P10). 확장은 조문마다 링크 하나만 따라가고(`fan_out: 1`) 그 하나를 질문이 아니라 관계 종류와 이름 순서로 고른다. 그 조문들에는 코퍼스 안의 조문으로 가는 링크가 4~12개 있다.
- What the criteria missed, if anything:
  - 50문항으로는 이 크기의 차이(+0.08)를 확인할 수 없었다. 구간의 폭이 0.20이다. 질문 수를 정할 때 구간의 폭을 먼저 따져 보지 않았다.
  - 동점 규칙은 글자까지 같은 답만 잡는다. linked_F18과 linked_R3처럼 내용이 같은 답에 다른 점수가 붙는 것은 걸러내지 못했다. 두 문항을 동점으로 놓으면 +0.060 [−0.030, +0.160], 7 / 2로 판정은 같다.
  - 시스템마다 한 번만 실행해서, 컨텍스트가 조금 달라질 때 거절과 답이 오가는 흔들림을 그래프의 효과와 나눌 수 없다.
