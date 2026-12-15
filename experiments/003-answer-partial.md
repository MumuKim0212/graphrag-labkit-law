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

# 003: 거절 완화 답변 프롬프트 (answer_v2)

Status: planned
Date: 2026-12-15
Branch: `MumuKim0212/003-answer-partial` · Config: `configs/003-answer-partial.yaml`

## 1. Hypothesis

- Change (one variable): 답변 프롬프트 `answer_v1.md` → `answer_v2.md`. 컨텍스트가 질문의 일부만 답하면 그 부분을 답하고 답하지 못한 부분을 밝히며, 아무 부분도 답하지 못할 때만 거절한다. 문단이 갑·을이나 사실관계를 언급하지 않는 것은 거절 이유가 아니라고 적었다. 자기 지식 금지와 다른 법령 규칙은 그대로다. 검색(k 10), 모델, temperature는 그대로다.
- Failure it targets: `report/PROCESS.md` §5. 과잉 거절 5(qa_250_2hop_955_rand, qa_2_1hop_4, qa_368_2hop_584, qa_104_3hop_182, qa_344_2hop_543), 근거 일부가 있는데 전체를 거절한 검색 누락 8(qa_125_2hop_226, qa_26_2hop_104_rand, qa_602_2hop_910, qa_102_3hop_175, qa_352_3hop_554, qa_366_3hop_580, qa_493_3hop_773, qa_550_3hop_837), 일부를 "찾을 수 없다"고 한 답 불완전 1(qa_299_2hop_473).
- Expected effect: 과잉 거절 5문항 중 일부가 2점, 근거 일부 8문항 중 다수가 0점에서 1점으로 오른다. 순증 +8~+12문항, 점수 +0.04~+0.07(추정). 위험은 두 가지다. 답변 불가 문항, 특히 주제는 있으나 묻는 사실이 없는 missing_fact 9문항에서 부분 답을 해 틀릴 수 있다. 지금 2점인 문항에서 덧붙인 문장이 감점될 수도 있다.
- 비용 예상: 거절 대신 답하면 출력 토큰이 는다. `dev_001_k10` 기록으로 추정하면 질문당 답변 USD는 $0.00096~0.00102(베이스라인의 1.54~1.62배)로, 상한(1.5배)을 조금 넘을 가능성이 높다. 상한은 그대로 둔다(§3).

## 2. Measurement

- Compared against (reused, not rerun): `dev_001_k10`
- Proxy metric (step 4): 해당 없음(답변 단계 변경, 검색은 같다).
- Split: dev
- Noise (step 3): (a) 7 of 119, (b) 3 of 119

## 3. Go/no-go criteria (written before results)

- LLM-free gate: n/a: answer-step change, always gets an answer run
- Headroom gate: n/a: answer-step change, always gets an answer run
- Cost cap: 질문당 답변 USD ≤ 0.000939 (`dev_000_baseline` 0.000626의 1.5배), p90 지연 ≤ 4.04초
- Adopt if (answer run): `dev_001_k10` 대비 쌍체 순증(나아진 문항 − 나빠진 문항) ≥ 8, 95% CI가 0을 포함하지 않음, 답변 불가 21문항 중 거절 ≥ 19, 비용 상한 충족. 하나라도 어기면 채택 기준 미달이다.
- 함께 기록(판정에는 쓰지 않음): §1의 대상 14문항 중 점수가 오른 문항, 지금 2점인 문항 중 내려간 문항, missing_fact 문항의 상태.

## 4. LLM budget

- Planned calls if the gates pass: answers 119 + judge 119, 질의 임베딩 120, smoke 1. 약 $0.26
- Calls so far in the project: 14,506 (see the ledger in report/PROCESS.md §10)

## 5. LLM-free results

검색이 같은 답변 단계 변경이라 LLM 없는 비교를 하지 않는다.

- Gates passed? n/a: answer-step change, always gets an answer run

## 6. Answer run (only if the gates passed)

- Experiment name: _..._
- Paired vs baseline: _B better N / A better N / same N, diff ±0.000, 95% CI [_, _]_
- Tokens / latency vs baseline: _..._
- LLM calls used: _answers __ + judge ___

## 7. Decision and notes

- Decision: _adopt / reject / inconclusive / below criteria, adopted by the owner_ · Approved by: _name, date_
- Why, with question IDs: _..._
- What the criteria missed, if anything: _..._
- If `main` moved while this branch was open: _which cards merged meanwhile; "combined effect not measured" or the rerun against the new chain_
