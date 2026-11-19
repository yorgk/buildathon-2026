# Buildathon 2026 (Builders at Ohio State)

Everything needed to start this event from zero. If you are a Claude Code session, read
`CLAUDE.md` first, then this file, then `PLAYBOOK.md`.

## The event (facts, as of 18 Nov 2026)

| | |
|---|---|
| Host | Builders at Ohio State, https://www.joinbuilders.org/buildathon |
| When | **Fri 20 Nov 2026, 6:00 p.m. ET** to **Sun 22 Nov 2026, 12:00 p.m. ET** (about 42 hours) |
| Where | Remote. Optional in-person kickoff (Evans Lab 1008) and closing (Hitchcock Hall 131) at Ohio State. Yorg competes remotely from Ann Arbor. |
| Cost | Free |
| Team | Solo or one teammate. Each person registers individually with a verified .edu email, then creates or joins a team. |
| Tracks | Four, from **Databricks**, **RWX**, **Machina** and **Builders**. **$5,000 to the top final score in each track.** $20,000 total. |
| Judging | None. No pitches. Submissions are scored automatically against **test cases you never see**, shown on a live leaderboard. |
| Scoring | Accuracy on a fixed set of hidden test cases (the site's example: 100 cases, higher accuracy wins). |
| Rules | Winner takes all: second place gets nothing. Leaderboards freeze at noon Sunday. |
| Problems | **Not announced yet.** The challenge kit is released at kickoff. The only example on the site is "Find what broke the build." |
| AI tools | Assumed allowed (Yorg, 18 Nov). Confirm in the kit. |
| Contact | hi@joinbuilders.org |
| Registered as | yorgk@umich.edu |

Unknown until kickoff: submission format (API, upload, repo, language), whether LLM credits are
provided, the four actual problems.

## The sponsors (what each track will probably look like)

- **RWX** (Columbus, Ohio; $12M Series A, Aug 2026). CI/CD and code-execution platform built for
  AI coding agents ("Mint"; task-based DAG pipelines, content-based caching). Their problem is
  likely the site's example: given failed build logs, identify what broke. That is log parsing plus
  classification, probably with an LLM. **Closest to Yorg's past work** (Red Queen: agents judged
  against hidden test cases).
- **Databricks**: data and ML platform. Likely a data or ML prediction problem scored against
  labels.
- **Machina**: identity not confirmed. The best-known match is Machina Labs (AI-driven robotic
  metal manufacturing). If so, possibly manufacturing or robotics data. Treat as unknown.
- **Builders**: the host's own track. Unknown.

## Yorg's weekend (calendar conflicts)

| When | What |
|---|---|
| Fri 6:00-7:00 p.m. | Kickoff (calendar block). Overlaps MSAIL Competitive Build (GGBL 2517, 6-8 p.m.), which is itself buildathon work time. |
| Fri 11:59 p.m. | PHYSICS 140 MP-11 due |
| Sat 11:59 p.m. | ENGR 101 Lab 12 autograder + exercises, Lecture Reflection 12 due |
| Sun 11:00 a.m.-12:00 p.m. | Final submissions (calendar block). Leaderboard freezes at noon. |
| Sun 1:00 p.m. | MATH 215 SI session |

Do the coursework before Friday evening if at all possible.

## Repo layout

```
CLAUDE.md          instructions for a fresh Claude Code session (read first)
PLAYBOOK.md        the hour-by-hour plan and the iteration loop, with a worked example
KIT.md             fill in at kickoff: what each track's kit actually contains
RUNS.md            log of every local score and every official submission
harness/split.py   carve a held-out validation set you never look at
harness/score.py   score predictions against labels (accuracy + confusion + misses)
harness/run.py     run solution/predict.py over a split and score it, in one command
solution/adapter.py  the ONLY file that knows the kit's data format (edit at kickoff)
solution/predict.py  the solution: rules first, then an optional LLM step
data/              kit data goes here (gitignored)
notes/             error analysis notes, one file per session
```

## Quick start (after the kit drops)

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # add an API key if you use an LLM
# 1. put the kit in data/ and edit solution/adapter.py to read it
python harness/split.py --holdout 0.25 --seed 7        # makes data/split.json once
python harness/run.py --split val                      # score on held-out cases
```

The harness ships with a tiny fake dataset (`data/_example/`) so every command above runs before
kickoff. The example baseline deliberately misses `dependency_version` (80% on val), so you can
practice one error-analysis round on it. Delete it once the real kit is in.
