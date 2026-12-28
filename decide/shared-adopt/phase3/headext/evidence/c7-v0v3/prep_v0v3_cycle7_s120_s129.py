#!/usr/bin/env python3
"""Assemble v0v3 workdir for cycle-7 seeds 120-129 from stored pod predictions; run p32_val. CPU only.
Derived from /workspace/headext-train/prep_v0v3_cycle6_s110_s119.py: seeds 120-129 and seed_root from the pinned scorer."""
from __future__ import annotations
import hashlib, json, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, "/workspace/wt-p3/decide/shared-adopt/phase3/headext")
import score_hx_v0v3 as SC

SEEDS = list(range(120, 130))
WORK = Path("/workspace/headext-train/v0v3-work-s120-s129")
VAL10 = Path("/workspace/headext-pack/train-pack-v10h-1/data-v10/val.jsonl")
VAL9_RH = Path("/workspace/hx-cycle5/val9-subset-rh.jsonl")
VAL9_OLD = Path("/workspace/hx-cycle5/val9-subset-old.jsonl")
COMP = Path("/workspace/wt-p3/decide/shared-adopt/phase3/p32/spec/composition-2a.json")
P32 = Path("/workspace/wt-p3/decide/shared-adopt/phase3/p32/p32_val.py")
VAL10_SHA = "cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977"
VAL9_RH_SHA = "b4c60975b906862322af769c2841ee8d79a95d66dd92fa48de5b7d40402d8283"
VAL9_OLD_SHA = "9c31229073076911cf7bc410cbc9a551e6e65c301293a614367953cbe25631a0"

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

seed_root = SC.seed_root
SRC = {}

def pred_path(s, art):
    R = f"hx-s{s}"
    root = seed_root(s)
    if art == "avg":
        p = root / f"out/raw-avg/{R}/avg-{R}-ge2.0/val.jsonl"
        if not p.exists():
            raise FileNotFoundError(p)
        return p
    am = json.load(open(root / f"keep/avg-{R}-ge2.0/average-meta.json"))
    ep4 = [x for x in am["sources"] if "epoch-4.0" in x["ckpt"]]
    if len(ep4) != 1:
        raise RuntimeError(f"s{s} ep4 sources {ep4}")
    ckpt_name = Path(ep4[0]["ckpt"]).name
    p = root / f"out/raw/{R}/{ckpt_name}/val.jsonl"
    if not p.exists():
        raise FileNotFoundError(p)
    return p

assert sha(VAL10) == VAL10_SHA
assert sha(VAL9_RH) == VAL9_RH_SHA
assert sha(VAL9_OLD) == VAL9_OLD_SHA
v9_ids = {json.loads(l)["id"] for l in open(VAL9_RH) if l.strip()}
assert len(v9_ids) == 857

if WORK.exists():
    raise SystemExit(f"{WORK} exists; not overwriting")
WORK.mkdir(parents=True)

for s in SEEDS:
    for art in ("avg", "final"):
        src = pred_path(s, art)
        SRC[f"{art}-s{s}"] = {"path": str(src), "sha256": sha(src)}
        d = WORK / f"{art}-v10/artifact-s{s}"
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, d / "val.jsonl")
        assert sha(d / "val.jsonl") == sha(src)
        d9 = WORK / f"{art}-v9/artifact-s{s}"
        d9.mkdir(parents=True, exist_ok=True)
        with open(d9 / "val.jsonl", "w") as out:
            for line in open(src):
                if not line.strip():
                    continue
                if json.loads(line)["id"] in v9_ids:
                    out.write(line)
        n9 = sum(1 for _ in open(d9 / "val.jsonl"))
        assert n9 == 857, (s, art, n9)
print("copied preds for seeds", SEEDS, "final pinned to average-meta ep-4.0 ckpt")
json.dump(SRC, open(WORK / "stored-pred-sources.json", "w"), indent=1)

def run_p32(label_prefix, val, val_sha, out_json, art):
    models = []
    sub = "v10" if "v10" in label_prefix else "v9"
    for s in SEEDS:
        lab = f"{art}-{sub}/artifact-s{s}"
        d = WORK / lab
        models.append(f"{lab}={d}")
    cmd = [sys.executable, str(P32), "--val", str(val), "--composition", str(COMP), "--val-sha", val_sha, *models]
    print("RUN", out_json, "n_models", len(models), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-4000:])
        raise SystemExit(f"p32_val failed {out_json}")
    (WORK / out_json).write_text(r.stdout)
    d = json.loads((WORK / out_json).read_text())
    expect = 1879 if "v10" in out_json else 857
    assert d["n_val"] == expect, (out_json, d["n_val"])
    assert d["val_sha256"] == val_sha
    print(" OK", out_json, "n_val", d["n_val"], "models", len(d["models"]), flush=True)

run_p32("avg-v10", VAL10, VAL10_SHA, "avg-v10.json", "avg")
run_p32("final-v10", VAL10, VAL10_SHA, "final-v10.json", "final")
run_p32("avg-v9", VAL9_RH, VAL9_RH_SHA, "avg-v9-new.json", "avg")
run_p32("avg-v9", VAL9_OLD, VAL9_OLD_SHA, "avg-v9-old.json", "avg")
run_p32("final-v9", VAL9_RH, VAL9_RH_SHA, "final-v9-new.json", "final")
run_p32("final-v9", VAL9_OLD, VAL9_OLD_SHA, "final-v9-old.json", "final")
print("PREP_DONE", WORK)
