"""Convert the KoBLEX statute corpus to labkit pages for the laws in the scope list: one page per article (조).

    python -I scripts/make_pages.py scratch/koblex_raw/statute_corpus.parquet corpus/scope_v1_laws.tsv corpus

Writes (both git-ignored; regenerate with this script):
- corpus/pages.jsonl: {"file": <law name>, "page": n, "text": ...} per article. `page` is the article's position in
  its law, 1, 2, ... in corpus order, because labkit needs whole-number pages and article ids are not (`43조의2`,
  stored by the corpus as `43조 2`). The text is the article's rows joined by newlines, in corpus order: the heading
  row (`제840조(재판상 이혼원인) ...`), its paragraphs (항) and items (호), each a row of the corpus. A row that is only
  a part, chapter, section or sub-section title (`제2관 재판상 이혼`) is keyed by the corpus to the next article
  number without a title; it stays at the top of that article's page, as the corpus keys it.
- corpus/page_map.tsv: law, page, article (`840조`, `43조의2`), the article title, the corpus `index` of its heading,
  and the number of rows. graphrag_ko and the golden script use it to turn an article into a page.

Some laws appear more than once in the corpus as whole identical blocks (four of the scope, 2026-12-15); the first
block is kept and the repeats are skipped, which the script prints. Reads only the corpus file, never a question
file. Refuses a law of the scope that the corpus does not have, a repeated block that differs from the first, and an
article whose rows are not contiguous inside a block (the page would mix two places).
"""

import collections
import json
import re
import sys
import unicodedata
from pathlib import Path

import pyarrow.parquet as pq

HEAD = re.compile(r"^(?P<law>.+?)\s+(?P<art>\d+)조(?:\s+(?P<sub>\d+))?(?:\s+(?P<rest>.*))?$")
UNIT = re.compile(r"\s+\d+(?:항|호|목)(?:\s+\d+(?:항|호|목))*$")  # paragraph / item / sub-item suffix


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def parse(hierarchy: str) -> tuple[str, int, int, str]:
    m = HEAD.match(hierarchy.strip())
    if not m:
        raise ValueError(f"unexpected hierarchy {hierarchy!r}")
    title = UNIT.sub("", (m["rest"] or "").strip()).strip()
    return m["law"], int(m["art"]), int(m["sub"] or 0), title


def article_label(art: int, sub: int) -> str:
    return f"{art}조의{sub}" if sub else f"{art}조"


def main(corpus_path: str, scope_path: str, out_dir: str) -> int:
    scope = [line.split("\t")[0] for line in Path(scope_path).read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.startswith("#")]
    wanted = set(scope)
    rows = pq.read_table(corpus_path, columns=["index", "hierarchy", "content"]).to_pylist()
    blocks: dict[str, list[list[dict]]] = collections.defaultdict(list)
    prev = None
    for r in rows:
        law = parse(nfc(r["hierarchy"]))[0]
        if law in wanted:
            if law != prev:
                blocks[law].append([])
            blocks[law][-1].append(r)
        prev = law
    rows = []
    for law in scope:
        first, *repeats = blocks.get(law) or [[]]
        for b in repeats:
            if [(x["hierarchy"], x["content"]) for x in b] != [(x["hierarchy"], x["content"]) for x in first]:
                raise SystemExit(f"{law}: a repeated block in the corpus differs from the first")
        if repeats:
            print(f"{law}: {len(repeats)} identical repeated block(s) of {len(first)} rows skipped")
        rows += first
    articles: dict[tuple, dict] = {}
    order: dict[str, list] = collections.defaultdict(list)
    last_key = None
    for r in rows:
        law, art, sub, title = parse(nfc(r["hierarchy"]))
        if law not in wanted:
            last_key = None
            continue
        key = (law, art, sub)
        text = nfc(r["content"]).replace("\r\n", "\n").replace("\r", "\n").strip()
        if key not in articles:
            articles[key] = {"lines": [], "title": "", "index": "", "rows": 0}
            order[law].append(key)
        elif key != last_key:
            raise SystemExit(f"{law} {article_label(art, sub)}: its rows are not contiguous in the corpus")
        a = articles[key]
        if text:
            a["lines"].append(text)
        a["rows"] += 1
        if title and not a["title"]:
            a["title"], a["index"] = title, nfc(r["index"]).strip()
        last_key = key
    missing = [law for law in scope if law not in order]
    if missing:
        raise SystemExit(f"laws of the scope not in the corpus: {missing}")
    out = Path(out_dir)
    n_pages = 0
    with (out / "pages.jsonl").open("w", encoding="utf-8", newline="\n") as pages, \
            (out / "page_map.tsv").open("w", encoding="utf-8", newline="\n") as pmap:
        pmap.write("# law\tpage\tarticle\ttitle\tindex\trows\n")
        for law in scope:
            for page, key in enumerate(order[law], 1):
                a = articles[key]
                pages.write(json.dumps({"file": law, "page": page, "text": "\n".join(a["lines"])},
                                       ensure_ascii=False) + "\n")
                pmap.write(f"{law}\t{page}\t{article_label(key[1], key[2])}\t{a['title']}\t{a['index']}\t{a['rows']}\n")
                n_pages += 1
    chars = sum(len("\n".join(a["lines"])) for a in articles.values())
    print(f"laws {len(scope)}, pages (articles) {n_pages}, characters {chars}")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
