"""Card 008: what the graph's chunks did on the 50 linked questions, and how much room there was for them.

    python scripts/linked_changes.py      # reads results/test_008_*/ and the v4 graph, no model calls

Written after the results were seen: it explains the outcome and does not change the verdict. Needs the local
runs.jsonl files, golden/linked.jsonl and out/index/9c324ec746 (all git ignored).
"""

import collections
import json
from pathlib import Path

K13, GRAPH, DEC = "test_008_k13", "test_008_graph_10_3", "test_008_decompose"
INDEX = Path("out/index/9c324ec746/default/graph")


def rows(path):
    return [json.loads(x) for x in Path(path).open(encoding="utf-8")]


def unit(chunk_id):
    source, rest = chunk_id.rsplit("#p", 1)
    return source, int(rest.split("#")[0])


gold = {g["qid"]: g for g in rows("golden/linked.jsonl")}
targets = {q: {(t["file"], t["page"]) for t in g["targets"]} for q, g in gold.items()}
runs = {e: {r["qid"]: r for r in rows(f"results/{e}/runs.jsonl")} for e in (K13, GRAPH, DEC)}
grade = {e: {r["qid"]: r["correctness"] for r in rows(f"results/{e}/grades.jsonl")} for e in (K13, GRAPH, DEC)}
context = {e: {q: [c["chunk_id"] for c in runs[e][q]["context"]] for q in gold} for e in runs}
cited = {e: {q: {c["chunk_id"] for c in runs[e][q]["citations"]} for q in gold} for e in runs}

print("question: k13 -> graph | targets only the graph's chunks brought (cited?) | chunks k13 cited and the graph dropped")
for q in gold:
    new = [c for c in context[GRAPH][q] if unit(c) in targets[q] - {unit(x) for x in context[K13][q]}]
    used = [c for c in new if c in cited[GRAPH][q]]
    lost = sorted(cited[K13][q] - set(context[GRAPH][q]))
    if new or lost or grade[K13][q] != grade[GRAPH][q]:
        print(f"  {q:11} {grade[K13][q]} -> {grade[GRAPH][q]} | {new} {'cited' if used else ''} | {lost}")

names = {n["id"]: n for n in rows(INDEX / "nodes.jsonl")}
label = {}
for line in Path("corpus/page_map.tsv").read_text(encoding="utf-8-sig").splitlines():
    if line.strip() and not line.startswith("#"):
        cells = line.split("\t")
        label[(cells[0], int(cells[1]))] = f"{cells[0]} 제{cells[2]}"
near = collections.defaultdict(set)
for e in rows(INDEX / "edges.jsonl"):
    a, b = names[e["source"]]["name"], names[e["target"]]["name"]
    near[a].add(b)
    near[b].add(a)
known = {n["name"] for n in names.values()}
assert all(label[t] in known for q in gold for t in targets[q]), "a target article has no node under this name"
inside = set(label.values())
links = {a: (near[a] & inside) - {a} for a in inside}  # links to articles in the corpus, either direction
tally = collections.defaultdict(collections.Counter)
room = []
for q in gold:
    top10 = {unit(c) for c in context[GRAPH][q][:10]}
    missing = targets[q] - top10
    reach = {t for t in missing if any(label[t] in near[label[s]] for s in top10)}
    got = missing & {unit(c) for c in context[GRAPH][q][10:]}
    kind = gold[q]["set"]
    tally[kind]["questions"] += 1
    tally[kind]["a target is missing from the top 10"] += bool(missing)
    tally[kind]["... and one link away"] += bool(reach)
    tally[kind]["... and fetched"] += bool(got)
    tally[kind]["k13 has every target"] += targets[q] <= {unit(c) for c in context[K13][q]}
    for t in sorted(missing):
        via = [(i, label[u], len(links[label[u]])) for i, u in enumerate(dict.fromkeys(map(unit, context[GRAPH][q][:10])), 1)
               if label[t] in links[label[u]]]
        room.append((q, label[t], "fetched" if t in got else "not fetched", via[0] if via else None))
print()
for kind, c in tally.items():
    print(kind, dict(c))
print("all", dict(sum(tally.values(), collections.Counter())))
print()
print("target missing from the top 10 | (article rank, article, its number of links) of the first retrieved article linked to it")
for q, target, result, via in room:
    print(f"  {q:11} {target} | {result} | {via}")
