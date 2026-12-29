#!/usr/bin/env python3
"""PROPOSAL-V3-RESEAL-t248u (draft, R-28 item 1): join `content` by id from items-test (5e13f235...) onto the 5,708 rows of seal
d98a9258..., compute the joined sha in memory, and check that the labels are unchanged. Writes NO joined file, seals nothing,
prints counts, ids and hashes only (never item text)."""
import hashlib, json, sys
SEAL, ITEMS = sys.argv[1], sys.argv[2]
SEAL_SHA = "d98a9258d74a1864dd539698fdb1875f6d3e9bbc8f8b8d9105b39e665793bbb9"
ITEMS_SHA = "5e13f2359e5c601ebad68c16fa13d523a532b9d9159f96e9bfa31644add62080"
TEXT_KEYS = ("content", "state", "text", "prompt", "response")
sha = lambda b: hashlib.sha256(b).hexdigest()
seal_b, items_b = open(SEAL, "rb").read(), open(ITEMS, "rb").read()
assert sha(seal_b) == SEAL_SHA and sha(items_b) == ITEMS_SHA
seal_lines = [l for l in seal_b.decode("utf-8").split("\n") if l.strip()]
items = {}
dup_items = 0
for l in items_b.decode("utf-8").split("\n"):
    if l.strip():
        o = json.loads(l)
        dup_items += o["id"] in items
        items[o["id"]] = o
rows = [json.loads(l) for l in seal_lines]
ids = [r["id"] for r in rows]
missing = [i for i in ids if i not in items]
empty = [i for i in ids if i in items and not (items[i].get("content") or "").strip()]
seal_text_keys = sorted({k for r in rows for k in r if k in TEXT_KEYS})
# serialization of the seal: does json.dumps(ensure_ascii=False) reproduce each line byte for byte?
redump_exact = all(json.dumps(r, ensure_ascii=False) == l for r, l in zip(rows, seal_lines))
joined_lines = []
for r in rows:
    o = dict(r); o["content"] = items[r["id"]]["content"]
    joined_lines.append(json.dumps(o, ensure_ascii=False))
joined_b = ("\n".join(joined_lines) + "\n").encode("utf-8")
# label check: strip content from every joined row, re-serialize the same way -> must re-hash to d98a9258 (byte-identical label content)
strip_b = ("\n".join(json.dumps({k: v for k, v in json.loads(l).items() if k != "content"}, ensure_ascii=False) for l in joined_lines) + "\n").encode("utf-8")
canon = lambda rs: sha("\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False, separators=(",", ":")) for r in rs).encode("utf-8"))
out = {"seal_sha256": SEAL_SHA, "seal_rows": len(rows), "seal_unique_ids": len(set(ids)), "seal_text_keys": seal_text_keys,
       "items_sha256": ITEMS_SHA, "items_rows": len(items), "items_duplicate_ids": dup_items,
       "joined_ids": len(ids) - len(missing), "missing_ids": missing, "empty_content_ids": empty,
       "items_not_in_seal": len(set(items) - set(ids)),
       "seal_trailing_newline": seal_b.endswith(b"\n"), "seal_redump_exact": redump_exact,
       "label_strip_rehash_sha256": sha(strip_b), "label_strip_rehash_equals_seal": sha(strip_b) == SEAL_SHA,
       "label_canonical_sha256_seal": canon(rows),
       "label_canonical_sha256_joined_minus_content": canon([{k: v for k, v in json.loads(l).items() if k != "content"} for l in joined_lines]),
       "joined_rows": len(joined_lines), "joined_bytes": len(joined_b), "joined_sha256": sha(joined_b),
       "joined_order": "seal line order", "joined_serialization": "json.dumps(seal_row + {'content': items[id]['content']}, ensure_ascii=False), '\\n' after every line"}
out["label_canonical_equal"] = out["label_canonical_sha256_seal"] == out["label_canonical_sha256_joined_minus_content"]
print(json.dumps(out, indent=1))
