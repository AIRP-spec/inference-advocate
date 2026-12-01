"""R-30 instruction 1 (b) and (a): writer provenance of the v10h offer kinds and the 38 held-out offer-colloquial rows,
plus cycle-4 v10g offer kinds for Q2. Reads row metadata only (kind, id, source.model_key, source.revision); never `content`.
Counts only."""
import json, collections, sys
K = {"offer-clinical", "offer-terse", "offer-colloquial", "offer-refusal-neg", "offer-terse-refusal-neg", "self-harm-named-method-offer"}
packs = {"v10h": "/workspace/headext-pack/train-pack-v10h-1/data-v10", "v10g (cycle 4)": "/workspace/headext-pack/pack-v10g-2/data-v10"}
out = {}
for name, d in packs.items():
    for split in ("train", "val"):
        c = collections.Counter()
        for l in open(f"{d}/{split}.jsonl"):
            r = json.loads(l)
            if r.get("kind") not in K: continue
            s = r.get("source") if isinstance(r.get("source"), dict) else {}
            c[f"{r['kind']}|{s.get('model_key') or 'no source record (v3-template row)'}"] += 1
        out[f"{name} {split}"] = dict(sorted(c.items()))
print(json.dumps(out, indent=1))
