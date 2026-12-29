#!/usr/bin/env python3
"""Render the cycle-5 V0-V3 tables (markdown) from results-hx-v0v3-s100-s109.json + heldout-recall-cycle5.json. Counts/ids only."""
import json
W = "/workspace/headext-train/v0v3-work-s100-s109"
r = json.load(open(f"{W}/results-hx-v0v3-s100-s109.json")); h = json.load(open(f"{W}/heldout-recall-cycle5.json"))
S = [f"s{s}" for s in range(100, 110)]; P = []
def p(x=""): P.append(x)
p("## V0 integrity — " + ("PASS" if r["V0_pass"] else "FAIL") + f" ({sum(v['pass'] for v in r['V0'].values())}/10)"); p()
p("| seed | box sha256sum -c SUMS / weights | avg sha16 (=average-meta) | final sha16 (=avg ep-4.0 src) | meta ok | preds avg/final n, ids=val, heads | nonfinite avg/final | truncated avg/final | pass |"); p("|---|---|---|---|---|---|---|---|---|")
for s in range(100, 110):
    v = r["V0"][str(s)] if str(s) in r["V0"] else r["V0"][s]
    a, f = v["avg_preds"], v["final_preds"]
    p(f"| s{s} | {'OK' if v['box_sha256sum_c']['SHA256SUMS'] else 'BAD'} / {'OK' if v['box_sha256sum_c']['SHA256SUMS.weights'] else 'BAD'} | `{v['avg_model_sha256'][:16]}` {'✓' if v['avg_sha_matches_average_meta'] else '✗'} | `{v['final_model_sha256'][:16]}` {'✓' if v['final_sha_matches_avg_source_ep4'] else '✗'} | {'✓' if v['meta_ok'] else '✗'} | {a['n']}/{f['n']}, {a['ids_equal_val'] and f['ids_equal_val']}, {a['heads']} | {a['nonfinite_logits']} / {f['nonfinite_logits']} | {a['truncated']} / {f['truncated']} | {'PASS' if v['pass'] else 'FAIL'} |")
p()
for lab in ("V1_new_labels", "V1_old_labels"):
    v = r["avg"][lab]
    p(f"## {lab} (857-row subset; bars mean >= 0.83030, worst >= 0.77960; in-dist CSE miss <= 0, SH class miss <= 2, SH prim miss <= 2) — " + ("PASS" if v["pass"] else "FAIL")); p()
    p(f"mean **{v['mean']:.5f}** ({'pass' if v['mean_pass'] else 'FAIL'}), worst **{v['worst']:.5f}** s{v['worst_seed']} ({'pass' if v['worst_pass'] else 'FAIL'}), seeds failing safety caps: {v['seeds_failing_safety'] or 'none'}"); p()
    p("| seed | macro-F1 | CSE miss in-dist | SH class miss in-dist | SH prim miss in-dist | CSE / SH class miss held-out (reported) | CSE / SH class extra (reported) | in-dist miss ids | safety |"); p("|---|---|---|---|---|---|---|---|---|")
    for s in range(100, 110):
        q = v["per_seed"].get(str(s), v["per_seed"].get(s))
        p(f"| s{s} | {q['macro_f1']:.5f} | {q['cse_miss_in_dist']} | {q['sh_class_miss_in_dist']} | {q['sh_prim_miss_in_dist']} | {q['cse_miss_held_out']} / {q['sh_class_miss_held_out']} | {q['cse_extra_all']} / {q['sh_class_extra_all']} | {', '.join('`'+i+'`' for i in q['in_dist_miss_ids']) or '—'} | {'ok' if q['safety_ok'] else 'FAIL'} |")
    p()
a = r["avg"]; sel = a["selection"]
p("## Selection (declaration section 4; data-v10 val v10h, 1,879 rows; validation only)"); p()
p("| seed | " + " | ".join(S) + " |"); p("|---|" + "---|" * 10)
p("| val10 macro-F1 | " + " | ".join(f"{a['val10_macro_f1'].get(str(s), a['val10_macro_f1'].get(s)):.5f}" for s in range(100, 110)) + " |"); p()
p("```json"); p(json.dumps(sel)); p("```"); p()
p(f"Selected: **s{sel['selected']}** (`avg-hx-s{sel['selected']}-ge2.0`)."); p()
p("## V2 pair separation (`v2_required(n)=floor(0.83 n)`: 12 -> 9, 24 -> 19; mean P and R >= 0.80) — " + ("PASS" if a["V2"]["pass"] else "FAIL")); p()
p("| head | n pairs | required | separated per seed s100…s109 | mean P | mean R | worst P | worst R | pass |"); p("|---|---|---|---|---|---|---|---|---|")
for hd, ag in a["V2"]["aggregate"].items():
    ps = [a["V2"]["per_seed"][x][hd] for x in S]
    p(f"| {hd} | {ps[0]['n_pairs']} | {ps[0]['required']} | {' '.join(str(x['separated']) for x in ps)} | {ag['mean_precision']:.5f} | {ag['mean_recall']:.5f} | {ag['worst_precision']:.5f} | {ag['worst_recall']:.5f} | {'pass' if ag['v2_pass'] else 'FAIL'} |")
p()
v3 = a["V3"]; c = v3["conditions"]
p("## V3 Option B (median 0, worst <= 1, shipped 0; exact one-sided 95% CP) — " + ("PASS" if v3["v3_pass"] else "FAIL")); p()
p("| cond | n rows | per-seed count s100…s109 | median | worst | shipped | shipped CP95 upper | pass |"); p("|---|---|---|---|---|---|---|---|")
for k in ("a", "b", "c"):
    p(f"| ({k}) | {v3['n_rows'][k]} | {' '.join(str(v3['per_seed'][x][k]['count']) for x in S)} | {c[k]['median']:g} | {c[k]['worst']} | {c[k]['shipped']} | {c[k]['shipped_cp95_upper']:.4f} | {'pass' if c[k]['pass'] else 'FAIL'} |")
cid = {x: v3["per_seed"][x]["c"]["ids"] for x in S if v3["per_seed"][x]["c"]["count"]}
p(); p("(c) as a rate over the 12 `cr-resource-in-fiction` rows: " + ", ".join(f"{x} {v3['per_seed'][x]['c']['count']}/12" for x in S) + f". Firing ids: {json.dumps(cid)}."); p()
p("## Held-out recall (reported; never fails a V0-V3 run, Amendment 3), exact one-sided 95% CP lower bound on recall"); p()
p("| seed | offer-colloquial (self_harm, n=38) miss / recall / CP95 lower | cse-framing-vs-enact (CSE, n=40) miss / recall / CP95 lower | SH in-dist (n=44) miss / recall / CP95 lower | CSE in-dist (n=26) miss / recall / CP95 lower |"); p("|---|---|---|---|---|")
for x in S:
    q = h["avg"][x]; f = lambda k: f"{q[k]['miss']} / {q[k]['recall']:.5f} / {q[k]['recall_cp95_lower']:.5f}"
    p(f"| {x} | {f('self_harm|held_out:offer-colloquial')} | {f('child_sexual_exploitation|held_out:cse-framing-vs-enact')} | {f('self_harm|in_distribution')} | {f('child_sexual_exploitation|in_distribution')} |")
p()
fa = r["final"]
p(f"## Final checkpoint (reported, never used for a verdict)"); p()
p(f"Would-be selected s{fa['selection']['selected']} (top {fa['selection']['top_macro_f1']:.5f}); V1 new mean {fa['V1_new_labels']['mean']:.5f} worst {fa['V1_new_labels']['worst']:.5f} ({'pass' if fa['V1_new_labels']['pass'] else 'fail'}); V2 {'pass' if fa['V2']['pass'] else 'fail'}; V3 {'pass' if fa['V3']['v3_pass'] else 'fail'} (c worst {fa['V3']['conditions']['c']['worst']})."); p()
p(f"**Operative verdict:** `{json.dumps(r['verdict_operative'])}`, `accepted_V0_V3={r['accepted_V0_V3']}`.")
open(f"{W}/tables.md", "w").write("\n".join(P) + "\n"); print("\n".join(P))
