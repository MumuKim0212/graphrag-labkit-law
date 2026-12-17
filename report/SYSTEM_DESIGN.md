<!--
GUIDE: Only for a system with structure beyond retrieve-then-answer (an agent, a reranker chain, query
rewriting). Documents each node's role, the flow and branches, and the stop conditions.
- Keep it in sync with the code. After implementation, replace the draft diagram with the one generated from the
  code (e.g. a graph library's mermaid export) and list what changed from the draft in section 4.
- Changing the node set needs a reason in PROCESS.md §7: which failure bucket and which question IDs.
- For every node, write who reads its output (docs/steps/07-structure.md).
Keep guide comment in place after filling in.
-->

# 시스템 설계

최종 시스템(k 10)은 검색하고 답하는 한 단계 구조다. §1~§4는 첫 test에서 비교한 다섯 시스템(`PROCESS.md` §8.1)의 단계와, 구조를 더한 두 시스템(그래프, 질문 분해)이 무엇을 바꾸는지 적는다. 카드 008에서 달라진 것은 §5에 있다. 코드는 `src/graphrag_ko/system.py`와 `graph_retrieve.py`다.

## 1. 단계

| 단계 | 하는 일 | 읽는 것 | 출력을 쓰는 곳 | 쓰는 시스템 |
|---|---|---|---|---|
| 검색 | kiwi BM25와 임베딩 검색을 RRF로 합쳐 후보 20개를 만들고 상위 k개를 고름. 질의 임베딩 1회 | 질문 | 답변, 그래프 확장, 질문 분해의 첫 부분 | T1 (k 5), T2 (k 10), T3 (k 7), T4 (7개) |
| 그래프 확장 | 검색된 청크의 조문에서 명시적 참조(에도 불구하고 → 준용 → 참조)를 양방향으로 한 번 따라가 청크를 최대 3개 더함. 모델 호출 없음 | 검색된 청크 7개, 규칙 기반 그래프(`ontology/v1.yaml`) | 답변 | T3 |
| 질문 분해 | 질문을 하위 질문 최대 3개로 나눔. 모델 호출 1회 | 질문 | 하위 질문 검색만. 답변 단계에는 넘기지 않음 | T4 |
| 하위 질문 검색 | 하위 질문마다 같은 검색을 하고, 순위대로 번갈아 새 청크를 더해 모두 10개까지 채움 | 하위 질문 | 답변 | T4 |
| 답변 | 근거가 되는 청크만 써서 답하거나 거절함. 모델 호출 1회 | 원래 질문, 청크 최대 10개(T1은 5개) | 사용자, 채점 | T1–T4 |
| 검색 없는 답변 | 청크 없이 모델의 지식만으로 답함. 모델 호출 1회 | 질문 | 채점 | T5 |

답변 모델과 프롬프트는 T1–T4가 같다(`gemini-3.5-flash-lite`, `prompts/answer_v1.md`). T5는 프롬프트만 다르다(`prompts/closed_book_v1.md`).

## 2. 흐름

```mermaid
flowchart TD
    Q[질문] --> S[검색: BM25 + 임베딩, RRF]
    S -->|"T1: 상위 5개 / T2: 상위 10개"| A[답변]
    S -->|"T3: 상위 7개"| G[그래프 확장: 참조 조문의 청크 최대 3개]
    G -->|"최대 10개"| A
    S -->|"T4: 상위 7개"| M[하위 질문 검색 결과와 합치기: 최대 10개]
    Q -->|T4| D[질문 분해: 하위 질문 최대 3개]
    D --> DS[하위 질문마다 검색]
    DS --> M
    M --> A
    Q -->|T5| C[검색 없는 답변]
```

T2, T3, T4는 모두 최대 10개 청크를 답변 단계에 넘긴다. T3와 T4는 T2의 8~10위 자리 3개를 다른 방법으로 채운 것이라, 점수 차이는 그 3개를 고르는 방법에서 나온다.

## 3. 분기와 종료 조건

- 반복이나 재검색은 없다. 모든 시스템이 질문마다 한 번 답하고 끝난다.
- 거절: 답변 모델이 청크에 답이 없다고 판단하면 정해진 문장으로 거절하고 출처를 비운다.
- 그래프 확장: 따라갈 링크나 새 청크가 없으면 더하지 않는다. 이때 청크는 10개보다 적다. 코퍼스에 없는 조문은 시드로도, 이어진 조문으로도 쓰지 않는다.
- 질문 분해: 응답을 읽을 수 없거나 하위 질문이 없으면 원래 질문의 상위 7개만으로 답한다(`steps.decompose.fallback`에 이유를 남김). dev 119문항에서는 한 번도 없었다.

## 4. 초안에서 바뀐 것

- 그래프 확장은 원래 검색된 조문의 나머지 청크부터 채웠다. 그러면 dev 119문항 중 71문항에서 링크를 하나도 따라가지 못해, 나머지 청크를 더하지 않도록 했다(`seed_rest: false`, `PROCESS.md` §6.0).
- 카드 005 실행 뒤, 코퍼스에 없는 조문을 확장에서 뺐다. 기록된 검색 결과로 다시 계산하면 dev의 target_recall은 그대로다(카드 005 §7).

## 5. 카드 008에서 달라진 것

조문을 이어야 하는 새 질문 50개의 비교(`EVALUATION.md` §8)에서도 단계와 흐름은 §1~§3과 같다. 바뀐 것은 설정 세 가지이고, 최종 시스템(k 10)에는 적용하지 않았다.

| 바뀐 것 | 첫 test | 카드 008 | 이유 |
|---|---|---|---|
| 답변에 넘기는 청크 수 | 10개 (k 10, 그래프 7 + 3, 질문 분해 7 + 3) | 주 비교는 13개 (k 13, 그래프 10 + 3, 질문 분해 10 + 3). 첫 test와 같은 모양의 k 10, 그래프 7 + 3도 함께 실행 | 검색 8~10위를 버리지 않고 그래프 청크를 더하면 어떤지 보려고. 같은 13개를 검색만으로 채운 k 13과 비교한다 |
| 온톨로지 | `ontology/v1.yaml` | `ontology/v4.yaml` | 다른 법의 조문 나열, 범위, "법 제N조"를 연결한다. 다른 법으로 가는 링크가 416개에서 919개로 늘었다 |
| 조문 표시 | 법령 안의 순번 (p.41) | 실제 조문 번호 (제26조) | 답이 순번을 조문 번호로 적은 오류가 있었다 (`EVALUATION.md` §5). 검색 없는 답변을 뺀 모든 시스템에 똑같이 켰다 |

**링크를 고르는 방법은 그대로다.** 검색된 조문마다 링크를 하나만 따라가고(`fan_out: 1`), 어느 링크인지는 관계 종류(에도 불구하고 → 준용 → 참조)와 이름 순서로 정한다. 질문의 내용은 보지 않는다. 벌칙 질문 6개에서 필요한 조문이 링크 하나 거리에 있었는데 가져오지 못한 것이 이 때문이다.
