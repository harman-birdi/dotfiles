# agent-setup

My personal Claude Code configuration for agent-first FDE work at Vanta. One git repo holds the
rules, skills, and shell helpers. Every Claude session loads them: on my Mac, and on every Ona box
through Ona dotfiles.

```
claude/CLAUDE.md                 standing rules for every session (→ ~/.claude/CLAUDE.md)
claude/skills/feasibility/       draft an FDE Feasibility Evaluation in the template format
claude/skills/integrations/      connector work in obsidian: platform, precedent, verifiers
claude/skills/project/           PROJECT.md = durable memory for a branch/workstream
claude/skills/tune-agent/        "fix the input, not the output": route a fix to the right layer
claude/skills/plan-ticket/       Jira key → research → 3-5 questions → PLAN.md with diagrams
  references/vanta-layers.md     running map of Vanta's codebase as layers (update it over time)
  references/plan-template.md    the fixed plan sections
  references/diagram-cookbook.md which diagram answers which question, with examples
  scripts/check-plan.py          verifier: sections, placeholders, diagrams render (--render)
claude/skills/review-mock-integration-prs/  track and agent-review the open mock data / mock integration PRs
claude/skills/share-to-drive/    upload a plan or write-up to Google Docs with gsync, pull comments back
bin/plan-for-drive.py            Drive copy of a plan: the interactive map becomes tables
claude/agents/implementer.md     Sonnet: writes the code for one plan step, runs its verifier
claude/agents/code-reviewer.md   Opus: reviews and tests each step, PASS or FIX
claude/skills/build-from-plan/   build a plan step by step: Sonnet implements, Opus reviews, max 2 fix rounds
maps/build-workflow.html         diagram of the plan → build → review workflow
claude/agents/plan-reviewer.md   Opus subagent, no context, reviews a plan in the same session
claude/output-styles/fde.md      reply format for every session (answer first, labels, TL;DR)
hooks/guard-slack.py             Slack guard: posts need your approval, drafts and reads are fine
plugins.txt                      team plugins to enable on every box (fde, …)
bin/enable-plugins.sh            enables plugins.txt at user scope (run by install.sh on Ona)
bin/skills-catalog.py            lists every skill/plugin/subagent (behind `ws skills <box>`)
bin/plan-html.py                 renders a plan as a page (behind `ws plan <box> [KEY]`)
examples/FDE-842.md              example plan made with plan-ticket
maps/vanta-system-map.html       the whole-Vanta system map (`ws map`); maps/CHANGELOG.md logs changes
templates/PROJECT.md             template the project skill copies
shell/agents.sh                  oo defaults + `ws` helper
install.sh                       links everything into ~/.claude (safe to re-run)
post-start-install.sh            Ona EFS hook: keeps auth across boxes, then re-runs install.sh
LEARNINGS.md                     one line per tuning change
```

## The mental model

| Layer | What it is | Here |
|---|---|---|
| **Specialists** | Reusable config that any session can load | the skills in `claude/skills/` |
| **Workstreams** | One Ona env + one Claude session per active branch | `ws new <name>` |
| **Memory** | Sessions remember nothing, so state lives in files | `PROJECT.md`, skill "Repo notes" |
| **Tuning** | Fix the cause in config, not the output | `tune-agent` skill + `LEARNINGS.md` |

---

## One-time setup

### 1. Put this repo on GitHub
Create a **private** repo (for example `harman-birdi/agent-setup`) and push these files to it.

### 2. Ona: dotfiles and secrets
1. Ona → user settings → **Dotfiles** → paste the repo URL. New environments run `install.sh`.
2. Run **go/ona-env-wizard** if you have not already. It sets up your personal Ona secrets.
3. Add these to your **personal Ona secrets** (https://app.gitpod.io/settings/members?user-settings=secrets):
   - `EFS_MOUNT_POINT` = `/efs-home`. This keeps Claude/gh auth across boxes; see go/efs.
   - `JIRA_API_TOKEN` and `JIRA_USERNAME`. The `fde:intake` skill needs them for `acli`.
4. Restart, or create, an environment to pick up the changes.

### 3. Your Mac
```sh
git clone git@github.com:<you>/agent-setup.git ~/code/agent-setup
~/code/agent-setup/install.sh
```
Check that `OO_BRANCH_PREFIX` in `shell/agents.sh` matches your branch names.

### 4. First Ona box (once; EFS keeps it after that)
```sh
ws new setup-check          # creates an env, waits for setup, opens Claude desktop on it
```
In that session, run once:
1. `claude auth login` (if prompted)
2. Say "do the Glean MCP auth" and follow the link.
3. `npx gsync auth login` (run it from an editor terminal). Needed for `share-to-drive` and `fde:intake`.
4. (automatic now) the `fde` plugin is enabled by install.sh from `plugins.txt`
5. `acli jira auth status`

Then open a **second** env and confirm that you are still logged in. If you are, EFS works.

---

## Daily workflows

### Feasibility (research-heavy; Cowork or Claude Code)
1. A request arrives in `#fde-intake`.
2. In a Claude Code session on an obsidian box, run `/fde:intake <slack url>`. It creates the Jira
   ticket and a context brief.
3. Say "draft the feasibility from the brief". The `feasibility` skill writes the template sections
   and leaves `<TODO!>` for the estimate, the urgency, and the verdict.
4. You fill in the `<TODO!>`s, paste the draft into a copy of the template, and send it for review.

### Integration work
```sh
ws new integ-<vendor>       # fresh env + Claude session
```
Say "use the integrations skill: <task>". The agent classifies the task, finds the platform and a
precedent connector, and proposes acceptance criteria. After you agree on them, it implements to
green and attaches the evidence.

### A project
```sh
ws new <project>            # first time
ws open <project>           # every time after
```
First session: "start a project". The skill interviews you and writes `PROJECT.md`.
Later sessions: "resume". The agent reads `PROJECT.md` and gives a 3-line status.

### Plan a ticket
```sh
ws new fde-842               # or ws open <box>
```
In the session: `/plan-ticket FDE-842`. The agent researches, asks 3-5 questions, writes
`~/.claude/fde-plans/FDE-842.md`, checks it, has the `plan-reviewer` subagent review it, and
replies with the TL;DR. Read it on your Mac:
```sh
ws plan fde-842 FDE-842      # opens the plan as a page with diagrams (any running box works)
ws plan fde-842 --list       # all plans
```

### Diagrams (my preference)
Two interactive diagrams, drawn from one `layersmap` block in a plan or feasibility file:
the **layers map** (what each ticket touches) and the **flow map** (how data moves, what is
downstream). `ws plan <box> <name>` shows both with a switch. Tickets and the diagram go hand in
hand: `check-plan.py` fails a plan whose tickets and map disagree. The rule lives in
`claude/output-styles/fde.md`, so every new box and session follows it.

### The Vanta system map
```sh
ws map                       # opens maps/vanta-system-map.html: every layer of Vanta, clickable
```
To update it, edit the data lists at the bottom of that file (or ask an agent to), and add a
line to `maps/CHANGELOG.md`. Published copy: https://claude.ai/artifact/SAEHJBChQ1eMrbhWZtHQPo

### Share a plan to Google Drive
In the session: "share the FDE-842 plan to Drive, folder <name>". The `share-to-drive` skill makes
a Drive copy (the interactive map becomes tables), asks before uploading, and uploads with gsync.
Later: "pull the comments on the FDE-842 doc" brings reviewers' comments back into the plan.
If gsync says you are not logged in: `npx gsync auth login` from an editor terminal on that box.

### Slack: drafts only
Agents never post, reply or react in Slack as you. They write drafts (in the reply, or as an
unsent Slack draft) for you to edit and send. The rule is in `claude/output-styles/fde.md`, and
`hooks/guard-slack.py` enforces it in every session: Slack write tools stop and ask you first
(refused in headless runs), and posting to Slack from the shell is blocked. Reading Slack is fine.

### Build a ticket from its plan (Opus plans, Sonnet codes, Opus reviews)
In the session, after `/plan-ticket FDE-123`: "build FDE-123 from the plan". For each step, a Sonnet
`implementer` writes the code and an Opus `code-reviewer` reviews and tests it (max 2 fix rounds,
then it asks you). Passed steps are committed locally; you push. Same session, no new ones.
Diagram: `open ~/.agent-setup/maps/build-workflow.html`.

### What skills do I have?
```sh
ws skills fde-842            # page with every skill, plugin and subagent on that box, searchable
```
To turn on another team plugin everywhere: add its name to `plugins.txt`, push, then `ws open <box>`.

### Seeing everything
```sh
ws                          # all envs: running/stopped, PR state, unpushed work
ws stop --all               # end of day
```

### When an agent gets something wrong
Say **"tune: <what went wrong>"**. The `tune-agent` skill picks the layer (rule, skill, hook, test,
tool), proposes a diff to this repo, and logs it in `LEARNINGS.md`. Then push, and run
`agent-setup-update` on other boxes, or just create new ones.

---

## What happens automatically on a new box

`ws new <name>` (always use it; plain `oo new -t claude` skips step 4):

1. Ona creates the box and runs these dotfiles: rules, skills, `ws`, the repo-sync hook.
2. About a minute later the box links `~/.claude` to the shared EFS home (logins, history).
   `~/.claude/remote` (the Claude app's per-box helper) links to local disk instead, so
   boxes can't break each other.
3. `ws` waits for step 2 to finish, pulls your latest dotfiles on the box (rules, skills, hooks,
   subagents, output style), enables the team plugins in `plugins.txt` (prints `[ws] plugin on: fde`),
   then opens Claude in the desktop app. `ws open` does the same on an existing box.
4. The repo-sync hook updates `main`, brings it into your branch, and starts `just post-pull`.

## Switching between workstreams

- One box per workstream: `ws new <name>` once, then `ws open <name>` or click the session in
  Claude desktop's sidebar.
- Several sessions can share one box (for example, build in one and review in another), but
  they share one working copy. Don't run two branches on the same box at the same time.
- `ws` shows every box with its PR state. Run `ws stop --all` at the end of the day.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| "Couldn't find `<id>.ona.environment`" | Ona SSH config not written on the Mac | `ona environment ssh-config` |
| "Couldn't start Claude Code on `<id>.claude.oo`" | App connected before the box finished setup, or `~/.claude-remote-local` is missing | `ws open <name>` (it waits and repairs); log: `~/Library/Logs/Claude/ssh.log` |
| No `[repo-sync]` lines at session start | Hook not registered | On the box: `cat ~/.claude/settings.json`; rerun `agent-setup-update` |
| Logged out on a new box | Box is in a different region from your EFS home | Use your usual region (`OO_CLASS` in `shell/agents.sh`) |
| Skill or rule change not showing | Not pushed, or old box | Push, then `agent-setup-update` on the box |

## Pace (from the Automation AI-first doc)
Get **one** session through the full loop (spec → PR → review → rollout) before you run several
in parallel. Go back to one stream if reviews pile up. Next step after that: an orchestrator that
sends briefs out to N envs. See Jeremiah Pratt's `/dispatch` skill (access-mgmt-knowledge-base)
and Sam Storino's Stratus CLI, which also passes Claude auth to each box.

## Sources
- Automation: Becoming AI-First (Engineer Edition): https://docs.google.com/document/d/1pML0Ug7MN4YG3QpM5ZWuAHjiWffGlc2AHIkIcX7SLis
- FDE Feasibility Evaluation Template: https://docs.google.com/document/d/13iBgwxYloebqd6eqGSpMhwkwDxRFvgNFD9QUctdE4SA
- How to Use the FDE Intake Claude Code Skill: https://app.getguru.com/card/iq9rEyoT
- EFS network directory (go/efs): https://docs.google.com/document/d/1sypPRmiGrbh4g2UmbkNNLo8ELKG7mSK_Avs7vyx2KPk
- oo: https://github.com/adamtrain/oo
