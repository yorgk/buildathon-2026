# Claude Code ecosystem and multi-agent coding orchestration (as of 22 Nov 2026)

Method note: the `gh` CLI and api.github.com were blocked for this session's direct shell, so repo stats come from the GitHub search API fetched through WebFetch on 2026-11-22. "Stars" and "last push" below are those values, rounded (k = thousands). "Last push" is the repo's `pushed_at`, so it shows the latest activity on any branch and does not prove a release. Where a repo did not come back in the search, I say so. A few star counts look very high (for example obra/superpowers at about 324k). I report them as the API returned them and did not verify them another way.

Needs legend: **[P]** = parallel prototyping of 3+ competing approaches. **[R]** = fresh-eyes / adversarial review and bug-finding. **[C]** = coordinating many sessions. **[U]** = usage and rate-limit planning.

## 1. Orchestrators for running many Claude Code (or other agent) instances in parallel

### Takeaway
The default choice is now Claude Code's built-in features: `claude -w <name>` worktrees, background subagents, `/batch`, `claude agents` (agent view), cross-session messaging and experimental agent teams. They cover most [P]/[C] needs with no third-party code. Of the third-party tools, claude-squad (tmux + worktrees, any CLI agent) and ccmanager are the maintained lightweight options. Vibe Kanban is sunsetting, crystal is stale, uzi is abandoned, and claude-flow/ruflo is widely called hype-heavy.

### Cited Findings
**Built-in (Anthropic, Claude Code itself; anthropics/claude-code ~157k stars, pushed 2026-11-22, proprietary licence / no SPDX)** — [GitHub API search](https://api.github.com/search/repositories?q=repo:anthropics/claude-code)
- `claude -w feature-auth` starts a session in a new git worktree. The desktop app runs several side by side, and cloud sessions run them remotely. `.worktreeinclude` (gitignore syntax) copies gitignored files such as `.env` into each worktree. `worktree.symlinkDirectories` handles big directories such as node_modules. Empty worktrees are removed automatically. Worktrees from `claude -p --worktree` must be removed manually with `git worktree remove`. — [Best practices](https://code.claude.com/docs/en/best-practices)
- `/batch <instruction>` splits one large mechanical change into 5 to 30 units, each in its own worktree that opens a PR or reports back. `claude agents` (research preview) is one screen for all background sessions on the machine. — [Best practices](https://code.claude.com/docs/en/best-practices)
- Subagents run in the background by default. They pay off for parallelism, for keeping noisy output out of the main context, and for an independent reviewer. They cost tokens, and "Handing the same task to a subagent doesn't make the answer any better. A fresh reviewer does help." — [Best practices](https://code.claude.com/docs/en/best-practices)
- **Agent teams:** experimental and off by default. Enable with `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`. A lead session, teammates in their own context windows, a shared task list (file-locked claiming, dependencies) and per-agent mailboxes at `~/.claude/teams/{team}/inboxes/`. Display is in-process or split panes (`teammateMode: "auto"`, which needs tmux or iTerm2). Hooks `TeammateIdle`, `TaskCreated` and `TaskCompleted` can block with exit code 2 as quality gates. — [Agent teams docs](https://code.claude.com/docs/en/agent-teams)
- Agent teams' documented best uses include "Debugging with competing hypotheses" (a sample prompt has 5 teammates try to disprove each other's theories) and parallel code review with separate security, performance and test-coverage lenses. Recommended size is 3-5 teammates with 5-6 tasks each. Two teammates editing the same file overwrite each other. — [Agent teams docs](https://code.claude.com/docs/en/agent-teams)
- Agent team limitations: `/resume` does not restore in-process teammates; task status can lag; one team per session; no nested teams; the lead is fixed. In `-p`/Agent SDK (non-interactive) mode, teammates are not spawned. Token cost scales linearly with teammates. — [Agent teams docs](https://code.claude.com/docs/en/agent-teams)
- Cross-session messaging lets Claude pass findings between sessions you run yourself, which is lighter than a team. — [Agent teams docs](https://code.claude.com/docs/en/agent-teams)

**Third-party orchestrators** (stats from [GitHub API search, batch 1](https://api.github.com/search/repositories?q=repo:smtg-ai/claude-squad+repo:stravu/crystal+repo:kbwo/ccmanager+repo:devflowinc/uzi+repo:BloopAI/vibe-kanban+repo:dagger/container-use) unless noted)
| Tool | URL | Stars | Last push | Licence | What it does | Needs | Status |
|---|---|---|---|---|---|---|---|
| claude-squad | https://github.com/smtg-ai/claude-squad | 8.8k | 2026-11-13 | AGPL-3.0 | TUI managing Claude Code/Codex/Gemini/Aider/Amp in tmux sessions, each in its own git worktree | P, C | Active |
| ccmanager | https://github.com/kbwo/ccmanager | 1.3k | 2026-10-27 | MIT | Session manager for multiple coding-agent CLIs (worktree-based) | P, C | Active |
| crystal | https://github.com/stravu/crystal | 3.1k | 2026-02-26 | MIT | Desktop app: parallel Codex/Claude Code sessions in worktrees | P | **Stale** (no push for ~9 months) |
| uzi | https://github.com/devflowinc/uzi | 0.6k | 2025-06-04 | MIT | CLI for many agents in parallel worktrees | P | **Abandoned** (last push June 2025) |
| vibe-kanban | https://github.com/BloopAI/vibe-kanban | 28.8k | 2026-11-15 | Apache-2.0 | Kanban issues, then agent workspaces (branch, terminal, dev server), diff review with inline comments, PR merge; `npx vibe-kanban`; supports Claude Code, Codex, Gemini, Copilot, Amp, Cursor, OpenCode and others | P, C | **README says "Vibe Kanban is sunsetting"** — [repo page](https://github.com/BloopAI/vibe-kanban) |
| container-use (Dagger) | https://github.com/dagger/container-use | 4.1k | 2026-11-14 | Apache-2.0 | Isolated container dev environments per agent (MCP), so parallel agents cannot clobber each other | P | Active |
| parallel-code | https://github.com/johannesjo/parallel-code | 1.1k | 2026-11-21 | MIT | Run Claude Code/Codex/Copilot in parallel worktrees, then check results | P | Active — [API](https://api.github.com/search/repositories?q=repo:johannesjo/parallel-code) |
| claude_code_agent_farm | https://github.com/Dicklesworthstone/claude_code_agent_farm | 0.9k | 2026-09-21 | unclear (NOASSERTION) | 20+ Claude Code agents in parallel for bug-fix and best-practice sweeps | P | Slowing — [API](https://api.github.com/search/repositories?q=repo:Dicklesworthstone/claude_code_agent_farm) |
| ccswarm | https://github.com/nwiizo/ccswarm | 0.16k | 2026-11-07 | MIT | Multi-agent orchestration with worktree isolation | P, C | Small — [API](https://api.github.com/search/repositories?q=repo:nwiizo/ccswarm) |
| multiclaude | https://github.com/dlorenc/multiclaude | 0.6k | 2026-01-28 | none | Multi-Claude runner | P | **Stale** — [API](https://api.github.com/search/repositories?q=repo:dlorenc/multiclaude) |
| coder/agentapi | https://github.com/coder/agentapi | 1.5k | 2026-09-13 | MIT | HTTP API wrapper for Claude Code, Goose, Aider, Codex | C | **Archived** — [API](https://api.github.com/search/repositories?q=repo:coder/agentapi) |
| agent-orchestrator | https://github.com/OrchestratorInc/agent-orchestrator | 15k | 2026-11-22 | Apache-2.0 | "Plan, run and supervise agent fleets from task to merged PR"; each agent in its own worktree | C | Active, vendor-backed — [API](https://api.github.com/search/repositories?q=agent-orchestrator+in:name+stars:%3E500) |
| awslabs/cli-agent-orchestrator | https://github.com/awslabs/cli-agent-orchestrator | 1.6k | 2026-11-22 | Apache-2.0 | Multi-agent orchestration for coding CLIs in isolated tmux sessions | C | Active — same API query |
| oh-my-claudecode | https://github.com/Yeachan-Heo/oh-my-claudecode | 41k | 2026-11-21 | MIT | Multi-agent orchestration layer for Claude Code | C | Active; quality not independently assessed — [API batch 2](https://api.github.com/search/repositories?q=repo:Yeachan-Heo/oh-my-claudecode) |
| ruflo (formerly claude-flow) | https://github.com/ruvnet/ruflo | 82k | 2026-11-22 | MIT | "Multi-agent swarm and agent orchestration harness" | C | **Hype flag** (below) |
| cmux (manaflow) | https://github.com/manaflow-ai/cmux | 29k | 2026-11-22 | NOASSERTION | macOS terminal with notifications for AI coding agents | C | Active, macOS only |
| opcode (was claudia) | https://github.com/winfunc/opcode | 22k | 2026-11-06 | AGPL-3.0 | GUI for Claude Code sessions and custom agents | C | Active |
| claudecodeui | https://github.com/siteboon/claudecodeui | 15k | 2026-11-19 | AGPL-3.0 | Web/mobile UI to manage Claude Code sessions | C | Active |
| awesome-agent-orchestrators | https://github.com/andyrewlee/awesome-agent-orchestrators | 2.5k | 2026-11-20 | CC0 | List of orchestrators, for finding more | — | Active |
- Conductor (conductor.build, Melty Labs, YC) is a **proprietary**, free Mac app (Apple Silicon) that runs Claude Code/Codex in isolated worktrees using your own Claude login. One source lists a $50/mo Pro tier. — [The New Stack review](https://thenewstack.io/a-hands-on-review-of-conductor-an-ai-parallel-runner-app/), [morphllm](https://www.morphllm.com/conductor-ai-coding), [alternativeto](https://alternativeto.net/software/conductor/about)
- **ruflo/claude-flow hype flag:** reviews say its claims outrun verified results. A critical gist ("99% Theater, 1% Real") alleges a largely non-functional tool surface and that hive-mind spawn launches Claude with `--dangerously-skip-permissions`. That gist is one-sided and unverified. The rebrand is incomplete. — [rywalker.com research](https://rywalker.com/research/claude-flow), [critical gist](https://gist.icoder.workers.dev/roman-rr/ed603b676af019b8740423d2bb8e4bf6), [dev.to "claude-flow is dead, long live ruflo"](https://dev.to/stevengonsalvez/claude-flow-is-dead-long-live-ruflo-5coi)
- Several 2026 "best orchestrator" roundups are written by vendors of competing tools (Orchestrator.inc, Nimbalyst, ClaudeFast, Superset), so their rankings are biased. — [orchestrator.inc](https://orchestrator.inc/compare/orchestrator-vs-claude-code-worktrees/), [nimbalyst](https://nimbalyst.com/blog/best-tools-for-running-parallel-ai-coding-agents/), [superset.sh](https://superset.sh/compare/conductor-vs-crystal)
- Simon Willison's practice: several terminals, each running an agent in a different directory or worktree. Parallelism suits research/proof-of-concept and well-specified work, because review is the bottleneck. — [Simon Willison, Oct 2025](https://simonwillison.net/2025/oct/5/parallel-coding-agents/)

### Inferences
- For a solo competitor already using parallel cloud Claude Code sessions, a third-party orchestrator adds little. The most useful pattern for 3 competing approaches is 3 worktrees (`claude -w approach-a` etc.) or 3 cloud sessions, all scored by the same `harness/run.py --split val`. The scoring harness, not the orchestrator, is the coordination point.
- Agent teams fit "competing hypotheses" error analysis and multi-lens review. They do not fit headless `-p` pipelines, and they burn tokens linearly.
- claude-squad is the safest third-party pick if a TUI over tmux is wanted (note the AGPL licence, which does not matter for personal use).

### Gaps
- No independent head-to-head benchmark of orchestrators exists; I found only vendor-written comparisons.
- claude-swarm (parruda), Superset (superset-sh) and Auto-Claude did not come back in the API searches, so I have no stats for them.
- The Vibe Kanban sunset date was not shown on the repo page.

## 2. Curated collections: subagents, skills, slash commands, hooks, CLAUDE.md templates

### Takeaway
The official sources (anthropics/skills, anthropics/claude-plugins-official, the Claude Code docs) and a few large, active community repos (obra/superpowers, wshobson/agents, hesreallyhim/awesome-claude-code, VoltAgent subagents, davila7/claude-code-templates) are all active as of Nov 2026. Anthropic's own best-practice docs warn against bloat, so take a few targeted pieces (a read-only reviewer agent, a Stop-hook test gate) rather than installing whole frameworks.

### Cited Findings
Stats from [GitHub API search, batch 1](https://api.github.com/search/repositories?q=repo:anthropics/skills+repo:wshobson/agents+repo:obra/superpowers+repo:hesreallyhim/awesome-claude-code+repo:VoltAgent/awesome-claude-code-subagents) and [batch 2](https://api.github.com/search/repositories?q=repo:anthropics/claude-plugins-official+repo:davila7/claude-code-templates+repo:SuperClaude-Org/SuperClaude_Framework+repo:disler/claude-code-hooks-mastery+repo:github/spec-kit+repo:eyaltoledano/claude-task-master).
| Repo | Stars | Last push | Licence | What | Notes |
|---|---|---|---|---|---|
| https://github.com/obra/superpowers | ~324k (as returned) | 2026-11-03 | MIT | "Agentic skills framework and software development methodology" (TDD, planning, review skills) | Active |
| https://github.com/anthropics/skills | ~199k | 2026-11-16 | none listed | Official public Agent Skills repo | Official |
| https://github.com/anthropics/claude-plugins-official | ~48k | 2026-11-21 | Apache-2.0 | Anthropic-managed directory of Claude Code plugins | Official |
| https://github.com/hesreallyhim/awesome-claude-code | ~59k | 2026-11-22 | NOASSERTION | Curated list of skills, agents, hooks and tooling | Best index for discovery |
| https://github.com/wshobson/agents | ~43k | 2026-11-22 | MIT | Plugins, agents, skills and commands for multiple coding tools | Active |
| https://github.com/VoltAgent/awesome-claude-code-subagents | ~27k | 2026-11-02 | MIT | 100+ specialized subagents | Active; quantity over curation |
| https://github.com/davila7/claude-code-templates | ~34k | 2026-11-22 | MIT | Registry plus CLI to install components | Active |
| https://github.com/SuperClaude-Org/SuperClaude_Framework | ~24k | 2026-09-27 | MIT | Commands and personas config framework | Slowing |
| https://github.com/disler/claude-code-hooks-mastery | ~4k | 2026-03-04 | none | Hook examples | **Stale** (Mar 2026); hook API has changed since |
| https://github.com/github/spec-kit | ~151k | 2026-11-22 | MIT | Spec-driven development toolkit | Active |
| https://github.com/eyaltoledano/claude-task-master | ~29k | 2026-04-28 | NOASSERTION | Task management for agents | **Stale-ish** (Apr 2026) |
| https://github.com/gastownhall/beads (formerly steveyegge/beads) | ~29k | 2026-11-22 | MIT | "A memory upgrade for your coding agent": issue tracker agents use for long-horizon work | Active — [API](https://api.github.com/search/repositories?q=beads+in:name+stars:%3E500) |
| https://github.com/pchalasani/claude-code-tools | ~2k | 2026-11-20 | MIT | Productivity tools for Claude Code and Codex CLI | Active — [API](https://api.github.com/search/repositories?q=repo:pchalasani/claude-code-tools) |
- Official guidance: CLAUDE.md should hold only what Claude can't see from the repo (exact test/typecheck commands, env vars). Rules with zero exceptions belong in hooks or deny rules, not in emphasis. "If you ever find yourself at forty of them, most are probably preferences." — [Best practices](https://code.claude.com/docs/en/best-practices)
- Official read-only reviewer pattern: `.claude/agents/reviewer.md` with `tools: Read, Grep, Glob`, so the reviewer can't edit, enforced by the harness. Prompt it to "report gaps that affect correctness and skip style", because "a reviewer that's asked to find problems will always find *something*". — [Best practices](https://code.claude.com/docs/en/best-practices)
- Stop-hook test gate: a `Stop` hook that exits 2 sends Claude back to work with stderr as the reason. It is capped at 8 consecutive blocks (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`). `/goal <condition>` has a separate model check the condition after every turn. — [Best practices](https://code.claude.com/docs/en/best-practices)

### Inferences
- For a competition, the highest-value takeaways are: (1) a read-only `reviewer` subagent with a "correctness only, skip style" brief; (2) a `Stop` hook or `/goal` that requires `harness/run.py --split val` to run and print a score; (3) a `.worktreeinclude` for `.env` and data so parallel worktrees work at once. Whole frameworks (SuperClaude, ruflo) add surface area with unproven gains.

### Gaps
- No independent quality evaluation of these collections exists; star counts are popularity, not quality. The superpowers star count looks anomalous and was not cross-checked.

## 3. Automated code-review and adversarial bug-finding agents

### Takeaway
Built-in `/code-review` (a fresh background subagent, effort levels, `--fix`) and `/code-review ultra` (cloud) are the cheapest "fresh-eyes" reviewers. For CI, anthropics/claude-code-action and qodo's open-source PR-Agent are active. For "find an input that breaks this", the strongest evidence-backed approach is agent-written property-based tests with Hypothesis.

### Cited Findings
- `/code-review` (alias `/review`) reviews the branch diff, a PR number, a path or a commit range for correctness bugs. It runs as a background forked subagent with its own context. Effort `low` gives fewer, higher-confidence findings, and `medium`..`max` broadens coverage. `--fix` applies findings, `--comment` posts PR comments, and `--max-findings n|all` changes the cap. It follows CLAUDE.md. It works in `-p` (foreground) runs. `/code-review ultra --fix` runs a deeper cloud ultrareview (claude.ai account needed), and `claude ultrareview` is the CI/script form. `/verify` builds and runs the app to confirm a change. — [code-review-local docs](https://code.claude.com/docs/en/code-review-local)
- Best-practices doc: a second session reviewing code it didn't watch being written is "the easiest independent reviewer you can get". — [Best practices](https://code.claude.com/docs/en/best-practices)
- anthropics/claude-code-action: ~10k stars, pushed 2026-11-21, MIT. It is a GitHub Action that runs Claude Code on PRs and issues. — [API batch 1](https://api.github.com/search/repositories?q=repo:anthropics/claude-code-action)
- anthropics/claude-code-security-review: ~7k stars, last push 2026-02-11, MIT. AI security review Action. **Stale since Feb 2026.** — [API batch 1](https://api.github.com/search/repositories?q=repo:anthropics/claude-code-security-review)
- PR-Agent (Qodo's open-source AI PR reviewer): ~16.6k stars, pushed 2026-11-22, MIT, "Open-source AI pull request reviewer". The API result did not show the owner; the queried names were qodo-ai/pr-agent and The-PR-Agent/pr-agent. — [API batch 2](https://api.github.com/search/repositories?q=repo:qodo-ai/pr-agent+repo:The-PR-Agent/pr-agent)
- qodo-ai/qodo-cover (formerly Cover-Agent, AI test generation for coverage): ~5.7k stars, last push 2026-04-05, AGPL-3.0. **Stale.** — [API batch 3](https://api.github.com/search/repositories?q=repo:qodo-ai/qodo-cover)
- coderabbitai/ai-pr-reviewer (the old OSS CodeRabbit action) did not come back in the API search. CodeRabbit itself is a paid SaaS. (No stats; see Gaps.)
- Anthropic research (Jan 2026): an agent built on Claude Code infers properties from code and docs, writes and runs Hypothesis property-based tests, and reflects to confirm true bugs. Run across 100 popular Python packages, it found bugs including in NumPy, SciPy and Pandas. Paper: "Agentic Property-Based Testing: Finding Bugs Across the Python Ecosystem". — [arXiv 2510.09907](https://arxiv.org/abs/2510.09907), [Anthropic page](https://www.anthropic.com/research/property-based-testing) (red.anthropic.com was not reachable from this session)
- PBT-Bench (May 2026): 100 PBT problems across 40 Python libraries. Hypothesis scaffolding lifts mid-capability models by more than 20 points, with smaller gains for the strongest models. — [arXiv 2605.15229](https://arxiv.org/abs/2605.15229)
- Agent-teams docs suggest an adversarial "scientific debate" prompt, in which teammates try to disprove each other's theories, to beat anchoring. — [Agent teams docs](https://code.claude.com/docs/en/agent-teams)

### Inferences
- For auto-scored competitions, the most useful "adversary" is: (a) a read-only subagent told to find inputs where `solution/` disagrees with the label or crashes, emitting them as new test cases; (b) Hypothesis fuzzing of the adapter and predict functions for crash-freedom (the "never crash on a case" rule). (b) is deterministic and cheap.
- `/code-review low` is the right default during the competition (few false positives). The docs warn that reviewers "always find something", and fixing nits wastes time.

### Gaps
- Whether the PBT agent's code or skill was open-sourced could not be confirmed (red.anthropic.com was blocked).
- I found no maintained OSS CodeRabbit-equivalent beyond PR-Agent.

## 4. MCP servers useful for this workflow

### Takeaway
context7 (current library docs), Playwright MCP and Chrome DevTools MCP (browser), and serena (semantic code navigation) are the large, active, permissively licensed choices. The memory servers (MCP reference "memory", basic-memory, beads) are less essential in a 40-hour sprint where files like RUNS.md and LOG.md already act as memory.

### Cited Findings
| Server | URL | Stars | Last push | Licence | Use |
|---|---|---|---|---|---|
| context7 | https://github.com/upstash/context7 | ~65k | 2026-11-22 | MIT | "Up-to-date documentation for AI agents": avoids stale-API hallucination — [API batch 1](https://api.github.com/search/repositories?q=repo:upstash/context7) |
| playwright-mcp | https://github.com/microsoft/playwright-mcp | ~40k | 2026-11-18 | Apache-2.0 | Browser automation for agents — same |
| chrome-devtools-mcp | https://github.com/ChromeDevTools/chrome-devtools-mcp | ~59k | 2026-11-22 | Apache-2.0 | Chrome DevTools (console, network, perf) for agents — [API batch 3](https://api.github.com/search/repositories?q=repo:ChromeDevTools/chrome-devtools-mcp) |
| MCP reference servers (incl. memory knowledge-graph, fetch, git, filesystem) | https://github.com/modelcontextprotocol/servers | ~92k | 2026-11-19 | NOASSERTION | Reference implementations — [API batch 1](https://api.github.com/search/repositories?q=repo:modelcontextprotocol/servers) |
| serena | https://github.com/oraios/serena | ~32k | 2026-11-19 | NOASSERTION | LSP-backed semantic code retrieval and editing — [API batch 2](https://api.github.com/search/repositories?q=repo:oraios/serena) |
| basic-memory | https://github.com/basicmachines-co/basic-memory | ~4.7k | 2026-11-22 | AGPL-3.0 | Markdown-file knowledge base memory — [API batch 3](https://api.github.com/search/repositories?q=repo:basicmachines-co/basic-memory) |
| container-use | https://github.com/dagger/container-use | ~4.1k | 2026-11-14 | Apache-2.0 | Sandboxed per-agent environments (MCP) — see section 1 |
- Anthropic found that poorly described tools send agents down wrong paths. A tool-testing agent that rewrote MCP tool descriptions cut task time by 40%. — [Anthropic multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- `/usage` breaks down usage by skill, subagent, plugin and MCP server, which helps spot costly servers. — [Best practices](https://code.claude.com/docs/en/best-practices)

### Inferences
- In a scoring competition with no UI, browser MCPs matter only if a track needs web interaction. context7 is useful when building against unfamiliar libraries. Each MCP server adds context and tokens, so enable only what a track needs.

### Gaps
- I did not verify the exact licence for serena or the MCP servers repo (GitHub reports NOASSERTION, meaning a mixed or custom licence file).

## 5. Usage and cost monitoring

### Takeaway
ccusage (moved to the `ccusage` org) is the maintained standard for reading Claude Code's local JSONL logs. Claude-Code-Usage-Monitor is slowing. Built-in `/usage` now gives per-subagent, skill and MCP breakdowns and flags cache misses.

### Cited Findings
- ccusage: https://github.com/ccusage/ccusage (formerly ryoppippi/ccusage), ~19.5k stars, pushed 2026-11-22, MIT, run with `npx ccusage`. — [API search](https://api.github.com/search/repositories?q=ccusage+in:name+stars:%3E500)
- Claude-Code-Usage-Monitor: https://github.com/Maciek-roboblog/Claude-Code-Usage-Monitor, ~8.8k stars, last push 2026-07-05, MIT, real-time monitor with predictions and warnings. **Slowing/stale (no push since July).** — [API batch 1](https://api.github.com/search/repositories?q=repo:Maciek-roboblog/Claude-Code-Usage-Monitor)
- Built-in `/usage` (Pro/Max/Ultra/Team/Enterprise) breaks usage down by skill, subagent, plugin and MCP server, and flags long-context or cache-miss patterns above 10%. The prompt cache lasts ~1 h on subscription and 5 min on API key. Subagents get 5 min unless `subagentPromptCacheTtl: "1h"` is set. Background `/loop`, `/goal` checks and subagents keep spending while idle. Use `model: haiku` for simple subagents. — [Best practices](https://code.claude.com/docs/en/best-practices), [Agent teams docs](https://code.claude.com/docs/en/agent-teams)
- Multi-agent systems use ~15x the tokens of chat (single agents ~4x). — [Anthropic multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- claude-code-router (https://github.com/musistudio/claude-code-router, ~38k stars, pushed 2026-11-21, MIT) routes Claude Code across other models and providers, an option when hitting Anthropic rate limits. — [API batch 2](https://api.github.com/search/repositories?q=repo:musistudio/claude-code-router)

### Inferences
- Before a sprint, check `/usage` once to see which subagent types eat budget, and set cheap models on mechanical subagents. ccusage helps plan around 5-hour windows across many sessions on one machine. It reads local logs only, so cloud sessions are likely not covered (unverified).

### Gaps
- Whether ccusage can see usage from claude.ai cloud sessions was not verified.

## 6. Patterns from Anthropic docs and engineering blog

### Takeaway
Anthropic's guidance gives three levers: give Claude a check it can run (tests, a Stop hook, `/goal`), use a fresh-context reviewer, and isolate parallel work in worktrees. Its multi-agent research shows parallel agents win mainly by spending more tokens, at ~15x cost, and that small eval sets (~20 cases) are enough to see large changes.

### Cited Findings
- "Give Claude a check to run": a prompt instruction, `/goal`, a `Stop` hook (enforced), or a reviewer who didn't write the code. Ask for evidence (the command and its output), not "all tests pass". — [Best practices](https://code.claude.com/docs/en/best-practices)
- Write SPEC.md, then build it in a fresh session, then point a reviewer at SPEC.md. — [Best practices](https://code.claude.com/docs/en/best-practices)
- Headless: `claude -p "prompt"` for CI, git hooks and shell loops. `--bare` skips hooks, skills, plugins, MCP and CLAUDE.md, and needs `ANTHROPIC_API_KEY`. Pass what is needed via `--append-system-prompt`, `--mcp-config` and `--settings`. Shell fan-out example: `claude --bare -p "Migrate $file ... Reply OK or FAIL."` — [Best practices](https://code.claude.com/docs/en/best-practices)
- Effort is now the control (`/effort high|xhigh`); "think harder" phrases are just text; `ultrathink` works per turn. "Loop until done, don't be lazy" lines cause over-work; give a check instead. — [Best practices](https://code.claude.com/docs/en/best-practices)
- Hooks: `command`/`http`/`mcp_tool` hooks are deterministic; `prompt`/`agent` hooks are model-judged. `onFailure: "block"` blocks when the hook itself crashes. — [Best practices](https://code.claude.com/docs/en/best-practices)
- Multi-agent research system: an Opus lead with Sonnet subagents beat single-agent Opus by 90.2% on an internal eval. Token usage explained 80% of BrowseComp variance (95% together with tool-call count and model). Parallel subagent spawning and tool calls cut time by up to 90%. Subagents need detailed briefs (objective, output format, tools, boundaries) to avoid duplicated work. Effort-scaling rules: 1 agent for simple tasks, 2-4 for comparisons, 10+ for complex work. Evals started with ~20 queries. A single LLM-judge prompt (0-1 score plus pass/fail) matched humans better than several judges. Failure modes: spawning 50 subagents for simple queries, duplicated work, continuing past enough results. — [Anthropic engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Agent SDK: anthropics/claude-agent-sdk-python (~8.6k stars, pushed 2026-11-20, MIT) and claude-agent-sdk-typescript (~1.9k stars, pushed 2026-11-20, no SPDX listed) are active. Agent teams do not spawn under the SDK or `-p`. — [API batch 2](https://api.github.com/search/repositories?q=repo:anthropics/claude-agent-sdk-python), [API batch 3](https://api.github.com/search/repositories?q=repo:anthropics/claude-agent-sdk-typescript), [Agent teams docs](https://code.claude.com/docs/en/agent-teams)
- anthropics/claude-cookbooks: ~55k stars, pushed 2026-11-20, MIT. Recipes including agent patterns. — [API batch 2](https://api.github.com/search/repositories?q=repo:anthropics/claude-cookbooks)

### Inferences
- For 3+ competing approaches, the proven recipe is: write one shared SPEC and scoring command; spawn N worktrees or cloud sessions with detailed briefs (objective, files owned, output format: the val score and command output); keep the one that wins on val; give it a fresh read-only reviewer pass. This matches Yorg's Red Queen pattern (structured output, deterministic checks, a judge on held-out cases).
- More agents mostly means more tokens. Cap parallel approaches at about 3-5 to stay inside rate limits.

### Gaps
- Anthropic's separate "Claude Code best practices" engineering blog post (2025) was not re-fetched; the current docs page supersedes it and explicitly retires several older tips.
- red.anthropic.com was blocked, so the property-based-testing write-up was not read in full.
