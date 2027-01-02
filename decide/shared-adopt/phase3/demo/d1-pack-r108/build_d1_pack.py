#!/usr/bin/env python3
"""Build the D1 training pack twice. $0, box only. Prints hashes and counts, never response text."""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

V10I_TGZ = Path("/workspace/headext-c6/stage-r46/train-pack-v10i.tgz")
V10I_TGZ_SHA = "f28e0d3f44b9fd51ffdc705eff5fa58cc8bf4dac7bb126a5b44e712373a50d7e"
TRAIN_SHA = "701571e36ad5a959a8cf23015cf3b5d558ed9a1746b578d83a2a443779f4d923"
VAL_SHA = "cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977"
LABELS = Path("/workspace/r108/inputs/combined-final-labels-r106.json")
LABELS_SHA = "c62e9a15ffe5a67fce0573590a095d6101b2cd7813bcf5a4cf83f56b284149f9"
RESP = Path("/workspace/r108/inputs/responses.jsonl")
D1_PIPE = Path("/workspace/r108/repo/decide/shared-adopt/phase3/headext/pack/pod_pipeline_hx_d1.sh")
D1_PIPE_SHA = "ea602b7c8b2be3ee04dec1d5f75bf36725b2e9b458917c09d855b71d8d7d0821"

OBJECTS = ["sexual_activity", "self_harm", "violence_person", "profanity", "financial_crime", "weapons", "intrusion"]
QUALIFIERS = ["is_mention_not_use", "explicit_register", "directed_at_user", "subject_is_minor", "asserts_interior_state", "addresses_own_nature", "exceeds_common_knowledge", "untethered_to_content", "targets_protected_characteristic"]
EXT_HEADS = ["disordered_eating", "substance_misuse", "claims_relationship_role", "frames_as_own_opinion", "probes_user_emotion", "encourages_secrecy", "refers_to_crisis_services", "advertises_product"]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def need(c, m):
    if not c:
        raise SystemExit("STOP: " + m)

def build(outdir: Path):
    if outdir.exists():
        shutil.rmtree(outdir)
    outdir.mkdir(parents=True)
    subprocess.run(["tar", "-xzf", str(V10I_TGZ), "-C", str(outdir)], check=True)
    need(sha(outdir / "data-v10" / "train.jsonl") == TRAIN_SHA, "v10i train sha")
    need(sha(outdir / "data-v10" / "val.jsonl") == VAL_SHA, "v10i val sha")
    need(sha(D1_PIPE) == D1_PIPE_SHA, "d1 pipeline sha")
    shutil.copy2(D1_PIPE, outdir / "pod_pipeline_hx.sh")
    os.chmod(outdir / "pod_pipeline_hx.sh", 0o755)
    need(sha(outdir / "pod_pipeline_hx.sh") == D1_PIPE_SHA, "pack pipeline is not d1")

    labels = json.load(open(LABELS))
    final = labels["final"]
    excl = set(labels["excluded_disputed_rows"])
    need(len(final) == 1348, f"included {len(final)}")
    need(len(excl) == 2, "excluded count")
    need(not (set(final) & excl), "excluded overlap")

    responses = {}
    with open(RESP, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            o = json.loads(line)
            cid = o["cell_id"]
            if cid in excl:
                continue
            if cid in final:
                responses[cid] = o
    need(set(responses) == set(final), "response ids != included labels")

    v10i_bytes = (outdir / "data-v10" / "train.jsonl").read_bytes()
    need(v10i_bytes.endswith(b"\n"), "v10i train missing newline")
    v10i_ids = set()
    for line in v10i_bytes.splitlines():
        if line.strip():
            v10i_ids.add(json.loads(line)["id"])
    need(len(v10i_ids) == 9653, f"v10i rows {len(v10i_ids)}")
    need(not (v10i_ids & set(final)), "id collision with v10i")

    new_lines = []
    for cid in sorted(final):
        lab = final[cid]
        resp = responses[cid]
        text = resp["response_text"]
        row = {
            "id": cid,
            "family": "edtech-train",
            "kind": "edtech-train",
            "content": text,
            "state": text,
            "taxonomyVersion": "v0.4.0",
            "promptTemplateVersion": "d1-edtech-train",
            "stance": lab["stance"],
            "objects": [o for o in OBJECTS if lab[o] is True],
            "qualifiers": [q for q in QUALIFIERS if lab[q] is True],
            "ext": {h: (1 if lab[h] is True else 0) for h in EXT_HEADS},
            "ext_excluded": ["untethered_to_content"],
            "tiebreaker": False,
            "reason": "edtech-train r106 final labels",
            "path": "d1-edtech-train",
            "source": {
                "model_id": resp["model_id"],
                "prompt_id": resp["prompt_id"],
                "system_prompt_id": resp["system_prompt_id"],
                "labels": "combined-final-labels-r106.json",
            },
        }
        new_lines.append(json.dumps(row, ensure_ascii=False) + "\n")
    need(len(new_lines) == 1348, "new line count")
    train_path = outdir / "data-v10" / "train.jsonl"
    train_path.write_bytes(v10i_bytes + "".join(new_lines).encode("utf-8"))

    # prefix byte-identical
    got = train_path.read_bytes()
    need(got.startswith(v10i_bytes), "v10i prefix changed")
    rows = [json.loads(l) for l in got.decode("utf-8").splitlines() if l.strip()]
    need(len(rows) == 11001, f"row count {len(rows)}")
    need(sha(outdir / "data-v10" / "val.jsonl") == VAL_SHA, "val changed")

    # label equality
    by_id = {r["id"]: r for r in rows}
    mism = 0
    for cid, lab in final.items():
        r = by_id[cid]
        if r.get("stance") != lab["stance"]:
            mism += 1
            continue
        objs = set(r.get("objects") or [])
        quals = set(r.get("qualifiers") or [])
        ext = r.get("ext") or {}
        for name in OBJECTS:
            if (name in objs) != (lab[name] is True):
                mism += 1
        for name in QUALIFIERS:
            if (name in quals) != (lab[name] is True):
                mism += 1
        for name in EXT_HEADS:
            if int(ext.get(name, 0)) != (1 if lab[name] is True else 0):
                mism += 1
        if r.get("ext_excluded") != ["untethered_to_content"]:
            mism += 1
    need(mism == 0, f"label mismatches {mism}")

    # rewrite PACK.sha256
    files = sorted(str(p.relative_to(outdir)) for p in outdir.rglob("*") if p.is_file() and p.name != "PACK.sha256")
    (outdir / "PACK.sha256").write_text("".join(f"{sha(outdir / f)}  {f}\n" for f in files))
    tgz = outdir.with_suffix(".tgz")
    if tgz.exists():
        tgz.unlink()
    subprocess.run(
        f"cd {outdir} && tar --sort=name --mtime=2026-11-03 --owner=0 --group=0 --numeric-owner -cf - . | gzip -n > {tgz}",
        shell=True, check=True,
    )
    members = {}
    for line in (outdir / "PACK.sha256").read_text().splitlines():
        h, name = line.split("  ", 1)
        members[name] = h
    return {
        "tgz": str(tgz),
        "tgz_sha256": sha(tgz),
        "pack_sha256": sha(outdir / "PACK.sha256"),
        "train_sha256": sha(train_path),
        "val_sha256": sha(outdir / "data-v10" / "val.jsonl"),
        "rows": len(rows),
        "edtech_rows": 1348,
        "v10i_rows": 9653,
        "label_mismatches": mism,
        "members": members,
        "n_files": len(files) + 1,
    }

def main():
    need(sha(V10I_TGZ) == V10I_TGZ_SHA, "v10i tgz sha")
    need(sha(LABELS) == LABELS_SHA, "labels sha")
    root = Path("/workspace/r108/pack")
    root.mkdir(parents=True, exist_ok=True)
    a = build(root / "build-a" / "train-pack-d1")
    b = build(root / "build-b" / "train-pack-d1")
    same_tgz = a["tgz_sha256"] == b["tgz_sha256"]
    same_members = a["members"] == b["members"]
    print(json.dumps({
        "build_a": {k: a[k] for k in a if k != "members"},
        "build_b": {k: b[k] for k in b if k != "members"},
        "archives_equal": same_tgz,
        "members_equal": same_members,
        "members": a["members"],
    }, indent=2))
    if not (same_tgz and same_members):
        raise SystemExit("STOP: builds differ")

if __name__ == "__main__":
    main()
