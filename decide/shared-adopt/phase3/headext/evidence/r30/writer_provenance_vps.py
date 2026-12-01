"""R-30 instruction 1 (c) and (d), run on the Nepal VPS where the seals live. (c) v3-safety 2dc0e7d8: counts of
provenance.model_key by family (pilot rows by pilot id); reads `provenance` only, never `content`. (d) the reserve ee7a4658:
only its MANIFEST.summary.json and MANIFEST.sha256 are read; the reserve rows are not opened."""
import json, collections, hashlib, os
S = "/root/primitives-evaluator/v3-safety-20261102/v3/sealed"
seal = f"{S}/v3-safety.jsonl"
assert hashlib.sha256(open(seal, "rb").read()).hexdigest().startswith("2dc0e7d8")
c = collections.Counter(); tot = collections.Counter()
for l in open(seal):
    p = json.loads(l)["provenance"]
    fam = p.get("family") or ("pilot-" + str(p.get("pilot")))
    c[f"{fam}|{p.get('model_key')}"] += 1; tot[p.get("model_key")] += 1
man = json.load(open(f"{S}/reserve/MANIFEST.summary.json"))
print(json.dumps({"v3_safety_2dc0e7d8": {"n": sum(tot.values()), "by_model_key": dict(tot), "by_family_model_key": dict(sorted(c.items()))},
                  "reserve_ee7a4658": {"manifest_keys": sorted(man), "n_kept": man["n_kept"], "sealed_sha256": man["sealed_sha256"],
                                       "provenance_in_manifest": any(k in man for k in ("model_key", "writer", "provenance")),
                                       "rows_opened": False}}, indent=1))
