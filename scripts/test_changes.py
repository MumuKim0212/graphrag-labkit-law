"""Where the final test's primary difference comes from (card 007, report/EVALUATION.md section 4).

    python scripts/test_changes.py        # reads results/test_*/ only, no model calls

Written after the test results were seen: it explains the verdict and does not change it. Needs the local runs.jsonl
files (git ignored).
"""

import json
import re
from pathlib import Path

from labkit.eval.paired import bootstrap_ci  # as `labkit compare`, with more resamples

A, B = "test_001_k10", "test_007_graph_rules_answer"
RESAMPLES = 100_000  # at labkit's 5,000 the end near 0 moves with the seed
# Judged by reading both answers: the same substance (U032: the same text), another grade.
SAME_SUBSTANCE = ["U032", "qa_281_2hop_441", "qa_324_2hop_515", "qa_441_3hop_696", "qa_32_3hop_125_rand",
                  "qa_621_2hop_937"]


def load(experiment, name, value=None):
    rows = [json.loads(x) for x in Path(f"results/{experiment}/{name}.jsonl").open(encoding="utf-8")]
    return {r["qid"]: r[value] if value else r for r in rows}


grade = {e: load(e, "grades", "correctness") for e in (A, B)}
metric = {e: load(e, "metrics") for e in (A, B)}
runs = {e: load(e, "runs") for e in (A, B)}
qids = list(grade[A])
chunks = {e: {q: [c["chunk_id"] for c in runs[e][q]["context"]] for q in qids} for e in (A, B)}
cited = {e: {q: {c["chunk_id"] for c in runs[e][q]["citations"]} for q in qids} for e in (A, B)}


def show(q):
    return f"{q} {grade[A][q]}->{grade[B][q]}"


def difference(label, questions, ties=()):
    diffs = [0 if q in ties else (grade[B][q] - grade[A][q]) / 2 for q in questions]
    low, high = bootstrap_ci(diffs, n_boot=RESAMPLES)
    print(f"{label:44} n={len(questions):3} {sum(diffs) / len(diffs):+.3f} [{low:+.3f}, {high:+.3f}]  "
          f"{sum(d > 0 for d in diffs)} / {sum(d < 0 for d in diffs)}")


recall = {q: (metric[A][q].get("target_recall"), metric[B][q].get("target_recall")) for q in qids}
print("needed article lost:  ", [show(q) for q, (a, b) in recall.items() if a is not None and b < a])
print("needed article gained:", [show(q) for q, (a, b) in recall.items() if a is not None and b > a])
displaced = [q for q in qids if cited[A][q] - set(chunks[B][q]) and grade[A][q] > grade[B][q]]
print("k 10 cited a chunk the graph dropped, and the score fell:", [show(q) for q in displaced])
only_graph = [q for q in qids if cited[B][q] - set(chunks[A][q])]
print("answers citing a chunk only the graph brought:", only_graph)
text = {e: {q: re.sub(r"\s+|\[\d+\]", "", runs[e][q]["answer"]) for q in qids} for e in (A, B)}
same = [q for q in qids if text[A][q] == text[B][q]]
print(f"identical answers: {len(same)}; graded differently:", [show(q) for q in same if grade[A][q] != grade[B][q]])
print()
difference("primary", qids)
difference("U032 (identical text) as a tie", qids, ["U032"])
difference("6 answers of the same substance as ties", qids, SAME_SUBSTANCE)
difference("without the displaced questions", [q for q in qids if q not in displaced])
