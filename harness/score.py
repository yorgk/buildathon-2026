"""Scoring helpers: accuracy, per-label recall, and the confusion pairs that matter most.

Change accuracy() at kickoff if the official metric is different (F1, exact match on a field,
tolerance on a number). Keep it identical to the official rule, or local scores will mislead.
"""
from collections import Counter


def accuracy(pairs):
    """pairs: list of (prediction, label). Returns fraction correct."""
    return sum(p == y for p, y in pairs) / len(pairs) if pairs else 0.0


def report(rows):
    """rows: list of (id, prediction, label). Prints a short summary, returns accuracy."""
    acc = accuracy([(p, y) for _, p, y in rows])
    print(f"accuracy {acc:.3f}  ({sum(p == y for _, p, y in rows)}/{len(rows)})")
    labels = Counter(y for _, _, y in rows)
    hits = Counter(y for _, p, y in rows if p == y)
    print("per-label recall:")
    for lab, n in labels.most_common():
        print(f"  {str(lab):30s} {hits[lab]:4d}/{n:<4d} {hits[lab] / n:.2f}")
    conf = Counter((y, p) for _, p, y in rows if p != y)
    if conf:
        print("top confusions (truth -> predicted):")
        for (y, p), n in conf.most_common(8):
            print(f"  {str(y)} -> {str(p)}: {n}")
    return acc
