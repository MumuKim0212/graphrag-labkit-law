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

Status: planned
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

| Config | Proxy metric (dev) | Net vs baseline (+/−) | Context chars / est. tokens |
|---|---|---|---|
| baseline | | – | |
| _variant_ | | | |

- Headroom: upside _N_ (_qids_), already correct among improved _N_, risk _N_ (_qids_)
- Gates passed? _yes / no — if no, skip section 6 and decide in section 7_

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
