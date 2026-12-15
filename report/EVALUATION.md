<!--
GUIDE: Final evaluation. Written after step 8; a reader should get the conclusion and its evidence from this
document alone.
- The process and how decisions were reached are in PROCESS.md; link there.
- Every number states its question count and split. Numbers used to pick a setup are dev values; say so.
- Do not give means alone: give paired counts (better / worse / same) and a 95% CI. A difference smaller than
  the noise (PROCESS.md §3) is not a difference.
- Every sentence that says "why" carries the question IDs and data it rests on (cited chunks, retrieval metrics).
- Put cost (time, tokens, LLM calls) next to accuracy.
- Separate untested improvement ideas from tried ideas that did not help.
Keep guide comment in place after filling in.
-->

# Evaluation

Process and decisions: [PROCESS.md](PROCESS.md). All numbers are test (n = _N_) unless marked dev.

## 1. Result in one table

| System | Config | Score | Fully correct | Status match | USD/question | p90 s |
|---|---|---|---|---|---|---|
| T1 | | | | | | |

## 2. What the differences are

| Comparison | Better / worse / same | Mean diff | 95% CI | Noise |
|---|---|---|---|---|
| T2 vs T1 | | | | |

## 3. Which changes mattered

_From the dev cards' paired results (not extra test runs): change, effect, cost, card._

## 4. What did not work, and why

_Tried ideas with no effect, each with the question IDs that show why._

## 5. Remaining failures

_Counts per bucket on test, with question IDs; what would be needed to fix them._

## 6. Ideas not tested

_Clearly separated from section 4._

## 7. Limitations

- 골든셋의 데이터 문제 2문항(dev). `qa_74_3hop_116`은 참조 답이 코퍼스의 조문과 다르고(43조의2 위반은 52조 ①의 300만원 이하 과태료인데 50조의 징역·벌금을 답으로 둠), `qa_145_2hop_559_rand`는 일반 주식회사를 물으면서 정답 조문이 신용보증기금법 15조의2다(`PROCESS.md` §5). 골든셋은 고치지 않았다(소유자 결정, 2026-12-15). dev의 틀린 문항을 보다가 찾은 오류라서, dev만 고치면 한쪽만 유리해지고 기존 비교도 다시 맞춰야 하기 때문이다. 같은 종류의 오류가 test에도 있을 수 있지만 확인하지 않았다. 대신 두 문항을 뺀 점수를 함께 싣는다:

  | dev 실험 | 점수 (119) | 두 문항 제외 (117) | 두 문항의 점수 (qa_74 / qa_145, 2점 만점) |
  |---|---|---|---|
  | `dev_000_baseline` | 0.685 | 0.697 | 0 / 0 |
  | `dev_000_baseline_r2` | 0.706 | 0.718 | 0 / 0 |
  | `dev_001_k10` (채택) | 0.811 | 0.825 | 0 / 0 |
  | `dev_002_closed_book` | 0.496 | 0.500 | 1 / 0 |
  | `dev_003_answer_partial` | 0.840 | 0.850 | 1 / 0 |
  | `dev_006_decompose` | 0.824 | 0.838 | 0 / 0 |

  | dev 비교 | 119문항 | 두 문항 제외 (117) |
  |---|---|---|
  | `dev_000_baseline` → `dev_001_k10` | +22 / −2, 95% CI [0.071, 0.185] | +22 / −2, [0.073, 0.188] |
  | `dev_001_k10` → `dev_002_closed_book` | +14 / −58, [−0.424, −0.206] | +13 / −58, [−0.432, −0.214] |
  | `dev_001_k10` → `dev_003_answer_partial` | +13 / −8, [−0.013, 0.071] | +12 / −8, [−0.017, 0.068] |
  | `dev_001_k10` → `dev_006_decompose` | +10 / −8, [−0.038, 0.063] | +10 / −8, [−0.038, 0.064] |

  두 문항을 빼도 카드의 판정은 하나도 바뀌지 않는다.
- Noise: _…_
- Dev size: _…_
- Judge reliability: _10 graded answers read by hand, N disagreements_
- _Structure effect measured on improved retrieval only; test seen more than once?_
