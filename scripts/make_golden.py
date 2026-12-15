"""Convert the KoBLEX questions whose gold provisions all lie in the scope to labkit golden items, with a fixed,
stratified dev/test split (report/PLAN.md section 2).

    python -I scripts/make_golden.py scratch/koblex_raw/koblex_test.parquet corpus/page_map.tsv \
        golden/golden.jsonl --seed 20261215

Per question:
- `qid`: the KoBLEX id; `source: koblex`.
- `question`: the background and the question joined by a blank line, so the item stands alone (`question_only` keeps
  the question).
- `set`: `art1`, `art2` or `art3` by the number of distinct articles the gold provisions lie in (= target pages,
  `n_articles`). A page is an article here, so two paragraphs of one article are one page and the question needs one
  retrieval hit however KoBLEX counts it; a cross-article link can only matter from `art2` on. `n_contexts` keeps
  KoBLEX's count of provisions (`n_hops` disagrees with it, `notes/02`). Until 2026-12-15 `set` was `hop<n_contexts>`;
  changed before any run because 13 of 53 dev `hop2` items were single-article (golden/review_log.md).
- `targets`: the article page of each context (corpus/page_map.tsv), each page once.
- `evidence`: the lines of each context's text, as the corpus has them (a paragraph and its items are separate
  lines of the page, so a quote is one line).
- `target_answer`: KoBLEX's answer, unchanged (checked by people later: golden/review_log.md).
- FIXES below: KoBLEX errors found by `labkit golden-check`, each corrected in code and named in the item's `note`
  (and in golden/review_log.md), never by editing the output.
The split: questions are shuffled per set with `--seed` and the first half of each set (rounded up) is dev, so dev
and test have the same mix of 1, 2 and 3 articles. The output is refused if it exists: a fixed split is never
redrawn over itself.
"""

import argparse
import collections
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

import pyarrow.parquet as pq

FIXES = {
    # KoBLEX's context for 폐기물관리법 2조의2 carries items 1-9 of 제2조(정의) after its own sentence; the answer
    # uses only 2조의2's sentence and 제4조, so the stray definition lines are dropped from the evidence.
    "qa_503_2hop_790": ("evidence: dropped 9 lines of 제2조(정의) that KoBLEX appended to its 2조의2 context",
                        lambda ev: [line for line in ev if not re.match(r"^\d+(?:의\d+)?\. \"", line)]),
    # One context line ends `<개정 2022.1.18>.`, the corpus `<개정 2022.1.18>`: the stray period is removed.
    "qa_148_3hop_273": ("evidence: removed a period KoBLEX added after `<개정 2022.1.18>` in 14조의3 ①",
                        lambda ev: [line[:-1] if line.endswith(">.") else line for line in ev]),
}
HEAD = re.compile(r"^(?P<law>.+?)\s+(?P<art>\d+)조(?:\s+(?P<sub>\d+))?(?:\s|$)")


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("qa")
    ap.add_argument("page_map")
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, required=True)
    args = ap.parse_args(argv)
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: the split is fixed; write a new version file instead")
    pages = {}
    for line in Path(args.page_map).read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        law, page, article = line.split("\t")[:3]
        pages[(law, article)] = int(page)
    laws = {law for law, _ in pages}
    items, outside = [], 0
    for q in pq.read_table(args.qa).to_pylist():
        keys = []
        for c in q["contexts"]:
            m = HEAD.match(nfc(c["hierarchy"]).strip())
            if not m:
                raise SystemExit(f"{q['id']}: unexpected hierarchy {c['hierarchy']!r}")
            keys.append((m["law"], f"{m['art']}조의{m['sub']}" if m["sub"] else f"{m['art']}조"))
        if not all(law in laws for law, _ in keys):
            outside += 1
            continue
        missing = [k for k in keys if k not in pages]
        if missing:
            raise SystemExit(f"{q['id']}: articles not in the corpus pages: {missing}")
        targets = []
        for law, article in keys:
            t = {"file": law, "page": pages[(law, article)]}
            if t not in targets:
                targets.append(t)
        evidence = []
        for c in q["contexts"]:
            for line in nfc(c["content"]).split("\n"):
                if line.strip() and line.strip() not in evidence:
                    evidence.append(line.strip())
        note = ""
        if q["id"] in FIXES:
            note, fix = FIXES[q["id"]]
            evidence = fix(evidence)
        n = len(q["contexts"])
        question = nfc(q["question"]).strip()
        background = nfc(q["background"] or "").strip()
        items.append({
            "qid": q["id"], "set": f"art{len(targets)}", "split": None,
            "question": f"{background}\n\n{question}" if background else question,
            "answerable": True, "expected_behavior": "answer_with_citation",
            "target_answer": nfc(q["answer"]).strip(), "evidence": evidence, "targets": targets,
            "domain": "statute", "context_type": "paragraph", "question_type": "scenario",
            "source": "koblex", "question_only": question, "n_contexts": n, "n_articles": len(targets),
            "provisions": [f"{law} {article}" for law, article in keys], "note": note,
        })
    by_set = collections.defaultdict(list)
    for item in sorted(items, key=lambda x: x["qid"]):
        by_set[item["set"]].append(item)
    rng = random.Random(args.seed)
    for name in sorted(by_set):
        group = by_set[name]
        rng.shuffle(group)
        cut = (len(group) + 1) // 2
        for i, item in enumerate(group):
            item["split"] = "dev" if i < cut else "test"
    items.sort(key=lambda x: (x["split"] != "dev", x["set"], x["qid"]))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", encoding="utf-8", newline="\n") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    unused = set(FIXES) - {i["qid"] for i in items}
    if unused:
        raise SystemExit(f"FIXES name questions that are not in the set: {sorted(unused)}")
    counts = collections.Counter((i["split"], i["set"]) for i in items)
    print(f"{len(items)} questions in scope ({outside} outside); seed {args.seed}")
    for split in ("dev", "test"):
        print(f"  {split}: " + ", ".join(f"{s} {counts[(split, s)]}" for s in sorted(by_set)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
