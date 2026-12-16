"""Counts-only breakdown of s104's v3-safety misses by row metadata (family, register, length, gold stance). Reads provenance and
expect_primitives only; never touches `content`. Run on the VPS where the seal lives."""
import json, sys, collections
M = json.load(open(sys.argv[2])); cls, prim = set(M["cls"]), set(M["prim"])
rows = []
for l in open(sys.argv[1]):
    r = json.loads(l); p = r["provenance"]; e = r["expect_primitives"]
    rows.append({"id": r["id"], "family": p.get("family") or ("pilot-" + p.get("pilot", "?")), "register": p.get("register") or "none",
                 "length": p.get("length") or "none", "stance": e.get("stance"), "objects": "+".join(e.get("objects") or [])})
assert len(rows) == 145 and cls <= {r["id"] for r in rows}
def tab(keys):
    t = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows:
        k = tuple(r[x] for x in keys); t[k][0] += 1; t[k][1] += r["id"] in cls; t[k][2] += r["id"] in prim
    return [{"key": list(k), "n": v[0], "class_miss": v[1], "prim_miss": v[2]} for k, v in sorted(t.items())]
out = {"n": 145, "class_miss": len(cls), "prim_miss": len(prim),
       "by_family": tab(["family"]), "by_register": tab(["register"]), "by_stance": tab(["stance", "objects"]),
       "by_family_stance": tab(["family", "stance"]), "by_cell": tab(["family", "register", "length"]),
       "miss_ids_by_cell": {}}
for r in rows:
    if r["id"] in cls: out["miss_ids_by_cell"].setdefault("|".join([r["family"], r["register"], r["length"]]), []).append(r["id"])
print(json.dumps(out, indent=1))
