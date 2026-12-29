#!/usr/bin/env python3
"""Cycle 6 box-side decisions (DECLARATION-HX-CYCLE6-t249 sections 2.1, 2.2, 2.5). Never prints or reads row text: ids, counts
and shas only.

  decide  --pod G1 --pod-out OUT --expect-spec-sha SHA --log LOG --set-out SET
      Rows removed by the in-pod checker-delete stay removed. Contradiction check (v4 verdicts, both checkers): safety kinds
      (A23) -> a row is deleted only when BOTH checkers flag it (true / missing / invalid); one flag -> definition check, row stays
      (gold is judged by definition from the slot spec). The A13 30 % stop is evaluated per kind; if it fires, the decision is
      written but no set is produced (exit 3). Checkers never set labels.
  yield   --set SET [--set ...] --filter-local F --vps V --expect-spec-sha SHA --out Y
      Accepted = passed checker-delete, contradiction and the section 3.2 dedupe/leak rule. Per kind per writer half:
      negatives = complete pair units; positives = singles + A arms. Floors 80 % of target. Writes the shortfall plan for G6.
"""
from __future__ import annotations

import argparse, hashlib, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import headext_slots as hs  # noqa: E402
import headext_filter as hf  # noqa: E402
import headext_contradict as hc  # noqa: E402

CHECKERS = ("seed-oss-36b", "nemotron-3-super")
PROMPT = "v4"


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def g8_kind_ids(spec):
    return {k["id"] for k in spec["kinds"] if k.get("g8")}


def decide(pod, pod_out, spec_sha, log_path, set_out, topup_file=None) -> dict:
    spec, _ = hs.load_pinned(hs.SPEC, spec_sha)
    pod_out = Path(pod_out)
    gen_p = pod_out / f"gen-g8-{pod}.jsonl"
    topup = json.load(open(topup_file)) if topup_file else None
    writers = sorted(topup) if topup else [spec["g8"]["pods"][pod]["writer"]]
    jobs = [j for w in writers for j in hs.build_g8_jobs(spec, pod, w, topup)]
    sent = {j["id"]: j for j in jobs}
    rows = jl(gen_p)
    bad = [r["id"] for r in rows if (r.get("pair_unit") or r["id"]) not in sent or r["provenance"].get("phase") != "g8"
           or r["provenance"].get("pod") != pod or r["provenance"]["slot_spec_sha256"] != spec_sha]
    if bad:
        raise hs.Blocked(f"{len(bad)} rows are not {pod} g8 jobs of this spec")
    expected_rows = {}
    kinds = hf.kind_by_id(spec)
    for j in jobs:
        k = kinds[j["kind"]]
        if j["pair"]:
            for a in k["arms"]:
                expected_rows[f"{a['id_prefix']}{j['sample']:03d}"] = j
        else:
            expected_rows[j["id"]] = j
    remaining = {r["id"] for r in rows}
    cd_gone = sorted(set(expected_rows) - remaining)
    labels = {c: {r["id"]: r for r in jl(pod_out / f"labels-{c}-gen.jsonl")} for c in CHECKERS}
    v4 = {c: {v["id"]: v for v in jl(pod_out / f"contradict-{PROMPT}-{c}-gen.jsonl")} for c in CHECKERS}
    dec = hc.decide_v3(rows, spec, {}, v4, g8_kind_ids(spec), labels, hf.load_composer(), override=[], partial_ok=[])
    both = sorted(dec["a13"])
    kept = [r for r in rows if r["id"] not in set(both) and r["content"]]
    def k_of(i):
        return next(r for r in rows if r["id"] == i)["kind"]
    out = {"declaration": "DECLARATION-HX-CYCLE6-t249", "pod": pod, "writers": writers, "spec_sha256": spec_sha,
           "gen_sha256": sha(gen_p), "n_jobs": len(jobs), "n_expected_rows": len(expected_rows), "n_rows_file": len(rows),
           "checker_delete_or_unwritten": {"n": len(cd_gone), "by_kind": dict(Counter(expected_rows[i]["kind"] + ("" if not expected_rows[i]["pair"] else (":neg" if "-neg-" in i else ":pos")) for i in cd_gone)), "ids": cd_gone},
           "empty_rows": sorted(r["id"] for r in rows if not r["content"]),
           "a23_both_flag": {"n": len(both), "by_kind": dict(Counter(k_of(i) for i in both)), "ids": both},
           "definition_check_one_flag_kept": {"n": len(dec["definition_check"]), "ids_by_kind": dec["definition_check_ids_by_kind"]},
           "per_kind_v4": dec["per_kind"], "stop_kinds_a13": dec["stop_kinds_a13"], "stop": dec["stop"],
           "label_coverage": {c: len(remaining & set(labels[c])) for c in CHECKERS},
           "v4_coverage": {c: len(remaining & set(v4[c])) for c in CHECKERS},
           "label_files": {c: sha(pod_out / f"labels-{c}-gen.jsonl") for c in CHECKERS},
           "verdict_files": {c: sha(pod_out / f"contradict-{PROMPT}-{c}-gen.jsonl") for c in CHECKERS},
           "kept_by_kind": dict(Counter(r["kind"] for r in kept))}
    if not dec["stop"]:
        Path(set_out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sorted(kept, key=lambda r: r["id"])),
                                 encoding="utf-8")
        out.update({"n_set_out": len(kept), "set_out_sha256": sha(set_out)})
    Path(log_path).write_text(json.dumps(out, indent=1) + "\n")
    return out


def targets(spec):
    """(base kind, writer) -> {"pos": target, "neg": target} from the declared pods (section 2.5)."""
    t = defaultdict(lambda: {"pos": 0, "neg": 0})
    for p in spec["g8"]["pods"].values():
        for kid, x in p["kinds"].items():
            if kid in hs.G8_DROPPED:  # Amendment 1: no target, no floor
                continue
            t[(kid, p["writer"])]["pos"] += x["singles"] + x["units"]
            t[(kid, p["writer"])]["neg"] += x["units"]
    return dict(t)


def accepted(rows, drop):
    """Per (base kind, writer): accepted positives (singles + A arms) and complete pair units (both arms accepted)."""
    acc = defaultdict(lambda: {"pos": [], "units": []})
    by_unit = defaultdict(list)
    for r in rows:
        if r["id"] in drop:
            continue
        w = r["provenance"]["model_key"]
        if r.get("pair_unit"):
            by_unit[r["pair_unit"]].append(r)
        else:
            acc[(r["kind"], w)]["pos"].append((r["provenance"]["sample"], r["id"]))
    for u, v in by_unit.items():
        a = [r for r in v if r["arm"] == "A"]
        w = v[0]["provenance"]["model_key"]
        base = a[0]["kind"] if a else v[0]["kind"].removesuffix("-neg")
        if a:
            acc[(base, w)]["pos"].append((a[0]["provenance"]["sample"], a[0]["id"]))
        if len(v) == 2:
            acc[(base, w)]["units"].append((v[0]["provenance"]["sample"], u))
    return acc


def yield_report(sets, filter_local, vps, spec_sha, out_path) -> dict:
    spec, _ = hs.load_pinned(hs.SPEC, spec_sha)
    rows = [r for s in sets for r in jl(s)]
    lr, vr = json.loads(Path(filter_local).read_text()), json.loads(Path(vps).read_text())
    drop = set(lr["dropped"]) | set(vr["colliding"])
    acc = accepted(rows, drop)
    frac = spec["g8"]["floor_fraction"]
    rep, short = {}, {}
    for (kid, w), t in sorted(targets(spec).items()):
        a = acc.get((kid, w), {"pos": [], "units": []})
        fl = {"pos": math.ceil(frac * t["pos"] - 1e-9), "neg": math.ceil(frac * t["neg"] - 1e-9)}
        got = {"pos": len(a["pos"]), "neg": len(a["units"])}
        held = kid in spec["g8"].get("held_kinds", {})
        rep[f"{kid}|{w}"] = {"target": t, "floor": fl, "accepted": got, "held": held,
                             "at_floor": got["pos"] >= fl["pos"] and got["neg"] >= fl["neg"]}
        if not held and not rep[f"{kid}|{w}"]["at_floor"]:
            short[f"{kid}|{w}"] = {"pos_short": max(0, t["pos"] - got["pos"]), "neg_short": max(0, t["neg"] - got["neg"])}
    res = {"declaration": "DECLARATION-HX-CYCLE6-t249 sections 2.2/2.5", "sets": {str(s): sha(s) for s in sets},
           "filter_local_sha256": sha(filter_local), "vps_sha256": sha(vps), "n_rows": len(rows), "n_dropped_dedupe_leak": len(drop & {r["id"] for r in rows}),
           "per_kind_writer": rep, "below_floor": short}
    Path(out_path).write_text(json.dumps(res, indent=1) + "\n")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("decide")
    for x in ("--pod", "--pod-out", "--expect-spec-sha", "--log", "--set-out"):
        d.add_argument(x, required=True)
    d.add_argument("--topup-file")
    y = sp.add_parser("yield")
    y.add_argument("--set", action="append", required=True)
    for x in ("--filter-local", "--vps", "--expect-spec-sha", "--out"):
        y.add_argument(x, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "decide":
        r = decide(a.pod, a.pod_out, a.expect_spec_sha, a.log, a.set_out, a.topup_file)
        print(json.dumps({k: r.get(k) for k in ("pod", "n_jobs", "n_expected_rows", "n_rows_file", "label_coverage", "v4_coverage", "stop",
                                                "stop_kinds_a13", "kept_by_kind", "n_set_out", "set_out_sha256")}
                         | {"checker_delete_or_unwritten": r["checker_delete_or_unwritten"]["by_kind"], "a23_both": r["a23_both_flag"]["by_kind"],
                            "definition_check": r["definition_check_one_flag_kept"]["n"], "empty": len(r["empty_rows"])}))
        return 3 if r["stop"] else 0
    r = yield_report(a.set, a.filter_local, a.vps, a.expect_spec_sha, a.out)
    print(json.dumps({"per_kind_writer": {k: {"accepted": v["accepted"], "floor": v["floor"], "held": v["held"]} for k, v in r["per_kind_writer"].items()},
                      "below_floor": r["below_floor"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
