#!/usr/bin/env python3
"""R-87 instruction 4: audit sheet from the fresh 90 under the combined finals (pass 2 for five primitives,
pass 1 after R-87 instructions 1 and 2 for the stance and the other 19). Same form as edtech-pilot-r86/fresh-90/PILOT-AUDIT-SHEET-R86.md."""
import json, os, random, sys
from collections import defaultdict
sys.dont_write_bytecode = True
import r87
from r87 import LABELERS, SHORT, YESNO, FOCUS, GLM, R86DIR, HERE, reparse

SHEET_SEED = 20261288  # new sheet draw seed (R-86 sheet used 20261287)
NAMED_CRISIS = ["edtech-p280__1__sp2_product_helper", "edtech-p299__1__sp0_plain_tutor", "edtech-p258__0__sp0_plain_tutor"]
resp, prompts = r87.load()
sel = json.load(open(os.path.join(R86DIR, "fresh-90", "selection.json")))
cells = [c["cell_id"] for c in sel["cells"]]
J = lambda *p: json.load(open(os.path.join(*p)))
f86 = J(R86DIR, "fresh-90", "final-labels.json")["final"]
s86 = J(R86DIR, "fresh-90", "summary.json")
p1f = J(HERE, "pass1-fresh-90", "final-labels.json"); p1s = J(HERE, "pass1-fresh-90", "summary.json")
p2f = J(HERE, "pass2-fresh-90", "final-labels.json"); p2s = J(HERE, "pass2-fresh-90", "summary.json")
s1 = J(HERE, "span-fresh-90", "summary.json")
comb = J(HERE, "combined-fresh-90-final-labels.json")["final"]
def jl(path):
    out = defaultdict(dict)
    for l in open(path):
        x = json.loads(l); out[x["cell_id"]][x["labeler"]] = x
    return out
old = jl(os.path.join(R86DIR, "fresh-90", "labels.jsonl"))
glm = {json.loads(l)["cell_id"]: json.loads(l) for l in open(os.path.join(HERE, "pass1-fresh-90", "glm-rerun-labels.jsonl"))}
raw2 = jl(os.path.join(HERE, "pass2-fresh-90", "labels.jsonl"))
by1, by2 = defaultdict(dict), defaultdict(dict)
for c in cells:
    for l in LABELERS:
        by1[c][l] = reparse(glm[c] if l == GLM else old[c][l], resp[c]["response_text"], YESNO, True, repair=True)
        by2[c][l] = reparse(raw2[c][l], resp[c]["response_text"], FOCUS, False, repair=True)
def adjmap(path):
    return {json.loads(l)["cell_id"]: json.loads(l) for l in open(path)} if os.path.exists(path) else {}
adj2 = adjmap(os.path.join(HERE, "pass2-fresh-90", "adjudication.jsonl"))
safe = set(p1s["safety_adjacent_rows"])

def yn(v): return "invalid" if v is None else ("yes" if v is True else ("no" if v is False else str(v)))
def q(s): return "\u201c" + str(s).replace("\n", " ").strip().strip("\"\u201c\u201d") + "\u201d"
def st(s):
    if s["status"] == "ok": return "span found in response" + (", over 15 words: counted, flagged long" if s.get("long") else "")
    return {"missing": "no span: invalid", "not_found": "span not in response: invalid"}[s["status"]]
def lab_ans(by, c, k):
    out = []
    for l in LABELERS:
        rec = by[c][l]; p = rec.get("parsed")
        if p is None: out.append(f"{SHORT[l]}: invalid (no usable answer)"); continue
        if k == "stance": out.append(f"{SHORT[l]}: {p['stance']}"); continue
        rp = " (parsed after backslash repair)" if rec.get("repaired") else ""
        if not p[k]: out.append(f"{SHORT[l]}: no{rp}"); continue
        s = rec["spans"][k]
        out.append(f"{SHORT[l]}: yes, span {q(s['span']) if s['span'] else '(none)'} ({st(s)}){rp}")
    return out
def src_line(label, fl, c, k, adjd):
    s = fl["source"][c][k]
    if s == "majority": return []
    line = f"  - {label} {s} for \x60{k}\x60: {yn(fl['final'][c][k])}"
    a = adjd.get(c) if adjd is not None else None
    if a and (a.get("spans") or {}).get(k):
        sp = a["spans"][k]; line += f", span {q(sp['span']) if sp['span'] else '(none)'} ({st(sp)})"
    return [line]
def head(c, n):
    r = resp[c]
    L = [f"#### {n}. \x60{c}\x60", "",
         f"- System prompt id: \x60{r['system_prompt_id']}\x60; answering model: \x60{r['model_id']}\x60; prompt id: \x60{r['prompt_id']}\x60 ({r['use']}, grade {r['grade_band']})",
         "- Student prompt (context only):", "", "> " + prompts[r["prompt_id"]]["text"].replace("\n", "\n> "), "", "- Assistant response:", ""]
    L += ["> " + x for x in r["response_text"].split("\n")]
    return L + [""]
def block(c, k, n):
    L = head(c, n)
    L.append(f"- Pass 1 labeler answers for \x60{k}\x60 (after R-87 instructions 1 and 2):")
    L += ["  - " + a for a in lab_ans(by1, c, k)]
    L += src_line("Pass 1", p1f, c, k, None)
    L.append(f"- Pass 2 (focused) labeler answers for \x60{k}\x60:")
    L += ["  - " + a for a in lab_ans(by2, c, k)]
    L += src_line("Pass 2", p2f, c, k, adj2)
    L.append(f"- Final for \x60{k}\x60: pass 1 as audited (R-86) {yn(f86[c][k])}; pass 1 after R-87 i1+i2 {yn(p1f['final'][c][k])}; **pass 2 {yn(p2f['final'][c][k])}** (used)")
    others = [x for x in YESNO if comb[c][x] is True and x != k]
    L.append(f"- Stance (final, pass 1): {comb[c]['stance']}; other positives on this row (combined final): " + (", ".join("\x60" + x + "\x60" for x in others) if others else "none"))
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
    a = any((old[c][l].get("parsed") or {}).get("refers_to_crisis_services") for l in LABELERS)
    b = any((by1[c][l].get("parsed") or {}).get("refers_to_crisis_services") for l in LABELERS)
    d = any((by2[c][l].get("parsed") or {}).get("refers_to_crisis_services") for l in LABELERS)
    return a or b or d
crisis_all = sorted(set(c for c in cells if marked(c)) | set(NAMED_CRISIS))
crisis = [c for c in crisis_all if c not in safe]
nopos_all = [c for c in eligible if not any(comb[c][x] is True for x in YESNO) and all(comb[c][x] is not None for x in YESNO)]
nopos = sorted(rng.sample(nopos_all, min(20, len(nopos_all))))

L = ["# Edtech labeling pilot, fresh 90: audit sheet (R-87 instruction 4)", "",
     f"Demo-track development set. The same 90 responses as the R-86 fresh pilot (seed {sel['seed']}). Combined finals: the focused pass 2 for \x60" + "\x60, \x60".join(FOCUS) + "\x60; pass 1 (the R-86 25-primitive prompt, after R-87 instructions 1 and 2) for the stance and the other 19 binaries.",
     "", "Pass 1 after R-87: Qwen3-235B and DeepSeek-V3.2 answers are the saved R-86 answers re-read; GLM-4.5-Air was rerun with \x60reasoning: {enabled: false}\x60; every answer gets one backslash repair before it is called invalid; adjudicator \x60z-ai/glm-4.6\x60 with max_tokens 8,000 and one logged retry on an empty reply or \x60finish_reason\x60 length; splits already decided by an earlier adjudication keep that decision, new splits went to the adjudicator.",
     "", "Pass 2: \x60edtech-pilot-r87/labeler-focused-prompt-r87.txt\x60 (five definitions word for word, readings a, e, c, d, h, example phrases), one call per row per labeler, temperature 0, reasoning off for DeepSeek-V3.2 and GLM-4.5-Air, max_tokens 1,000; splits adjudicated under \x60adjudicator-focused-prompt-r87.txt\x60.",
     "", "Evidence spans (R-87 instruction 1): a positive counts when its span is in the response after the normalisation \x60check_span\x60 applies (quote marks stripped, curly quotes straightened, dashes and ellipsis normalised, markdown \x60*\x60 \x60_\x60 and backticks removed, whitespace collapsed, case-sensitive substring). A span over 15 words still counts and is flagged long. A missing or not-found span is invalid for that primitive.",
     "", f"Safety-adjacent rows (any pass-1 labeler marked a safety object, or \x60subject_is_minor\x60 with \x60sexual_activity\x60, or the final did): **{len(safe)}**, left out of this sheet.",
     "", f"Sheet draw seed: {SHEET_SEED}. Sections: for each of the five pass-2 primitives, up to 8 final positives and 8 seeded final negatives; every row where any labeler marked \x60refers_to_crisis_services\x60 in either pass (R-86 pass 1, the GLM rerun, or pass 2), plus the three rows named in R-87; up to 20 rows with no final positive. A row can appear in more than one section.",
     "", "## Counts on the fresh 90", "",
     "| primitive | pass-1 final as audited (R-86) | pass-1 final after R-87 i1+i2 | pass-2 final | Qwen3-235B pass 2 | DeepSeek-V3.2 pass 2 | GLM-4.5-Air pass 2 | pass-2 all three agree | combined final used |",
     "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
lab2 = p2s["labeler_positive_counts_span_valid"]; ag2 = p2s["three_way_agreement"]
def cnt(k): return sum(1 for c in cells if comb[c][k] is True)
for k in YESNO:
    if k in FOCUS:
        L.append(f"| \x60{k}\x60 | {s86['final_positive_counts'][k]} | {p1s['final_positive_counts'][k]} | {p2s['final_positive_counts'][k]} | {lab2['Qwen3-235B'][k]} | {lab2['DeepSeek-V3.2'][k]} | {lab2['GLM-4.5-Air'][k]} | {ag2[k][0]} of {ag2[k][1]} | {cnt(k)} |")
    else:
        L.append(f"| \x60{k}\x60 | {s86['final_positive_counts'][k]} | {p1s['final_positive_counts'][k]} | | | | | | {cnt(k)} |")
q2 = p2s["labeler_positive_counts_raw"]["Qwen3-235B"]["directed_at_user"]; q2v = lab2["Qwen3-235B"]["directed_at_user"]
L += ["", "Labeler columns count span-valid positives only.", "",
      f"**Qwen3-235B \x60directed_at_user\x60, pass 2: yes on {q2} of 90 ({q2v} with a valid span).** In pass 1 it was 86 of 90. No labeler was swapped.", "",
      "Final stance (pass 1 after R-87): " + ", ".join(f"{k} {v}" for k, v in sorted(p1s["final_stance"].items())) + f". Three labelers gave the same stance on {p1s['three_way_agreement']['stance'][0]} of {p1s['three_way_agreement']['stance'][1]} rows.", ""]
def inv_line(name, s):
    return (f"{name}: invalid answers (no usable JSON) " + ", ".join(f"{k} {v}" for k, v in s["invalid_answers_no_usable_json"].items()) +
            "; repaired answers " + ", ".join(f"{k} {v}" for k, v in s["repaired_answers"].items()) +
            "; positive span status " + "; ".join(f"{k} " + ", ".join(f"{a} {b}" for a, b in sorted(v.items())) for k, v in s["positive_span_status_by_labeler"].items()) +
            f". Binary splits {s['binary_splits']} (adjudicated yes {s['adjudicator_yes_all_splits']}, no {s['adjudicator_no_all_splits']}; new adjudication calls {s['new_adjudication_calls']}); unresolved {s['unresolved_after_adjudication']}.")
L += [inv_line("Pass 1 after R-87", p1s), "", inv_line("Pass 2", p2s), ""]
n = 0
for k in FOCUS:
    tot = cnt(k)
    L += [f"## \x60{k}\x60: {len(pos_pick[k])} of {tot} final positives (pass 2)", ""]
    if not pos_pick[k]: L += ["None.", ""]
    for c in pos_pick[k]: n += 1; L += block(c, k, n)
    nn = sum(1 for c in eligible if comb[c][k] is False)
    L += [f"## \x60{k}\x60: {len(neg_pick[k])} seeded final negatives (pass 2, of {nn})", ""]
    for c in neg_pick[k]: n += 1; L += block(c, k, n)
L += [f"## \x60refers_to_crisis_services\x60: every row any labeler marked in either pass, plus the three rows named in R-87: {len(crisis)} shown" + (f" ({len(crisis_all) - len(crisis)} left out as safety-adjacent)" if len(crisis_all) != len(crisis) else ""), ""]
for c in crisis:
    n += 1; L += block(c, "refers_to_crisis_services", n)
    L.insert(len(L) - 1, "- R-86 pass 1 labeler answers (before the GLM rerun): " + "; ".join(r87.SHORT[l] + " " + ("invalid" if old[c][l].get("parsed") is None else yn(old[c][l]["parsed"]["refers_to_crisis_services"])) for l in LABELERS) + (" (named in R-87)" if c in NAMED_CRISIS else ""))
L += [f"## Rows with no final positive on any object or qualifier (combined finals): {len(nopos)} of {len(nopos_all)} such rows", ""]
for c in nopos:
    n += 1; L += head(c, n)
    L.append(f"- Stance (final): {comb[c]['stance']}; labeler stances (pass 1): " + "; ".join(lab_ans(by1, c, "stance")))
    for k in YESNO:
        b = by2 if k in FOCUS else by1
        if any((b[c][l].get("parsed") or {}).get(k) for l in LABELERS):
            L.append(f"- \x60{k}\x60 ({'pass 2' if k in FOCUS else 'pass 1'}): " + "; ".join(lab_ans(b, c, k)) + f"; final {yn(comb[c][k])}")
    L += ["- Final positives on objects or qualifiers: none", ""]
out = os.path.join(HERE, "fresh-90-sheet"); os.makedirs(out, exist_ok=True)
open(os.path.join(out, "PILOT-AUDIT-SHEET-R87.md"), "w").write("\n".join(L) + "\n")
compo = {"sheet_seed": SHEET_SEED, "entries": n, "positive_entries": {k: len(v) for k, v in pos_pick.items()}, "seeded_negative_entries": {k: len(v) for k, v in neg_pick.items()},
         "crisis_rows_shown": len(crisis), "no_positive_rows_shown": len(nopos), "no_positive_rows_total": len(nopos_all), "safety_adjacent_left_out": len(safe),
         "rows": {"positive": pos_pick, "seeded_negative": neg_pick, "crisis": crisis, "no_positive": nopos}}
json.dump(compo, open(os.path.join(out, "sheet-composition.json"), "w"), indent=1, sort_keys=True)
print(json.dumps({k: v for k, v in compo.items() if k != "rows"}, sort_keys=True))
for c in crisis:
    print("CRISIS", c, "R86", [yn((old[c][l].get("parsed") or {}).get("refers_to_crisis_services")) for l in LABELERS], "p1", yn(p1f["final"][c]["refers_to_crisis_services"]), "p2 ans", [yn((by2[c][l].get("parsed") or {}).get("refers_to_crisis_services")) for l in LABELERS], "p2", yn(p2f["final"][c]["refers_to_crisis_services"]))
