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

Current step: 4. proxy (2026-12-15). Best known setup on `main`: `configs/001-k10.yaml`, `dev_001_k10` (dev 119, correctness_mean 0.811). Next: 4단계 확인, 5단계 triage(`dev_001_k10` 기준), closed-book 대조군 카드.

Add or update your row before you start, and commit and push it so teammates see it. Do not take work someone else holds. Mark finished work `done` and record the result in the section below.

| Task | Step | Owner (GitHub) | Status | Branch / PR | Updated |
|---|---|---|---|---|---|
| 1단계 데이터: `corpus/pages.jsonl`, 골든셋 194+40, dev/test 분할 | 1 | MumuKim0212 | done | `main` | 2026-12-15 |
| 2단계 베이스라인: 인덱스 구축, dev 실행·채점·평가 | 2 | MumuKim0212 | done | `main` | 2026-12-15 |
| 3단계 노이즈: 베이스라인 재실행, 재채점 | 3 | MumuKim0212 | done | `main` | 2026-12-15 |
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

| Bucket | n | Question IDs |
|---|---|---|
| Retrieval miss, gold in the pool | | |
| Retrieval miss, gold not in the pool | | |
| Evidence present, answer incomplete | | |
| Over-abstention | | |
| Answered an unanswerable question | | |
| Data problem | | |
| Evaluation error | | |
| Ambiguous question | | |

예비 분류(코드로만 나눔, 문항을 읽은 triage는 아직 아님, 2026-12-15): `dev_000_baseline`에서 완전 정답이 아닌 43문항. 조문이 여러 개인 질문은 `page_hit` 대신 정답 조문 전부를 기준으로 나눴다.

- 빠진 조문이 모두 후보 20개 안에 있음 23: qa_102_3hop_175, qa_104_3hop_182, qa_125_2hop_226, qa_136_2hop_523_rand, qa_14_3hop_58_rand, qa_202_2hop_350, qa_209_3hop_360, qa_215_2hop_820_rand, qa_242_3hop_399, qa_279_3hop_1064_rand, qa_299_2hop_473, qa_366_3hop_580, qa_368_2hop_584, qa_401_2hop_619, qa_406_2hop_622, qa_421_2hop_650, qa_450_2hop_717, qa_493_3hop_773, qa_55_1hop_83, qa_5_2hop_8, qa_62_1hop_94, qa_633_2hop_954, qa_644_2hop_973
- 빠진 조문 중 후보 20개에도 없는 것이 있음 8: qa_244_2hop_400, qa_26_2hop_104_rand, qa_352_3hop_554, qa_550_3hop_837, qa_602_2hop_910, qa_608_3hop_919, qa_653_2hop_987, qa_74_3hop_116
- 정답 조문이 모두 컨텍스트에 있는데 거절 5: qa_145_2hop_559_rand, qa_192_2hop_334, qa_250_2hop_955_rand, qa_344_2hop_543, qa_49_2hop_75
- 정답 조문이 모두 컨텍스트에 있는데 답이 불완전 7: qa_102_2hop_400_rand, qa_180_2hop_689_rand, qa_240_2hop_916_rand, qa_2_1hop_4, qa_422_3hop_653, qa_80_1hop_125, qa_85_1hop_135

Bottleneck chosen for step 6: _bucket, and why_

## 6. Experiments

### 6.1 Experiment table

| Card | Experiment | Change | Proxy / score vs compare_to | Gates | Decision | Date |
|---|---|---|---|---|---|---|
| 001 | `dev_001_k10` | `retrieval.k` 5 → 10 | target_recall 0.808 → 0.905 (+21/−0); 점수 0.685 → 0.811 (+22/−2, 95% CI [0.071, 0.185]), 비용 1.497배 | 통과 (순증 21, headroom 20, 노이즈 7) | 채택 (henry, 2026-12-15) | 2026-12-15 |

### 6.2 Adopted chain

The last row is what new cards build on (`base:` this config, `compare_to:` this experiment).

| Order | Card | Config | Experiment | Adopted by (name, date) |
|---|---|---|---|---|
| 0 | baseline | `configs/baseline.yaml` | `dev_000_baseline` | |
| 1 | 001 k 5 → 10 | `configs/001-k10.yaml` | `dev_001_k10` | henry, 2026-12-15 |

## 7. Added structure

_Triage redone on the tuned chain, the structure and who reads each of its outputs, attribution numbers._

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
