<!--
GUIDE: Progress record. Follows docs/WORKFLOW.md: section N holds step N (§0 holds constraints and dated
decisions; §9 incidents; §10 the LLM call ledger).
- Fill a section when its step is done. Write the reasoning and the options you dropped, not only the result.
- Give every number its question count and split (dev/test).
- Attach question IDs and data to every explanation of a cause. Mark guesses as guesses.
- The experiment table, the adopted chain, and the ledger (§6, §10) are updated after every experiment.
- Final results go in EVALUATION.md; this document is the record of how you got there.
- Update the status table at the top when you start and when you finish a task (CLAUDE.md "Start of every task").
Keep guide comment in place after filling in.
-->

# Progress record

## Current state

Current step: 6. experiments (2026-12-15). Best known setup on `main`: `configs/001-k10.yaml`, `dev_001_k10` (dev 119, correctness_mean 0.811). §0에서 정한 카드 순서(004, 005, 006)는 끝났다. Next: LLM 추출 파일럿(§6.0). 2차 실행과 감사 1단계 채점까지 했고 결론은 아직 정해지지 않았다. 2단계 라벨 방식의 소유자 결정을 기다린다(`report/PILOT_EXTRACT.md` §7.5).

Add or update your row before you start, and commit and push it so teammates see it. Do not take work someone else holds. Mark finished work `done` and record the result in the section below.

| Task | Step | Owner (GitHub) | Status | Branch / PR | Updated |
|---|---|---|---|---|---|
| 1단계 데이터: `corpus/pages.jsonl`, 골든셋 194+40, dev/test 분할 | 1 | MumuKim0212 | done | `main` | 2026-12-15 |
| 2단계 베이스라인: 인덱스 구축, dev 실행·채점·평가 | 2 | MumuKim0212 | done | `main` | 2026-12-15 |
| 3단계 노이즈: 베이스라인 재실행, 재채점 | 3 | MumuKim0212 | done | `main` | 2026-12-15 |
| 4단계 대리 지표 | 4 | MumuKim0212 | done | `main` | 2026-12-15 |
| 카드 002 closed-book 대조군 | 6 | MumuKim0212 | done | `MumuKim0212/002-closed-book` | 2026-12-15 |
| 5단계 triage (`dev_001_k10`) | 5 | MumuKim0212 | done | `main` | 2026-12-15 |
| 카드 003 거절 완화 프롬프트 (answer_v2) | 6 | MumuKim0212 | done | `MumuKim0212/003-answer-partial` | 2026-12-15 |
| 카드 004 이웃 청크 확장 (비그래프 대조군) | 6 | MumuKim0212 | done | `MumuKim0212/004-neighbors` | 2026-12-15 |
| 카드 005 규칙 기반 참조 그래프 | 6 | MumuKim0212 | done | `MumuKim0212/005-graph-rules` | 2026-12-15 |
| 카드 006 질문 분해 (7단계 비교 대상) | 6–7 | MumuKim0212 | done | `MumuKim0212/006-decompose` | 2026-12-15 |
| LLM 추출 파일럿 (H3·H4): 감사 1단계 채점, 2단계 라벨 방식 결정 대기 | 6 (§6.0) | MumuKim0212 | in review | `main` | 2026-12-16 |
| 카드 001 k 5 → 10 (소유자 요청, §0) | 6 | MumuKim0212 | done | `MumuKim0212/001-k10` | 2026-12-15 |

Status values: `waiting` / `in progress` / `in review` / `done` / `on hold`

## 0. Constraints and dated decisions

One bullet per decision, with its date and reason. A decision that changes later gets a new bullet; the old one stays.

- 2026-12-14: added a project layer for graph and ontology work (`docs/ONTOLOGY.md`, `ontology/`, rules in `CLAUDE.md`) instead of editing the step files, so the labkit procedure stays comparable with other projects. Why: the template is generic and has no rule for ontology versioning, graph index keys, provenance, or graph-specific failure buckets.
- 2026-12-14: 소유자 결정. 도메인은 한국 법령(KoBLEX + 법령 코퍼스), 질문은 KoBLEX에 직접 작성한 답변 불가 질문을 더함, 제공자는 Gemini(API 키는 `.env`), 마감 2026-12-30, 보고서는 한국어. 이유: 근거 조문 라벨과 큰 법령 코퍼스가 있는 한국어 데이터 중 가장 적합(`notes/02-data-candidates.md`).
- 2026-12-14: 코퍼스 범위는 63개 법령, 8,250조(`corpus/scope_v1_laws.tsv`)이고 모든 시스템이 같은 범위를 쓴다. 남는 KoBLEX 질문은 194개. 이유: 15%를 넘기면 질문은 거의 늘지 않고 추출 비용만 는다(`notes/04-budget-estimate.md`).
- 2026-12-14: 예산 상한 USD 35, USD 30에서 멈추고 보고. 이유: 처음에 원한 USD 20으로는 추출 카드 두 개(004, 005)를 같은 범위에서 비교하기 어렵다(추정, 파일럿에서 재확인).
- 2026-12-15: labkit의 `page`는 조(條) 하나로 한다(법령별 1, 2, ... 코퍼스 순서, 조→페이지 대응은 `corpus/page_map.tsv`). 이유: 정답 라벨이 조·항 단위이고 labkit은 정수 페이지가 필요하며 `43조의2` 같은 조 번호는 정수가 아니다. 항·호는 페이지 안의 줄이고, 청크는 페이지를 넘지 않는다.
- 2026-12-15: 시스템 코드는 템플릿 커밋 `c245969`에서 가져왔다(`README.md`).
- 2026-12-15: 골든 `set`을 근거 문맥 수(`hop<n>`)가 아니라 정답 조의 서로 다른 수(`art<n>`)로 정하고 같은 시드로 다시 층화해 분할했다(PLAN §2). 이유: 페이지가 곧 조라서 같은 조의 두 항이 근거인 질문은 대상 페이지가 하나뿐이다. 처음 라벨에서는 dev hop2 53개 중 13개, hop3 20개 중 2개가 그런 질문이었고, 조 사이 연결이 필요 없는 질문이 다중 홉 유형에 섞여 H1·H2·H5의 유형별 결과를 흐렸을 것이다. 평가된 실행이 하나도 없는 때(2026-12-15)에 바꿨고 문항의 내용은 그대로이며 `set`과 `split`만 달라졌다. 이전 분할(dev 118 / test 116)은 쓰이지 않았다.
- 2026-12-15: 소유자 결정. 채택 비용 상한은 제안대로 확정한다: 질문당 답변 USD ≤ 베이스라인의 1.5배, p90 지연 ≤ 2배, 인덱스 구축 USD는 품질 옆에 보고하고 총예산으로 제한(`docs/WORKFLOW.md` Project facts). `report/PLAN.md`도 제안대로 확정했다. 이유: 결과가 하나도 없을 때 정해야 기준이 결과에 맞춰지지 않는다.
- 2026-12-15: 소유자 요청으로 k 변경 카드(001, 6단계)를 4·5단계 승인 전에 먼저 실행한다. 이유: 베이스라인의 완전 정답이 아닌 43문항 중 23문항은 빠진 조문이 모두 후보 20개 안에 있다(§5). PLAN §3.1의 "k는 step 2에서 정하고 이후 고정"에서 벗어나는 변경이며, k가 채택되면 이후 카드는 모두 그 설정 위에서 비교한다. 카드에 필요한 노이즈(§3), 대리 지표(§4), 버킷(§5)은 카드 작성 전에 베이스라인 자료로 구했다. 4·5단계의 기준 표시와 승인은 그대로 남아 있다.
- 2026-12-15: 소유자 결정. `results/*/runs.jsonl`은 커밋하지 않는다(`.gitignore`). 이유: KoBLEX 질문 원문(CC BY-NC 4.0)과 조문 원문(재배포 미확인)이 들어 있고, 골든 파일과 코퍼스도 같은 이유로 커밋하지 않는다. `results/README.md`의 "runs.jsonl은 커밋"에서 벗어나며, 답변 기록은 각자의 `out/runs.db`에만 남는다.
- 2026-12-15: 소유자 결정. 카드 001(k 5 → 10)을 채택한다. 이후 카드는 `base: 001-k10.yaml`, `compare_to: dev_001_k10`. 이유: 카드 §3의 기준을 모두 충족했다(순증 20, 95% CI [0.071, 0.185], 비용 1.497배, 답변 불가 거절 21/21).
- 2026-12-15: 소유자 결정. 비용 상한(질문당 답변 USD ≤ 1.5배, p90 ≤ 2배)은 계속 `dev_000_baseline` 기준이다. k 10이 상한을 거의 다 써서(1.497배), 컨텍스트를 더하는 카드(이웃 확장, 그래프 확장, 질문 분해)는 **답변 단계에 넘기는 청크 수를 10으로 맞춰** 비교한다: 예를 들어 `retrieval.k` 7 + `expansion.max_units` 3, 질문 분해는 `max_units` 10. 이유: 같은 청크 수에서 비교해야 이득이 컨텍스트 양이 아니라 무엇을 넣었는지에서 왔다고 말할 수 있고, 비용도 상한 안에 남는다. 이런 카드는 `k`와 확장을 함께 바꾸므로 "변경 하나"는 "10개 중 일부를 확장으로 채움"으로 본다.
- 2026-12-15: 소유자 결정. 5단계 triage 뒤 다음 카드로 거절 완화 답변 프롬프트(카드 003, `answer_v2.md`)를 먼저 한다. PLAN §3.2와 `docs/WORKFLOW.md` Project deviations에 추가했다(결과 전). 이유: 실패 28문항 중 17문항(처음에 18로 잘못 적음)이 거절이고 그중 13문항은 근거가 일부 또는 전부 있었다(§5). 비용 상한은 그대로 둔다. 답을 더 많이 하면 출력 토큰이 늘어 상한(1.5배)을 조금 넘을 것으로 예상된다(카드 §1).
- 2026-12-15: 소유자 결정. 채택 비용 상한 중 질문당 답변 USD를 `dev_000_baseline`의 1.5배에서 **2배**(≤ $0.001252)로 바꾼다. p90 지연(≤ 2배, 4.04초)은 그대로다. 이유: 채택된 k 10이 이미 1.497배라 청크 수가 같은 변형도 토큰 수의 우연한 차이로 상한을 넘을 수 있다. 카드 001~003의 결과를 본 뒤이지만 다음 카드(004)의 결과를 보기 전에 바꿨고, 카드 004부터 적용한다. 카드 003의 판정은 바뀌지 않는다(순증이 노이즈 안). 답변에 넘기는 청크 수를 10으로 맞추는 규칙도 그대로다.
- 2026-12-15: 소유자 결정. 다음 순서: 이웃 조문 확장(비그래프 대조군) → 규칙 기반 그래프 → 질문 분해(7단계). 조 단위 문맥 카드는 비용 때문에 미룬다(§5). 이웃 확장과 규칙 기반 그래프는 겨냥하는 실패가 각각 4문항으로 노이즈 7보다 작아 게이트에서 멈출 수 있고, 그 경우 그 사실을 결과로 기록한다. 질문 분해는 비용이 상한을 넘더라도 그래프의 비교 대상(H6)으로 실행한다.
- 2026-12-15: 소유자 결정. LLM 추출 파일럿을 한다. 목적은 점수가 아니라 H3·H4 검증이다. 질문과 무관하게 시드로 뽑은 같은 청크를 스키마 없이 한 번, 온톨로지 제약으로 한 번 추출해 정밀도와 비용을 비교한다. 본 구축으로 가는 기준은 파일럿 전에 소유자가 확인하고, 감사 표본의 라벨은 소유자가 직접 적는다. 기준에 못 미치면 본 구축 없이 결과를 기록한다. 본 추출 2회와 최종 test까지 합쳐 $30 안에 들어오는지 파일럿의 실제 비용으로 다시 추정하고, 본 구축은 소유자가 승인한 뒤에 시작한다. 제안한 기준과 방법은 `report/PILOT_EXTRACT.md`(확인 전).
- 2026-12-15: 소유자 결정. 파일럿 전에 온톨로지 v2를 고쳤다(아직 쓴 실행 없음): `cites` 삭제, 인용 하나에 관계 하나(`applies`는 "준용"만), `regulates`는 중심 대상만 청크당 최대 2개, "대통령령으로 정하는 …"은 정의어에서 제외. 기준도 하나 더했다: 모델만 뽑을 수 있는 관계의 정밀도를 따로 재고 0.85(하한 0.75)를 적용한다. 이유: 코퍼스에서 세어 보니 쉬운 관계와 너무 넓은 관계가 정밀도를 부풀릴 수 있었다(`ontology/CHANGELOG.md`). 나머지 기준의 확인과 파일럿 실행은 아직이다.
- 2026-12-15: 소유자 결정. `report/PILOT_EXTRACT.md` §3의 기준(커밋 `647bcab`)을 확정하고 파일럿 실행을 승인했다. 이 기록은 첫 호출 전에 커밋했다.
- 2026-12-15: 소유자 결정. 카드 005와 006은 채택하지 않는다. 카드 005에 "링크 하나로 닿는 문항 7개"는 온톨로지 v1 그래프에서의 상한이라는 한계를 더했다(카드 §7). v1은 범위 인용의 중간 조문과 "같은 법 제N조"를 연결하지 않는다.
- 2026-12-15: 소유자 결정. 골든셋은 고치지 않는다. qa_74_3hop_116과 qa_145_2hop_559_rand는 보고서에 한계로 적고, 두 문항을 뺀 점수를 함께 싣는다(`report/EVALUATION.md` §7). 이유: dev의 틀린 문항에서만 찾은 오류라 dev만 고치면 한쪽만 유리해지고, 기존 비교도 다시 맞춰야 한다.
- 2026-12-15: 소유자 결정. 코퍼스에 없는 조문 노드가 그래프 확장의 시드가 되는 문제를 다음 그래프 카드 전에 템플릿에서 고친다. 고쳤다: 그런 노드는 시드뿐 아니라 닿는 노드와 PPR에서도 뺀다. 시드에서만 빼면 같은 조문이 링크로 닿아 같은 낭비가 다시 생기기 때문이다. 템플릿 테스트 397개 통과, 시험 폴더로 복사함.
- 2026-12-15: 소유자 결정. 최종 test에 넣을 그래프 설정은 파일럿 결과를 보고 정한다.
- 2026-12-16: 소유자 결정. 추출 파일럿을 고친 프롬프트로 다시 실행한다(`report/PILOT_EXTRACT.md` §7.2의 결함). 1차는 라벨 없이 버리고, §3의 기준은 그대로 둔다.
- 2026-12-16: 소유자가 감사 청크를 적게 시작해 나중에 늘릴 수 있는지 물었다. 가능하되 늘리는 조건은 라벨 전에 정한다: 40개를 먼저 보고 99% 구간으로 분명할 때만 멈추며, 아니면 80개까지 본다(`report/PILOT_EXTRACT.md` §4.1). §3의 기준값은 그대로다.
- 2026-12-16: 소유자 결정. 파일럿 감사의 라벨 방식을 바꿨다. 소유자가 직접 매기기로 했으나(2026-12-15), 1단계(관계 121개)는 Claude Sonnet과 Opus가 따로 매기고 Claude가 전부 다시 읽어 확정했다. 사람이 매긴 라벨은 없다. 불일치 25개는 모두 Opus 쪽으로 확정되어 최종 라벨은 Opus 라벨과 같다. 방식과 한계는 `report/PILOT_EXTRACT.md` §4.2, §6. 이 기록은 채점 전에 커밋했고, §3의 기준값과 §4.1의 규칙은 그대로다.
- 2026-12-16: 소유자 결정. 1단계에서 두 모델이 갈린 25개는 Sonnet 서브에이전트의 절충안까지 나란히 보고 소유자가 직접 확정한다. 소유자의 판정이 최종 라벨이 되고 §4.1의 규칙을 다시 적용한다. 반영 방법과 한계는 소유자가 보기 전에 적었다(`report/PILOT_EXTRACT.md` §4.3).
- _YYYY-MM-DD: decision, and why_

## 1. Corpus and golden set

### 1.1 Extraction check

원본은 PDF가 아니라 KoBLEX 법령 코퍼스(parquet, 233,544행, 행 하나가 조 머리·항·호·편장절 제목 하나)이므로 OCR·표 문제는 없다. 변환은 `scripts/make_pages.py`(질문 파일은 읽지 않음). 결과: 63개 법령, 8,250페이지(조), 2,994,647자, 페이지 중앙값 194자, p90 832자, 최대 11,908자, 빈 페이지 0.

| 발견 | 범위 | 조치 |
|---|---|---|
| 법령 전체가 코퍼스에 두 번 이상 들어 있음(같은 내용의 블록 반복) | 범위 안 4개: 조세범 처벌법, 형의 집행 및 수용자의 처우에 관한 법률, 공직선거법(각 2회), 소송촉진 등에 관한 특례법(3회) | 반복 블록이 첫 블록과 같음을 확인하고 첫 블록만 쓴다. 다르면 스크립트가 멈춘다 |
| 편·장·절·관 제목 행이 제목 없는 다음 조 번호로 키가 붙어 있음(`민법 840조` → `제2관 재판상 이혼`) | 6,175행(전체 코퍼스) | 코퍼스가 붙인 대로 그 조 페이지의 첫 줄에 둔다. 검색에는 해가 적고 규칙 기반 온톨로지의 장·절 구간으로 쓸 수 있다 |
| 조 번호가 정수가 아님(`43조 2` = 제43조의2) | 범위 안 다수 | 페이지는 순번, `page_map.tsv`에 `43조의2`로 기록 |
| 제목 없는 조 | 474개: 삭제된 조 434(`제104조의2 삭제 <1988.12.31>`), 제목 없는 옛 법령 조문 40(귀속재산처리법 등) | 그대로 둔다. 건축사법 제42조는 본문 없이 `제42조`만 있다(원문 확인 필요, 질문과 무관) |
| 항 행에는 호가 없고 호가 별도 행 | 전체 | 조의 모든 행을 순서대로 줄로 이어 붙이므로 페이지에는 호까지 있다. KoBLEX 근거 문맥 중 31개는 항과 호를 한 덩어리로 담고 있어 근거 인용은 줄 단위로 나눈다 |


### 1.2 Golden set

- `golden/golden.jsonl`(`scripts/make_golden.py`): KoBLEX 226개 중 정답 조문이 모두 범위 안인 194개(밖 32개). 질문은 `background` + 빈 줄 + `question`, `set`은 정답 조의 서로 다른 수로 `art1` 79 / `art2` 84 / `art3` 31(KoBLEX 근거 문맥 수로는 48 / 106 / 40, 항목의 `n_contexts`). `targets`는 조 페이지(같은 조 안의 두 항은 페이지 하나), `evidence`는 문맥의 줄.
- `golden/unanswerable.jsonl`(`scripts/make_unanswerable.py`): 직접 작성한 답변 불가 40개, `set: unanswerable`, `expected_behavior: abstain`. 종류: 범위 밖 법령 16(근접 오답: 주택 vs 상가건물 임대차, 도로교통법 vs 그 시행령 등), 삭제 조문 7(간통, 영아살해 등), 범위 안 법령이 시행령·고시·조례에 맡긴 사실 17. 시스템 결과 없이 코퍼스와 일반 법률 지식으로 썼다. 각 질문의 핵심어로 코퍼스를 검색해(`--probe`) 걸린 페이지를 읽고, 답이 있는 4개(공직선거법 선거비용제한액 산식, 국가배상법 장해배상 산식, 농지법 이행강제금 25%, 세무사법 보수교육 8시간)는 다른 질문으로 바꿨다.
- 분할: 시드 20261215, KoBLEX는 `set`별, 답변 불가는 종류별로 섞어 앞의 절반(올림)을 dev. dev 119(art1 40, art2 42, art3 16, 답변 불가 21) / test 115(39, 42, 15, 19). 2026-12-15 고정, 시스템 실행 전.
- `labkit golden-check`: 234개, 문제 0. KoBLEX 오류 2건은 코드로 고치고 항목 `note`와 `golden/review_log.md`에 기록.
- 남은 검토(소유자): KoBLEX 정답의 원문 대조 표본, 질문이 단독으로 이해되는지, 답변 불가 40개가 정말 답이 없는지와 난이도.

### 1.3 Judge

- judge `rubric-v1`(`src/graphrag_ko/judge.py`), 모델 `gemini-3.6-flash`, 프롬프트 `prompts/judge_v1.md`, 0..2점. 답변 모델 `gemini-3.5-flash-lite`와 다르다(`labkit check` 4번 통과).
- `judge_v1.md`는 템플릿 시작 버전을 법령용으로 고쳤다(2026-12-15, 첫 채점 전이라 제자리 수정, 헤더에 사유). 핵심 변경은 추가 진술의 규칙이다. 템플릿 판은 "참조 답과 근거가 뒷받침하지 않는 주장"을 근거 없음으로 감점했는데, judge는 시스템이 본 문맥을 보지 못한다. 이웃 조문이나 그래프 확장으로 문맥이 늘어난 시스템이 참조 답에 없는 맞는 법적 설명을 덧붙이면 감점되어 그래프·이웃 카드에 불리하다. 그래서 참조 답이나 근거와 모순될 때만 오류로 본다. 대가는 모순되지 않는 환각 사실을 잡지 못하는 것이다(감수). 핵심 사실에 법령명·조·기간·금액·벌칙 종류·요건·행위자를 명시했고, 근거로 든 법령·조가 참조 답과 다르면 오류로 본다.
- `answer_v1.md`도 법령용으로 고쳤다(2026-12-15, 첫 실행 전): 법령 문체, 묻는 법령이 아닌 다른 법령의 조문은 답이 아니다(템플릿의 "다른 문서" 문장을 옮긴 것), 여러 조문이 필요한 질문은 4문장 안팎(참조 답의 길이만 보고 정한 형식 규칙, 내용은 보지 않음), 조문이 보이면 법령명과 조를 적는다. **일부러 넣지 않은 것**: 시행령 등에 위임만 한 조문, 삭제된 조문, 시행령은 별개 문서라는 규칙. 처음에는 넣었다가 뺐다. 직접 쓴 답변 불가 질문(test 절반 포함)이 바로 그 상황을 겨냥하고 같은 사람이 썼으므로 규칙이 질문에 맞춰진다. 베이스라인이 그런 질문에 답하는 것이 dev에서 확인되면 5단계 triage의 발견이고, dev 결과를 근거로 한 답변 단계 카드(`answer_v2.md`)로 고친다. 출처 표시의 `p.<번호>`는 조 번호가 아니라 법령 안 순번이다(템플릿 코드의 `format_context`; 사용자에게 보이는 출처가 어색한 문제로 남겨 둔다).
- judge를 사람 판정과 대조하지 않았다. 첫 smoke 실행 뒤에 dev 15~20문항을 직접 채점해 비교한다.

## 2. Baseline

_Config, experiment name, dev n, headline numbers, cost per question._

- 실험: `dev_000_baseline` (2026-12-15), 설정 `configs/baseline.yaml` 그대로(changed = nothing), 커밋 `e5571f1`(clean), dev 119문항, `complete: true`, 오류 0.
- 시스템: `hybrid` (kiwi 내용어 BM25 + gemini-embedding-2 768차원, RRF), 조문 페이지를 최대 400자 청크로 나눔(12,954청크, 400자 초과 문장 74개는 줄바꿈·공백에서 자름), pool 20 → k 5, 답변 1회 호출(gemini-3.5-flash-lite, `prompts/answer_v1.md`), 채점 rubric-v1(gemini-3.6-flash).
- 인덱스: `out/index/229d294c8f/default`, 임베딩 12,954회 2,352,799 입력 토큰, $0.4706.

| 세트 | n | correctness_mean (0–1) | fully_correct | status_ok | target_recall | all_targets_hit | citation_on_target |
|---|---|---|---|---|---|---|---|
| art1 (조문 1개) | 40 | 0.825 | 77.5% | 90.0% | 0.950 | 95.0% | 87.5% |
| art2 (조문 2개) | 42 | 0.560 | 50.0% | 61.9% | 0.750 | 52.4% | 61.9% |
| art3 (조문 3개) | 16 | 0.250 | 18.8% | 37.5% | 0.604 | 18.8% | 37.5% |
| unanswerable | 21 | 1.000 | 100% | 100% | – | – | – |
| 전체 | 119 | 0.685 | 63.9% | 74.8% | 0.808 | 64.3% | 68.4% |

- 검색(답할 수 있는 98문항): page_hit@5 0.969, page_hit@1 0.755, MRR 0.846, evid@5 0.693, pool(20)에서 page_hit 1.000, pool_evid_full 0.684. 정답 조문 하나는 거의 늘 잡히지만, 두 번째·세 번째 조문이 k 5 안에 들지 못한다.
- 비용: 답변 $0.0745(문항당 $0.000626, 1,512 토큰), smoke 1회분 낭비 $0.00097, 채점 $0.1355. 지연 p50 1.51초, p90 2.02초.
- 상태: answered 68 / abstained 51. 답할 수 있는 98문항 중 30문항에서 답을 거절했다(art1 4, art2 16, art3 10). 그중 25문항은 정답 조문 중 하나 이상이 컨텍스트에 없었고, 5문항은 모두 있었는데도 거절했다. 답을 했지만 0점은 2문항이다. 미답변 21문항은 모두 거절해 맞았다.
- 읽기(추정, 5단계 triage 전): 조문 수가 늘수록 점수가 떨어지는 주원인은 답변 단계가 아니라 다중 조문 검색이다. 그래프 확장(참조 조문 따라가기)이 노리는 지점과 맞는다. 자세한 원인 분류는 5단계에서 한다.
- `results/dev_000_baseline/runs.jsonl`은 120행이다. smoke 실행 1행(`config.smoke: true`, qa_0_2hop_1_rand)이 함께 들어 있으며 점수에는 들어가지 않는다(labkit 설계, `results/README.md`).

## 3. Noise

- (a) rerun, identical config: 7 of 119 changed (`dev_000_baseline_r2`, 2026-12-15): 나아짐 6(qa_180_2hop_689_rand, qa_209_3hop_360, qa_240_2hop_916_rand, qa_2_1hop_4, qa_5_2hop_8, qa_85_1hop_135), 나빠짐 1(qa_401_2hop_619). correctness_mean 0.685 → 0.706, 차이 +0.021, 95% CI [0.000, 0.042].
- (b) regrade, same answers: 3 of 119 changed (`results/dev_000_baseline/grades__regrade1.jsonl`): qa_197_2hop_752_rand, qa_209_3hop_360, qa_422_3hop_653. 평균 0.685 → 0.689.
- Noise figure used in later comparisons: **7** (`--noise 7`). 변화는 모두 1점 차이이고 답변 불가 21문항에서는 하나도 바뀌지 않았다. 검색 결과(target_recall)는 두 실행에서 같고, 상태가 바뀐 문항은 2개(qa_401_2hop_619, qa_5_2hop_8)다.
- 주의: 아무것도 바꾸지 않은 재실행이 +0.021 올랐다. 이 정도의 평균 차이는 개선의 증거가 아니다.

## 4. Proxy metric

대리 지표는 `target_recall`(정답 조문 중 컨텍스트에 들어온 비율). `dev_000_baseline`의 답변 점수와의 Pearson 상관(`labkit.eval.metrics.proxy_check`):

| 지표 | 답할 수 있는 98문항 | art2+art3 58문항 |
|---|---|---|
| target_recall | **0.707** | **0.696** |
| all_targets_hit | 0.705 | 0.680 |
| evid | 0.611 | 0.669 |
| evid_full | 0.610 | 0.655 |
| gold | 0.298 | 0.548 |
| page_hit | 0.240 | 0.134 |
| mrr | 0.171 | 0.231 |

- `all_targets_hit`와 사실상 같지만 3개 조문 질문의 부분 개선까지 보이는 `target_recall`을 쓴다. 컨텍스트 전체에서 재는 값이라 k를 바꿔도 비교된다(`gold@5` 같은 `@5` 지표는 k를 늘려도 변하지 않는다).
- 방향 일치(`dev_000_baseline` → `dev_001_k10`, `direction_agreement`): 점수가 바뀐 24문항 중 같은 방향 13, 반대 방향 0, 지표 변화 없음 11. 반대가 없으므로 `target_recall`을 유지한다. 11문항은 지표가 설명하지 못한 변화(답변 노이즈 또는 주변 청크의 영향)다.

## 5. Triage

대상: 채택 체인의 마지막 실험 `dev_001_k10`에서 완전 정답이 아닌 28문항(모두 답할 수 있는 문항; 답변 불가 21문항은 모두 맞음). 베이스라인이 아니라 k10을 쓴 이유는 다음 카드가 이 설정 위에서 비교되기 때문이다(§0). 문항마다 답, 컨텍스트 청크, 후보 20개, 판정 이유를 읽었다(2026-12-15). 분류는 같은 자료를 받은 별도 세션(에이전트, 내 분류를 보지 않음)이 독립적으로 한 번 더 했고, 28문항 중 23문항이 일치했다. 어긋난 5문항은 아래 "판정"에 적었다.

| Bucket | n | Question IDs |
|---|---|---|
| Retrieval miss, gold in the pool | 8 | qa_62_1hop_94, qa_125_2hop_226, qa_421_2hop_650, qa_102_3hop_175, qa_209_3hop_360, qa_366_3hop_580, qa_493_3hop_773, qa_14_3hop_58_rand |
| Retrieval miss, gold not in the pool | 8 | qa_244_2hop_400, qa_26_2hop_104_rand, qa_602_2hop_910, qa_653_2hop_987, qa_352_3hop_554, qa_550_3hop_837, qa_608_3hop_919, qa_215_2hop_820_rand |
| Evidence present, answer incomplete | 4 | qa_102_2hop_400_rand, qa_279_3hop_1064_rand, qa_299_2hop_473, qa_5_2hop_8 |
| Over-abstention | 5 | qa_250_2hop_955_rand, qa_2_1hop_4, qa_368_2hop_584, qa_104_3hop_182, qa_344_2hop_543 |
| Answered an unanswerable question | 0 | |
| Data problem | 2 | qa_145_2hop_559_rand, qa_74_3hop_116 |
| Evaluation error | 1 | qa_273_2hop_431 |
| Ambiguous question | 0 | |

판정(두 분류가 달랐던 문항):
- qa_14_3hop_58_rand, qa_215_2hop_820_rand: 정답 조문 페이지는 컨텍스트에 있었지만, 답에 필요한 문장이 든 청크는 없었다(qa_14는 산지관리법 시행령 39조 ③이 후보 15위, qa_215는 공직선거법 59조 본문 청크가 후보 밖). 페이지 기준으로는 "답 불완전"이지만 고칠 곳은 검색이므로 검색 누락으로 셌다.
- qa_74_3hop_116: 데이터 문제. 참조 답은 출국 신고 위반에 "1년 이하 징역 또는 500만원 이하 벌금"(50조)을 들지만, 코퍼스에서 43조의2 신고 위반은 52조 ①의 "300만원 이하의 과태료"다. 50조도 후보 밖이다.
- qa_145_2hop_559_rand: 데이터 문제. 질문은 일반 "주식회사" 이사회를 묻는데 정답 조문은 신용보증기금법 15조의2(기금의 이사회)다. 상법은 코퍼스에 없어 거절이 타당하다.
- qa_273_2hop_431: 평가 오류로 본다(다툼 있음). 답은 103조·104조로 두 계약 모두 무효라고 말했고, judge는 각 계약에 결론을 붙이지 않았다고 1점을 줬다. "답 불완전"으로 볼 수도 있다.

겹치는 표시(버킷과 별개, `docs/ONTOLOGY.md` §6):
- 거절: 28문항 중 17문항이 거절이다. 검색 누락 16문항 중 8문항은 정답의 일부가 컨텍스트에 있었는데도 전체를 거절했다(qa_125_2hop_226, qa_26_2hop_104_rand, qa_602_2hop_910, qa_102_3hop_175, qa_352_3hop_554, qa_366_3hop_580, qa_493_3hop_773, qa_550_3hop_837). 과잉 거절 5문항과 합치면 13문항이다.
- Hop missed(정답 조문 일부만 컨텍스트에): 13문항(qa_125, qa_421, qa_102_3hop_175, qa_209, qa_366, qa_493, qa_26, qa_602, qa_653, qa_352, qa_550, qa_608, qa_74; 처음에 qa_74를 빠뜨려 12로 적음).
- Link not followed(빠진 조문과 들어온 조문 사이에 본문의 명시적 참조가 있음): 4문항. qa_26_2hop_104_rand(185조 "제177조의 규정을 위반한 자"), qa_102_3hop_175(형법 229조 "제225조 내지 제228조의 죄에 의하여 만들어진"), qa_352_3hop_554(47조 "제26조제1항을 위반한 자"), qa_608_3hop_919(퇴직급여법 2조 "「근로기준법」 제2조제1항제6호에 따른 평균임금"). 앞의 셋은 빠진 벌칙 조문이 들어온 조문을 가리키는 역방향 참조다. dev의 다중 조문 58문항 전체에서 정답 조문 사이에 명시적 참조가 있는 문항은 13문항(22%)이고, 그중 8문항은 k10이 이미 완전히 맞혔다(`scratch/tools/links.py`, 정규식 근사).
- Parametric answer(closed-book 완전 정답, 카드 002): 10문항(qa_104_3hop_182, qa_125_2hop_226, qa_244_2hop_400, qa_273_2hop_431, qa_2_1hop_4, qa_366_3hop_580, qa_368_2hop_584, qa_493_3hop_773, qa_602_2hop_910, qa_62_1hop_94). 답할 수 있는 dev 98문항 전체로는 42문항이다.
- 청크 경계: 답에 필요한 문장이 조문의 다른 청크에 있거나 청크 경계에서 잘린 경우가 있다(qa_14, qa_215, qa_102_2hop_400_rand의 "3. 오존(O3)"가 두 청크에 걸침).

Bottleneck chosen for step 6: **검색 누락(두 버킷 합계 16 = 후보 안 8 + 후보 밖 8)**. 두 버킷이 각각 8로 가장 크다. 고칠 수단이 갈린다:
- 후보 안 8문항: k는 비용 상한(1.497배)에 닿아 더 늘릴 수 없다. 같은 청크 수 안에서 순서를 바꾸는 재순위화나 이웃 확장이 대상이다. 조 단위 문맥(PLAN 카드, H1)은 청크 경계 3문항을 겨냥하지만 비용 때문에 맞지 않는다: 지금의 10개 청크(평균 2,491자, 조문 약 9개)를 조 전체로 넓히면 평균 5,876자로 질문당 비용이 베이스라인의 약 2.5배가 되고, 상한 1.5배 안에는 조문이 약 4개만 들어가 다중 조문 질문에 불리하다(베이스라인 토큰 단가로 추정, 정답 라벨은 쓰지 않음).
- 후보 밖 8문항: 4문항(qa_244, qa_653, qa_550, qa_608)은 정답 조문이 다른 법령에 있는 복합 질문이라 질문 분해(7단계)가 맞고, 명시적 참조로 닿는 문항은 3문항(qa_26과 qa_352는 역방향, qa_608은 다른 법령으로 가는 정방향)이다. 질문 분해는 질문마다 모델 호출이 하나 늘어 약 2.1배로 추정되므로 상한을 넘는다: 7단계 비교 대상으로 측정할 수는 있어도 기준 안에서 채택할 수는 없다.
- 규칙 기반 그래프의 상한: "Link not followed"는 4문항으로 노이즈 7보다 작다. 그래프 카드(H2)는 dev에서 노이즈를 넘는 개선을 보이기 어렵다(H2의 예측과 같은 방향). 그래프 카드를 만든다면 링크를 양방향(역참조 포함)으로 따라가야 4문항을 모두 덮는다.
- 과잉 거절(5 + 겹침 8)은 답변 단계 문제다. 프롬프트를 바꾸는 카드는 PLAN §3.2에 계획되어 있지 않으므로, 하려면 먼저 PLAN §3.2와 `docs/WORKFLOW.md` Project deviations에 넣어야 한다(소유자 결정).

## 6. Experiments

### 6.0 Ontology and extraction track

`docs/ONTOLOGY.md` §9의 순서대로 적는다.

- 2026-12-15: §5가 그래프로 고칠 수 있는 버킷을 이름 붙였다: "Link not followed" 4문항(qa_26_2hop_104_rand, qa_102_3hop_175, qa_352_3hop_554, qa_608_3hop_919). 노이즈 7보다 작다.
- 2026-12-15: 온톨로지 v1(`ontology/v1.yaml`, 이유와 한계는 `ontology/CHANGELOG.md`). 클래스 2개(법령, 조), 관계 5개(포함, 참조, 준용, 에도 불구하고, 법령 인용). 코퍼스 본문과 dev triage만 보고 만들었다. 오프라인 점검(모델 호출 없음): 조 머리 8,250개를 모두 찾았고 조 번호가 `corpus/page_map.tsv`와 모두 같다. 조와 조 사이 링크 11,272개 중 7,127개가 코퍼스 안의 조를 가리킨다.
- 추출 파일럿: 규칙 기반 그래프(카드 005)는 모델로 추출하지 않으므로 해당 없음. LLM 추출 카드 전에 한다(아래).
- 구축 예산(카드 005): LLM 호출 0. 그래프 설정은 인덱스 키가 달라 청크 12,954개를 다시 임베딩하므로 약 $0.47(`229d294c8f` 구축 때 $0.4706). PLAN §5의 임베딩 $1 안팎 안이다. 소유자는 카드 순서에 동의했고(§0), 이 금액을 따로 확인받지는 않았다.
- 2026-12-15: 설계 점검에서 나온 시스템 변경. 그래프 확장은 먼저 시드 조문의 나머지 청크를 더한 뒤에 링크를 따라간다. `dev_001_k10`의 상위 7개 청크로 세어 보니 119문항 중 71문항에서 이 나머지 청크가 자리 3개를 모두 채워 링크를 하나도 따라가지 못한다(정답 라벨은 쓰지 않음). 템플릿에 `expansion.seed_rest`(기본 true)를 더하고 여기로 복사했다. 카드 005는 false를 쓴다.

- 2026-12-15: 추출 파일럿 준비(아직 실행하지 않음, 모델 호출 0). 기준 제안과 라벨링 방법은 `report/PILOT_EXTRACT.md`, 온톨로지는 `ontology/v2.yaml`(v1 + 규율 대상, 정의어), 설정은 `configs/pilot-extract-open.yaml`과 `configs/pilot-extract-ontology.yaml`, 라벨 시트와 채점은 `scripts/pilot_audit.py`.
- 2026-12-15: 준비 중에 찾아 템플릿에서 고친 것 두 가지(`graph_extract.py`). 첫째, 시스템 프롬프트의 `{ontology}`가 채워지지 않아 온톨로지가 모델에 전달되지 않았다. 그대로 실행했다면 두 방식의 비교가 무의미했다. 둘째, 조문의 두 번째 이후 청크(전체의 36%)는 어느 조문인지 적혀 있지 않아 관계의 주어를 알 수 없었다. 이제 프롬프트에 `{unit}`으로 조문 이름을 넘긴다. 이전에 이 코드를 쓴 실행은 없다.
- 2026-12-15: 추출 파일럿 1차 실행(302회, $0.2576, 실패 0). 라벨링 전에 두 방식 모두의 프롬프트 결함을 찾아 멈췄다: 조문 이름에 프롬프트 문구 `Passage of`가 붙고(A 11개, B 21개 관계), 항 번호가 붙은 조문 이름이 조문과 합쳐지지 않는다. 비용은 표준가로 기준 4에 미달(상한 합계 $23.76 > $21), Batch 가격으로는 충족($11.88). 수치와 근거는 `report/PILOT_EXTRACT.md` §7. 프롬프트를 고쳐 다시 추출할지, 감사 청크를 늘릴지는 소유자 결정 대기.
- 2026-12-16: 추출 파일럿 2차 실행(302회, $0.2462, 실패 0). 프롬프트 v3과 `ontology/v3.yaml`(항·호를 조문에 합침). 찾은 결함은 사라졌고(A의 항 번호 22개만 남음), B의 조문 참조 58개 중 55개가 규칙 v1과 같다. 비용은 표준가로 기준 4에 미달(상한 합계 $22.89 > $21), Batch 가격으로는 충족($11.45). 소유자의 1단계 라벨 대기(`report/PILOT_EXTRACT.md` §7.4).
- 2026-12-16: 파일럿 감사 1단계 채점(관계 121개, Claude 라벨). 정밀도는 스키마 없음 0.734, 온톨로지 0.833, 모델만 뽑을 수 있는 관계 0.767이고, 미리 정한 규칙으로는 정해지지 않아 2단계가 필요하다. 애매한 10개를 맞음으로 바꿔도 같다. 다만 Sonnet 라벨만 쓰면 통과라, 결론이 라벨 기준에 달려 있다(`report/PILOT_EXTRACT.md` §7.5).
- 본 구축 전에 풀어야 할 것: 추출한 그래프에서 "형법 제225조" 같은 조문 노드의 출처는 그 조문을 인용한 청크까지 포함하고, 그 조문 자신의 청크는 거기서 관계가 뽑혔을 때만 들어간다. 본 구축을 하게 되면 카드 전에 정한다.

### 6.1 Experiment table

| Card | Experiment | Change | Proxy / score vs compare_to | Gates | Decision | Date |
|---|---|---|---|---|---|---|
| 001 | `dev_001_k10` | `retrieval.k` 5 → 10 | target_recall 0.808 → 0.905 (+21/−0); 점수 0.685 → 0.811 (+22/−2, 95% CI [0.071, 0.185]), 비용 1.497배 | 통과 (순증 21, headroom 20, 노이즈 7) | 채택 (henry, 2026-12-15) | 2026-12-15 |
| 002 | `dev_002_closed_book` | 검색 없음(`closed_book`), 대조군 | 점수 0.811 → 0.496 (+14/−58, 95% CI [−0.424, −0.206]); 답할 수 있는 98문항 중 완전 정답 42; 답변 불가 21문항 중 18문항에 답함 | n/a (답변 단계 변경) | 대조군, 채택 안 함 (henry, 2026-12-15) | 2026-12-15 |
| 003 | `dev_003_answer_partial` | 답변 프롬프트 v1 → v2 (부분 답 허용, 거절 완화) | 점수 0.811 → 0.840 (+13/−8, 순증 5 < 노이즈 7, 95% CI [−0.013, 0.071]); 비용 $0.000986 (상한 초과); 답변 불가 21/21 거절 | n/a (답변 단계 변경) | 기준 미달, reject (henry, 2026-12-15) | 2026-12-15 |
| 004 | `dev_004_neighbors_retrieval` | 청크 10개 중 3개를 이웃 청크로 (k 7 + 3), 비그래프 대조군 | target_recall 0.905 → 0.896 (+2/−4) | 미통과 (순증 −2, headroom −2, 노이즈 7) | 게이트에서 중단, reject. 그래프 대조군으로 설정 유지 | 2026-12-15 |
| 005 | `dev_005_graph_rules_retrieval` (참고 `dev_005_graph_rules_ppr_retrieval`) | 청크 10개 중 3개를 명시적 참조로 이어진 조문으로 (k 7 + 3, 규칙 기반 그래프, 온톨로지 v1) | target_recall 0.905 → 0.896 (+3/−5); 이웃 대조군 004와 차이 0.000 (+1/−1); PPR 0.898 | 미통과 (순증 −2, headroom −1, 노이즈 7) | 게이트에서 중단, reject. H2의 예측과 같은 방향; 링크 하나로 닿는 문항이 7개뿐 | 2026-12-15 |
| 006 | `dev_006_decompose` | 청크 10개 중 3개를 하위 질문의 검색 결과로 (k 7 + 3, 질문마다 모델 호출 1회 추가), 7단계 비교 대상 | target_recall 0.905 → 0.934 (+9/−2); 그래프 005보다 +8/−0 (95% CI [0.014, 0.065]); 점수 0.811 → 0.824 (+10/−8, 95% CI [−0.038, 0.063]); 비용 1.73배, p90 4.68초 (상한 4.04초 초과) | n/a (검색 중 모델 호출) | 기준 미달, reject. 비교 대상으로 설정 유지 | 2026-12-15 |

### 6.2 Adopted chain

The last row is what new cards build on (`base:` this config, `compare_to:` this experiment).

| Order | Card | Config | Experiment | Adopted by (name, date) |
|---|---|---|---|---|
| 0 | baseline | `configs/baseline.yaml` | `dev_000_baseline` | |
| 1 | 001 k 5 → 10 | `configs/001-k10.yaml` | `dev_001_k10` | henry, 2026-12-15 |

## 7. Added structure

소유자가 §0에서 정한 순서에 따라 6단계 승인 전에 비교 카드(006)로 실행했다. 채택한 구조는 없다.

- **Triage**: 채택 체인이 `dev_001_k10` 그대로이므로 §5의 triage가 조정된 체인의 triage다. 근거는 다른 법령의 조문이 필요한 복합 질문 4문항(qa_244_2hop_400, qa_653_2hop_987, qa_550_3hop_837, qa_608_3hop_919)과 H6이다.
- **구조**: 모델이 질문을 하위 질문 최대 3개로 나누고, 각 하위 질문을 검색해 원래 질문의 상위 7개 뒤에 최대 3개를 더한다. 하위 질문은 검색만 읽고, 답변 단계는 원래 질문과 청크만 본다.
- **같은 자리 3개를 채우는 방법 비교**(답할 수 있는 dev 98문항, target_recall): 검색 8~10위 0.905, 이웃 0.896, 규칙 기반 그래프 0.896, 하위 질문 0.934. 하위 질문이 그래프보다 +8/−0으로 노이즈 7보다 크다.
- **귀속**: 하위 질문으로만 들어온 정답 조문이 12문항에 있다. 겨냥한 4문항 중 3문항에서 빠진 조문이 들어왔지만(qa_244, qa_550, qa_608) 점수가 오른 문항은 없다: 둘은 거절, 하나는 부분 답 그대로다.
- **점수**: 0.811 → 0.824, 순증 2로 노이즈 안이다. 정답 조문이 모두 들어와 있는데도 완전히 맞히지 못한 문항이 13에서 16으로 늘었다. 남은 병목은 검색보다 답변 단계 쪽으로 옮겨 갔다(카드 006 §7).

## 8. Final test

### 8.1 Configs committed before the first test run

| Run | Config | Commit | Why this system |
|---|---|---|---|
| T1 | | | |

### 8.2 Results
_Pointer to EVALUATION.md. Whether test was seen more than once, and why._

## 9. Incidents

One entry per thing that broke: what happened, how it was found, how it was fixed, what would have caught it earlier.

- _YYYY-MM-DD: …_

## 10. LLM call ledger

Every batch of model calls, so total cost and call counts can be audited.

| Date | Experiment / task | Answer calls | Judge calls | Embedding calls | USD | Cumulative calls |
|---|---|---|---|---|---|---|
| 2026-12-15 | 베이스라인 인덱스 구축 (`229d294c8f`) | 0 | 0 | 12,954 | 0.4706 | 12,954 |
| 2026-12-15 | `dev_000_baseline` smoke + dev 119 실행·채점 (질의 임베딩 120회 포함) | 120 | 119 | 120 | 0.2109 | 13,313 |
| 2026-12-15 | 노이즈 (a) `dev_000_baseline_r2` 실행·채점 | 119 | 119 | 119 | 0.2099 | 13,670 |
| 2026-12-15 | 노이즈 (b) `dev_000_baseline__regrade1` 재채점 | 0 | 119 | 0 | 0.1352 | 13,789 |
| 2026-12-15 | 카드 001 `dev_001_k10_retrieval` + `dev_001_k10` (smoke 1 포함) 실행·채점 | 120 | 119 | 239 | 0.2530 | 14,267 |
| 2026-12-15 | 카드 002 `dev_002_closed_book` (smoke 1 포함) 실행·채점 | 120 | 119 | 0 | 0.1864 | 14,506 |
| 2026-12-15 | 카드 003 `dev_003_answer_partial` (smoke 1 포함) 실행·채점 | 120 | 119 | 120 | 0.2566 | 14,865 |
| 2026-12-15 | 카드 004 `dev_004_neighbors_retrieval` + smoke 1 | 1 | 0 | 120 | 0.0049 | 14,986 |
| 2026-12-15 | 카드 005 그래프 인덱스 구축 (`157140d574`) | 0 | 0 | 12,954 | 0.4706 | 27,940 |
| 2026-12-15 | 카드 005 `dev_005_graph_rules_retrieval`, `dev_005_graph_rules_ppr_retrieval` + smoke 1 | 1 | 0 | 239 | 0.0082 | 28,180 |
| 2026-12-15 | 카드 006 `dev_006_decompose` (smoke 1 포함) 실행·채점. 답변 호출에 분해 120회 포함 | 240 | 119 | 355 | 0.2673 | 28,894 |
| 2026-12-15 | 추출 파일럿 1차 `pilot_open_v1`, `pilot_onto_v1` (smoke 2 포함). 추출 호출 302회를 답변 열에 적음 | 302 | 0 | 0 | 0.2576 | 29,196 |
| 2026-12-16 | 추출 파일럿 2차 `pilot_open_v2`, `pilot_onto_v2` (smoke 2 포함) | 302 | 0 | 0 | 0.2462 | 29,498 |
