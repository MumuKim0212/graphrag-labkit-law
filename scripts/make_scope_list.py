"""Write the corpus scope list: laws chosen greedily by (questions touching the law) / (articles of the law) until the
cumulative article count reaches the target. Same rule as scope_coverage.py.
Usage: python -I make_scope_list.py <qa.parquet> <corpus.parquet> <target_articles> <out.tsv>
"""
import collections
import re
import sys

import pyarrow.parquet as pq

qa = pq.read_table(sys.argv[1]).to_pylist()
corpus = pq.read_table(sys.argv[2]).to_pylist()
target = int(sys.argv[3])
HEAD = re.compile(r"^(?P<law>.+?)\s+(?P<art>\d+)조(?:\s+(?P<sub>\d+))?\s")


def key(h):
    m = HEAD.match(h + " ")
    return (m["law"], int(m["art"]), int(m["sub"]) if m["sub"] else 0)


arts = collections.defaultdict(set)
for r in corpus:
    k = key(r["hierarchy"])
    arts[k[0]].add((k[1], k[2]))
n_art = {law: len(s) for law, s in arts.items()}
qlaws = [{key(c["hierarchy"])[0] for c in q["contexts"]} for q in qa]
touch = collections.Counter(l for s in qlaws for l in s)
order = sorted(touch, key=lambda l: (-touch[l] / n_art[l], l))

chosen, size = [], 0
for law in order:
    chosen.append(law)
    size += n_art[law]
    if size >= target:
        break
inside = [s for s in qlaws if s <= set(chosen)]
with open(sys.argv[4], "w", encoding="utf-8", newline="\n") as f:
    f.write("# law\tarticles\tquestions_touching\n")
    for law in chosen:
        f.write(f"{law}\t{n_art[law]}\t{touch[law]}\n")
print("laws", len(chosen), "articles", size, "questions fully inside", len(inside), "of", len(qa))
