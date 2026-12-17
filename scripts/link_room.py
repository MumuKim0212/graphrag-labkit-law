"""How many questions could one link help? Articles k 10 missed that are one link away from an article it retrieved.

    python scripts/link_room.py      # reads finished runs and the v4 graph, no model calls

Written after the results were seen (report/EVALUATION.md section 8); it changes no verdict. Needs out/runs.db, golden/ and
out/index/9c324ec746 (all git ignored). "Room" is the mean score gained if every question with such an article became
fully correct: an upper bound, not an estimate.
"""

import collections
import json
import sqlite3
from pathlib import Path

INDEX = Path("out/index/9c324ec746/default/graph")
RELATIONS = {"overrides", "applies", "refers_to"}


def rows(path):
    return [json.loads(x) for x in Path(path).open(encoding="utf-8")]


def unit(chunk_id):
    source, rest = chunk_id.rsplit("#p", 1)
    return source, int(rest.split("#")[0])


label = {}
for line in Path("corpus/page_map.tsv").read_text(encoding="utf-8-sig").splitlines():
    if line.strip() and not line.startswith("#"):
        cells = line.split("\t")
        label[(cells[0], int(cells[1]))] = f"{cells[0]} 제{cells[2]}"
inside = set(label.values())
name = {n["id"]: n["name"] for n in rows(INDEX / "nodes.jsonl")}
near = collections.defaultdict(set)
for e in rows(INDEX / "edges.jsonl"):
    a, b = name[e["source"]], name[e["target"]]
    if e["relation"] in RELATIONS and a in inside and b in inside and a != b:
        near[a].add(b)
        near[b].add(a)

gold = {g["qid"]: g for f in ("golden", "linked") for g in rows(f"golden/{f}.jsonl")}
db = sqlite3.connect("file:out/runs.db?mode=ro", uri=True)
for experiment in ("dev_001_k10", "test_001_k10", "test_008_k10"):
    score = {r["qid"]: r["correctness"] for r in rows(f"results/{experiment}/grades.jsonl")}
    count, room = collections.Counter(), collections.Counter()
    found = []
    for qid, context, config in db.execute("SELECT qid, context, config FROM runs WHERE experiment = ?", (experiment,)):
        if json.loads(config).get("smoke") or not gold.get(qid, {}).get("targets"):
            continue
        top = {label[unit(c["chunk_id"])] for c in json.loads(context)}
        missing = {label[(t["file"], t["page"])] for t in gold[qid]["targets"]} - top
        linked = missing & set().union(*(near[a] for a in top))
        count["answerable"] += 1
        count["missed an article"] += bool(missing)
        count["one link away"] += bool(linked)
        count["... and not fully correct"] += bool(linked) and score[qid] < 2
        if linked:
            room[gold[qid]["set"]] += (2 - score[qid]) / 2
            found.append((qid, score[qid]))
    n = len(score)
    print(experiment, dict(count), f"room +{sum(room.values()) / n:.3f} (n {n})", {k: round(v / n, 3) for k, v in room.items()})
    print("   (question, judge score):", found)
