#!/usr/bin/env python3
"""SessionStart hook (Bob, new tasks only).

Prints a pointer to AGENTS.md and the open rows of the work-items table in
agents-workarea/INDEX.md. Nothing else: all rules live in AGENTS.md.
"""
import json
import os
import sys

try:
    data = json.loads(sys.stdin.read() or "{}")
except Exception:
    data = {}

root = data.get("cwd") or os.getcwd()
index = os.path.join(root, "agents-workarea", "INDEX.md")

print("Read AGENTS.md (hard rules) and agents-workarea/INDEX.md before acting.")

open_rows = []
try:
    in_table = False
    with open(index, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("## Work items"):
                in_table = True
                continue
            if in_table and line.startswith("## "):
                break
            if in_table and line.startswith("|"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                # header, separator and empty template rows have no item name
                if len(cells) >= 7 and cells[1] and cells[0].lower() != "area" \
                        and not set(cells[0]) <= {"-", " "} and cells[4].lower() != "done":
                    open_rows.append(cells)
except OSError:
    pass

if open_rows:
    print("Open work items (area / item / status / owner / handoff):")
    for c in open_rows:
        print(f"- {c[0]} / {c[1]} / {c[4]} / {c[5]} / {c[6]}")
else:
    print("No open work items listed.")
