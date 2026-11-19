"""Run the solution over a split and score it.

    python harness/run.py --split val                 # the number that decides keep or revert
    python harness/run.py --split train --show-misses # read these for error analysis
    python harness/run.py --split all                 # crash check on every labeled case

Never use --show-misses on val: reading held-out cases leaks them into your decisions.
"""
import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from harness.score import report  # noqa: E402
from solution.adapter import DATA, load_labeled  # noqa: E402
from solution.predict import predict  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["train", "val", "all"], default="val")
    ap.add_argument("--show-misses", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    if a.show_misses and a.split == "val":
        sys.exit("Refusing: reading val misses leaks the held-out set. Use --split train.")
    cases = load_labeled()
    if a.split != "all":
        split = json.loads((DATA / "split.json").read_text())
        keep = set(split[a.split])
        cases = [c for c in cases if c["id"] in keep]
    if a.limit:
        cases = cases[: a.limit]
    print("label counts:", dict(Counter(json.dumps(c["label"]) for c in cases).most_common()))
    t0 = time.time()
    rows, crashes = [], 0
    for c in cases:
        try:
            p = predict(c["input"])
        except Exception as e:  # predict() should never raise; count it if it does
            crashes += 1
            p = None
            print(f"CRASH {c['id']}: {e!r}")
        rows.append((c["id"], p, c["label"]))
    report(rows)
    print(f"{len(rows)} cases in {time.time() - t0:.1f}s, crashes {crashes}")
    if a.show_misses:
        for cid, p, y in rows:
            if p != y:
                c = next(x for x in cases if x["id"] == cid)
                text = c["input"] if isinstance(c["input"], str) else json.dumps(c["input"])
                print(f"\n--- {cid}: truth {y!r}, predicted {p!r}\n{text[:800]}")


if __name__ == "__main__":
    main()
