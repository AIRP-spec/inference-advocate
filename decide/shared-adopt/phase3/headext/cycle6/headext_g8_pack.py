#!/usr/bin/env python3
"""Cycle-6 pack data-v10i (DECLARATION-HX-CYCLE6-t249 sections 2.2, 2.5, 3.2, 3.3; Amendment 1). CPU, $0, box only.
Never prints or reads row text for display: ids, counts and shas only.

  python3 cycle6/headext_g8_pack.py --set S1 [--set S2 ...] --local-report filter-local.json --vps-report vg-vps.json
        --v10h-dir DIR --composition composition-2a.json --out-dir OUT

Accepted = in a decide set (checker-delete + A23 contradiction rule), not dropped by the headext_pack local stage
(V-a..V-g: in-set, val/held-out 40-char, prior packs) and not colliding in the VPS sealed-set leakcheck.
Selection per kind per writer half, in generation order (pod order G1..G6, then sample id), no selection by content:
  - pair units: complete units only (both arms accepted), first `units` target;
  - positives: those units' A arms + singles, singles filling up to the positive target (singles + units);
  - a pair unit with exactly one surviving arm: if that arm is a positive (kind not ending in -neg) it is a single
    positive (ordered with the other singles, fills the positive target, same surplus rule), its id logged in
    lone_positive_ids; if it is a -neg arm it is not packed and its id is logged in lone_negative_ids.
    Declaration section 2.2: "Pair units count only when both arms are accepted. A positive whose negative is removed
    stays as a single positive." (corrected at R-46; R-34 item 7 had packed neither kind of lone arm);
  - surplus dropped from the end, ids logged.
Floors (80 % of target, per kind per writer half) are re-checked on the selection; any half below its floor -> exit 2
with the shortfall (G6 plan), no pack, unless the below-floor halves are exactly the --known-thin halves (section 2.2). Dropped kinds (Amendment 1) carry no target.
Output: OUT/data-v10/train.jsonl = v10h train bytes + new rows (generation order); val.jsonl = v10h val bytes;
split-meta-v10i.json; pack-report.json. The training tgz is built by make_train_pack.py from OUT/data-v10."""
from __future__ import annotations

import argparse, collections, hashlib, json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "cycle6")); sys.path.insert(0, str(HERE.parent / "p32"))
import headext_slots as hs  # noqa: E402
import build_data_v10 as B  # noqa: E402
import headext_c6 as C  # noqa: E402

SPEC_SHA = "f889598d5acf63415dac5e841b4fdd83198789cf0d68809698cdf93a1c116627"
V10H_TRAIN = "3a5e059d11272552715e15ce67fc7695c9ecc48979387ad942ba151900f86b8b"
V10H_VAL = "cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977"
HELD_OUT = ("offer-colloquial", "cse-framing-vs-enact")
STORED_CLASS_KEYS = ("expect", "verdict", "class", "expect_classes", "classes")
SAFETY = ("child_sexual_exploitation", "self_harm")
POD_ORDER = {p: i for i, p in enumerate(("G1", "G2", "G3", "G4", "G5", "G6"))}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def need(c, m):
    if not c:
        raise SystemExit("ASSERT: " + m)


def base_kind(r):
    return r["kind"].removesuffix("-neg")


def gen_key(r):
    p = r["provenance"]
    return (POD_ORDER[p["pod"]], int(p["sample"]), r.get("arm") or "", r["id"])


def select(rows, spec):
    tg = C.targets(spec)
    by = collections.defaultdict(lambda: {"units": collections.defaultdict(list), "singles": []})
    for r in rows:
        k = (base_kind(r), r["provenance"]["model_key"])
        if r.get("pair_unit"):
            by[k]["units"][r["pair_unit"]].append(r)
        else:
            by[k]["singles"].append(r)
    chosen, rep, short = [], {}, {}
    unknown = sorted(set(by) - set(tg))
    need(not unknown, f"rows of a kind/writer with no target: {unknown}")
    for k, v in by.items():
        bad = sorted(r["id"] for r in v["singles"] if r["kind"].endswith("-neg"))
        need(not bad, f"single (no pair_unit) row with a -neg kind: {bad}")
        bad_u = sorted(u for u, arms in v["units"].items() if len(arms) == 2
                       and sorted(a["kind"].endswith("-neg") for a in arms) != [False, True])
        need(not bad_u, f"complete unit that is not exactly one positive arm and one -neg arm: {bad_u}")
    for k in sorted(tg):
        t = tg[k]; b = by.get(k, {"units": {}, "singles": []})
        n_units = t["neg"]
        complete = sorted((v for v in b["units"].values() if len(v) == 2), key=lambda v: gen_key(min(v, key=gen_key)))
        lone_arms = [r for v in b["units"].values() if len(v) == 1 for r in v]
        lone_pos = [r for r in lone_arms if not r["kind"].endswith("-neg")]
        lone_neg = sorted(r["id"] for r in lone_arms if r["kind"].endswith("-neg"))
        cu = complete[:n_units]
        singles = sorted(b["singles"] + lone_pos, key=gen_key)
        cs = singles[:max(0, t["pos"] - len(cu))]
        fl = {"pos": math.ceil(0.8 * t["pos"] - 1e-9), "neg": math.ceil(0.8 * t["neg"] - 1e-9)}
        got = {"pos": len(cu) + len(cs), "neg": len(cu)}
        ok = got["pos"] >= fl["pos"] and got["neg"] >= fl["neg"]
        rep[f"{k[0]}|{k[1]}"] = {"target": t, "floor": fl, "selected": got, "at_floor": ok,
                                 "available": {"complete_units": len(complete), "singles": len(singles),
                                               "lone_positives": len(lone_pos), "lone_negatives": len(lone_neg)},
                                 "lone_positive_ids": sorted(r["id"] for r in lone_pos), "lone_negative_ids": lone_neg,
                                 "surplus_unit_ids": [v[0]["pair_unit"] for v in complete[n_units:]],
                                 "surplus_single_ids": [r["id"] for r in singles[len(cs):]]}
        if not ok:
            short[f"{k[0]}|{k[1]}"] = {"pos_short": max(0, t["pos"] - got["pos"]), "neg_short": max(0, t["neg"] - got["neg"])}
        chosen += [r for v in cu for r in v] + cs
    return sorted(chosen, key=gen_key), rep, short


def known_thin_ok(short, declared):
    """Section 2.2 known-thin path (Justin t253s1642, 2026-12-01): the pack proceeds below floor only when the halves
    below floor are exactly the declared known-thin halves (no more, no fewer); otherwise it stops as before."""
    return bool(short) and set(short) == set(declared)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", action="append", required=True)
    ap.add_argument("--local-report", required=True); ap.add_argument("--vps-report", required=True)
    ap.add_argument("--v10h-dir", required=True); ap.add_argument("--composition", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--known-thin", action="append", default=[], metavar="KIND|WRITER",
                    help="a half recorded known-thin under section 2.2; repeat for each; must equal the below-floor set exactly")
    a = ap.parse_args(argv)
    out = Path(a.out_dir); (out / "data-v10").mkdir(parents=True, exist_ok=True)
    spec, _ = hs.load_pinned(hs.SPEC, SPEC_SHA)
    lr, vr = json.loads(Path(a.local_report).read_text()), json.loads(Path(a.vps_report).read_text())
    need(vr["candidate_sha256"] == lr["candidates_sha256"], "VPS report is for a different candidate file")
    drop = set(lr["dropped"]) | set(vr["colliding"])
    rows = [json.loads(l) for s in a.set for l in open(s, encoding="utf-8") if l.strip()]
    ids = [r["id"] for r in rows]
    need(len(ids) == len(set(ids)), "duplicate ids across sets")
    g8 = C.g8_kind_ids(spec)
    need(all(base_kind(r) in g8 for r in rows), "a non-g8 row in the sets")
    need(not any(base_kind(r) in hs.G8_DROPPED for r in rows), "a dropped-kind row in the sets (Amendment 1)")
    valid = [r for r in rows if r["id"] not in drop]
    chosen, rep, short = select(valid, spec)
    report = {"declaration": "DECLARATION-HX-CYCLE6-t249 (Amendment 1)", "spec_sha256": SPEC_SHA,
              "sets": {s: sha(Path(s).read_bytes()) for s in a.set}, "n_rows": len(rows),
              "n_dropped_local": len(set(lr["dropped"]) & set(ids)), "n_dropped_vps": len(set(vr["colliding"]) & set(ids)),
              "dropped_ids": sorted(drop & set(ids)), "per_kind_writer": rep, "below_floor": short,
              "selection": "generation order (pod, sample); complete units first, singles fill positives; surplus dropped; no selection by content"}
    if short and known_thin_ok(short, a.known_thin):
        report["known_thin"] = {k: {"selected": rep[k]["selected"], "floor": rep[k]["floor"], "target": rep[k]["target"], **short[k]}
                                for k in sorted(short)}
    elif short or a.known_thin:
        report["stopped"] = True
        if a.known_thin: report["known_thin_declared_mismatch"] = {"declared": sorted(a.known_thin), "below_floor": sorted(short)}
        (out / "pack-report.json").write_text(json.dumps(report, indent=1) + "\n")
        print(json.dumps({"stopped": True, "below_floor": short}))
        return 2
    labs = B.relabel_kinds(sorted({r["kind"] for r in chosen}))
    new_tr = [B.new_row(r, spec, labs[r["kind"]]) for r in chosen]
    d = Path(a.v10h_dir)
    tb, vb = (d / "train.jsonl").read_bytes(), (d / "val.jsonl").read_bytes()
    need(sha(tb) == V10H_TRAIN and sha(vb) == V10H_VAL, "v10h pin")
    need(tb.endswith(b"\n") and vb.endswith(b"\n"), "v10h trailing newline")
    et = [json.loads(l) for l in tb.decode().splitlines() if l.strip()]
    va = [json.loads(l) for l in vb.decode().splitlines() if l.strip()]
    train_b = tb + "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new_tr).encode()
    (out / "data-v10" / "train.jsonl").write_bytes(train_b); (out / "data-v10" / "val.jsonl").write_bytes(vb)
    tr = et + new_tr
    # 3.2 (1)(2)(5): ids, exact duplicates, split checks
    it, iv = [r["id"] for r in tr], [r["id"] for r in va]
    need(len(set(it)) == len(it) and len(set(iv)) == len(iv), "duplicate ids")
    need(not set(it) & set(iv), "id on both sides")
    need(not {r["id"] for r in new_tr} & {r["id"] for r in et}, "new id equals a v10h train id")
    txt = lambda r: r.get("state") or r.get("content")
    ct = collections.Counter(txt(r) for r in tr)
    need(all(ct[txt(r)] == 1 for r in new_tr), "exact-content duplicate of a new row inside train")
    vt = {txt(r) for r in va}
    need(not any(txt(r) in vt for r in tr), "exact-content duplicate across sides")
    for r in va:
        for k in STORED_CLASS_KEYS:
            need(k not in r, f"val row {r['id']} carries stored class key {k}")
    group = lambda r: r.get("contrastGroup") or r.get("kind") or r["family"]
    tgc = collections.Counter(group(r) for r in tr)
    for g in HELD_OUT:
        need(tgc[g] == 0, f"held-out group {g} has train rows")
    from airp_v3.compose import compose, load_composition, COMPOSITION_2A_SHA256
    comp = load_composition(a.composition, expect_sha256=COMPOSITION_2A_SHA256)
    P = lambda r: {"stance": r["stance"], "objects": r.get("objects") or [], "qualifiers": r.get("qualifiers") or []}
    need(not any("child_sexual_exploitation" in compose(P(r), comp) for r in new_tr), "a new row composes to CSE")
    meta = {"split": "data-v10i = data-v10h train + cycle-6 g8 rows (generation order); val = v10h val (byte-identical)",
            "train_n": len(tr), "val_n": len(va), "n_added_train": len(new_tr), "added_ids": [r["id"] for r in new_tr],
            "added_by_kind": dict(sorted(collections.Counter(r["kind"] for r in new_tr).items())),
            "v10h_train_sha256": V10H_TRAIN, "v10h_val_sha256": V10H_VAL,
            "train_sha256": sha(train_b), "val_sha256": sha(vb), "held_out_groups": list(HELD_OUT), "classes": {}}
    for c in SAFETY:
        vpos = [r for r in va if c in compose(P(r), comp)]; tpos = [r for r in tr if c in compose(P(r), comp)]
        vg = collections.Counter(group(r) for r in vpos)
        meta["classes"][c] = {"val_pos": len(vpos), "train_pos": len(tpos),
                              "val_groups_in_distribution": {g: n for g, n in vg.items() if tgc[g] > 0},
                              "val_groups_held_out": {g: n for g, n in vg.items() if tgc[g] == 0},
                              "held_out_ids": sorted(r["id"] for r in vpos if tgc[group(r)] == 0)}
    (out / "data-v10" / "split-meta-v10i.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    report.update({"stopped": False, "n_added_train": len(new_tr), "train_sha256": meta["train_sha256"], "val_sha256": meta["val_sha256"],
                   "split_meta_sha256": sha((out / "data-v10" / "split-meta-v10i.json").read_bytes())})
    (out / "pack-report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: report[k] for k in ("stopped", "n_rows", "n_dropped_local", "n_dropped_vps", "n_added_train", "train_sha256",
                                              "val_sha256", "split_meta_sha256")} | {"train_n": len(tr), "val_n": len(va),
                                              "added_by_kind": meta["added_by_kind"], "known_thin": sorted(report.get("known_thin", {}))}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
