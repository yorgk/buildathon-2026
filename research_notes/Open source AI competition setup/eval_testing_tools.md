# Open-source tools for local eval harnesses, adversarial test generation, and fast/selective test execution (Python first, C++ second), as of 22 Nov 2026

Method note: Version numbers and release dates come from the live PyPI JSON API, queried 2026-11-22. Star counts come from GitHub repo pages fetched with WebFetch the same day. The GitHub REST API, arxiv.org, readthedocs.io, testmon.org and discord.com were all blocked from this session. So: stars are missing for some repos, the "Names Are All You Need" paper is known only from search snippets, and the testmon and Discord pages could not be read in full. "Last release" means the last PyPI upload. This is a reasonable signal of activity, but it is not the last commit.

## Context: why the Blast Radius winner won (framing for all sections)

### Takeaway
The task asked which tests fail, with 300 s charged for every missed failure. Under that scoring, running the candidate tests beats predicting them. The tools that matter most here make execution cheap: a warm forked interpreter, code-object hot-swapping and parallel workers. Static/coverage selection tools mainly serve to make the candidate set safe and small. They are not a substitute for running it.

### Cited Findings
- Meta's Predictive Test Selection (Machalica, Samylkin, Porth, Chandra; arXiv 1810.05286) trains a classifier to estimate the chance that a test fails on a given change. It reports catching >95% of individual test failures and >99.9% of faulty changes. The authors preferred this over dynamic/coverage-based selection "due to unknown accuracy of the latter" at their scale — [arXiv/ar5iv](https://ar5iv.arxiv.org/html/1810.05286); [Meta Engineering blog, 21 Nov 2018](https://engineering.fb.com/developer-tools/predictive-test-selection/)
- A 2025 TU Wien thesis (Aichmann) replicates PTS outside Meta and notes that the original paper describes its features and training only at a high level — [TU Wien repositum](https://repositum.tuwien.at/bitstream/20.500.12708/215633/1/Aichmann%20Stefan%20-%202025%20-%20Predictive%20Test%20Selection%20A%20Replication%20Study.pdf)
- A coverage-based Python RTS tool built on pytest + coverage.py + git missed 0–2% of faults at file granularity and 16–24% at line granularity (Kauhanen et al. 2021) — [core.ac.uk PDF](https://core.ac.uk/download/479167931.pdf)

### Inferences
- The Kauhanen numbers point the same way as our loss: fine-grained static/coverage selection leaks failing tests (16–24% at line level). With 300 s per miss, a single leak cancels out a lot of saved CI seconds. A coarse-but-safe candidate set that is then actually executed dominates.
- For a rerun of this kind of track, the recipe is: (1) a safe, coarse candidate set (testmon/coverage contexts/import graph); (2) run those candidates in a warm forked interpreter after hot-patching the changed functions; (3) output only the tests that actually fail.

### Gaps
- No public write-up of the Blast Radius winner's exact implementation was found. The description in the brief is the only source.

## (a) Building a local scorer that mirrors the hidden-test score

### Takeaway
No open-source "competition harness" template is mature enough to beat a 100-line `split.py` + `run.py`. The useful pieces are pytest plugins for determinism (pytest-randomly, pytest-timeout, pytest-rerunfailures), a held-out split fixed by a seed, and a scorer that copies the official formula exactly (for Blast Radius: simulated CI seconds + 300 × missed failing tests).

### Cited Findings
- **pytest-randomly**: 5.1.0, released 2026-11-08, MIT. It randomises test order and controls `random.seed`. Useful for exposing order-dependent tests and pinning seeds so a local score is reproducible — [PyPI](https://pypi.org/project/pytest-randomly/); [GitHub](https://github.com/pytest-dev/pytest-randomly)
- **pytest-split**: 0.11.0, released 2026-02-03, MIT. It "splits the test suite to equally sized sub suites based on test execution time." It records per-test durations, which is exactly the input a simulated-CI-seconds scorer needs — [PyPI](https://pypi.org/project/pytest-split/); [docs](https://jerry-git.github.io/pytest-split)
- Flakiness distorts any local-vs-official comparison. At Google, 84% of pass→fail transitions came from flaky tests (Papadakis/Le Traon/Micco follow-up to Memon et al., "Taming Google-scale Continuous Testing", ICSE-SEIP 2017) — [Google Research](https://research.google/pubs/taming-google-scale-continuous-testing/); [ICSE-SEIP 2019 PDF](https://mpapad.github.io/publications/pdfs/ICSE-SEIP2019.pdf)
- Memon et al. avoided a "rerun recently failed tests" heuristic because it mostly reruns flaky tests — [UMD abstract](https://www.cs.umd.edu/~atif/pubs/Memon_2017_TGC_3103112.3103143-abstract.html)
- NameRTS (Wang, Pradel, Liu; arXiv 2605.25356, May 2026) built "the first Python RTS dataset with ground truth" of affected test files per commit. Treat it as a ready-made generator of holdout cases (commit → affected tests) — [arXiv PDF](https://arxiv.org/pdf/2605.25356) (abstract via search snippet only; the full text could not be fetched)

### Inferences
- Harness pattern (unchanged from CLAUDE.md, and still right):
  - `split.py` with a fixed seed, plus a holdout grouped by time or by commit. Never split randomly across near-duplicate cases.
  - `run.py --split val` computes the official formula exactly.
  - A disk cache keyed by hash.
  - Per-case try/except with a safe fallback.
- **Generator-based holdouts**: when the kit gives a repo and a scoring rule, but few labelled cases, make your own labelled cases. For Blast Radius that means taking real historical sqlglot commits, plus mutants (section b) applied to the pinned commit, running the full suite once per case to get ground-truth failing tests, and scoring your selector against those. This gives hundreds of local cases instead of a handful.
- Run each val case twice and drop tests whose outcome flips. The official score can't reward catching a flaky test, and a local scorer that counts it adds noise.

### Gaps
- No well-known open-source "competition harness template" turned up in this session's searches. This is low confidence: a search aimed at Kaggle/AIcrowd starter kits was not done, because those are ML-oriented.

## (b) Adversarial, mutant and property-based test generation

### Takeaway
For Python: **mutmut 3** (mature, fast, fork-based, coverage-selected tests) or the newer **pytest-gremlins** produce mutants. Mutants double as synthetic "commits" for a Blast-Radius-style validation set. **Hypothesis** (with `hypothesis write`, the ghostwriter) and **CrossHair** generate inputs. **Atheris** is the coverage-guided fuzzer. For C++: **Mull** (LLVM, 863★) is the practical choice; **dextool mutate** is niche (115★, written in D); **AFL++** and libFuzzer handle fuzzing.

### Cited Findings — mutation testing (Python)
- **mutmut** — [github.com/boxed/mutmut](https://github.com/boxed/mutmut). ~1.6k★, BSD-3-Clause, 3.8.1 released 2026-10-28 (active). Features: "Parallel and fast execution", "Knows which tests to execute", incremental and resumable runs, `mutmut apply <mutant>` writes a mutant to disk. Needs `fork` (Windows only via WSL). mutmut 3 mutates code only inside functions, using trampolines; mutmut 2 is still the option for module-level code — [PyPI README](https://pypi.org/project/mutmut/); [GitHub](https://github.com/boxed/mutmut)
- **Cosmic Ray** — [github.com/sixty-north/cosmic-ray](https://github.com/sixty-north/cosmic-ray). 667★, MIT, 8.9.0 released 2026-11-10 (active). "Makes small changes to your source code, running your test suite for each one" — [GitHub](https://github.com/sixty-north/cosmic-ray); [PyPI](https://pypi.org/project/cosmic-ray/). pytest-gremlins' comparison table says it has a "complex setup; distributed mode requires Celery" (a competitor's claim) — [pytest-gremlins README](https://pypi.org/project/pytest-gremlins/)
- **mutatest** — 3.1.0, last release 2022-02-20, MIT. **STALE/abandoned** — [PyPI](https://pypi.org/project/mutatest/)
- **MutPy** — 0.6.1, last release 2019-11-17. **ABANDONED** (supports Python 3.4–3.7 only) — [PyPI](https://pypi.org/project/MutPy/); [gremlins README](https://pypi.org/project/pytest-gremlins/)
- **pytest-gremlins** — [github.com/mikelane/pytest-gremlins](https://github.com/mikelane/pytest-gremlins). MIT, 1.14.3 released 2026-11-16 (very active, young). Runs as a pytest plugin (`pytest --gremlins`). Uses "mutation switching" (instrument once, toggle mutants through an env var: the mutant-schemata idea), coverage-guided test selection per mutant, content-hash caching and parallel workers. Its README's own benchmark table carries a TODO saying the numbers predate mutmut v3's parallelisation, so treat its speed claims as unverified — [PyPI README](https://pypi.org/project/pytest-gremlins/)
- **poodle** — 1.4.0 released 2026-10-31, MIT, another active Python mutation tool (not evaluated in depth) — [PyPI](https://pypi.org/project/poodle/); [GitHub](https://github.com/WiredNerd/poodle)

### Cited Findings — mutation testing (C/C++)
- **Mull** — [github.com/mull-project/mull](https://github.com/mull-project/mull). 863★, Apache-2.0, 2,142 commits, copyright running to 2026 (maintained). An LLVM-based "practical mutation testing and fault injection tool for C and C++". Tags include JIT/LLVM; based on a 2018 IEEE workshop paper — [GitHub](https://github.com/mull-project/mull)
- **dextool mutate** — [github.com/joakim-brannstrom/dextool](https://github.com/joakim-brannstrom/dextool). 115★, written in D (needs DMD/LDC), LLVM ≥14 with versions up to 20 tested, mutate plugin self-described as "production ready". Supports mutant schemata (all mutants compiled in once), with a cap on mutants per schema because large schemata can fail to compile, plus parallel testing within a schema — [GitHub](https://github.com/joakim-brannstrom/dextool); [release notes](https://github.com/joakim-brannstrom/dextool/releases?page=2); [3rd-party docs mirror](https://haliliceylan.github.io/Dextool-Docs/config-options)
- The mutant-schemata speedup for C-family code is 2×–30× (Vercammen et al. 2022, Clang-based proof of concept) — [ar5iv 2210.17215](https://ar5iv.labs.arxiv.org/html/2210.17215)
- **Dredd** (Imperial College) — a mutation tool aimed at large C++ codebases. Mentioned only; not evaluated — [github.com/mc-imperial/dredd](https://github.com/mc-imperial/dredd)

### Cited Findings — property-based testing, symbolic execution and fuzzing
- **Hypothesis** — [github.com/HypothesisWorks/hypothesis](https://github.com/HypothesisWorks/hypothesis). ~9.2k★, MPL-2.0, 6.170.17 released 2026-11-20 (very active, frequent releases), 18k+ commits — [PyPI](https://pypi.org/project/hypothesis/); [GitHub](https://github.com/HypothesisWorks/hypothesis)
- **hypothesis-auto** — 1.1.5, last release 2023-01-19. **STALE**. It auto-tests type-annotated functions; use Hypothesis' built-in ghostwriter (`hypothesis write`) instead — [PyPI](https://pypi.org/project/hypothesis-auto/)
- **HypoFuzz** — 25.11.1 released 2025-11-03. Licence is `LicenseRef-HypoFuzz` (not plain OSI; check the terms). "Adaptive fuzzing for property-based tests": runs existing Hypothesis tests as a coverage-guided fuzzer — [PyPI](https://pypi.org/project/hypofuzz/)
- **CrossHair** — [github.com/pschanely/CrossHair](https://github.com/pschanely/CrossHair). ~1.4k★, MIT (per PyPI), 0.0.114 released 2026-11-19 (active, still 0.0.x). Runs functions on symbolic inputs with an SMT solver. `crosshair diffbehavior` finds inputs where two function versions differ; `crosshair cover` generates unit tests; it can also serve as a Hypothesis backend — [GitHub](https://github.com/pschanely/CrossHair); [PyPI](https://pypi.org/project/crosshair-tool/)
- **Atheris** — [github.com/google/atheris](https://github.com/google/atheris). 1.7k★, Apache-2.0, 3.1.0 released 2026-06-17. Coverage-guided Python fuzzer built on libFuzzer, with bytecode instrumentation. Fuzzes native extensions with ASan/UBSan, and supports structure-aware fuzzing through `FuzzedDataProvider` and custom mutators. **Python 3.11–3.14 only** (3.10 and below dropped), Linux/macOS — [GitHub](https://github.com/google/atheris); [PyPI](https://pypi.org/project/atheris/)
- **Schemathesis** — [github.com/schemathesis/schemathesis](https://github.com/schemathesis/schemathesis). MIT, 4.34.0 released 2026-11-22 (very active). Property-based API testing for OpenAPI/GraphQL/gRPC. Relevant only if a track exposes an HTTP API — [PyPI](https://pypi.org/project/schemathesis/)
- **Pynguin** — [github.com/se2p/pynguin](https://github.com/se2p/pynguin). MIT, 0.48.0 released 2026-10-16 (active research tool). "Automated unit test generation for Python" (search-based) — [PyPI](https://pypi.org/project/pynguin/)
- **AFL++** — [github.com/AFLplusplus/AFLplusplus](https://github.com/AFLplusplus/AFLplusplus). ~6.9k★, mainly AGPL-3.0-or-later (some files Apache-2.0; optional commercial licence), latest release 5.03c, 5.04a in development — [GitHub](https://github.com/AFLplusplus/AFLplusplus)

### Inferences
- **The highest-leverage use of mutation tools in a Blast-Radius-style track is not test quality. It is generating labelled validation cases.** Use `mutmut apply` (or Cosmic Ray) on the pinned repo to turn each mutant into a synthetic commit, then run the full suite to get the true failing set. That gives an unlimited, held-out, generator-based validation set for the selector. Keep generated mutants separate from the train mutants, e.g. by splitting on module.
- For classification/LLM tracks: use Hypothesis strategies, or CrossHair `diffbehavior` between your rule function and a reference, to produce edge-case inputs. Keep any generator-derived cases out of the val split if the generator was tuned on val.
- C++/ESP32-style tracks: Mull needs a Clang/LLVM toolchain that matches its supported versions. Check the install docs early, because version matching is the usual time sink (inference; not verified against Mull's docs, which were not readable here).

### Gaps
- Head-to-head speed numbers (mutmut 3 vs gremlins vs Cosmic Ray) on a real repo: no neutral benchmark found.
- Mull's supported LLVM versions and latest release date: not readable from the fetched page.
- The `hypothesis write` ghostwriter is known from Hypothesis docs (readthedocs was blocked); the GitHub page fetched did not mention it.

## (c) Test impact analysis / regression test selection (RTS)

### Takeaway
**pytest-testmon** is the mature dynamic (coverage-fingerprint) selector. **pytest-impacted** is the active static (import-graph/AST) selector. pytest-picked is a git-diff heuristic. Research tools (pytest-ekstazi, pytest-rts, NameRTS) are stale or paper-only. For scoring that charges 300 s per miss, use these to build the candidate set, then execute it.

### Cited Findings
- **pytest-testmon** — [github.com/tarpas/pytest-testmon](https://github.com/tarpas/pytest-testmon). ~1.0k★, MIT, 2.3.1 released 2026-11-19 (active). "Selects tests affected by changed files and methods". The first `pytest --testmon` run builds `.testmondata`; later runs execute only the affected tests. The project runs a CI pilot programme where "no tests are deselected initially" — [PyPI README](https://pypi.org/project/pytest-testmon/); [GitHub](https://github.com/tarpas/pytest-testmon)
- **pytest-impacted** — [github.com/promptromp/pytest-impacted](https://github.com/promptromp/pytest-impacted). MIT, 0.38.1 released 2026-11-13 (active, labelled **beta**). Works from git diff + AST + transitive import graph, with no imports at analysis time. Aware of conftest and dependency files, supports custom invalidation globs, works under xdist, has an `impacted-tests` CLI and an optional Rust extension (37–65× faster import parsing). Python 3.11+. Fails open: if git is unavailable it runs every test — [PyPI README](https://pypi.org/project/pytest-impacted/)
- **pytest-picked** — 0.5.1, last release 2024-11-06, MIT. "Run the tests related to the changed files" (file-name heuristic). **Quiet/slow-moving** — [PyPI](https://pypi.org/project/pytest-picked/)
- **pytest-fastest** — 0.0.12, last release 2023-10-04. "Use SCM and coverage to run only needed tests". **STALE** — [PyPI](https://pypi.org/project/pytest-fastest/)
- **pytest-incremental** — 0.6.0, last release 2021-04-24. **STALE** — [PyPI](https://pypi.org/project/pytest-incremental/)
- **pytest-rts** (F-Secure) — 2.5.0, last release 2021-05-17, Apache-2.0. Coverage-based RTS. **STALE**. This is likely the tool behind the Kauhanen et al. paper (0–2% missed faults at file level, 16–24% at line level) — [PyPI](https://pypi.org/project/pytest-rts/); [paper](https://core.ac.uk/download/479167931.pdf)
- **pytest-ekstazi** — 1.0.0, last release 2022-09-10. Implements Ekstazi (Gligoric, Eloussi, Marinov). **STALE** — [GitHub](https://github.com/Igorxp5/pytest-ekstazi); [PyPI](https://pypi.org/project/pytest-ekstazi/)
- **pytest-ranking** (Cheng, Ke, Marinov, FSE Companion 2025) — 0.3.4, released 2025-04-08, MIT. Regression test *prioritisation* (failing tests first), evaluated on 4,308 builds of 14 Python projects — [FSE 2025 demo](https://conf.researchr.org/details/fse-2025/fse-2025-demonstrations/14/pytest-ranking-A-Regression-Test-Prioritization-Tool-for-Python); [PyPI](https://pypi.org/project/pytest-ranking/)
- **NameRTS** (arXiv 2605.25356, May 2026). Builds a bipartite graph of code elements ↔ names, then selects a test if a modified element can reach a name the test uses. Targets Python's dynamic typing (imprecise call graphs) and eager imports (file-level RTS too conservative). One snippet says the BabelRTS baseline is safe on only 76.6% of commits. NameRTS's own headline numbers could not be retrieved — [arXiv](https://arxiv.org/pdf/2605.25356)
- **coverage.py** — [github.com/coveragepy/coveragepy](https://github.com/coveragepy/coveragepy) (repo moved from nedbat/). Apache-2.0, 7.17.4 released 2026-11-20 (very active). **pytest-cov** 7.1.0, released 2026-03-21, MIT — [PyPI coverage](https://pypi.org/project/coverage/); [PyPI pytest-cov](https://pypi.org/project/pytest-cov/)
- **tach** (gauge-sh) — 0.35.3 released 2026-10-06, MIT. Module-boundary/import-graph enforcement. Its import-graph output could serve as a static impact map — [PyPI](https://pypi.org/project/tach/)
- **Meta PTS**: ML over change/test features, >95% of failing tests caught — [ar5iv](https://ar5iv.arxiv.org/html/1810.05286). **Google TAP**: ~4.2M tests in CI; transition-based selection studied in "Assessing Transition-based Test Selection Algorithms at Google" — [Google Research](https://research.google/pubs/assessing-transition-based-test-selection-algorithms-at-google/); [Memon et al.](https://research.google/pubs/taming-google-scale-continuous-testing/)

### Inferences
- Use coverage.py dynamic contexts (`--cov-context=test` in pytest-cov, or `[run] dynamic_context = test_function`) to get a per-test line map from one full run on the pinned commit. Then a test's candidates are the tests whose covered lines intersect the diff hunks, plus every test under a changed conftest/fixture, plus tests importing any changed module-level code. (From prior knowledge of coverage.py; the docs were not re-verified this session because readthedocs was blocked.)
- Known blind spots of coverage-based selection, which is why we lost:
  - Changes to module-level code, decorators and class bodies run at import time, so coverage attributes them to collection rather than to any test.
  - Data files and grammar tables. sqlglot has dialect tables and tokenizer maps.
  - Tests whose failure comes from a *new* code path the old coverage never touched.
  - Parametrised tests sharing one function.
  Static selection (pytest-impacted, NameRTS) closes some of these at the cost of precision. Execution closes them all.
- Under the Blast Radius scoring rule, a selected test that passes costs only its CI seconds. A missed failure costs 300 s. Optimal selection therefore leans heavily toward recall, and execution-based confirmation is the only way to get recall to ~100% while keeping precision.

### Gaps
- testmon's exact granularity and reliability write-up (testmon.org blog) could not be fetched. Per its PyPI summary it fingerprints "changed files and methods".
- NameRTS: tool URL, safety/precision numbers, and whether code is released are all unknown (arxiv blocked).
- Meta's newer (post-2018) test selection work and Google's 2020s papers were not retrieved.

## (d) Fast test execution: parallelism, warm/forked interpreters, hot-swapping, sharding

### Takeaway
This is the category that decided Blast Radius:
1. Import the package and collect tests once in a parent.
2. Hot-patch the changed functions, jurigged-style: rewrite `__code__` in place.
3. Fork a child per test or batch, so state stays isolated.
4. Spread the children across cores with xdist-style workers.
5. Pack batches with LPT using recorded durations.

Off-the-shelf pieces exist (pytest-xdist, pytest-forked, pytest-fast, jurigged), but the winning combination is custom glue of about 200 lines.

### Cited Findings
- **pytest-xdist** — [github.com/pytest-dev/pytest-xdist](https://github.com/pytest-dev/pytest-xdist). ~1.9k★, MIT, 3.8.0 released 2025-07-01 (mature; last release over a year ago, but this is the pytest-dev standard). `-n auto` spawns one worker per CPU — [GitHub](https://github.com/pytest-dev/pytest-xdist); [PyPI](https://pypi.org/project/pytest-xdist/)
- **pytest-forked** — 1.7.5, released 2026-08-08, MIT. Runs each test in a forked subprocess for *isolation* (it survives segfaults), not for speed; POSIX only — [PyPI](https://pypi.org/project/pytest-forked/)
- **pytest-isolate** — 0.0.18, released 2026-11-22, MIT. "Run pytest tests in isolated subprocesses" (active, early) — [PyPI](https://pypi.org/project/pytest-isolate/)
- **pytest-fast** — 0.17.0, released 2026-10-31. "Resident forkserver-based pytest accelerator — collect once, fork warm workers, idempotently respawn on source/env change. POSIX only." **The closest off-the-shelf match to the winning pattern**, but young and with no licence listed on PyPI — [PyPI](https://pypi.org/project/pytest-fast/)
- **forkserver** (pytest plugin) — 0.1.2, released 2025-01-16, minimal — [PyPI](https://pypi.org/project/forkserver/)
- **ltest / pytest-local** (daskol) — a forking pytest server that preloads heavy modules (e.g. JAX) — [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fdaskol%2Fpytest-local)
- **pyseidon** — 0.1.3, last release 2017. "Boot-once, run-many-times": the server does one-time setup and forks per client. **ABANDONED**, but the reference design is clear — [GitHub](https://www.github.com/gdb/pyseidon); [PyPI](https://pypi.org/project/pyseidon/)
- **Discord "pytest daemon"** — an in-house warm process that reloads only changed modules. Slow global conftest imports and session fixtures had dominated runtime; the daemon cut median test time from 20 s to 2 s. Internal, not open-sourced — [Discord blog](https://discord.com/blog/pytest-daemon-10x-local-test-iteration-speed) (summary via search; the page itself was blocked)
- CPython's `multiprocessing` forkserver supports preloading modules in the server before forking children. Buffered stdout/stderr must be flushed so children don't inherit it — [CPython forkserver.py](https://chromium.googlesource.com/external/github.com/python/cpython/+/369f04a1bcc26ddd05e2910d32d7008132b81a3c/Lib/multiprocessing/forkserver.py)
- **jurigged** — [github.com/breuleux/jurigged](https://github.com/breuleux/jurigged). ~1.7k★, MIT, 0.6.1 released 2025-05-13 (slow-moving). How it works:
  - Diffs source per function/method, executes the new code, finds old functions via `gc.get_referrers()` and swaps their `__code__`.
  - On a module change, re-runs only the changed lines.

  Limitations:
  - Running functions, generators and async functions keep their old code.
  - Instances can end up with new methods but old data.
  - Decorators and closures may update only partially.
  - Not thread-safe.

  **This is the "code-object swapping + rerun only affected statements" mechanism the winner described** — [GitHub](https://github.com/breuleux/jurigged); [PyPI](https://pypi.org/project/jurigged/)
- **reloadium** — ~3.0k★, Apache-2.0 on GitHub, but the PyPI package ships with no licence field. 1.5.1, last release 2024-05-22, 57 commits in the public repo. A hot-reload/profiling tool centred on PyCharm. **STALE on PyPI.** The public repo seems to be mainly a wrapper/issue tracker (inference from the low commit count) — [GitHub](https://github.com/reloadware/reloadium); [PyPI](https://pypi.org/project/reloadium/)
- **"pytest-hot-reload"**: no PyPI package by this name exists (the PyPI JSON lookup failed on 2026-11-22). The nearest real tools are pytest-fast, jurigged and pytest-watcher (0.6.3, released 2026-01-10, rerun on file change) — [PyPI pytest-watcher](https://pypi.org/project/pytest-watcher/)
- **pytest-split** — duration-based splitting into equal sub-suites (sharding), 0.11.0 released 2026-02 — [PyPI](https://pypi.org/project/pytest-split/)
- **pytest-run-parallel** (Quansight Labs) — 0.10.0, released 2026-08-04, MIT. Runs tests *concurrently in threads* (aimed at free-threaded CPython). Not a speed-up for a normal suite — [PyPI](https://pypi.org/project/pytest-run-parallel/)
- **Bazel / Pants** — hermetic, target-level test caching and selection (Google TAP runs Bazel-style targets). Too heavy to adopt for one repo within a 40-hour event — [Google Research](https://research.google/pubs/taming-google-scale-continuous-testing/)

### Inferences
- Recipe for a Blast-Radius-type rerun (synthesis, not from one source):
  1. The parent process imports sqlglot and runs pytest collection once (seconds saved per run).
  2. Apply the diff by swapping function code objects, jurigged-style. If the diff touches module-level statements, re-execute those statements in the module namespace. If the patch fails, fall back to a cold subprocess.
  3. Fork per candidate batch (fork isolates mutations to global state).
  4. Order candidates by predicted failure probability and pack batches across cores with LPT (longest processing time first, from recorded durations), so wall time ≈ max(shard time).
  5. Add a per-test timeout (pytest-timeout) so a hang never costs the whole case.
- Correctness traps in a warm process:
  - Module-level caches and `functools.lru_cache` built from old code.
  - Dialect registries filled at import (sqlglot dialects register in a metaclass), so a changed class body needs a module re-import, not just a code swap.
  - Enum/class-attribute changes.
  - Fixtures with session scope.

  Fall back to a cold run whenever the diff touches class bodies or module top-level code.
- C++ equivalent: ccache/sccache plus building only the affected test targets (CTest `-R`, Bazel), plus GoogleTest sharding env vars. Not researched in depth.

### Gaps
- No public benchmark compares pytest-fast vs pytest-xdist vs a hand-rolled fork server.
- pytest-fast's source repo, licence and star count were not found (the PyPI page lists no project URL).
- Star counts for pytest-split, pytest-picked, pytest-impacted, pytest-gremlins and pynguin were not retrieved (GitHub API blocked).
