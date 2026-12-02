#!/usr/bin/env python3
"""PreToolUse hook: no agent speaks for Harman in Slack without his explicit approval.

- Slack MCP tools that post, reply, react, schedule, edit, delete or create a canvas
  → "ask": Claude Code stops and shows Harman the exact call; nothing is sent unless he approves.
  In headless runs (no one to ask) that means the call is refused.
- Slack *drafts* (slack_send_message_draft) are allowed: they sit unsent in Harman's own
  Slack for him to edit and send himself.
- Reading Slack (search, read channel/thread/profile) is always allowed.
- Shell commands that post to Slack (webhooks, chat.postMessage and friends) → denied outright.
Installed by install.sh into ~/.claude/settings.json; applies to every session on every box.
"""
import json
import re
import sys

try:
    event = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
tool = str(event.get("tool_name", ""))
inp = event.get("tool_input") or {}

WRITE = re.compile(r"send|post|reply|schedule|reaction|react|update|edit|delete|remove|create|upload|invite|join|share|pin", re.I)
REASON = ("Harman's rule: agents never post in Slack for him. Write the message as a draft in your reply "
          "(or with the Slack draft tool) for him to edit and send. Only proceed if he approves this exact message now.")


def decide(decision, reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": decision,
                                             "permissionDecisionReason": reason}}))
    sys.exit(0)


if tool.startswith("mcp__") and "slack" in tool.lower():
    name = tool.split("__")[-1].lower()
    if "draft" in name:
        sys.exit(0)  # unsent draft in his own Slack: fine
    if WRITE.search(name):
        decide("ask", REASON)
    sys.exit(0)

if tool == "Bash":
    cmd = str(inp.get("command", ""))
    if re.search(r"hooks\.slack\.com|slack\.com/api/(chat\.|reactions\.|files\.|conversations\.(invite|join|create))|\bslack\s+(chat|send|post)\b", cmd, re.I):
        decide("deny", "Posting to Slack from the shell is blocked. " + REASON)
sys.exit(0)
