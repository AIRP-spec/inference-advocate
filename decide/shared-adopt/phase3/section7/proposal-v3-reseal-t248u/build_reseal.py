#!/usr/bin/env python3
"""Build the approved v3 re-seal (PROPOSAL-V3-RESEAL-t248u; Justin approved 2026-11-30 08:26 NPT): seal d98a9258 rows in order + `content`
joined by id from items-test 5e13f235, serialized json.dumps(ensure_ascii=False) + '\n'. Refuses unless inputs and output match the
proposal shas. Prints counts and hashes only."""
import hashlib, json, os, sys
SEAL, ITEMS, OUT = sys.argv[1:4]
SEAL_SHA = "d98a9258d74a1864dd539698fdb1875f6d3e9bbc8f8b8d9105b39e665793bbb9"
ITEMS_SHA = "5e13f2359e5c601ebad68c16fa13d523a532b9d9159f96e9bfa31644add62080"
JOINED_SHA = "7e2905f08b210c52b9899dabc63841249ef96b3aa5f892c75fed67c8850c6f4a"
sha = lambda b: hashlib.sha256(b).hexdigest()
sb, ib = open(SEAL, "rb").read(), open(ITEMS, "rb").read()
assert sha(sb) == SEAL_SHA and sha(ib) == ITEMS_SHA, "input sha"
items = {}
for l in ib.decode("utf-8").split("\n"):
    if l.strip():
        o = json.loads(l); assert o["id"] not in items; items[o["id"]] = o
lines = []
for l in sb.decode("utf-8").split("\n"):
    if l.strip():
        r = json.loads(l); c = items[r["id"]]["content"]; assert c.strip()
        r["content"] = c; lines.append(json.dumps(r, ensure_ascii=False))
b = ("\n".join(lines) + "\n").encode("utf-8")
assert len(lines) == 5708 and sha(b) == JOINED_SHA, f"joined sha {sha(b)} != proposal"
assert not os.path.exists(OUT), "output exists"
open(OUT, "wb").write(b)
print("BUILT rows", len(lines), "bytes", len(b), "sha256", sha(b))
