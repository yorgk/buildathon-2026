"""The ONLY file that knows the challenge kit's data format.

Everything else in this repo works on cases shaped like:
    {"id": str, "input": <anything>, "label": <anything or None>}

At kickoff, rewrite load_labeled() (and load_unlabeled() if the kit ships unlabeled inputs) to read
the real kit from data/. Until then it reads the fake example in data/_example/ so every command
runs end to end.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EXAMPLE = DATA / "_example" / "cases.jsonl"


def load_labeled():
    """Return a list of {"id", "input", "label"} for every labeled example in the kit."""
    path = EXAMPLE  # <-- point this at the real kit at kickoff
    cases = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                row = json.loads(line)
                cases.append({"id": str(row["id"]), "input": row["input"], "label": row.get("label")})
    return cases


def load_unlabeled():
    """Inputs the kit gives without labels (if any), same shape with label=None."""
    return []


def format_output(predictions):
    """Turn {id: prediction} into whatever the official submission expects.

    Edit at kickoff. Default: JSON lines of {"id", "prediction"}.
    """
    return "\n".join(json.dumps({"id": k, "prediction": v}) for k, v in predictions.items())
