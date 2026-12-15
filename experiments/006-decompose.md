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

Status: running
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
