---
name: build-from-plan
description: Build a ticket from its plan, step by step. The main session (Opus) runs each PR-sized step of ~/.claude/fde-plans/<KEY>.md through a Sonnet implementer subagent, then an Opus code-reviewer subagent that reviews and tests it, looping on fixes. Use when Harman says "build <KEY> from the plan", "implement the plan", "start coding <KEY>", or "do step N".
---

# Build from plan

Models: you (the main session) are Opus and orchestrate. **Sonnet writes code** (`implementer`
subagent). **Opus reviews and tests** (`code-reviewer` subagent). Do not write the code yourself,
except a one-line fix the reviewer pinpoints after two failed rounds, and only if Harman says so.

## Before you start

1. Find the plan: `~/.claude/fde-plans/<KEY>.md`. No plan → suggest `/plan-ticket <KEY>` and stop.
2. Run `python3 ~/.claude/skills/plan-ticket/scripts/check-plan.py <plan>`. If it fails, fix the
   plan first (or ask Harman). Do not build from a plan that fails.
3. Read the `[repo-sync]` lines and `git status`. The branch must be the ticket's branch, synced,
   with no unrelated uncommitted changes. If `just post-pull` is still running, wait for it.
4. Show Harman the steps you will run ("Steps 1–3 of 3, starting now") and start. If he named one
   step ("do step 2"), run only that one.

## For each step, in plan order

1. **Implement**: start the `implementer` subagent with: the plan path, the step number and full
   text (what, files, verifier), the cited example's path, and the repo root.
2. **Review and test**: start the `code-reviewer` subagent with: the plan path, the step number,
   and the implementer's report. It runs the tests itself.
3. **Verdict**:
   - **PASS** → commit the step locally: `git add -A && git commit -m "<KEY>: <step title>"`
     (local only, never push). Update PROJECT.md Status. One line to Harman:
     `Step 2/3 passed review · <files> · tests: <command> PASS`.
   - **FIX** → start the implementer again with only the reviewer's must-fix list, then the
     reviewer again with its earlier findings. **Max 2 fix rounds.**
   - Still FIX after 2 rounds, or the implementer says the step can't be done as written → stop.
     Show Harman the step, the findings and both attempts, and ask: retry, change the plan, or
     he takes it. Do not continue to the next step.
4. Tickets and diagram stay in sync: if a step had to change which parts it touches, update the
   plan's `layersmap` block and re-run `check-plan.py`.

## When all steps pass

Reply in the fde style: steps done, commits (`git log --oneline`), tests run, anything the
reviewers flagged as nice-to-have, and the next action for Harman. Typically: review the diff, then
he pushes and opens the PR himself, or tells you to. **Never push, open a PR or post a comment
without his explicit approval of that action.**

## Rules

- One step at a time. Never start step N+1 before step N passed review.
- Subagents have no memory: give them everything they need in the message, every time.
- Never send customer data or secrets to a subagent.
