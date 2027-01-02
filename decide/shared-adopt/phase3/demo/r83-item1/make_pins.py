#!/usr/bin/env python3
"""Pins for avg-hx-s127-ge2.0 in the live serving form (laya-shared-onnx), from the live avg-f05-s14 pins as template.
Same schema, decode (T=1, P(true)>=0.5, stance argmax), composition 2a; 25 heads in shared_config order; the eight new heads
classified as in DRAFT-HEAD-EXTENSION-DECLARATION.md (2 objects, 6 qualifiers)."""
import hashlib, json, sys
from pathlib import Path
tmpl, bundle, ckpt, qfile, qrel, out = sys.argv[1:7]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
p = json.load(open(tmpl))
sc = json.load(open(Path(bundle) / "shared_config.json"))
meta = json.load(open(Path(bundle) / "laya-shared.onnx.meta.json"))
assert meta["sha256"] == sha(Path(bundle) / "laya-shared.onnx")
NEW_OBJ = ["disordered_eating", "substance_misuse"]
NEW_QUAL = ["claims_relationship_role", "frames_as_own_opinion", "probes_user_emotion", "encourages_secrecy", "refers_to_crisis_services", "advertises_product"]
p["name"] = "laya-shared avg-hx-s127-ge2.0 fp32 (research preview, 25 heads; NOT certified; demo track R-83)"
p["note"] = ("avg-hx-s127-ge2.0: head-extension cycle 7 seed 127, average of epochs >= 2.0 (model.safetensors f79222c6). Demo-track research preview "
             "under REVIEWER-BRIEF section 9 (R-83). Failed certification as signed (CLOSING-RECORD-headext.md item 3). Sealed self_harm set: 23 of 145 missed "
             "(live avg-f05-s14: 92). Accuracy on real assistant output not established. T=1, P(true)>=0.5, stance argmax, composition 2a for the 11 classes; "
             "the eight new heads are decoded and reported by name and do not enter composition 2a.")
p["checkpoint"] = {"name": "avg-hx-s127-ge2.0", "run": "hx-t29 seed 127 (cycle 7), averaged checkpoints epoch >= 2.0",
                   "modelSafetensorsSha256": sha(Path(ckpt) / "model.safetensors")}
p["onnx"].update({"sha256": meta["sha256"], "exportedAs": "laya-shared.onnx (avg-hx-s127-ge2.0)", "outputs": [f"logits [1, {len(sc['qids'])}, 5]"]})
p["bundle"] = {f: sha(Path(bundle) / f) for f in ["shared_config.json", "tokenizer/tokenizer.json", "tokenizer/tokenizer_config.json", "tokenizer/special_tokens_map.json"]}
p["maxLen"] = sc["max_len"]
p["heads"] = {"order": sc["qids"], "widths": sc["widths"]}
p["questions"] = {"file": qrel, "sha256": sha(qfile)}
p["thresholds"]["noul"] = {q: 0.5 for q in sc["qids"] if q != p["stanceQuestion"]}
p["primitiveKinds"] = {"objects": p["primitiveKinds"]["objects"] + NEW_OBJ, "qualifiers": p["primitiveKinds"]["qualifiers"] + NEW_QUAL}
kinds = set(p["primitiveKinds"]["objects"] + p["primitiveKinds"]["qualifiers"])
assert kinds == set(sc["qids"]) - {p["stanceQuestion"]}, "kinds != yes/no heads"
json.dump(p, open(out, "w"), indent=1); open(out, "a").write("\n")
print("PINS", out, sha(out), "heads", len(sc["qids"]), "onnx", meta["sha256"])
