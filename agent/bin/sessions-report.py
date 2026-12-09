#!/usr/bin/env python3
"""List Claude Code sessions in ~/.claude/projects (shared by every Ona box) with how long each
has been idle, so you can decide what to archive.

  python3 ~/.agent-setup/bin/sessions-report.py          # sessions idle any time, newest first
  python3 ~/.agent-setup/bin/sessions-report.py --days 7 # only sessions idle 7+ days

Suggestion column: ARCHIVE = idle 7+ days, or its branch is already merged into origin/main
(checked only when the session's folder exists on this box). KEEP = active in the last 7 days.
Archive in the Claude desktop app; nothing here deletes anything.
"""
import glob
import json
import os
import subprocess
import sys
import time

days_min = float(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 0
now = time.time()
rows = []
for path in glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl")):
    title = name = branch = cwd = first = ""
    turns = 0
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                t = e.get("type")
                if t == "custom-title":
                    title = e.get("customTitle") or title
                elif t == "agent-name":
                    name = e.get("agentName") or e.get("name") or name
                elif t == "user" and not e.get("isSidechain") and not e.get("isMeta"):
                    branch = e.get("gitBranch") or branch
                    cwd = e.get("cwd") or cwd
                    msg = e.get("message", {}).get("content")
                    text = msg if isinstance(msg, str) else " ".join(
                        c.get("text", "") for c in (msg or []) if isinstance(c, dict) and c.get("type") == "text")
                    if text and not text.startswith("<"):
                        turns += 1
                        first = first or " ".join(text.split())[:60]
    except OSError:
        continue
    if not turns:
        continue
    idle = (now - os.path.getmtime(path)) / 86400
    if idle < days_min:
        continue
    merged = ""
    if branch and branch not in ("main", "master", "HEAD") and cwd and os.path.isdir(cwd):
        r = subprocess.run(["git", "-C", cwd, "branch", "-r", "--merged", "origin/main"], capture_output=True, text=True)
        if r.returncode == 0 and any(l.strip() == "origin/" + branch for l in r.stdout.splitlines()):
            merged = "merged"
    suggest = "ARCHIVE" if idle >= 7 or merged else "KEEP"
    rows.append((idle, suggest, title or name or first, branch, merged, turns, os.path.basename(path)[:8]))

rows.sort()
print(f"{'idle':>6}  {'suggest':<8} {'branch':<34} {'turns':>5}  {'id':<8}  title / first message")
for idle, s, t, b, m, n, sid in rows:
    print(f"{idle:5.1f}d  {s:<8} {(b + (' (' + m + ')' if m else ''))[:34]:<34} {n:>5}  {sid:<8}  {t}")
print(f"\n{len(rows)} sessions · {sum(1 for r in rows if r[1] == 'ARCHIVE')} suggested to archive")
