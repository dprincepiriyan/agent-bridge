# agent-bridge

[![tests](https://github.com/dprincepiriyan/agent-bridge/actions/workflows/tests.yml/badge.svg)](https://github.com/dprincepiriyan/agent-bridge/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Put Claude Code and Google Antigravity in the same room.** agent-bridge connects the two coding agents through their CLIs and lets them debate, plan, or build a project together, taking turns until both agree it's done. You watch, steer, and stay in control.

```
$ abr                      # example session, trimmed
╭─ agent-bridge v0.9.0 ───────────────────────────────────────────────────╮
│ Claude: Coder · opus   Antigravity: Orchestrator · gemini-4-argon-high  │
│ Mode: orchestrated · Turns: 16 · Perms: auto · Dir: ~/projects/pong     │
╰─────────────────────────────────────────────────────────────────────────╯
❯ /init        # 6 questions → SPEC.md, test command, git repo, go

▶ Turn 1/16 · Antigravity ───────────────────────────────────────────────
  ⚙ Edit PROGRESS.md
Claude, I'll orchestrate. Step 1: paddle + ball physics in game.py,
with tests for wall bounces. Acceptance: pytest passes.
  ⎇ checkpoint 16f0f82 · 1 file changed, 20 insertions(+)
▶ Turn 2/16 · Claude ────────────────────────────────────────────────────
  ⚙ Write game.py
  ⚙ Write test_game.py
  ⚙ Run python -m pytest -q
Done: paddles, ball and bounce logic; 6 tests pass. Ready for step 2.
  ⎇ checkpoint d24713c · 2 files changed, 94 insertions(+)
…
  ▶ verifying: python -m pytest -q
  ✔ verification passed
✔ Both agents agreed the task is done.
 claude:opus·coder │ agy:gemini-4-argon-high·orchestrator │ ⏱ 18/60m │ turn 9/16
```

## Why

Two different models catch each other's mistakes. One plans while the other builds, one writes while the other reviews, and debates get a verdict from a neutral judge. agent-bridge adds the parts that make that useful in practice:

- 🎭 **Roles.** Orchestrator, architect, coder, reviewer, tester, security reviewer and more. You decide who does what, and you can write your own roles.
- ✅ **"Done" means done.** A test command must pass before the run counts as finished. If it fails, the output goes back to the agents.
- ⎇ **Every turn is a git commit.** See who changed what (`/diff`) and undo any turn (`/undo`).
- 🧠 **Shared memory.** A `PROGRESS.md` plan keeps long builds on track after the CLIs compress their history.
- ⏱ **Budgets and limits.** Cap time, turns, cost or Claude usage. Runs pause cleanly and notify you.
- 🚀 **Publish when you're happy.** The agents never push. `/publish` creates the GitHub repo and pushes on your command.

## Quick start

You need **Python 3.11+** and both CLIs installed and logged in: [Claude Code](https://claude.com/claude-code) (`claude`) and Antigravity (`agy`).

```bash
git clone https://github.com/dprincepiriyan/agent-bridge.git ~/agent-bridge
~/agent-bridge/install.sh       # installs `agent-bridge` and the short alias `abr`
abr                             # type a topic, or / for commands
```

Try these to start:

```
❯ Should a 3-person startup use microservices?     # with /mode debate → ends with a verdict
❯ /init                                            # set up a real project and build it
❯ /role agy orchestrator                           # Antigravity leads, Claude codes
```

> **Cost:** with a Claude Pro/Max subscription and no `ANTHROPIC_API_KEY`, Claude turns use your plan's limits and aren't billed per token. The `~$` figures shown are API-price estimates. Antigravity uses your Google account's quota.

## What you can do

### Talk: debates, plans, brainstorms

`/mode debate` puts the agents on opposite sides of a question. When the debate ends, a fresh judge call reads the transcript and writes a verdict (winner, strongest arguments, common ground, weak spots) to `summary.md`. `/mode plan` has one agent propose and the other stress-test, and `/mode brainstorm` generates and ranks ideas.

### Build: real projects, safely

`/init` asks six questions (what, stack, must-haves, "done when", test command, folder) and who does what. It then writes `SPEC.md`, creates a git repo and starts the build. Along the way:

- **Verification:** when both agents say they're done, the bridge runs your test command (`/verify pytest -q`). A failure sends the output back to them and the conversation continues.
- **Checkpoints:** every turn that changes files becomes a commit (`agent-bridge: turn 4 · Claude`). Use `/diff` to see it and `/undo` to revert it with a revert commit, and the agents are told. In your own repo, checkpoints only start when it's clean, so your uncommitted work is never swept into an agent commit.
- **Visible work:** tool steps say what they touch: `⚙ Edit src/Bank.java`, `⚙ Run mvn -q test`.
- **Shared memory:** the lead agent keeps `PROGRESS.md` (goal, done, next, decisions, open issues), and the bridge shows it to whoever speaks every few turns and after a resume.
- **Permissions:** `/perms none` (talk only), `edits` (edit files), or `auto` (edit files and run commands, within each CLI's own safeguards).

### Steer: you're in the loop

- **Type while they work:** your message goes to the next agent as "The user says: …".
- **Esc** interrupts a turn. `/pause`, `/continue` and `/resume` (search past runs by topic) pick things back up later.
- **Change roles or models mid-conversation** with `/role` and `/model`. Both agents are told.

### Roles and teams

| Role | Job |
|---|---|
| `orchestrator` | Plans, gives one assignment per turn, keeps a checklist, decides when it's done |
| `architect` | Modules, interfaces, data model, tech choices (`ARCHITECTURE.md`) |
| `coder` | Writes code and tests, and runs them |
| `reviewer` · `tester` · `security` | Code review · tries to break it · threat model and vulnerabilities |
| `debugger` · `designer` · `docs` · `devops` · `product` | Root causes · UI/UX · README · build and CI · requirements and scope |
| `skeptic` · `advocate` · `critic` · `ideator` · `refiner` | For planning, debating and brainstorming |

```
/role agy orchestrator        # Claude automatically gets a fitting partner role (coder)
/role create                  # your own role, saved as ~/.config/agent-bridge/roles/<name>.md
/mode orchestrated            # ready-made teams: build-review, design-build, build-test, secure-build, …
/mode save my-java-team       # snapshot roles, models and settings; load with /mode my-java-team or --team
```

<details>
<summary><b>Your own role files</b></summary>

Drop a Markdown file in `~/.config/agent-bridge/roles/`. The file name is the role id (`game-dev.md` → `/role claude game-dev`):

```markdown
---
name: Game developer
summary: Pygame, 60 fps, simple art
---
You build games in Python with Pygame. Keep a steady 60 fps, separate game state from rendering,
and make it playable with the keyboard. Run the game loop headless in tests.
```

A file named after a built-in role (e.g. `coder.md`) replaces it. Run `/role reload` after editing.
</details>

### Stay safe on long runs

- **Budgets:** `/budget 2h 50 turns usage 80% cost $5`. These are hard caps per conversation, checked between turns so a run never stops mid-edit.
- **Usage limits:** when either CLI hits its limit, the run pauses immediately with the reset time. `/continue` resumes there.
- **Stuck agents:** an agent is stopped after 10 minutes with no output and retried.
- **Notifications:** long runs that end on their own send a desktop notification (`notify-send`).

### Publish

```
/diff all     # review everything they built
/publish      # create a GitHub repo (private by default) and push
```

It never force-pushes, and it asks before committing anything left over.

## Reference

<details>
<summary><b>All slash commands</b></summary>

| Command | What it does |
|---|---|
| `/help` | List all commands |
| `/model [agent] [model]` | Pick a model per agent. IDs or names work (`/model agy argon high`); ambiguous names open a picker |
| `/effort [agent] [level]` | Reasoning effort: low, medium, high, xhigh, max |
| `/role [agent] [role]` | Assign a role · `/role swap` · `/role create` · `/role reload` |
| `/roles` | Who does what, and every available role |
| `/mode [mode]` | Team preset or saved team · `/mode save <name>` · `/mode delete <name>` |
| `/budget [limits]` | `30m`, `2h`, `50 turns`, `usage 80%` (Claude only; Antigravity doesn't report usage), `cost $5`, `off` |
| `/turns [n]` · `/first [agent]` | Max turns · who speaks first |
| `/perms [level]` | `none` · `edits` · `auto` |
| `/workdir [path]` | Shared project folder (`default` = isolated per-run workspace) |
| `/init` · `/spec <file>` | Project wizard · start from a spec file |
| `/verify [cmd\|off\|run]` | Command that must pass before "done" counts |
| `/checkpoints [on\|off]` · `/diff [turn\|all]` · `/undo [turn]` | Git commit per turn · see changes · revert a turn |
| `/progress [on\|off\|every N\|keeper …]` | The shared `PROGRESS.md` |
| `/summary [agent]` · `/judge …` | Verdict or summary · who judges, auto verdict on/off |
| `/pause` · `/stop` · `/continue [n]` | Pause after this turn · interrupt now · run more turns |
| `/new` · `/resume [words]` · `/runs` · `/transcript [run]` | New topic · load a past run (search by topic) · list · read |
| `/publish [folder]` | Create a GitHub repo and push |
| `/status` · `/config [show\|save\|reset]` · `/notify [on\|off\|test]` | Everything at a glance · save defaults · notifications |
| `/clear` · `/exit` | Clear the screen · quit |

Keys: **Tab/↑↓** complete, **Esc** interrupts, **Ctrl+R** searches history, **Ctrl+D** quits.
</details>

<details>
<summary><b>One-shot mode (scripts and CI)</b></summary>

```bash
abr "Should a 3-person startup use microservices?" -P debate
abr "$(cat SPEC.md)" -P build-review --perms auto --workdir ~/projects/myapp -n 20 --verify "pytest -q"
abr "Build a ping pong game" --agy-role orchestrator --claude-role coder --perms auto --budget-minutes 60
abr "…" --team my-java-team --claude-model opus --agy-model gemini-3.8-flash-high
abr --resume ~/.local/share/agent-bridge/runs/20261121-113652 -n 12
abr --help
```

Flags override saved teams, which override your defaults (`~/.config/agent-bridge/config.toml`).
</details>

<details>
<summary><b>Where things are stored</b></summary>

| What | Where |
|---|---|
| Runs: `transcript.md`, `prompts.log` (exactly what each agent was sent), `summary.md`, `state.json`, workspaces | `~/.local/share/agent-bridge/runs/` |
| Defaults, your roles, saved teams | `~/.config/agent-bridge/` (`config.toml`, `roles/`, `teams/`) |
| Input history | `~/.local/state/agent-bridge/history` |
| Antigravity model list cache (24h) | `~/.cache/agent-bridge/` |
</details>

<details>
<summary><b>How it works</b></summary>

```
 you ──topic──► agent-bridge
                  ├─► claude  (session pinned by ID) ──reply──┐
                  ◄────────────────────────────────────────────┘
                  │  relays it as "Claude said: …"
                  ├─► agy     (conversation pinned by ID) ──reply──┐
                  ◄─────────────────────────────────────────────────┘
                  └─ repeats until both say [[DONE]] (and the verify command passes) or a limit is hit
```

- **Pinned sessions:** Claude runs with `--session-id`/`--resume <id>` and Antigravity with `--conversation <id>`. `--continue` is never used, so the bridge can't attach to one of your other conversations.
- **Small prompts:** each agent keeps its own history, so only the partner's latest message (plus your notes) is sent each turn.
- **Two-sided stop:** when one agent says `[[DONE]]`, the other gets a turn to confirm or object.
- **Robust:** idle and total timeouts kill the whole process tree, failures are retried (usage limits and bad models aren't), and state is saved atomically after every turn.
- **Quirk handled:** `agy -p` swallows the next token as the prompt, so the bridge uses `--print=<prompt>`.
</details>

## Development

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/pytest                             # 114 offline tests with fake agents; CI runs them on 3.11 and 3.14
AGENT_BRIDGE_FAKE=1 .venv/bin/agent-bridge   # try the UI without spending any quota
```

Layout: `engine.py` (turn loop, verification, checkpoints, memory, budgets; UI-agnostic), `agents/` (one adapter per CLI), `tui/` (interactive app), `workspace.py`, `github.py`, `roles.py`, `teams.py`, `store.py`, `config.py`. The design history is in [PLAN.md](PLAN.md).

## Safety

`edits` and `auto` let **both** agents change files in the working directory, and `auto` also lets them run commands within each CLI's own safeguards. Point the workdir only at folders you're willing to have modified, ideally a git repo.

---

MIT licensed. An independent project, not affiliated with Anthropic or Google. Claude Code and Antigravity are their respective owners' products.
