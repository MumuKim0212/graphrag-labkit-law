# graphrag-labkit-law

English | [한국어](docs/README.ko.md)

**Does a graph help a RAG system answer questions about Korean statutes?** This project builds a system that answers
from 8,250 articles of 63 Korean laws and decrees and refuses when they hold no answer, adds a graph of the references
between articles, and measures what the graph changes. It is run through the eight-step experiment workflow of
[rag-labkit](https://github.com/MumuKim0212/rag-labkit): a baseline, measured noise, one change per experiment card,
and a test split opened once.

## Findings

- **The only change with a confirmed gain is retrieving 10 chunks instead of 5**: the score rose from 0.683 to 0.800.
- **On general questions the graph lowered the score**, from 0.800 to 0.743 with the same 10 chunks. The verdict is
  borderline: the interval ends close to 0.
- **On questions that need linked articles, no difference was confirmed.** The graph scored 0.080 higher, but the interval
  includes 0.

| Comparison | Questions | Score | Difference (95% CI) | Better / worse |
|---|---|---|---|---|
| 5 → 10 chunks | first test, 115 | 0.683 → **0.800** | +0.117 [+0.061, +0.178] | 21 / 4 |
| Plain retrieval → graph, both 10 chunks | first test, 115 | 0.800 → 0.743 | −0.057 [−0.109, −0.004] | 6 / 16 |
| Plain retrieval → graph, both 13 chunks | new linked questions, 50 | 0.630 → 0.710 | +0.080 [−0.020, +0.180] | 9 / 2 |

The score is the mean of an LLM judge's grades (0-2) divided by 2. The two question sets differ in difficulty and
settings, so their scores are not compared with each other.

## Why

This analysis was made after the results were seen and was not used for any verdict.

- **Few questions had room for the graph.** In the first test retrieval missed an article in 16 questions, and in only 2 of
  them was a missing article one link away from a retrieved one.
- **The graph's chunks displaced useful ones.** In 6 of the 16 questions that got worse, the graph had dropped a chunk at
  ranks 8-10 that plain retrieval cited.
- **Links were not chosen by the question.** In 6 of the new questions about penalties the needed article was one link
  away, and the graph fetched none of them.

## How the comparison was kept fair

- **The rules came first.** The primary comparison and the rule for "raises / lowers / no difference confirmed" were
  committed before each test.
- **One run per system on test.** Settings were chosen on 119 dev questions only, and the final system did not change after
  the test. The 50 linked questions are a separate comparison, written after the first test.
- **Equal context size.** Compared only with the 5-chunk baseline, the graph would have looked helpful (+0.061). That gain
  came from having more chunks.
- **Non-graph alternatives.** Adjacent articles, question decomposition and answering without retrieval were measured too.
  Decomposition's mean score was not lower than the graph's on either question set.

| Part | What it is |
|---|---|
| Final system | Hybrid retrieval (morpheme BM25 and embeddings), answer from the top 10 chunks ([`configs/001-k10.yaml`](configs/001-k10.yaml)) |
| Graph | Explicit references between articles, extracted by rules without a model ([`ontology/`](ontology/)) |
| Models | Answers `gemini-3.5-flash-lite`, judge `gemini-3.6-flash`, embeddings `gemini-embedding-2` |
| Cost | USD 5.31 for the whole project; USD 0.00096 per question for the final system |

## Limits

- One domain (Korean statutes), one answer model, and a graph that follows one link per article. This is not a verdict on
  GraphRAG in general.
- A graph extracted by a model was not built, because the pilot's precision missed the criteria. Its effect on answers is
  unknown.
- With 115 and 50 questions, small differences cannot be seen, and each system was run once.
- Nothing here is legal advice, and no legal expert reviewed it.

## Documents

The reports are in Korean; the working documents in `docs/` are in English.

| Document | Contents |
|---|---|
| [`report/EVALUATION.md`](report/EVALUATION.md) | Results, causes, remaining failures, limits |
| [`report/RETROSPECTIVE.md`](report/RETROSPECTIVE.md) | What worked, what did not, what to do differently |
| [`report/SYSTEM_DESIGN.md`](report/SYSTEM_DESIGN.md) | The systems compared |
| [`report/PILOT_EXTRACT.md`](report/PILOT_EXTRACT.md) | The pilot of graph extraction by a model |
| [`report/PROCESS.md`](report/PROCESS.md) | Dated decisions, incidents, ledger of model calls |
| [`experiments/`](experiments/) | Eight experiment cards, hypotheses and criteria written before the results |

## Data and reproduction

- 194 questions and the statute text come from [KoBLEX](https://github.com/daehuikim/KoBLEX) (Lee et al.,
  [EMNLP 2025](https://aclanthology.org/2025.emnlp-main.200/), CC BY-NC 4.0). 40 unanswerable and 50 linked questions were
  written for this project.
- The KoBLEX files, golden set, statute text and answer logs are not in this repository. `make_pages.py`, `make_golden.py`,
  `make_unanswerable.py` and `make_linked.py` in `scripts/` rebuild the inputs from the KoBLEX files; each file's header shows
  its usage. Reading the KoBLEX files also needs `pyarrow`.
- The order of work is in [`docs/WORKFLOW.md`](docs/WORKFLOW.md); scores and retrieval measures are in [`results/`](results/).
- The system code (`src/graphrag_ko/`) is copied from the GraphRAG and ontology template
  [graphrag-labkit-ko](https://github.com/MumuKim0212/graphrag-labkit-ko), commit `201811a`. Bugs are fixed there first.

## License

[MIT License](LICENSE) for the code and documents, with two exceptions:

- Code and prompts taken from AutoRAG stay under the Apache License 2.0
  ([third_party/autorag/LICENSE](third_party/autorag/LICENSE)).
- KoBLEX data is not included and stays under CC BY-NC 4.0 (non-commercial), as do the short KoBLEX phrases quoted in the
  grading records (`results/`) and documents.
