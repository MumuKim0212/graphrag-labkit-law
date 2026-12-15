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

# 002: closed-book 대조군: 검색 없이 답하기

Status: decided
Date: 2026-12-15
Branch: `MumuKim0212/002-closed-book` · Config: `configs/002-closed-book.yaml`

## 1. Hypothesis

- Change (one variable): 검색을 없앤다(`system: closed_book`). 답변 모델(gemini-3.5-flash-lite), temperature, judge는 그대로이고, 프롬프트는 문단이 없다는 점만 다른 `prompts/closed_book_v1.md`(템플릿 버전을 첫 실행 전에 `answer_v1.md`와 같은 규칙으로 맞춤)를 쓴다. 채택 후보가 아닌 대조군이다(PLAN §3.1, `docs/ONTOLOGY.md` §1).
- Failure it targets: 특정 버킷이 아니다. 5단계의 "Parametric answer" 버킷(`docs/ONTOLOGY.md` §6)을 채우는 자료이며, 모델이 법령을 외워서 맞히는 문항은 검색이나 그래프의 가치를 보여 주지 못한다.
- Expected effect: 시나리오형 질문은 구체적인 기간·금액·조건을 묻기 때문에, 답할 수 있는 98문항 중 완전 정답은 소수(추정 10~25%)이고 대부분 거절하거나 틀릴 것이다. 조문 1개 질문에서 더 많이 맞힐 것이다. 답변 불가 21문항 중 범위 밖 법령(out_of_scope_law) 질문은 모델이 아는 법이면 답해 버려 틀릴 수 있다.

## 2. Measurement

- Compared against (reused, not rerun): `dev_001_k10` (채택 체인의 마지막 실험)
- Proxy metric (step 4): 해당 없음. 검색이 없어 `target_recall`은 0이다.
- Split: dev
- Noise (step 3): (a) 7 of 119, (b) 3 of 119

## 3. Go/no-go criteria (written before results)

- LLM-free gate: n/a: answer-step change, always gets an answer run
- Headroom gate: n/a: answer-step change, always gets an answer run
- Cost cap: 해당 없음(채택 후보가 아님). 질문당 비용과 지연은 기록만 한다.
- Adopt if (answer run): 채택하지 않는다(대조군). 결과 해석: 세트별 점수와 완전 정답 문항 ID를 기록하고, closed-book이 완전 정답(2점)인 문항은 5단계에서 "Parametric answer"로 표시한다. closed-book의 답변 가능 문항 점수가 `dev_001_k10`보다 노이즈(7) 이상 낮아야 "검색이 필요한 질문 세트"라고 말한다.

## 4. LLM budget

- Planned calls if the gates pass: answers 119 + judge 119, smoke 1, 임베딩 0. 약 $0.17(답변 약 $0.03, 채점 약 $0.14)
- Calls so far in the project: 14,267 (see the ledger in report/PROCESS.md §10)

## 5. LLM-free results

검색이 없는 답변 단계 변경이라 LLM 없는 비교를 하지 않는다.

- Gates passed? n/a: answer-step change, always gets an answer run

## 6. Answer run (only if the gates passed)

- Experiment name: `dev_002_closed_book` (dev 119, complete, 오류 0; answered 113 / abstained 6)
- Paired vs `dev_001_k10`: closed-book better 14 / k10 better 58 / same 47, diff −0.315 (0.811 → 0.496), 95% CI [−0.424, −0.206]
- Tokens / latency vs `dev_001_k10`: 질문당 $0.00038 (0.41배), 428 토큰 (0.18배), p90 1.36초 (0.69배)
- LLM calls used: answers 120 (smoke 1 포함) + judge 119, 임베딩 0, $0.1864

| 세트 | n | closed-book 점수 | 완전 정답 | k10 점수 |
|---|---|---|---|---|
| art1 | 40 | 0.600 | 52.5% | 0.888 |
| art2 | 42 | 0.571 | 40.5% | 0.798 |
| art3 | 16 | 0.438 | 25.0% | 0.406 |
| 답할 수 있는 98문항 | 98 | 0.561 | 42.9% (42문항) | 0.770 |
| unanswerable | 21 | 0.191 | 19.0% (거절 3, 답함 18) | 1.000 |

## 7. Decision and notes

- Decision: reject (대조군, 채택 후보가 아님) · Approved by: henry, 2026-12-15 (5단계 승인과 함께 병합 요청)
- Why, with question IDs: 대조군이라 채택하지 않는다. 결과는 5단계 triage의 "Parametric answer" 표시에 쓴다.
- 읽기 1, 모델의 사전 지식이 크다: 답할 수 있는 98문항 중 42문항을 검색 없이 완전히 맞혔다. 채점이 관대한지 6문항의 답과 참조 답을 대조했고(qa_104_3hop_182, qa_366_3hop_580, qa_244_2hop_400, qa_62_1hop_94, qa_150_1hop_277, qa_233_2hop_388), 조문 번호와 형량까지 맞았다. 형법·민법·형사소송법·행정소송법처럼 널리 알려진 법령이 대부분이다. 이 42문항은 검색이나 그래프의 가치를 보여 주기 어렵다.
- 읽기 2, art3에서는 closed-book(0.438)이 k10(0.406)보다 높다. 차이는 1문항 남짓이라 노이즈 안이다. 다만 k10이 조문을 모두 받지 못하면 거절하도록 만든 프롬프트("Use only the passages") 탓에, 모델이 아는 답도 버린다는 뜻이다. k10이 완전히 맞히지 못한 28문항 중 10문항을 closed-book은 완전히 맞혔다(qa_104_3hop_182, qa_125_2hop_226, qa_244_2hop_400, qa_273_2hop_431, qa_2_1hop_4, qa_366_3hop_580, qa_368_2hop_584, qa_493_3hop_773, qa_602_2hop_910, qa_62_1hop_94).
- 읽기 3, 검색의 가치는 거절에서 가장 크다: 답변 불가 21문항 중 18문항에 답해 버렸다(범위 밖 법령 8/8, 삭제 조문 3/4, 없는 사실 7/9; U001, U004, U007, U011, U012, U013, U014, U015, U018, U021, U022, U024, U026, U027, U030, U033, U034, U039). k10은 21문항을 모두 거절했다.
- What the criteria missed, if anything: 예상(완전 정답 10~25%)보다 훨씬 높았다. 최종 보고서의 결론은 이 42문항을 뺀 부분집합에서도 따로 보여야 한다(PLAN §5의 "검색이 필요한 질문"). 그 부분집합 정의는 5단계 결정으로 남긴다.
- Config kept: 대조군이라 `main`이 돌리는 설정을 바꾸지 않으므로 `configs/002-closed-book.yaml`과 `prompts/closed_book_v1.md`를 남긴다(BRANCHES의 "rejected → config 제거"에서 벗어남, 소유자 확인 필요). 지우면 결과가 계속 "inputs changed" 경고를 받는다.
- If `main` moved while this branch was open: 해당 없음.
