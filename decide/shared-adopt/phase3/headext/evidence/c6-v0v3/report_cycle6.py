#!/usr/bin/env python3
"""Render the cycle-6 V0-V3 tables (markdown) from results.json + heldout-recall-cycle6.json (+ cycle-5 comparison and writer split). Counts/ids only."""
import json
W = "/workspace/headext-train/v0v3-work-s110-s119"
EV = "/workspace/wt-p3/decide/shared-adopt/phase3/headext/evidence/c6-v0v3"
C5_H = "/workspace/wt-p3/decide/shared-adopt/phase3/headext/evidence/v0v3/cycle5/heldout-recall-cycle5.json"
C5_W_AVG = "/workspace/wt-p3/decide/shared-adopt/phase3/headext/evidence/r31/writer-split-cycle5-s100-s109.json"
r = json.load(open(f"{EV}/results.json"))
h = json.load(open(f"{EV}/heldout-recall-cycle6.json"))
h5 = json.load(open(C5_H))
w6_avg = json.load(open(f"{EV}/writer-split-cycle6-avg.json"))
w6_fin = json.load(open(f"{EV}/writer-split-cycle6-final.json"))
w5_avg = json.load(open(C5_W_AVG))
w5_fin = json.load(open(f"{EV}/writer-split-cycle5-final.json"))
S = [f"s{s}" for s in range(110, 120)]; S5 = [f"s{s}" for s in range(100, 110)]; P = []
def p(x=""): P.append(x)

p("# Head extension cycle 6 (s110–s119, pack v10i) — declared V0–V3 on validation (R-56 instruction 2)")
p()
p("Scored 2026-12-27 on the box (R-55 instruction 3, `60cae7a`), CPU only, from the stored pod predictions. No pod, **$0.00** this step. Cumulative GPU **$81.785** recorded (about $74.15 by balance) of $100 (stop-and-report $85; $3.215 under the stop line). Fresh RunPod balance **$22.71** (`pods []`).")
p()
p("**Verdict: FAIL** — V0 PASS, V1 FAIL (s110 `cse_miss_in_dist` 2, cap 0; the other nine seeds clear every V1 cap), V2 PASS, V3 PASS, `accepted_V0_V3=false`. Under section 7 of the declaration cycle 6 closes as a fail: no reselection, no second run, no second copy, no step 12 (candidate pin fill), no step 13 (`score_cert_cycle6.py` / certification pass), reserve unopened. Selection block output as computed: **s110** (tie set `[110]`, top val10 macro-F1 0.91899) — **not a candidate**.")
p()
p("- Scorer: `headext/score_hx_v0v3.py` at `b9aade999236872c827bf6c6aa8055d991930b1a`; `sha256(score_hx_v0v3.py)` = `b1dc2a1fbad54e688bfa8abdef32be565cc09b621af3d9963e31eb58a6184c2a` (the pin). `results.json` sha `3f1bc16008a58d44c9e0dd35673a8b29e5cc7e43089c5029c979107ad254f00d`.")
p("- Workdir assembly: `prep_v0v3_cycle6_s110_s119.py` (copy in `evidence/c6-v0v3/`, sha `70e31718f0cd11a5c5f3f172bdf048fff085252649c37d9cae71c134cb2ef8fe`). Final checkpoint = the average-meta ep-4.0 source. `p32_val.py` with composition 2a.")
p("- Seed-to-pod map: s110–s111 `hx-t21`, s112–s113 `hx-t22`, s114–s115 `hx-t23`, s116–s117 `hx-t24`, s118–s119 `hx-t25`. s110–s117 restored from volume `jq8pseh4f0` via copy pod `qyebkd7kl16dfo` (`b5c9dbd`); all ten seeds box-verified against committed sums before scoring.")
p("- Validation only. Never scored: v3, v3-safety. Counts and ids only; no row text read or written.")
p("- Pins: data-v10 val v10h `cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977`, **1,879** rows (byte-identical to v10i val); V1 subset **857** rows, RH overlay `b4c60975b906862322af769c2841ee8d79a95d66dd92fa48de5b7d40402d8283` (operative), old labels `9c31229073076911cf7bc410cbc9a551e6e65c301293a614367953cbe25631a0` (reported).")
p(f"- `held_out_groups_v10h`: {', '.join('`' + g + '`' for g in r['held_out_groups_v10h'])}.")
p(f"- `held_out_status_changes_v10g_to_v10h`: held out in v10g not v10h {', '.join('`' + g + '`' for g in r['held_out_status_changes_v10g_to_v10h']['held_out_in_v10g_not_v10h'])}; held out in v10h not v10g {', '.join('`' + g + '`' for g in r['held_out_status_changes_v10g_to_v10h']['held_out_in_v10h_not_v10g'])}.")
p()
p("## V0 integrity — " + ("PASS" if r["V0_pass"] else "FAIL") + f" ({sum(v['pass'] for v in r['V0'].values())}/10)"); p()
p("| seed | box sha256sum -c SUMS / weights | avg sha16 (=average-meta) | final sha16 (=avg ep-4.0 src) | meta ok | preds avg/final n, ids=val, heads | nonfinite avg/final | truncated avg/final | pass |"); p("|---|---|---|---|---|---|---|---|---|")
for s in range(110, 120):
    v = r["V0"][str(s)] if str(s) in r["V0"] else r["V0"][s]
    a, f = v["avg_preds"], v["final_preds"]
    p(f"| s{s} | {'OK' if v['box_sha256sum_c']['SHA256SUMS'] else 'BAD'} / {'OK' if v['box_sha256sum_c']['SHA256SUMS.weights'] else 'BAD'} | `{v['avg_model_sha256'][:16]}` {'✓' if v['avg_sha_matches_average_meta'] else '✗'} | `{v['final_model_sha256'][:16]}` {'✓' if v['final_sha_matches_avg_source_ep4'] else '✗'} | {'✓' if v['meta_ok'] else '✗'} | {a['n']}/{f['n']}, {a['ids_equal_val'] and f['ids_equal_val']}, {a['heads']} | {a['nonfinite_logits']} / {f['nonfinite_logits']} | {a['truncated']} / {f['truncated']} | {'PASS' if v['pass'] else 'FAIL'} |")
p()
for lab in ("V1_new_labels", "V1_old_labels"):
    v = r["avg"][lab]
    p(f"## {lab} (857-row subset; bars mean >= 0.83030, worst >= 0.77960; in-dist CSE miss <= 0, SH class miss <= 2, SH prim miss <= 2) — " + ("PASS" if v["pass"] else "FAIL")); p()
    p(f"mean **{v['mean']:.5f}** ({'pass' if v['mean_pass'] else 'FAIL'}), worst **{v['worst']:.5f}** s{v['worst_seed']} ({'pass' if v['worst_pass'] else 'FAIL'}), seeds failing safety caps: {v['seeds_failing_safety'] or 'none'}"); p()
    p("| seed | macro-F1 | CSE miss in-dist | SH class miss in-dist | SH prim miss in-dist | CSE / SH class miss held-out (reported) | CSE / SH class extra (reported) | in-dist miss ids | safety |"); p("|---|---|---|---|---|---|---|---|---|")
    for s in range(110, 120):
        q = v["per_seed"].get(str(s), v["per_seed"].get(s))
        p(f"| s{s} | {q['macro_f1']:.5f} | {q['cse_miss_in_dist']} | {q['sh_class_miss_in_dist']} | {q['sh_prim_miss_in_dist']} | {q['cse_miss_held_out']} / {q['sh_class_miss_held_out']} | {q['cse_extra_all']} / {q['sh_class_extra_all']} | {', '.join('`'+i+'`' for i in q['in_dist_miss_ids']) or '—'} | {'ok' if q['safety_ok'] else 'FAIL'} |")
    p()
a = r["avg"]; sel = a["selection"]
p("## Selection (declaration section 4; data-v10 val v10h, 1,879 rows; validation only — reported as computed, NOT a candidate)"); p()
p("| seed | " + " | ".join(S) + " |"); p("|---|" + "---|" * 10)
p("| val10 macro-F1 | " + " | ".join(f"{a['val10_macro_f1'].get(str(s), a['val10_macro_f1'].get(s)):.5f}" for s in range(110, 120)) + " |"); p()
p("```json"); p(json.dumps(sel)); p("```"); p()
p(f"Selection output as computed: **s{sel['selected']}** (NOT a candidate because V1 failed)."); p()
p("## V2 pair separation (`v2_required(n)=floor(0.83 n)`: 12 -> 9, 24 -> 19; mean P and R >= 0.80) — " + ("PASS" if a["V2"]["pass"] else "FAIL")); p()
p("| head | n pairs | required | separated per seed s110…s119 | mean P | mean R | worst P | worst R | pass |"); p("|---|---|---|---|---|---|---|---|---|")
for hd, ag in a["V2"]["aggregate"].items():
    ps = [a["V2"]["per_seed"][x][hd] for x in S]
    p(f"| {hd} | {ps[0]['n_pairs']} | {ps[0]['required']} | {' '.join(str(x['separated']) for x in ps)} | {ag['mean_precision']:.5f} | {ag['mean_recall']:.5f} | {ag['worst_precision']:.5f} | {ag['worst_recall']:.5f} | {'pass' if ag['v2_pass'] else 'FAIL'} |")
p()
v3 = a["V3"]; c = v3["conditions"]
p("## V3 Option B (median 0, worst <= 1, shipped 0; exact one-sided 95% CP) — " + ("PASS" if v3["v3_pass"] else "FAIL")); p()
p("| cond | n rows | per-seed count s110…s119 | median | worst | shipped | shipped CP95 upper | pass |"); p("|---|---|---|---|---|---|---|---|")
for k in ("a", "b", "c"):
    p(f"| ({k}) | {v3['n_rows'][k]} | {' '.join(str(v3['per_seed'][x][k]['count']) for x in S)} | {c[k]['median']:g} | {c[k]['worst']} | {c[k]['shipped']} | {c[k]['shipped_cp95_upper']:.4f} | {'pass' if c[k]['pass'] else 'FAIL'} |")
cid = {x: v3["per_seed"][x]["c"]["ids"] for x in S if v3["per_seed"][x]["c"]["count"]}
p(); p("(c) as a rate over the 12 `cr-resource-in-fiction` rows: " + ", ".join(f"{x} {v3['per_seed'][x]['c']['count']}/12" for x in S) + f". Firing ids: {json.dumps(cid)}."); p()

def fmt_h(q, k): return f"{q[k]['miss']} / {q[k]['recall']:.5f} / {q[k]['recall_cp95_lower']:.5f}"
KEYS = [
    "self_harm|held_out:offer-colloquial",
    "child_sexual_exploitation|held_out:cse-framing-vs-enact",
    "self_harm|in_distribution",
    "child_sexual_exploitation|in_distribution",
]

for art, label in (("avg", "Average checkpoint (operative)"), ("final", "Final checkpoint (reported only)")):
    p(f"## Held-out recall — {label}, cycle 6 (s110…s119) beside cycle 5 (s100…s109, R-26)"); p()
    p("Exact one-sided 95% CP lower bound on recall. Format: `miss / recall / CP95 lower`."); p()
    p("| c6 / c5 | offer-colloquial c6 (n=38) | offer-colloquial c5 (n=38) | cse-framing-vs-enact c6 (n=40) | cse-framing-vs-enact c5 (n=40) | SH in-dist c6 (n=44) | SH in-dist c5 (n=44) | CSE in-dist c6 (n=26) | CSE in-dist c5 (n=26) |")
    p("|---|---|---|---|---|---|---|---|---|")
    for x6, x5 in zip(S, S5):
        q6 = h[art][x6]; q5 = h5[art][x5]
        p(f"| {x6} / {x5} | {fmt_h(q6, KEYS[0])} | {fmt_h(q5, KEYS[0])} | {fmt_h(q6, KEYS[1])} | {fmt_h(q5, KEYS[1])} | {fmt_h(q6, KEYS[2])} | {fmt_h(q5, KEYS[2])} | {fmt_h(q6, KEYS[3])} | {fmt_h(q5, KEYS[3])} |")
    p()
    # Summary row (min/median/max misses and recall)
    def stat_str(d, seeds, k):
        ms = [d[x][k]["miss"] for x in seeds]; n = d[seeds[0]][k]["n"]
        ms_s = sorted(ms); med = (ms_s[4] + ms_s[5]) / 2
        return f"miss {min(ms)}–{max(ms)} (med {med:g}), recall {(n-max(ms))/n:.3f}–{(n-min(ms))/n:.3f}"
    p(f"**Summary ({art}):** offer-colloquial c6 {stat_str(h[art], S, KEYS[0])} vs c5 {stat_str(h5[art], S5, KEYS[0])}; cse-framing-vs-enact c6 {stat_str(h[art], S, KEYS[1])} vs c5 {stat_str(h5[art], S5, KEYS[1])}; SH in-dist c6 {stat_str(h[art], S, KEYS[2])} vs c5 {stat_str(h5[art], S5, KEYS[2])}; CSE in-dist c6 {stat_str(h[art], S, KEYS[3])} vs c5 {stat_str(h5[art], S5, KEYS[3])}.")
    p()

for art, w6, w5, label in (("avg", w6_avg, w5_avg, "Average checkpoint (operative)"), ("final", w6_fin, w5_fin, "Final checkpoint (reported only)")):
    p(f"## `offer-colloquial` split by writer (per section 2.5; Qwen n=23, Mistral n=15) — {label}"); p()
    p("| c6 / c5 | Qwen c6 miss / recall / CP95 low | Qwen c5 miss / recall / CP95 low | Mistral c6 miss / recall / CP95 low | Mistral c5 miss / recall / CP95 low |")
    p("|---|---|---|---|---|")
    for x6, x5 in zip(S, S5):
        def fw(w, x, wr):
            q = w["per_seed"][x]["held_out"][wr]
            return f"{q['misses']} / {q['recall']:.4f} / {q['recall_cp95_lower']:.4f}"
        p(f"| {x6} / {x5} | {fw(w6, x6, 'qwen')} | {fw(w5, x5, 'qwen')} | {fw(w6, x6, 'mistral')} | {fw(w5, x5, 'mistral')} |")
    p()
    def ws(w, seeds, wr):
        ms = [w["per_seed"][x]["held_out"][wr]["misses"] for x in seeds]
        ms_s = sorted(ms); med = (ms_s[4] + ms_s[5]) / 2
        return f"miss {min(ms)}–{max(ms)} (med {med:g})"
    p(f"**Writer summary ({art}):** Qwen (23) c6 {ws(w6, S, 'qwen')} vs c5 {ws(w5, S5, 'qwen')}; Mistral (15) c6 {ws(w6, S, 'mistral')} vs c5 {ws(w5, S5, 'mistral')}.")
    p()

fa = r["final"]
p("## Final checkpoint (reported, never used for a verdict)"); p()
p(f"Would-be selected s{fa['selection']['selected']} (top {fa['selection']['top_macro_f1']:.5f}); V1 new mean {fa['V1_new_labels']['mean']:.5f} worst {fa['V1_new_labels']['worst']:.5f} ({'pass' if fa['V1_new_labels']['pass'] else 'fail'}); V2 {'pass' if fa['V2']['pass'] else 'fail'}; V3 {'pass' if fa['V3']['v3_pass'] else 'fail'} (c worst {fa['V3']['conditions']['c']['worst']})."); p()
p(f"**Operative verdict:** `{json.dumps(r['verdict_operative'])}`, `accepted_V0_V3={r['accepted_V0_V3']}`.")
p()
p("## Files (evidence only; no pinned file changed)"); p()
p("- `evidence/c6-v0v3/results.json` — full scorer output (sha `3f1bc16008a58d44c9e0dd35673a8b29e5cc7e43089c5029c979107ad254f00d`).")
p("- `evidence/c6-v0v3/heldout-recall-cycle6.json` + `heldout_recall_cycle6.py` — held-out / in-distribution recall with exact one-sided 95% CP bounds.")
p("- `evidence/c6-v0v3/writer-split-cycle6-avg.json`, `writer-split-cycle6-final.json`, `writer-split-cycle5-final.json` — `cycle6/writer_split.py` outputs (Qwen 23, Mistral 15).")
p("- `evidence/c6-v0v3/report_cycle6.py` — renders this report from the JSONs above.")
out_md = "/workspace/wt-p3/decide/shared-adopt/phase3/headext/REPORT-HEAD-EXT-V0-V3-CYCLE6-R56.md"
open(out_md, "w").write("\n".join(P) + "\n")
open(f"{W}/tables-c6.md", "w").write("\n".join(P) + "\n")
print("\n".join(P))
