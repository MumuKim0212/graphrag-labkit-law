# Experiment results

Generated 2026-12-15T16:42:10 by `labkit report`. Numbers in parentheses are the difference from the comparison baseline (compare_to).

| Experiment | Card | Changed | Index | n | Score | Fully correct | Status match | Citation on target | page_hit@5 | evid@5 | gold@5 | USD/question | Tokens/question | LLM calls/question | p50 s | p90 s | Cost USD | Compared to |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev_000_baseline | – | baseline config | 229d294c8f | 119 | 0.685 | 63.9% | 74.8% | 68.4% | 0.969 | 0.693 | 1.57 | 0.00063 | 1512 | 1.00 | 1.50 | 2.02 | 0.0755 | dev_000_baseline |
| dev_000_baseline_r2 | – | baseline config | 229d294c8f | 119 | 0.706 (+0.021) | 67.2% (+3.4%) | 74.8% | 68.4% | 0.969 | 0.693 | 1.57 | 0.00063 (+0.00000) | 1513 (+1) | 1.00 | 1.44 (-0.07) | 1.93 (-0.09) | 0.0749 | dev_000_baseline |
| dev_001_k10 | experiments/001-k10.md | retrieval.k: 5 → 10 | 229d294c8f | 119 | 0.811 (+0.126) | 76.5% (+12.6%) | 85.7% (+10.9%) | 82.7% (+14.3%) | 0.969 | 0.693 | 1.57 | 0.00094 (+0.00031) | 2409 (+897) | 1.00 | 1.48 (-0.03) | 1.96 (-0.05) | 0.1128 | dev_000_baseline |
| dev_001_k10_retrieval | experiments/001-k10.md | retrieval.k: 5 → 10 | 229d294c8f | 119 | – | – | – | – | 0.969 | 0.693 | 1.57 | 0.00003 | 149 | 0.00 | 0.77 | 1.08 | 0.0035 | dev_000_baseline ⚠ retrieval-only against an answer run (or the reverse): only the metrics columns show a difference |
| dev_002_closed_book | experiments/002-closed-book.md | answer.prompt: prompts/answer_v1.md → prompts/closed_book_v1.md, retrieval.k: 5 → 10, system: hybrid → closed_book | 229d294c8f | 119 | 0.496 (-0.315) | 38.7% (-37.8%) | 82.3% (-3.4%) | 0.0% (-82.7%) | 0.000 (-0.969) | 0.000 (-0.693) | 0.00 (-1.57) | 0.00038 (-0.00056) | 428 (-1981) | 1.00 | 1.10 (-0.38) | 1.36 (-0.61) | 0.0455 | dev_001_k10 |
| dev_003_answer_partial | experiments/003-answer-partial.md | answer.prompt: prompts/answer_v1.md → prompts/answer_v2.md, retrieval.k: 5 → 10 | 229d294c8f | 119 | 0.840 (+0.029) | 74.0% (-2.5%) | 95.0% (+9.3%) | 93.9% (+11.2%) | 0.969 | 0.693 | 1.57 | 0.00099 (+0.00005) | 2526 (+116) | 1.00 | 1.77 (+0.29) | 2.14 (+0.17) | 0.1188 | dev_001_k10 |
