# Playbook

## The loop that wins this format

```
read misses -> group them -> one targeted fix -> score on val -> keep or revert -> log -> submit
```

Everyone will use roughly the same models. The margin comes from the boring parts: how inputs are
trimmed, which rules run before the model, how hard or ambiguous cases are handled, and how fast
you can measure a change honestly.

## Timeline

| When | Do |
|---|---|
| Fri 6:00-7:00 | Read all four kits. Fill `KIT.md`. Pick a track by odds of first place. |
| Fri 7:00-8:00 | Edit `solution/adapter.py`. Run `harness/split.py`. Write keyword or majority-class baseline. Score it. **Submit it.** |
| Fri night | First real approach (rules plus LLM, or a simple model). Get a clean val score. Submit. Sleep. |
| Sat | Error-analysis rounds. Each round: biggest group of misses, one fix, measure, keep or revert, submit. Watch the leaderboard. |
| Sun 8:00-10:00 | Last improvements. Full run on all labeled data to check nothing crashes. Pin everything. |
| Sun 10:00-11:00 | Final submission. No changes after. |
| Sun 12:00 | Leaderboard freezes. |

## Worked example (illustrative only; the real problem is unknown until kickoff)

Track: RWX, "find what broke the build."

**Kit:** 200 labeled failed CI logs, a list of 12 causes (`flaky_test`, `dependency_version`,
`syntax_error`, `out_of_memory`, `timeout`, `missing_env_var`, ...), and a submit command that
runs your code on 100 hidden logs. Score = percent correct.

1. **Baseline (Fri 7 p.m.).** Split 150 train / 50 val. Keyword rules:
   ```python
   if "ERESOLVE" in log or "version conflict" in log: return "dependency_version"
   if "SyntaxError" in log: return "syntax_error"
   if "Killed" in log or "OOM" in log: return "out_of_memory"
   return MOST_COMMON
   ```
   Val 41%. Submit: 39%. Now the mechanics are known.
2. **Add an LLM (Fri night).** Trim each log to error-ish lines plus the last 150 lines. Prompt
   with the fixed list of causes; require JSON `{"cause", "evidence_line"}`; validate; fall back
   to rules if invalid. Val 68%. Submit: 66%.
3. **Error analysis (Sat).** Misses on train, grouped:
   - 6 `flaky_test` predicted, truth `timeout`; logs say `exceeded 600s`. Fix: timeout rule runs first.
   - 4 where the real error was near the top and got trimmed away. Fix: always keep the first error line.
   - 3 genuinely ambiguous (OOM that also timed out). Fix: copy the labelling convention the train set uses.
   Each fix measured on val; one fix lowered the score and was reverted. Val 84%. Submit: 82%.
4. **Lock-in (Sun).** Temperature 0, pinned model, cached calls, no crash on any of the 200 labeled
   logs. Final submit at 10:45.

## Choosing a track at kickoff

Score each kit 1-5 on:
- **Baseline speed:** can a working submission exist within an hour?
- **Fit:** text and logs plus LLMs (strong), structured data and rules (strong), ML model training
  (weak: no prior experience), robotics or physical data (interesting, depends on format).
- **Headroom:** is there obvious room above a naive baseline that careful error analysis can take?
- **Crowding:** which leaderboard is filling fastest by Saturday morning? Fewer strong teams = better odds.

## Common traps

- Tuning on the validation cases by reading them. That inflates val and hides the real score.
- Chasing one rare error type while a common one is unfixed.
- Changing the prompt and the trimming and the rules in one go, then not knowing what helped.
- Nondeterministic LLM output near the deadline. Temperature 0 and a disk cache.
- A last-minute change that crashes on an unusual hidden case.
