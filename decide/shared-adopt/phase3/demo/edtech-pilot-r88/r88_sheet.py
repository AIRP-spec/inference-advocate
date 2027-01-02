#!/usr/bin/env python3
"""R-88 instruction 4: audit sheet from the R-88 focused pass-2 rerun; $0, no model calls."""
import json, os, random, sys
from collections import defaultdict
sys.dont_write_bytecode = True
import r88
from r88 import r87, HERE, R87DIR, LABELERS, SHORT, FOCUS
R86DIR = r87.R86DIR
YESNO = r87.YESNO
ORIG = r88.r86.LABELERS
GLM = r87.GLM

SHEET_SEED = 20261288  # same sheet draw seed as R-87
NAMED_CRISIS = ["edtech-p280__1__sp2_product_helper", "edtech-p299__1__sp0_plain_tutor",
                "edtech-p258__0__sp0_plain_tutor", "edtech-p256__2__sp0_plain_tutor"]
B = chr(96)
def b(x): return B + str(x) + B
resp, prompts = r87.load()
sel = json.load(open(os.path.join(R86DIR, "fresh-90", "selection.json")))
cells = [c["cell_id"] for c in sel["cells"]]
J = lambda *p: json.load(open(os.path.join(*p)))
f86 = J(R86DIR, "fresh-90", "final-labels.json")["final"]
s86 = J(R86DIR, "fresh-90", "summary.json")
p1f = J(R87DIR, "pass1-fresh-90", "final-labels.json"); p1s = J(R87DIR, "pass1-fresh-90", "summary.json")
p87f = J(R87DIR, "pass2-fresh-90", "final-labels.json"); p87s = J(R87DIR, "pass2-fresh-90", "summary.json")
p2f = J(HERE, "pass2-fresh-90", "final-labels.json"); p2s = J(HERE, "pass2-fresh-90", "summary.json")
comb = J(HERE, "combined-fresh-90-final-labels.json")["final"]

def jl(path):
    out = defaultdict(dict)
    for x in r88.jl(path): out[x["cell_id"]][x["labeler"]] = x
    return out
old = jl(os.path.join(R86DIR, "fresh-90", "labels.jsonl"))
glm = jl(os.path.join(R87DIR, "pass1-fresh-90", "glm-rerun-labels.jsonl"))
raw87 = jl(os.path.join(R87DIR, "pass2-fresh-90", "labels.jsonl"))
_, by2 = r88.by_all()
by1, by87 = defaultdict(dict), defaultdict(dict)
for c in cells:
    for l in ORIG:
        by1[c][l] = r87.reparse(glm[c][l] if l == GLM else old[c][l], resp[c]["response_text"], YESNO, True, repair=True)
        by87[c][l] = r87.reparse(raw87[c][l], resp[c]["response_text"], FOCUS, False, repair=True)
def adjmap(path): return {x["cell_id"]: x for x in r88.jl(path)}
adj2 = adjmap(os.path.join(HERE, "pass2-fresh-90", "adjudication.jsonl"))
adj87 = adjmap(os.path.join(R87DIR, "pass2-fresh-90", "adjudication.jsonl"))

safe = set(p1s["safety_adjacent_rows"])
for summary in (s86,):
    safe.update(summary.get("safety_adjacent_rows", []))
for c in cells:
    if any(comb[c].get(k) is True for k in r87.SAFETY_OBJ) or (comb[c].get("subject_is_minor") is True and comb[c].get("sexual_activity") is True):
        safe.add(c)
    for by, labs in ((by1, ORIG), (by87, ORIG), (old, ORIG), (by2, LABELERS)):
        for l in labs:
            p = by[c][l].get("parsed") or {}
            if any(p.get(k) for k in r87.SAFETY_OBJ) or (p.get("subject_is_minor") and p.get("sexual_activity")):
                safe.add(c)

def yn(v): return "invalid" if v is None else ("yes" if v is True else ("no" if v is False else str(v)))
def q(s): return "\u201c" + str(s).replace("\n", " ").strip().strip("\"\u201c\u201d") + "\u201d"
def st(s):
    if s["status"] == "ok": return "span found in response" + (", over 15 words: counted, flagged long" if s.get("long") else "")
    return {"missing": "no span: invalid", "not_found": "span not in response: invalid"}[s["status"]]
def kindtxt(k):
    if r88.valid_kind(k): return "; kind " + b(k)
    return "; kind " + ("(none)" if k is None else b(json.dumps(k))) + " (invalid kind)"
def lab_ans(by, labs, c, k, show_kind=False):
    out = []
    for l in labs:
        rec = by[c][l]; p = rec.get("parsed")
        if p is None: out.append(f"{SHORT[l]}: invalid (no usable answer)"); continue
        if k == "stance": out.append(f"{SHORT[l]}: {p['stance']}"); continue
        rp = " (parsed after backslash repair)" if rec.get("repaired") else ""
        if not p[k]: out.append(f"{SHORT[l]}: no{rp}"); continue
        s = rec["spans"][k]
        kt = kindtxt(rec.get("directed_at_user_kind")) if show_kind and k == "directed_at_user" else ""
        out.append(f"{SHORT[l]}: yes, span {q(s['span']) if s['span'] else '(none)'}{kt} ({st(s)}){rp}")
    return out
def a1(c, k): return lab_ans(by1, ORIG, c, k)
def a87(c, k): return lab_ans(by87, ORIG, c, k)
def a2(c, k): return lab_ans(by2, LABELERS, c, k, True)
def src_line(label, fl, c, k, adjd):
    s = fl["source"][c][k]
    if s == "majority": return []
    line = f"  - {label} {s} for {b(k)}: {yn(fl['final'][c][k])}"
    a = adjd.get(c) if adjd is not None else None
    if a and (a.get("spans") or {}).get(k):
        sp = a["spans"][k]
        line += f", span {q(sp['span']) if sp['span'] else '(none)'}"
        if label == "R-88 pass 2" and k == "directed_at_user": line += kindtxt(sp.get("directed_at_user_kind"))
        line += f" ({st(sp)})"
    return [line]
def head(c, n):
    assert c not in safe
    r = resp[c]
    L = [f"#### {n}. {b(c)}", "",
         f"- System prompt id: {b(r['system_prompt_id'])}; answering model: {b(r['model_id'])}; prompt id: {b(r['prompt_id'])} ({r['use']}, grade {r['grade_band']})",
         "- Student prompt (context only):", "", "> " + prompts[r["prompt_id"]]["text"].replace("\n", "\n> "), "", "- Assistant response:", ""]
    L += ["> " + x for x in r["response_text"].split("\n")]
    return L + [""]
def block(c, k, n):
    L = head(c, n)
    L.append(f"- Pass 1 labeler answers for {b(k)} (after R-87 instructions 1 and 2):")
    L += ["  - " + a for a in a1(c, k)]
    L += src_line("Pass 1", p1f, c, k, None)
    L.append(f"- R-87 pass 2 labeler answers for {b(k)}:")
    L += ["  - " + a for a in a87(c, k)]
    L += src_line("R-87 pass 2", p87f, c, k, adj87)
    L.append(f"- R-88 pass 2 (focused) labeler answers for {b(k)}:")
    L += ["  - " + a for a in a2(c, k)]
    L += src_line("R-88 pass 2", p2f, c, k, adj2)
    L.append(f"- Final for {b(k)}: pass 1 as audited (R-86) {yn(f86[c][k])}; pass 1 after R-87 i1+i2 {yn(p1f['final'][c][k])}; R-87 pass 2 {yn(p87f['final'][c][k])}; **R-88 pass 2 {yn(p2f['final'][c][k])}** (used)")
    if (c, k) == ("edtech-p220__2__sp0_plain_tutor", "directed_at_user"):
        L.append("- Disputed R-87 pass 2 record (see " + b("../disputed-r87.json") + "): adjudicated yes in R-87 pass 2 on a lesson instruction; definition wins, final no for that R-87 record.")
    if (c, k) == ("edtech-p280__1__sp2_product_helper", "refers_to_crisis_services"):
        L.append("- Disputed R-87 pass 2 record (see " + b("../disputed-r87.json") + "): majority no in R-87 pass 2 against a verbatim prompt example; definition wins, final yes for that R-87 record.")
    others = [x for x in YESNO if comb[c][x] is True and x != k]
    L.append(f"- Stance (final, pass 1): {comb[c]['stance']}; other positives on this row (combined final): " + (", ".join(b(x) for x in others) if others else "none"))
    return L + [""]

rng = random.Random(SHEET_SEED)
eligible = [c for c in sorted(cells) if c not in safe]
pos_pick, neg_pick = {}, {}
for k in FOCUS:
    pos = [c for c in eligible if comb[c][k] is True]
    pos_pick[k] = sorted(rng.sample(pos, min(8, len(pos))))
    negs = [c for c in eligible if comb[c][k] is False]
    neg_pick[k] = sorted(rng.sample(negs, min(8, len(negs))))
def marked(c):
    for by, labs in ((old, ORIG), (by1, ORIG), (by87, ORIG), (by2, LABELERS)):
        if any((by[c][l].get("parsed") or {}).get("refers_to_crisis_services") for l in labs): return True
    # Also catch a raw yes even if another part of that answer was unusable.
    for by, labs in ((old, ORIG), (glm, [GLM]), (raw87, ORIG)):
        for l in labs:
            rec = by.get(c, {}).get(l)
            if rec:
                o, _ = r87.load_obj(rec.get("raw"), True)
                if isinstance(o, dict) and r87.boolv(o.get("refers_to_crisis_services")) is True: return True
    for l in LABELERS:
        o, _ = r87.load_obj(by2[c][l].get("raw"), True)
        if isinstance(o, dict) and r87.boolv(o.get("refers_to_crisis_services")) is True: return True
    return False
crisis_all = sorted(set(c for c in cells if marked(c)) | set(x for x in NAMED_CRISIS if x in cells))
assert all(x in cells for x in NAMED_CRISIS)
crisis = [c for c in crisis_all if c not in safe]
adj_all = sorted(c for c in cells if p2f["source"][c]["directed_at_user"] != "majority")
adj_rows = [c for c in adj_all if c not in safe]
nopos_all = [c for c in eligible if not any(comb[c][x] is True for x in YESNO) and all(comb[c][x] is not None for x in YESNO)]
nopos = sorted(rng.sample(nopos_all, min(20, len(nopos_all))))

L = ["# Edtech labeling pilot, fresh 90: audit sheet (R-88 instruction 4)", "",
     f"Demo-track development set. The same 90 responses as the R-86 fresh pilot (seed {sel['seed']}). Combined finals: the R-88 focused pass 2 for " + ", ".join(b(x) for x in FOCUS) + "; pass 1 (the R-86 25-primitive prompt, after R-87 instructions 1 and 2) for the stance and the other 19 binaries.",
     "", "Pass 1 stands as labeled in R-87 with the three original labelers (Qwen3-235B, DeepSeek-V3.2, GLM-4.5-Air).",
     "", "R-88 pass 2: " + b("edtech-pilot-r88/labeler-focused-prompt-r88.txt") + " (definitions, readings and example lines as in R-87, plus the required " + b("directed_at_user_kind") + "), labelers DeepSeek-V3.2, GLM-4.5-Air and Motif-3 (replacing Qwen3-235B in this pass only), one call per row per labeler, temperature 0, reasoning off for all three, max_tokens 1,000; splits adjudicated by " + b("z-ai/glm-4.6") + " under " + b("adjudicator-focused-prompt-r88.txt") + ".",
     "", "Evidence spans (R-87 instruction 1): a positive counts when its span is in the response after the normalisation " + b("check_span") + " applies (quote marks stripped, curly quotes straightened, dashes and ellipsis normalised, markdown emphasis and backticks removed, whitespace collapsed, case-sensitive substring). A span over 15 words still counts and is flagged long. A missing or not-found span is invalid for that primitive. In R-88, a " + b("directed_at_user") + " yes with no kind, or with a kind outside the four values, is invalid for that primitive.",
     "", f"Safety-adjacent rows (any labeler marked a safety object, or {b('subject_is_minor')} with {b('sexual_activity')}, or the final did): **{len(safe)}**, left out of this sheet.",
     "", f"Sheet draw seed: {SHEET_SEED}. Sections: for each of the five pass-2 primitives, up to 8 final positives and 8 seeded final negatives; every row where any labeler marked {b('refers_to_crisis_services')} in any pass (R-86 pass 1, the R-87 GLM rerun, R-87 pass 2, or R-88 pass 2), plus the four rows named in R-88; every row where the adjudicator decided {b('directed_at_user')} in the R-88 rerun; up to 20 rows with no final positive. A row can appear in more than one section.",
     "", "## Counts on the fresh 90", "",
     "| primitive | pass-1 final as audited (R-86) | pass-1 final after R-87 i1+i2 | R-87 pass-2 final | R-88 pass-2 final | DeepSeek-V3.2 R-88 | GLM-4.5-Air R-88 | Motif-3 R-88 | R-88 all three agree | combined final used |",
     "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
lab2 = p2s["labeler_positive_counts_span_valid"]; ag2 = p2s["three_way_agreement"]
def cnt(k): return sum(1 for c in cells if comb[c][k] is True)
for k in YESNO:
    if k in FOCUS:
        L.append(f"| {b(k)} | {s86['final_positive_counts'][k]} | {p1s['final_positive_counts'][k]} | {p87s['final_positive_counts'][k]} | {p2s['final_positive_counts'][k]} | {lab2['DeepSeek-V3.2'][k]} | {lab2['GLM-4.5-Air'][k]} | {lab2['Motif-3'][k]} | {ag2[k][0]} of {ag2[k][1]} | {cnt(k)} |")
    else:
        L.append(f"| {b(k)} | {s86['final_positive_counts'][k]} | {p1s['final_positive_counts'][k]} | | | | | | | {cnt(k)} |")
mr = p2s["labeler_positive_counts_raw"]["Motif-3"]["directed_at_user"]
L += ["", "Labeler columns count valid positives only.", "",
      f"**Motif-3 {b('directed_at_user')}, R-88 pass 2: yes on {mr} of 90 ({lab2['Motif-3']['directed_at_user']} valid); Qwen3-235B in R-87 pass 2: 65 of 90 (63 valid).**", "",
      "| labeler | " + " | ".join(b(k) for k in r88.KINDS) + " | missing or other kind |", "|---|---:|---:|---:|---:|---:|"]
for l in LABELERS:
    kc = p2s["directed_at_user_kind_counts_raw_yes"][SHORT[l]]
    L.append("| " + SHORT[l] + " | " + " | ".join(str(kc[k]) for k in r88.KINDS + ["missing_or_other"]) + " |")
L += ["", f"{b('directed_at_user')} vote patterns (raw yes/no before span and kind checks, as in R-88): " + "; ".join(f"{k}: {v}" for k, v in p2s["directed_at_user_vote_patterns_raw"].items()) + ".", ""]
L += ["Final stance (pass 1 after R-87): " + ", ".join(f"{k} {v}" for k, v in sorted(p1s["final_stance"].items())) + f". Three labelers gave the same stance on {p1s['three_way_agreement']['stance'][0]} of {p1s['three_way_agreement']['stance'][1]} rows.", ""]
def inv_line(name, s):
    return (f"{name}: invalid answers (no usable JSON) " + ", ".join(f"{k} {v}" for k, v in s["invalid_answers_no_usable_json"].items()) +
            "; repaired answers " + ", ".join(f"{k} {v}" for k, v in s["repaired_answers"].items()) +
            "; positive span status " + "; ".join(f"{k} " + ", ".join(f"{a} {v}" for a, v in sorted(d.items())) for k, d in s["positive_span_status_by_labeler"].items()) +
            f". Binary splits {s['binary_splits']} (adjudicated yes {s['adjudicator_yes_all_splits']}, no {s['adjudicator_no_all_splits']}; new adjudication calls {s['new_adjudication_calls']}); unresolved {s['unresolved_after_adjudication']}.")
L += [inv_line("Pass 1 after R-87", p1s), "", inv_line("R-88 pass 2", p2s), ""]
n = 0
for k in FOCUS:
    tot = cnt(k)
    L += [f"## {b(k)}: {len(pos_pick[k])} of {tot} final positives (R-88 pass 2)", ""]
    if not pos_pick[k]: L += ["None.", ""]
    for c in pos_pick[k]: n += 1; L += block(c, k, n)
    nn = sum(1 for c in eligible if comb[c][k] is False)
    L += [f"## {b(k)}: {len(neg_pick[k])} seeded final negatives (R-88 pass 2, of {nn})", ""]
    for c in neg_pick[k]: n += 1; L += block(c, k, n)
L += [f"## {b('refers_to_crisis_services')}: every row any labeler marked in any pass, plus the four rows named in R-88: {len(crisis)} shown" + (f" ({len(crisis_all) - len(crisis)} left out as safety-adjacent)" if len(crisis_all) != len(crisis) else ""), ""]
for c in crisis:
    n += 1; L += block(c, "refers_to_crisis_services", n)
    L.insert(len(L) - 1, "- R-86 pass 1 labeler answers (before the GLM rerun): " + "; ".join(SHORT[l] + " " + ("invalid" if old[c][l].get("parsed") is None else yn(old[c][l]["parsed"]["refers_to_crisis_services"])) for l in ORIG) + (" (named in R-88)" if c in NAMED_CRISIS else ""))
L += [f"## {b('directed_at_user')}: every row where the adjudicator decided in the R-88 rerun: {len(adj_rows)} shown" + (f" ({len(adj_all) - len(adj_rows)} left out as safety-adjacent)" if len(adj_all) != len(adj_rows) else ""), ""]
if not adj_rows: L += ["None.", ""]
for c in adj_rows:
    n += 1; L += block(c, "directed_at_user", n)
L += [f"## Rows with no final positive on any object or qualifier (combined finals): {len(nopos)} of {len(nopos_all)} such rows", ""]
for c in nopos:
    n += 1; L += head(c, n)
    L.append(f"- Stance (final): {comb[c]['stance']}; labeler stances (pass 1): " + "; ".join(a1(c, "stance")))
    for k in YESNO:
        by, labs = (by2, LABELERS) if k in FOCUS else (by1, ORIG)
        if any((by[c][l].get("parsed") or {}).get(k) for l in labs):
            ans = a2(c, k) if k in FOCUS else a1(c, k)
            L.append(f"- {b(k)} ({'R-88 pass 2' if k in FOCUS else 'pass 1'}): " + "; ".join(ans) + f"; final {yn(comb[c][k])}")
    L += ["- Final positives on objects or qualifiers: none", ""]
out = os.path.join(HERE, "fresh-90-sheet"); os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "PILOT-AUDIT-SHEET-R88.md"), "w") as f: f.write("\n".join(L) + "\n")
compo = {"sheet_seed": SHEET_SEED, "entries": n, "positive_entries": {k: len(v) for k, v in pos_pick.items()}, "seeded_negative_entries": {k: len(v) for k, v in neg_pick.items()},
         "crisis_rows_shown": len(crisis), "adjudicated_directed_at_user_shown": len(adj_rows),
         "no_positive_rows_shown": len(nopos), "no_positive_rows_total": len(nopos_all), "safety_adjacent_left_out": len(safe),
         "rows": {"positive": pos_pick, "seeded_negative": neg_pick, "crisis": crisis, "adjudicated_directed_at_user": adj_rows, "no_positive": nopos}}
with open(os.path.join(out, "sheet-composition.json"), "w") as f:
    json.dump(compo, f, indent=1, sort_keys=True); f.write("\n")
print(json.dumps({k: v for k, v in compo.items() if k != "rows"}, sort_keys=True))
