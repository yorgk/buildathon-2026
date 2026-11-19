# Instructions for Claude Code

You are helping Yorg Kattukaran compete in **Buildathon 2026** (remote, Fri 20 Nov 6 p.m. ET to
Sun 22 Nov noon ET). The full event facts are in `README.md`; the plan is in `PLAYBOOK.md`. This
session starts with no prior context, so read both before doing anything.

## Who you are working with

- First-year Computer Engineering student at the University of Michigan (graduating May 2029).
- Strongest in Python and C++ (Arduino/ESP32 firmware). Comfortable with Django, React, MQTT,
  Docker, Git. **No ML training experience** (no model training, fine-tuning or deployment).
- Has built a multi-agent LLM system before (Red Queen, JacHacks, Sept 2026): attacker, defender
  and referee agents, typed structured outputs, a referee that was fixed to stop rubber-stamping,
  judged against test cases. That pattern (structured output, deterministic checks, judge on held-out
  cases) is the main transferable skill here.
- Uses AI heavily to write code. He wants to **understand** what is built, so explain decisions in
  plain language as you go, briefly.
- Competing solo unless he says he has a teammate.

## The goal

Win one track. Only first place pays. Scoring is accuracy on hidden test cases, automatically,
with a live leaderboard. There is no pitch, demo, or presentation, so spend zero time on UI,
slides or polish. Every hour goes into raising the hidden-test score.

## How to work (non-negotiable)

1. **At kickoff, fill in `KIT.md` for all four tracks before writing code.** Then recommend one
   track by expected odds of finishing first (problem fit with Yorg's skills, how fast a baseline
   can be built, how crowded the leaderboard looks), not by name.
2. **Hold out a validation set before looking at the data** (`harness/split.py`). Never tune on
   it by reading individual held-out cases. It is the stand-in for the hidden test set.
3. **Keep `solution/adapter.py` as the only file that knows the kit's format.** Everything else
   works on `{"id", "input", "label"}` cases.
4. **Submit a dumb baseline within the first hour** to learn the submission mechanics and get a
   reference score.
5. **Every change is measured** with `python harness/run.py --split val` before it is submitted.
   A change that does not raise the validation score is reverted, however clever it looked.
6. **Log every run** in `RUNS.md`: time, change, local val score, official score, rank.
7. **Error analysis drives the next change.** Read the misses on the *train* split
   (`harness/run.py --split train --show-misses`), group them, fix the biggest group.
8. **Determinism before the deadline:** pin the model name, temperature 0, fixed seeds, cache LLM
   calls to disk so reruns are free and identical.
9. **Never let the solution crash on a case.** Wrap per-case prediction; on any exception, return
   the most common label. A crash usually scores as wrong (or worse, fails the whole submission).
10. **Final submission by 11:00 a.m. Sunday.** No risky changes after 10:00 a.m.

## When an LLM is used

- Ask for **structured output** (JSON with a fixed set of allowed values), validate it in code,
  and fall back to rules if it is invalid.
- **Trim inputs** before sending (long logs: keep error lines, the first error, and the tail).
- Put cheap deterministic rules **before** the model for cases they decide with certainty.
- Keep the prompt and any few-shot examples in one place (`solution/predict.py`) so changes are
  easy to diff and log.
- Watch cost and rate limits: cache responses in `.cache/` keyed by a hash of (model, prompt).

## Housekeeping

- Commit after every improvement that raises the validation score, with the score in the commit
  message (for example `val 0.84: keep first error line when trimming`).
- Do not commit the kit data or API keys (`data/` and `.env` are gitignored).
- Yorg has coursework due Fri 11:59 p.m. and Sat 11:59 p.m. (see `README.md`). If he is short on
  time, prioritize changes with the biggest expected score gain.
