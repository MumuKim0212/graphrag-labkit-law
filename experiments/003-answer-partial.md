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

Status: decided
Date: 2026-12-15
Branch: `MumuKim0212/003-answer-partial` · Config: removed, kept in git history at 9df95be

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

- Experiment name: `dev_003_answer_partial` (dev 119, complete, 오류 0; answered 92 / abstained 27, k10은 81 / 38)
- Paired vs `dev_001_k10`: v2 better 13 / k10 better 8 / same 98, diff +0.029 (0.811 → 0.840), 95% CI [−0.013, 0.071]. 순증 5 < 노이즈 7.
- Tokens / latency vs `dev_001_k10`: 질문당 $0.000986 (k10의 1.05배, `dev_000_baseline`의 1.575배, 상한 1.5배 초과), 2,526 토큰, p90 2.14초
- LLM calls used: answers 120 (smoke 1 포함) + judge 119, 질의 임베딩 120, $0.2566

| 세트 | n | 점수 k10 → v2 | fully_correct | 상태 일치 |
|---|---|---|---|---|
| art1 | 40 | 0.887 → 0.887 | 87.5% → 85.0% | 90.0% → 95.0% |
| art2 | 42 | 0.798 → 0.809 | 71.4% → 66.7% | 88.1% → 95.2% |
| art3 | 16 | 0.406 → 0.594 | 31.3% → 31.3% | 50.0% → 87.5% |
| unanswerable | 21 | 1.000 → 1.000 | 100% → 100% | 100% → 100% |

- 대상 14문항: 9문항이 올랐다. 2점이 된 문항 2(qa_2_1hop_4, qa_104_3hop_182), 0 → 1점 7(qa_125_2hop_226, qa_26_2hop_104_rand, qa_602_2hop_910, qa_102_3hop_175, qa_366_3hop_580, qa_493_3hop_773, qa_550_3hop_837). 그대로 4(qa_250_2hop_955_rand는 답했지만 0점, qa_368_2hop_584·qa_344_2hop_543·qa_352_3hop_554는 여전히 거절), qa_299_2hop_473은 1점 그대로.
- 대상 밖에서 오른 문항 4: qa_273_2hop_431, qa_279_3hop_1064_rand, qa_608_3hop_919, qa_74_3hop_116.
- 나빠진 8문항은 모두 2 → 1점이다. 그중 5문항(qa_406_2hop_622, qa_450_2hop_717, qa_59_2hop_90, qa_422_3hop_653, qa_498_3hop_782)은 컨텍스트에 있는 부분을 "문서에서 찾을 수 없다"고 답했다(judge 이유). qa_139_1hop_254는 결론 없이 법문만 제시했고, qa_240_2hop_916_rand·qa_197_2hop_752_rand는 요건 하나를 빠뜨렸다.
- 답변 불가 21문항은 모두 거절했다(missing_fact 9문항 포함).

## 7. Decision and notes

- Decision: reject (채택 기준 미달) · Approved by: henry, 2026-12-15
- Why, with question IDs: §3의 세 조건을 어겼다. 순증 5 < 8, 95% CI [−0.013, 0.071]가 0을 포함, 질문당 $0.000986 > 상한 $0.000939. 답변 불가 거절(21/21)만 충족했다.
- 무엇이 일어났나: 거절은 줄었다(답할 수 있는 문항의 거절 17 → 6, art3 상태 일치 50% → 88%). art3 점수는 0.406 → 0.594로 크게 올랐다(16문항이라 노이즈 안의 차이일 수 있음). 그러나 "어떤 부분을 문서가 다루지 않는지 밝혀라"는 규칙이, 다룬 부분까지 "찾을 수 없다"고 말하게 만들어 2점 문항 8개를 1점으로 떨어뜨렸다. 0 → 1점 이득과 2 → 1점 손실이 상쇄됐다.
- What the criteria missed, if anything: 비용 상한은 §1에서 예상한 대로 넘었다(1.575배). 판정 결과는 비용 없이도 같다(순증이 노이즈 안).
- 다음 후보(새 카드, 소유자 결정): 부분 답은 허용하되 "다루지 않는 부분을 밝혀라" 문장을 빼고 "모든 문단을 확인한 뒤 답하라"로 바꾼 `answer_v3.md`. 같은 dev로 프롬프트를 두 번 고치므로 dev에 맞춰질 위험이 있고, 비용 상한도 다시 걸린다.
- 정정: `prompts/answer_v2.md` 머리 주석의 "18 of the 28 questions ... were refusals"는 17이 맞다(`report/PROCESS.md` §5). 실행에 쓴 파일이라 고치지 않는다. 주석은 모델에 전달되지 않으므로 결과에는 영향이 없다.
- If `main` moved while this branch was open: 해당 없음.
