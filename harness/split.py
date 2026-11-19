"""Carve a held-out validation set once, before looking at the data.

    python harness/split.py --holdout 0.25 --seed 7

Writes data/split.json = {"train": [ids], "val": [ids]}. Stratified by label so rare labels appear
in both. Refuses to overwrite an existing split unless --force, so the val set stays fixed.
"""
import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from solution.adapter import DATA, load_labeled  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", type=float, default=0.25)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    out = DATA / "split.json"
    if out.exists() and not a.force:
        sys.exit(f"{out} exists; the val set must stay fixed. Use --force only if the kit changed.")
    by_label = defaultdict(list)
    for c in load_labeled():
        by_label[json.dumps(c["label"])].append(c["id"])
    rng = random.Random(a.seed)
    train, val = [], []
    for ids in by_label.values():
        rng.shuffle(ids)
        k = max(1, round(len(ids) * a.holdout)) if len(ids) > 1 else 0
        val += ids[:k]
        train += ids[k:]
    out.write_text(json.dumps({"train": sorted(train), "val": sorted(val)}, indent=1))
    print(f"train {len(train)}  val {len(val)}  -> {out}")


if __name__ == "__main__":
    main()
