"""The extraction pilot's comparison (report/PILOT_EXTRACT.md): a labeling sheet for both arms, and the scores. No model.

    python scripts/pilot_audit.py stats --open pilot_open_v2 --ontology pilot_onto_v2
    python scripts/pilot_audit.py draw  --open pilot_open_v2 --ontology pilot_onto_v2 --seed 20261215 \
        --out golden/pilot_audit_v2
    python scripts/pilot_audit.py score --audit golden/pilot_audit_v2_1.csv                                  # stage 1
    python scripts/pilot_audit.py score --audit golden/pilot_audit_v2_1.csv golden/pilot_audit_v2_2.csv      # only if stage 1 says so

(with PYTHONPATH=src). The pilots are out/pilot/<name>/ from `python -m graphrag_ko.graph_extract --pilot`, the same N and
seed for both, so both arms read the same chunks.

`draw` takes UNITS chunks with the seed, the same for both arms, and every relation either arm kept for them. If that is
more than MAX_TRIPLES relations, chunks are dropped from the end of the drawn order, never below STAGE_1: the size is
decided by counts, before any label. The first STAGE_1 chunks of the drawn order are sheet <out>_1.csv, the rest
<out>_2.csv. Both arms' relations are shuffled together inside each chunk, and the sheet does not
say which arm a row is from (the names can hint at it): that is in <out>_N.key.jsonl, which the reviewer does not open. Both
files hold statute text and stay out of git (.gitignore).

Two stages, with the rule fixed before any label (report/PILOT_EXTRACT.md 4.1), so that looking after stage 1 does not
make passing easier: stage 1 decides only what its 99% interval settles (all precision criteria hold with the lower end
taken from it: stop, passed; the upper end of one group is under its required precision: stop, failed); anything else
goes on to sheet 2, and both sheets together are judged by the criteria with the 95% interval.

`score` reads the labels: 1 correct, 0 wrong (code F: the passage does not say it; N: it does, but a name cannot be
understood alone), ? undecided. A blank or ? is unlabeled and never counted as wrong. Precision is 1s / (1s + 0s), with a
95% (stage 1: 99%) interval from resampling chunks (relations of one chunk are not independent; both arms are resampled together). It
prints the ontology arm's precision without the citations (easy relations that a pattern finds too), the full-build
estimate from the pilot's real calls, with the upper end of its 95% interval, and each criterion.
"""

import argparse
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ARMS = ("open", "ontology")
UNITS, STAGE_1, MAX_TRIPLES = 80, 40, 320
LEVEL_1, LEVEL = 0.99, 0.95  # the interval that decides after stage 1, and after both
# Criteria of report/PILOT_EXTRACT.md section 3; change them there first, and only before the pilot runs.
CRITERIA = {"ontology": {"precision": 0.85, "lower": 0.75}, "model_only": {"precision": 0.85, "lower": 0.75}, "open": {"precision": 0.70, "lower": 0.60},
            "failed_units": 0.02, "both_builds_usd": 21.0, "one_build_usd": 12.0, "unlabeled": 0.05}
BATCH_SHARE = 0.5
CITATIONS = ("refers_to", "applies", "overrides")  # a pattern finds these too; the ontology arm's others need a model
GLOSS = {"refers_to": "인용한다 (refers_to)", "applies": "준용한다 (applies)", "overrides": "에도 불구하고 적용된다 (overrides)",
         "regulates": "주로 다루는 대상이다: 의무·허용·금지·권리 (regulates)",
         "penalizes": "벌칙·과태료·취소를 정한다 (penalizes)", "defines": "용어로 정의한다 (defines)"}
COLUMNS = ["번호", "구분", "조문", "주어", "관계", "목적어", "본문 / 근거 인용", "판정", "오류코드", "메모"]
VAGUE = re.compile(r"^(?:이|그|해당|동|본|같은|위|전)\s*(?:법|영|규칙|조|항|호|자|경우|사항|규정)?$|^제?\d+[항호목]$|다음 각|^전[조항]|각 호")


def rows_of(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load(names: dict[str, str]) -> dict[str, dict]:
    """{arm: {"summary", "units": {chunk_id: unit}, "calls"}}; refused unless both arms read the same chunks."""
    out = {}
    for arm, name in names.items():
        folder = Path("out/pilot") / name
        out[arm] = {"name": name, "summary": json.loads((folder / "summary.json").read_text(encoding="utf-8")),
                    "units": {u["chunk_id"]: u for u in rows_of(folder / "units.jsonl")}, "calls": rows_of(folder / "calls.jsonl")}
    for arm in ARMS:
        if out[arm]["summary"]["schema"] != arm:
            raise ValueError(f"{names[arm]} was extracted with schema {out[arm]['summary']['schema']!r}, not {arm!r}")
    if list(out["open"]["units"]) != list(out["ontology"]["units"]):
        raise ValueError("the two pilots read different chunks: use the same --pilot N and --seed")
    return out


def safe(text: str) -> str:
    """A cell a spreadsheet does not read as a formula."""
    return "'" + text if text[:1] in "=+-@" else text


def draw(names: dict[str, str], seed: int, out: Path) -> None:
    sheets = [out.with_name(f"{out.name}_{stage}.csv") for stage in (1, 2)]
    if any(p.exists() or p.with_suffix(".key.jsonl").exists() for p in sheets):
        raise FileExistsError(f"{out}_1 or _2 exists: a drawn sheet is frozen; write a new version")
    pilots = load(names)
    ok = [c for c in pilots["open"]["units"] if all("error" not in pilots[a]["units"][c] for a in ARMS)]
    picked = random.Random(seed).sample(ok, min(UNITS, len(ok)))
    size = lambda ids: sum(len(pilots[a]["units"][c]["triples"]) for a in ARMS for c in ids)  # noqa: E731
    while size(picked) > MAX_TRIPLES and len(picked) > STAGE_1:
        picked.pop()
    rng, n = random.Random(seed), 0
    for stage, path, part in zip((1, 2), sheets, (picked[:STAGE_1], picked[STAGE_1:])):
        n = write_sheet(pilots, names, seed, stage, part, path, rng, n)


def write_sheet(pilots: dict, names: dict, seed: int, stage: int, part: list[str], out: Path, rng, start: int) -> int:
    """One stage's sheet and key; rows are numbered on from `start`, and the last number is returned."""
    key_path, n = out.with_suffix(".key.jsonl"), start
    sheet, key = [], [{"kind": "key", "stage": stage, "pilots": names, "seed": seed, "units": part}]
    for c in sorted(part, key=list(pilots["open"]["units"]).index):
        unit = pilots["open"]["units"][c]
        label = unit.get("unit") or f"{unit['source']} p.{unit['page']}"
        sheet.append(["", "본문", label, "", "", "", safe(unit["content"]), "", "", ""])
        triples = [(a, t) for a in ARMS for t in pilots[a]["units"][c]["triples"]]
        rng.shuffle(triples)
        for arm, t in triples:
            n += 1
            sheet.append([n, "관계", label, safe(t["source"].split(":", 1)[-1]), safe(GLOSS.get(t["relation"], t["relation"])),
                          safe(t["target"].split(":", 1)[-1]), safe((t.get("evidence") or [""])[0]), "", "", ""])
            key.append({"n": n, "arm": arm, "chunk_id": c, "relation": t["relation"], "source": t["source"], "target": t["target"]})
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([COLUMNS, *sheet])
    with key_path.open("x", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(k, ensure_ascii=False) + "\n" for k in key)
    print(f"wrote {out}: {len(part)} chunks, {n - start} relations; do not open {key_path.name}")
    return n


def read_sheet(path: Path) -> list[dict]:
    data = path.read_bytes()
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp949")  # Korean Excel's plain "CSV"
    return list(csv.DictReader(text.splitlines(keepends=True)))


def labels(path: Path, key: list[dict]) -> dict[int, tuple[bool | None, str]]:
    """{n: (correct | None, code)}; every problem is listed at once."""
    out, problems = {}, []
    for row in read_sheet(path):
        if row["구분"] != "관계":
            continue
        n, value, code = int(float(row["번호"])), (row["판정"] or "").strip(), (row["오류코드"] or "").strip().upper()
        value = {"1.0": "1", "0.0": "0"}.get(value, value)
        if value not in ("1", "0", "?", ""):
            problems.append(f"번호 {n}: 판정은 1, 0, ? 중 하나입니다 ({value!r})")
        elif value == "0" and code not in ("F", "N"):
            problems.append(f"번호 {n}: 판정이 0이면 오류코드 F 또는 N이 필요합니다 ({code!r})")
        elif value != "0" and code:
            problems.append(f"번호 {n}: 오류코드는 판정이 0일 때만 적습니다")
        out[n] = ({"1": True, "0": False}.get(value), code)
    if set(out) != {k["n"] for k in key}:
        problems.append("번호가 key 파일과 다릅니다 (행을 지우거나 더하지 마세요)")
    if problems:
        raise ValueError("\n".join(problems))
    return out


def interval(values: list[float], level: float = 0.95) -> tuple[float, float]:
    v, tail = sorted(values), (1 - level) / 2
    return v[int(tail * len(v))], v[min(len(v) - 1, int((1 - tail) * len(v)))]


def groups_of(k: dict) -> tuple[str, ...]:
    return ("ontology", "model_only") if k["arm"] == "ontology" and k["relation"] not in CITATIONS else (k["arm"],)


def precision(key: list[dict], lab: dict, level: float, rounds: int = 10000) -> dict:
    groups = (*ARMS, "model_only")  # model_only: the ontology arm without its citations
    by_chunk = {a: defaultdict(lambda: [0, 0, 0]) for a in groups}  # correct, correct or N, labeled
    for k in key:
        value, code = lab[k["n"]]
        if value is not None:
            for group in groups_of(k):
                c = by_chunk[group][k["chunk_id"]]
                c[0] += value
                c[1] += value or code == "N"
                c[2] += 1
    chunks = sorted({k["chunk_id"] for k in key})

    def rate(arm, ids, i):
        good, total = sum(by_chunk[arm][c][i] for c in ids), sum(by_chunk[arm][c][2] for c in ids)
        return good / total if total else None

    rng, draws = random.Random(0), []
    for _ in range(rounds):
        ids = rng.choices(chunks, k=len(chunks))
        draws.append({a: rate(a, ids, 0) for a in groups})
    out = {}
    for a in groups:
        mine = [k for k in key if a in groups_of(k)]
        if rate(a, chunks, 0) is None:
            raise ValueError(f"{a}: no relation is labeled yet")
        out[a] = {"n": len(mine), "labeled": sum(lab[k["n"]][0] is not None for k in mine), "precision": rate(a, chunks, 0),
                  "fact_only": rate(a, chunks, 1), "ci": interval([d[a] for d in draws if d[a] is not None], level),
                  "errors": dict(Counter(lab[k["n"]][1] for k in mine if lab[k["n"]][0] is False)),
                  "by_relation": {r: (sum(lab[k["n"]][0] is True for k in mine if k["relation"] == r),
                                      sum(lab[k["n"]][0] is not None for k in mine if k["relation"] == r))
                                  for r, _ in Counter(k["relation"] for k in mine).most_common(12)}}
    diffs = [d["ontology"] - d["open"] for d in draws if None not in (d["ontology"], d["open"])]
    out["diff"] = (out["ontology"]["precision"] - out["open"]["precision"], *interval(diffs, level))
    return out


def build_cost(pilot: dict, prices: dict, rounds: int = 10000) -> dict:
    """The full build's USD from the pilot's calls: mean per chunk x all chunks, and the upper end of its 95% interval."""
    from labkit.cost import totals

    usd = [totals([c], prices)["usd"] for c in pilot["calls"]]
    n, total, rng = pilot["summary"]["units"], pilot["summary"]["of_chunks"], random.Random(0)
    means = [sum(rng.choices(usd, k=len(usd))) / n for _ in range(rounds)]
    return {"pilot": sum(usd), "per_chunk": sum(usd) / n, "full": sum(usd) / n * total, "upper": interval(means)[1] * total,
            "input_tokens": sum(c["input_tokens"] for c in pilot["calls"]) / n,
            "output_tokens": sum(c["output_tokens"] + c.get("thinking_tokens", 0) for c in pilot["calls"]) / n}


def costs(pilots: dict) -> dict:
    from labkit.cost import load_prices

    prices = load_prices(Path("configs/pricing.yaml"))
    return {a: build_cost(pilots[a], prices) for a in ARMS}


def print_costs(cost: dict) -> None:
    for a in ARMS:
        c = cost[a]
        print(f"{a:<9} pilot ${c['pilot']:.4f}, per chunk ${c['per_chunk']:.6f} ({c['input_tokens']:.0f} in / "
              f"{c['output_tokens']:.0f} out), full build ${c['full']:.2f} (upper ${c['upper']:.2f})")


def stats(names: dict[str, str]) -> None:
    """What needs no label: counts, refusals, vague names, how many names could join articles, agreement with v1 rules."""
    from graphrag_ko import graph_rules
    from graphrag_ko.ontology import load as load_ontology

    pilots = load(names)
    pages = rows_of(Path("corpus/pages.jsonl"))
    for a in ARMS:
        s, units = pilots[a]["summary"], [u for u in pilots[a]["units"].values() if "error" not in u]
        triples = [t for u in units for t in u["triples"]]
        ends = {n.split(":", 1)[-1] for t in triples for n in (t["source"], t["target"])}
        other = sorted(n for n in ends if not re.search(r"제\d+조", n))
        counts = [sum(n in p["text"] for p in pages) for n in other]
        print(f"{a}: {len(units)} chunks, {s.get('failed_units', 0)} failed, {len(triples)} relations "
              f"({len(triples) / len(units):.2f} per chunk, {sum(not u['triples'] for u in units)} chunks with none); "
              f"kept {s['relations_kept']} of {s['relations_proposed']}, refused {s['refused']}")
        print(f"  vague names {sum(bool(VAGUE.search(n)) for n in ends)} of {len(ends)}; names other than articles {len(other)}: "
              f"in 1 article or none as written {sum(c <= 1 for c in counts)}, in 2-30 {sum(2 <= c <= 30 for c in counts)}, "
              f"in more {sum(c > 30 for c in counts)}")
        print("  relations:", ", ".join(f"{r} {n}" for r, n in Counter(t["relation"] for t in triples).most_common(15)))
    sample = set(pilots["ontology"]["units"])
    chunks = rows_of(next(Path("out/index").glob("229d294c8f/default/chunks.jsonl")))
    _, edges, _, _ = graph_rules.build(load_ontology("ontology/v1.yaml", Path(".")), pages, chunks)
    rules = {(u["chunk_id"], e["source"], e["target"]) for e in edges if e["relation"] in CITATIONS for u in e["provenance"]
             if u["chunk_id"] in sample}
    model = {(c, t["source"], t["target"]) for c, u in pilots["ontology"]["units"].items() for t in u.get("triples", [])
             if t["relation"] in CITATIONS}
    print(f"article references in the same chunks: rules v1 {len(rules)}, ontology arm {len(model)}, both {len(rules & model)}")
    print_costs(costs(pilots))


def next_step(p: dict, stage: int, blank: float) -> str:
    """The rule of report/PILOT_EXTRACT.md 4.1 on the three precision criteria (p: with the interval of this stage)."""
    groups = (*ARMS, "model_only")
    if blank > CRITERIA["unlabeled"]:
        return "too many unlabeled relations: no decision; settle the labeling rules first"
    if all(p[a]["precision"] >= CRITERIA[a]["precision"] and p[a]["ci"][0] >= CRITERIA[a]["lower"] for a in groups):
        return "precision criteria passed" + (": stop, sheet 2 is not labeled" if stage == 1 else "")
    failed = [a for a in groups if stage == 2 or p[a]["ci"][1] < CRITERIA[a]["precision"]]
    if failed:
        return "precision criteria not met" + (f" ({', '.join(failed)}): stop, sheet 2 is not labeled" if stage == 1 else "")
    return "not settled: label sheet 2, then score both sheets together"


def score(paths: list[Path]) -> None:
    heads, key, lab = [], [], {}
    for path in paths:
        head, *rows = rows_of(path.with_suffix(".key.jsonl"))
        heads.append(head)
        key += rows
        lab |= labels(path, rows)
    stage = len(paths)
    if [h["stage"] for h in heads] != list(range(1, stage + 1)) or any(h["pilots"] != heads[0]["pilots"] for h in heads):
        raise ValueError("give sheet 1, or sheet 1 and then sheet 2 of the same draw")
    level = LEVEL_1 if stage == 1 else LEVEL
    pilots = load(heads[0]["pilots"])
    p, cost = precision(key, lab, level), costs(pilots)
    print(f"stage {stage}: {sum(len(h['units']) for h in heads)} chunks, {level:.0%} intervals")
    blank = sum(v[0] is None for v in lab.values()) / len(lab)
    for a in (*ARMS, "model_only"):
        r = p[a]
        print(f"{a:<10} precision {r['precision']:.3f} CI [{r['ci'][0]:.3f}, {r['ci'][1]:.3f}] over {r['labeled']} of {r['n']} "
              f"relations; counting only the facts {r['fact_only']:.3f}; errors {r['errors']}")
        print("   by relation: " + ", ".join(f"{k} {g}/{n}" for k, (g, n) in r["by_relation"].items()))
    d = p["diff"]
    print(f"ontology - open {d[0]:+.3f} CI [{d[1]:+.3f}, {d[2]:+.3f}]")
    print_costs(cost)
    both, single = sum(cost[a]["upper"] for a in ARMS), max(cost[a]["upper"] for a in ARMS)
    checks = [(f"{a} precision >= {CRITERIA[a]['precision']} and lower end >= {CRITERIA[a]['lower']}",
               p[a]["precision"] >= CRITERIA[a]["precision"] and p[a]["ci"][0] >= CRITERIA[a]["lower"]) for a in (*ARMS, "model_only")]
    checks += [(f"{a} failed chunks <= {CRITERIA['failed_units']:.0%}",
                pilots[a]["summary"].get("failed_units", 0) / pilots[a]["summary"]["units"] <= CRITERIA["failed_units"]) for a in ARMS]
    checks += [(f"unlabeled <= {CRITERIA['unlabeled']:.0%} ({blank:.1%})", blank <= CRITERIA["unlabeled"])]
    for name, share in (("standard price", 1.0), (f"batch price ({BATCH_SHARE:.0%})", BATCH_SHARE)):
        checks.append((f"{name}: both builds ${both * share:.2f} <= ${CRITERIA['both_builds_usd']:.0f} and each <= "
                       f"${CRITERIA['one_build_usd']:.0f}", both * share <= CRITERIA["both_builds_usd"]
                       and single * share <= CRITERIA["one_build_usd"]))
    for text, ok in checks:
        print(("PASS  " if ok else "FAIL  ") + text)
    print(f"NEXT  {next_step(p, stage, blank)}")


def main(argv: list[str]) -> int:
    from labkit.env import setup

    setup()
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("stats", "draw"):
        s = sub.add_parser(name)
        s.add_argument("--open", required=True)
        s.add_argument("--ontology", required=True)
        if name == "draw":
            s.add_argument("--seed", type=int, required=True)
            s.add_argument("--out", type=Path, required=True)
    sub.add_parser("score").add_argument("--audit", type=Path, nargs="+", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "score":
            score(args.audit)
        elif args.command == "draw":
            draw({a: getattr(args, a) for a in ARMS}, args.seed, args.out)
        else:
            stats({a: getattr(args, a) for a in ARMS})
    except (ValueError, FileExistsError, FileNotFoundError) as e:
        print(e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
