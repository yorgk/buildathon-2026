"""The solution. predict(case_input) -> label.

Structure (keep it this way, it makes error analysis and logging easy):
  1. rules()      cheap deterministic patterns that decide a case with certainty
  2. llm()        optional model call with structured output, validated in code
  3. fallback     most common label, so no case ever crashes the submission

Everything below is a placeholder for the fake example data. Replace at kickoff.
"""
import hashlib
import json
import os
from pathlib import Path

ALLOWED = None          # set to the kit's list of valid labels, e.g. ["timeout", "syntax_error", ...]
MOST_COMMON = "flaky_test"  # placeholder for the example data; set from real training labels
USE_LLM = os.getenv("USE_LLM", "0") == "1"
MODEL = os.getenv("MODEL", "")          # pin a specific model name before the deadline
CACHE = Path(__file__).resolve().parent.parent / ".cache"


def rules(x):
    """Return a label when a pattern decides the case for certain, else None."""
    text = x if isinstance(x, str) else json.dumps(x)
    if "SyntaxError" in text:
        return "syntax_error"
    if "Killed" in text or "out of memory" in text.lower():
        return "out_of_memory"
    if "exceeded" in text and "timeout" in text.lower():
        return "timeout"
    return None


def trim(x, tail=150):
    """Shrink a long text input: keep error-looking lines plus the last `tail` lines."""
    if not isinstance(x, str):
        return x
    lines = x.splitlines()
    keys = ("error", "fail", "exception", "exit code", "fatal")
    hits = [l for l in lines if any(k in l.lower() for k in keys)]
    return "\n".join(hits[:50] + ["..."] + lines[-tail:])


def _cached(prompt):
    CACHE.mkdir(exist_ok=True)
    key = hashlib.sha256((MODEL + "\n" + prompt).encode()).hexdigest()
    p = CACHE / f"{key}.json"
    if p.exists():
        return json.loads(p.read_text())
    import litellm  # imported lazily so the harness runs without an API key
    resp = litellm.completion(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        response_format={"type": "json_object"},
    )
    out = json.loads(resp.choices[0].message.content)
    p.write_text(json.dumps(out))
    return out


def llm(x):
    """Ask the model for exactly one allowed label as JSON; return None if invalid."""
    if not (USE_LLM and MODEL and ALLOWED):
        return None
    prompt = (
        "Classify the input. Answer with JSON {\"label\": ..., \"evidence\": ...}.\n"
        f"label must be exactly one of: {ALLOWED}\n\nINPUT:\n{trim(x)}"
    )
    try:
        out = _cached(prompt)
        label = out.get("label")
        return label if label in ALLOWED else None
    except Exception:
        return None


def predict(x):
    try:
        return rules(x) or llm(x) or MOST_COMMON
    except Exception:
        return MOST_COMMON
