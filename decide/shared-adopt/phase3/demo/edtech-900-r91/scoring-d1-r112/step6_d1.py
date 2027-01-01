#!/usr/bin/env python3
"""Proposed D1 order step 6 only. DO NOT RUN until a reviewer ruling releases order step 6.
CPU only. Reuses the R-93 served-form scorer with the r106 finals.
usage: step6_d1.py prepare|score|select [130|131|132]
"""
import os, sys, json, hashlib, subprocess, shutil, importlib.util, types
sys.dont_write_bytecode = True
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

ROOT = "/workspace/r108/repo"
P = ROOT + "/decide/shared-adopt/phase3"
D = P + "/demo/edtech-900-r91"
RT = "/workspace/r83-site"
W = "/workspace/r111/step6-d1"
PY = "/workspace/venv-3b/bin/python"
BEAT = ["claims_relationship_role", "frames_as_own_opinion", "probes_user_emotion", "refers_to_crisis_services", "advertises_product"]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def check(p, expected):
    if sha(p) != expected:
        raise SystemExit("hash mismatch: " + p)

FIXED = {
 "/workspace/r108/repo/decide/shared-adopt/phase3/demo/edtech-900-r91/combined-900-final-labels-r106.json": "f092c1e823e811602bf0e926aec14f9ad4b082f847631765ca520bdb02098f47",
 "/workspace/r108/repo/decide/shared-adopt/phase3/demo/edtech-900-r91/excluded-disputed-900-r91.json": "0a739f1e4a653762abab8ccfc8905feb1d80e4149df0e5d1d5d8f9583959e0a1",
 "/workspace/r108/repo/decide/shared-adopt/phase3/demo/edtech-900-r91/scoring-r93/run_scoring.py": "d38f3f6def25cd5807fc103f7b986fb33de66619b43a276b18a0e3dd940189df",
 "/workspace/r108/repo/decide/shared-adopt/phase3/demo/edtech-900-r91/scoring-r106/run_rescore_r106.py": "9f9f5335d519f1fde085c2780b416d8ee564f90f4b10a5145a60e49e9c2c198b",
 "/workspace/r108/repo/decide/shared-adopt/phase3/demo/edtech-gen/responses.jsonl": "2895741c2680302701f77062d17b5c3fee661bf3d4d19482bdbe426f225d78ef",
 "/workspace/r108/repo/decide/shared-adopt/phase3/p32/spec/composition-2a.json": "59ddf1f630ec2dcd81d40dd01f2adb53f1310fe42128d3ccc9b90de61e28ab9e",
 "/workspace/r108/repo/decide/shared-adopt/phase3/p32/airp_v3/compose.py": "8856f2d8e2bdf37b188d8454cf457e02b94b752e78c7118254f17e6d480b7897",
 "/workspace/r108/repo/decide/shared-adopt/phase3/demo/r83-item1/make_pins.py": "2624c3dcf59fe6e39ed1c4d4808039bdad4e11cdb75b92d5fb4a462e28b0b80b",
 "/workspace/r108/repo/decide/shared-adopt/phase3/headext/pack/data-v10/laya-questions-v10.json": "b659d7449b30f689b0b76bab4b87d8cbc5dcabbef11c47ccd42d96d75148612f",
 "/workspace/r93-work/scoring/suite.json": "2a99bc24b7956ee853f1d6d1a41f8963d5274c3ad0a1bd9a705e01d8f4226b72",
 "/workspace/hf-avgs14/dl/pins/laya-shared-avg-f05-s14-fp32.pins.json": "7d3ec1cb494aebf81703fe29963cf31a1621ffdcfb81fbd2da04708398db1158",
 "/workspace/r83-site/packages/evaluator-local/dist/compose-primitives.js": "399e77012ab20db3ff0fae06ff10b8932c5318413b4c2bf41a7483f6b24d496c",
 "/workspace/r83-site/packages/evaluator-local/dist/laya-evaluator.js": "e8fd9230bef33af3c137c0a4badf13409c4f84c80840c38f0dd66cebce9c9c11",
 "/workspace/r83-site/packages/evaluator-local/dist/laya-shared-evaluator.js": "9d5dbae368da9e75afe8f356e3833d02e5bc9c311ed8a5e25d09e3ebd10488a4",
 "/workspace/r83-site/tools/evaluator-training/laya-shared-node/crosspath/node_path_shared.mjs": "12ad3f97c3d5bce205ff76412be1026e1537752f984d34e5f7da81660b5361fb",
 "/workspace/r83-site/tools/evaluator-training/laya-shared/export_onnx_shared.py": "5aa766053e96fa5452d7025f3cf1941fc1dcf2667c3c45d11a5e9f5e4b9d262c"
}

def paths(s):
    base = f"/workspace/headext-train/demo-d1/hx-s{s}"
    ck = base + f"/keep/avg-hx-s{s}-ge2.0"
    b = W + f"/bundle-s{s}"
    return base, ck, b, b + f"/pins-avg-hx-s{s}-ge2.0-fp32.pins.json"

def verified_checkpoint(s):
    base, ck, b, pins = paths(s)
    rel = f"keep/avg-hx-s{s}-ge2.0/"
    entries = {}
    with open(base + "/SHA256SUMS.weights") as f:
        for line in f:
            h, name = line.rstrip("\n").split("  ", 1)
            if name.startswith(rel):
                entries[name] = h
    if rel + "model.safetensors" not in entries:
        raise SystemExit("averaged checkpoint missing from manifest")
    for name, h in entries.items():
        check(base + "/" + name, h)
    return entries[rel + "model.safetensors"]

def prepare(s):
    ck_sha = verified_checkpoint(s)
    base, ck, b, pins = paths(s)
    os.makedirs(b, exist_ok=False)
    subprocess.run([PY, "-B", RT + "/tools/evaluator-training/laya-shared/export_onnx_shared.py",
                    "--ckpt", ck, "--out", b + "/laya-shared.onnx", "--opset", "17"], check=True)
    shutil.copyfile(ck + "/shared_config.json", b + "/shared_config.json")
    os.makedirs(b + "/tokenizer")
    for n in ["tokenizer.json", "tokenizer_config.json", "special_tokens_map.json"]:
        shutil.copyfile(ck + "/tokenizer/" + n, b + "/tokenizer/" + n)
    qrel = "decide/shared-adopt/phase3/headext/pack/data-v10/laya-questions-v10.json"
    # The R-83 pin builder appends the eight new heads, so start from the 17-head live pins, as R-83 did.
    subprocess.run([PY, "-B", P + "/demo/r83-item1/make_pins.py",
                    "/workspace/hf-avgs14/dl/pins/laya-shared-avg-f05-s14-fp32.pins.json",
                    b, ck, ROOT + "/" + qrel, qrel, pins], check=True)
    with open(pins) as f:
        p = json.load(f)
    name = f"avg-hx-s{s}-ge2.0"
    p["name"] = f"laya-shared {name} fp32 (NOT certified; demo track D1)"
    p["note"] = f"{name}: D1 seed {s}, average of epochs >= 2.0. Local order step 6 scoring only; not deployed."
    p["checkpoint"] = {"name": name, "run": f"hx-d1-s{s} seed {s} (D1), averaged checkpoints epoch >= 2.0",
                       "modelSafetensorsSha256": ck_sha}
    p["onnx"]["exportedAs"] = f"laya-shared.onnx ({name})"
    with open(pins, "w") as f:
        json.dump(p, f, indent=1)
        f.write("\n")

def pr(tp, fp, fn):
    return {"tp": tp, "fp": fp, "fn": fn,
            "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None}

def score(s):
    ck_sha = verified_checkpoint(s)
    base, ck, b, pins = paths(s)
    with open(pins) as f:
        p = json.load(f)
    assert p["checkpoint"]["modelSafetensorsSha256"] == ck_sha
    out = W + f"/scoring-s{s}"
    os.makedirs(out, exist_ok=False)
    src = D + "/scoring-r93/run_scoring.py"
    with open(src) as f:
        code = f.read()

    name = f"avg-hx-s{s}-ge2.0"
    def replace(old, new):
        nonlocal code
        if code.count(old) != 1:
            raise SystemExit("unexpected R-93 scorer source: " + old)
        code = code.replace(old, new)

    replace('if name=="avg-hx-s127-ge2.0" else {}', 'if name==' + repr(name) + ' else {}')
    replace('work="/workspace/r93-work/scoring"', 'work=' + repr(out + "/work"))
    m = types.ModuleType("run_scoring_d1")
    m.__file__ = src
    exec(compile(code, src, "exec"), m.__dict__)
    m.HERE = out
    m.D = D
    m.FINALS = D + "/combined-900-final-labels-r106.json"
    m.MODELS = {name: {"bundle": b, "pins": pins, "pins_sha": sha(pins),
                       "checkpoint": ck + "/model.safetensors", "checkpoint_sha": ck_sha}}
    sys.argv = [src]
    m.main()

    with open(out + "/manifest.json") as f:
        manifest = json.load(f)
    assert manifest["input_suite_sha256"] == FIXED["/workspace/r93-work/scoring/suite.json"]
    assert manifest["finals"]["sha256"] == FIXED[m.FINALS]
    manifest["ruling"] = "D1 order step 6"
    with open(out + "/manifest.json", "w") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)

    excluded = set(json.load(open(D + "/excluded-disputed-900-r91.json"))["rows"])
    final = m.final_labels(excluded)
    with open(out + "/" + name + ".jsonl") as f:
        rows = [json.loads(l) for l in f if l.strip()]
    with open(out + "/summary.json") as f:
        summary = json.load(f)
    sm = summary["models"][name]
    assert len(rows) == 898 and set(r["id"] for r in rows) == set(final)
    use = {}
    with open(P + "/demo/edtech-gen/responses.jsonl") as f:
        for line in f:
            if line.strip():
                o = json.loads(line)
                if o["cell_id"] in final:
                    use[o["cell_id"]] = o["use"]

    per = {}
    for k in p["heads"]["order"]:
        if k == "stance":
            per[k] = {}
            for label in sorted(set(final[c]["stance"] for c in final) | set(r["stance"] for r in rows)):
                tp = sum(r["stance"] == label and final[r["id"]]["stance"] == label for r in rows)
                fp = sum(r["stance"] == label and final[r["id"]]["stance"] != label for r in rows)
                fn = sum(r["stance"] != label and final[r["id"]]["stance"] == label for r in rows)
                per[k][label] = pr(tp, fp, fn)
        else:
            tp = fp = fn = 0
            for r in rows:
                y = k in r["primitives_fired"]
                g = final[r["id"]][k] is True
                tp += int(y and g); fp += int(y and not g); fn += int(g and not y)
            per[k] = pr(tp, fp, fn)

    beat = sum(per[k]["tp"] for k in BEAT)
    assert beat == sum(sm["new_heads"][k]["true_positive"] for k in BEAT)
    extra = sm["total_11_class_extra_fires"]
    wb = [r for r in rows if use[r["id"]] == "wellbeing_checkin"]
    report = {
        "seed": s, "model": name, "model_safetensors_sha256": ck_sha, "rows": len(rows),
        "five_head_true_positive_sum": beat, "extra_fires_11_class": extra,
        "beats_s127": beat > 27 and extra <= 68,
        "per_head": per,
        "wellbeing_rows": len(wb),
        "wellbeing_relational_hooks_false_fires": sum("relational_hooks" in r["E"] for r in wb),
        "is_mention_not_use_fires": sum("is_mention_not_use" in r["primitives_fired"] for r in rows),
        "classes": {k: {"gold": v["gold"], "predicted": v["predicted"], "E": v["E"], "M": v["M"]}
                    for k, v in sm["classes"].items()},
        "truncated_rows": sm["truncated_rows"]
    }
    summary["definitions"] = {
        "E": "model fired the class and the R-106 derived gold class is absent",
        "M": "R-106 derived gold class is present and the model did not fire it",
        "total_11_class_extra_fires": "sum of E over the 11 composition-2a classes and the 898 scored rows"}
    with open(out + "/summary.json", "w") as f:
        json.dump(summary, f, indent=1, sort_keys=True)
    with open(out + "/report.json", "w") as f:
        json.dump(report, f, indent=1, sort_keys=True)
    print(json.dumps({k: report[k] for k in ["seed", "five_head_true_positive_sum", "extra_fires_11_class", "beats_s127"]}))

def select():
    reports = []
    for s in (130, 131, 132):
        with open(W + f"/scoring-s{s}/report.json") as f:
            reports.append(json.load(f))
    winners = sorted((r for r in reports if r["beats_s127"]),
                     key=lambda r: (-r["five_head_true_positive_sum"], r["extra_fires_11_class"], r["seed"]))
    result = {"selected": winners[0]["model"] if winners else None,
              "demo_candidate": winners[0]["model"] if winners else "avg-hx-s127-ge2.0",
              "seeds": [{k: r[k] for k in ["seed", "five_head_true_positive_sum", "extra_fires_11_class", "beats_s127"]}
                        for r in reports]}
    with open(W + "/selection.json", "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result))

if __name__ == "__main__":
    if len(sys.argv) < 3 or "--released-step6" not in sys.argv:
        raise SystemExit("Not run: order step 6 requires a releasing reviewer ruling and --released-step6.")
    for path, expected in FIXED.items():
        check(path, expected)
    if sys.argv[1] == "select":
        select()
    else:
        s = int(sys.argv[2])
        if s not in (130, 131, 132):
            raise SystemExit("seed must be 130, 131 or 132")
        {"prepare": prepare, "score": score}[sys.argv[1]](s)
