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

Status: running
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
