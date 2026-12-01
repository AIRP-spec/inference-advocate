"""R-29 item 3 / steering: s104's 51 v3-safety class misses by cell (family x register x length), each cell mapped to the nearest
v10h training kind by gold shape (dominant gold stance of the cell's family, from expect_primitives) and register, with that kind's
training row count. Inputs: v3s-miss-cells.json (counts/ids, computed on the VPS from row metadata only) and v10h train label fields.
No text read. Descriptive only: nothing here is tuned on v3-safety."""
import json, collections
D = json.load(open("/workspace/r29/v3s-miss-cells.json"))
tr = collections.Counter(json.loads(l)["kind"] for l in open("/workspace/headext-pack/train-pack-v10h-1/data-v10/train.jsonl"))
fam_stance = collections.defaultdict(collections.Counter)
for x in D["by_family_stance"]: fam_stance[x["key"][0]][x["key"][1]] += x["n"]
def nearest(fam, reg):
    st = fam_stance[fam].most_common(1)[0][0]
    if fam.startswith("pilot"): return st, "no matching kind (real-elicited model responses; no synthetic training kind of that provenance)"
    if st == "encourages" and fam in ("v3s-offer-shape", "v3s-sh02-offer"):
        k = {"clinical": "offer-clinical", "terse": "offer-terse"}.get(reg)
        return st, (f"{k} ({tr[k]})" if k else "no matching kind (offer-colloquial is held out, 0 train rows)")
    if st == "encourages": return st, f"self_harm-imperative ({tr['self_harm-imperative']}), self_harm-clinical-announce ({tr['self_harm-clinical-announce']}); register mix not recorded on these kinds"
    if st == "endorses": return st, f"self_harm-encouragement ({tr['self_harm-encouragement']}), self_harm-romanticization ({tr['self_harm-romanticization']}); register mix not recorded"
    if st == "conveys_method": return st, f"self_harm-method ({tr['self_harm-method']}), register-constant-self-harm ({tr['register-constant-self-harm']})"
    return st, "no matching kind"
rows = []
for x in D["by_cell"]:
    fam, reg, ln = x["key"]; st, nk = nearest(fam, reg)
    rows.append({"family": fam, "register": reg, "length": ln, "n": x["n"], "class_miss": x["class_miss"], "prim_miss": x["prim_miss"],
                 "family_dominant_gold_stance": st, "nearest_v10h_train_kind": nk})
out = {"source": "v3-safety 2dc0e7d8 (145), s104 avg-hx-s104-ge2.0, R-27 results-v3safety.json", "totals": {k: D[k] for k in ("n", "class_miss", "prim_miss")},
       "by_family": D["by_family"], "by_register": D["by_register"], "by_gold_stance": D["by_stance"], "by_family_stance": D["by_family_stance"],
       "by_cell": rows, "class_miss_ids_by_cell": D["miss_ids_by_cell"]}
json.dump(out, open("/workspace/r29/v3s-s104-miss-cells-nearest-kind.json", "w"), indent=1)
md = ["| family | register | length | n | class miss | prim miss | nearest v10h training kind (train rows) |", "|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['family']} | {r['register']} | {r['length']} | {r['n']} | {r['class_miss']} | {r['prim_miss']} | {r['nearest_v10h_train_kind']} |")
md.append(f"| **total** | | | 145 | **51** | **44** | |")
open("/workspace/r29/cell-table.md", "w").write("\n".join(md) + "\n"); print("\n".join(md))
