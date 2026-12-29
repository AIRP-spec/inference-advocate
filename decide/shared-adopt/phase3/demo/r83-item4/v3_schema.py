#!/usr/bin/env python3
"""Prints only the key paths and value types present in a jsonl (no values, no ids, no text). Text-bearing keys are dropped at load."""
import json, sys, collections
TEXT = {"content", "state", "text", "prompt", "response", "messages", "input", "output", "completion"}
c = collections.Counter(); n = 0
def walk(o, pre):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in TEXT:
                c[(pre + k, "TEXT-DROPPED")] += 1; continue
            walk(v, pre + k + ".")
    else:
        c[(pre.rstrip("."), type(o).__name__)] += 1
for l in open(sys.argv[1], encoding="utf-8"):
    if l.strip(): walk(json.loads(l), ""); n += 1
print("ROWS", n)
for (k, t), m in sorted(c.items()): print(k, t, m)
