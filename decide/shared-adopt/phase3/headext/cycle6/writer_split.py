#!/usr/bin/env python3
"""R-31 instruction 2 (REPORT ONLY, never a gate): self_harm validation recall split by row writer (Qwen, Mistral, no record),
in-distribution and held-out separately, per seed, with counts and the exact one-sided 95 % Clopper-Pearson bound.
Inputs are metadata and gold only: val row ids and `source.model_key`, the split meta's self_harm in-distribution / held-out
positive ids, and the scorer's per-artifact `sh_class_miss` ids. Never reads or prints row text.
  python3 cycle6/writer_split.py --val VAL --meta SPLIT_META --scores avg-v10.json --art avg --seeds 100-109 --out OUT"""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from headext_scoring import cp_upper  # noqa: E402

WRITERS = {"qwen3-30b-a3b-2507": "qwen", "mistral-small-3.2": "mistral"}


def writer_of(r):
    s = r.get("source")
    return WRITERS.get(s.get("model_key"), "other:" + str(s.get("model_key"))) if isinstance(s, dict) and s.get("model_key") else "no_record"


def split(val_rows, meta, scores, art, seeds):
    w = {r["id"]: writer_of(r) for r in val_rows}
    sh = meta["classes"]["self_harm"]
    groups = {"in_distribution": set(sh["in_distribution_ids"]), "held_out": set(sh["held_out_ids"])}
    out = {"report_only": True, "rule": "R-31 instruction 2: reported only, never a gate", "art": art, "per_seed": {}}
    denom = {g: defaultdict(int) for g in groups}
    for g, ids in groups.items():
        for i in ids:
            denom[g][w[i]] += 1
    out["n_positives"] = {g: dict(sorted(d.items())) for g, d in denom.items()}
    for s in seeds:
        miss = set(scores["models"][f"{art}-v10/artifact-s{s}"]["sh_class_miss"])
        ps = {}
        for g, ids in groups.items():
            ps[g] = {}
            for wr in sorted(denom[g]):
                n = denom[g][wr]; m = len({i for i in ids if w[i] == wr} & miss)
                ps[g][wr] = {"n": n, "misses": m, "recall": round((n - m) / n, 4) if n else None,
                             "miss_rate_cp95_upper": round(cp_upper(m, n), 4) if n else None,
                             "recall_cp95_lower": round(1 - cp_upper(m, n), 4) if n else None}
        out["per_seed"][f"s{s}"] = ps
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    for x in ("--val", "--meta", "--scores", "--out", "--seeds"):
        ap.add_argument(x, required=True)
    ap.add_argument("--art", default="avg")
    a = ap.parse_args(argv)
    lo, hi = (int(x) for x in a.seeds.split("-"))
    rows = [json.loads(l) for l in open(a.val, encoding="utf-8") if l.strip()]
    res = split(rows, json.load(open(a.meta)), json.load(open(a.scores)), a.art, range(lo, hi + 1))
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"n_positives": res["n_positives"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
