"""Blind hand check of the judge on the final test answers (step 8, exit criterion 3).

    python scripts/judge_check.py make     # writes the sheet (no grades in it) and the key
    python scripts/judge_check.py score    # compares the filled sheet with the judge

Sample, fixed before anyone grades by hand: 10 answers of the two systems of the primary comparison (k 10 and the rule
graph), answerable questions only, refusals left out (the rubric gives a refusal 0 without any judgment). Stratified by
the judge's grade, 4 with 2, 4 with 1 and 2 with 0, so that the middle grade, where a judge can go wrong, is covered;
the agreement is therefore that of this sample, not of all answers. At most one answer per question.

The sheet holds question and reference text, so it is written under scratch/ (git ignored).
"""

import json
import random
import re
import sys
from pathlib import Path

SEED = 20261216
QUOTA = {2: 4, 1: 4, 0: 2}
EXPERIMENTS = ("test_001_k10", "test_007_graph_rules_answer")
FOLDER = Path("scratch/judge_check")
SHEET, KEY = FOLDER / "sheet.md", FOLDER / "key.json"

HEAD = """# judge 손 채점표 (10개)

시스템의 답을 참조 답과 근거에 비추어 0, 1, 2로 채점한다. 각 항목의 `점수:` 뒤에 숫자를 적고 저장하면 된다.
judge의 점수는 이 파일에 없다. 다 적기 전에는 `key.json`, `report/EVALUATION.md` §4–5, 카드 007 §6을 보지 않는다(문항별 점수가 있다).

- **2**: 질문이 묻는 핵심 사실(금액, 기간, 형량, 조건, 누가 무엇을)이 모두 있고, 참조 답이나 근거와 어긋나지 않는다. 덧붙인 설명이나 다른 표현은 괜찮다.
- **1**: 일부만 맞다. 핵심 사실 하나 이상은 맞지만, 물은 것이 빠졌거나 부차적인 내용이 어긋난다.
- **0**: 주된 사실이 틀렸거나 없다. 또는 다른 질문에 답했다.

문체, 길이, 출처 표시는 보지 않는다. 참조 답과 다른 법령이나 조문을 근거로 들면 틀린 사실로 본다. 조문을 적지 않은 것은 감점하지 않는다. 애매하면 점수를 하나 고르고 `메모:`에 이유를 적는다.
"""


def rows(path):
    return [json.loads(line) for line in Path(path).open(encoding="utf-8")]


def make():
    if SHEET.exists():
        sys.exit(f"{SHEET} exists: it may hold hand grades. Move it away first.")
    golden = {g["qid"]: g for p in Path("golden").glob("*.jsonl") for g in rows(p) if g.get("split") == "test"}
    pool = {grade: [] for grade in QUOTA}
    for experiment in EXPERIMENTS:
        runs = {r["qid"]: r for r in rows(f"results/{experiment}/runs.jsonl")}
        for g in rows(f"results/{experiment}/grades.jsonl"):
            if golden[g["qid"]]["set"] != "unanswerable" and runs[g["qid"]]["status"] == "answered":
                pool[g["correctness"]].append((g["qid"], experiment, g["correctness"], runs[g["qid"]]["answer"]))
    rng, picked, used = random.Random(SEED), [], set()
    for grade in sorted(QUOTA):  # the rarest grade first
        candidates = sorted(pool[grade])
        rng.shuffle(candidates)
        for item in candidates:
            if sum(p[2] == grade for p in picked) == QUOTA[grade]:
                break
            if item[0] not in used:
                used.add(item[0])
                picked.append(item)
    rng.shuffle(picked)
    out = [HEAD]
    for n, (qid, _, _, answer) in enumerate(picked, 1):
        g = golden[qid]
        evidence = g["evidence"] if isinstance(g["evidence"], list) else [g["evidence"]]
        out += [f"\n---\n\n## {n}\n", f"**질문**\n\n{g['question']}\n", f"**참조 답**\n\n{g['target_answer']}\n",
                "**근거**\n\n" + "\n".join(f"- {e}" for e in evidence) + "\n", f"**시스템의 답**\n\n{answer}\n",
                "점수: \n", "메모: \n"]
    FOLDER.mkdir(parents=True, exist_ok=True)
    SHEET.write_text("\n".join(out), encoding="utf-8")
    KEY.write_text(json.dumps([{"n": n, "qid": p[0], "experiment": p[1], "judge": p[2]}
                               for n, p in enumerate(picked, 1)], ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(picked)} answers -> {SHEET}; candidates per grade: { {g: len(v) for g, v in pool.items()} }")


def score():
    text = SHEET.read_text(encoding="utf-8-sig")
    parts = re.split(r"^## (\d+)\s*$", text, flags=re.M)[1:]
    hand = {}
    for n, body in zip(parts[::2], parts[1::2], strict=True):
        found = re.findall(r"^점수:[ \t]*([0-2])?[ \t]*$", body, flags=re.M)
        hand[int(n)] = int(found[-1]) if found and found[-1] else None
    missing = [n for n, v in hand.items() if v is None]
    if missing:
        sys.exit(f"no valid grade (0, 1 or 2) for: {missing}")
    key = json.loads(KEY.read_text(encoding="utf-8"))
    for k in key:
        mark = "" if hand[k["n"]] == k["judge"] else "  <- differs"
        print(f"{k['n']:2} {k['qid']:24} {k['experiment']:30} judge {k['judge']} hand {hand[k['n']]}{mark}")
    diffs = [hand[k["n"]] - k["judge"] for k in key]
    print(f"same {diffs.count(0)} of {len(diffs)}; hand higher {sum(d > 0 for d in diffs)}, "
          f"hand lower {sum(d < 0 for d in diffs)}; two apart {sum(abs(d) == 2 for d in diffs)}")


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]]()
