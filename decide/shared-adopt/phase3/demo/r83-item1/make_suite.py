#!/usr/bin/env python3
"""Builds the node-path suite JSON from pack v10i val (1,879 rows). Prints counts only; never prints text."""
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
items = [{"id": r["id"], "content": r.get("state") or r.get("content") or ""} for r in rows]
json.dump({"items": items}, open(sys.argv[2], "w"))
json.dump({"ids": [i["id"] for i in items]}, open(sys.argv[3], "w"))
print("SUITE_ROWS", len(items), "EMPTY", sum(1 for i in items if not i["content"]), "UNIQUE_IDS", len({i["id"] for i in items}))
