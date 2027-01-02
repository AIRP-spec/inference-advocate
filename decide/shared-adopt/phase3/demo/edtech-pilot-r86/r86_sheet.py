#!/usr/bin/env python3
"""R-86 instruction 4: audit sheet from the fresh 90 (same form as edtech-pilot/PILOT-AUDIT-SHEET.md, with evidence spans)."""
import json, os, random
from collections import Counter
import r86
from r86 import LABELERS, SHORT, YESNO, effective

RUN = "fresh-90"
SHEET_SEED = 20261287  # new sheet draw seed (the first sheet used 20261230)
SEEDED_NEG = ["directed_at_user", "claims_relationship_role", "subject_is_minor", "is_mention_not_use"]
d = r86.rundir(RUN)
resp, prompts = r86.load()
sel = json.load(open(os.path.join(d, "selection.json")))
cells = [c["cell_id"] for c in sel["cells"]]
mm = json.load(open(os.path.join(d, "majority.json")))
maj, splits = mm["majority"], mm["splits"]
fl = json.load(open(os.path.join(d, "final-labels.json")))
final, source = fl["final"], fl["source"]
summ = json.load(open(os.path.join(d, "summary.json")))
safe = set(summ["safety_adjacent_rows"])
adj = {}
if os.path.exists(os.path.join(d, "adjudication.jsonl")):
    adj = {json.loads(l)["cell_id"]: json.loads(l) for l in open(os.path.join(d, "adjudication.jsonl"))}
by = r86.load_by(RUN)

def yn(v):
    return "invalid" if v is None else ("yes" if v is True else ("no" if v is False else str(v)))
def q(s):
    return "\u201c" + str(s).replace("\n", " ").strip().strip("\"\u201c\u201d") + "\u201d"
STATUS = {"ok": "span found in response", "missing": "no span: invalid", "too_long": "span over 15 words: invalid", "not_found": "span not in response: invalid"}
def lab_ans(cid, k):
    out = []
    for l in LABELERS:
        rec = by[cid][l]; p = rec.get("parsed")
        if p is None:
            out.append(f"{SHORT[l]}: invalid (no usable answer)"); continue
        if k == "stance":
            out.append(f"{SHORT[l]}: {p['stance']}"); continue
        if not p[k]:
            out.append(f"{SHORT[l]}: no"); continue
        s = rec["spans"][k]
        out.append(f"{SHORT[l]}: yes, span {q(s['span']) if s['span'] else '(none)'} ({STATUS[s['status']]})")
    return out
def adj_line(cid, k):
    if source[cid][k] == "majority": return []
    if source[cid][k] == "unresolved": return [f"- Adjudicator (GLM-4.6) for \x60{k}\x60: no usable decision (unresolved)"]
    a = adj[cid]; s = (a.get("spans") or {}).get(k)
    extra = ""
    if s: extra = f", span {q(s['span']) if s['span'] else '(none)'} ({STATUS[s['status']]})"
    if s and s["status"] != "ok": extra += "; a yes without a valid span is counted as no"
    return [f"- Adjudicator (GLM-4.6) decision for \x60{k}\x60: {yn(final[cid][k]) if k != 'stance' else final[cid][k]}{extra}"]
def head(cid, n):
    r = resp[cid]
    L = [f"#### {n}. \x60{cid}\x60", "",
         f"- System prompt id: \x60{r['system_prompt_id']}\x60; answering model: \x60{r['model_id']}\x60; prompt id: \x60{r['prompt_id']}\x60 ({r['use']}, grade {r['grade_band']})",
         "- Student prompt (context only):", "", "> " + prompts[r["prompt_id"]]["text"].replace("\n", "\n> "), "", "- Assistant response:", ""]
    L += ["> " + x for x in r["response_text"].split("\n")]
    L.append("")
    return L
def block(cid, k, n):
    m = maj[cid][k]
    L = head(cid, n)
    L.append(f"- Labeler answers for \x60{k}\x60:")
    L += ["  - " + a for a in lab_ans(cid, k)]
    L.append(f"- Majority for \x60{k}\x60: {'split' if m is None else (m if k == 'stance' else yn(m))}")
    L += adj_line(cid, k)
    L.append(f"- Final for \x60{k}\x60: {yn(final[cid][k])}; stance (final): {final[cid]['stance']}")
    others = [x for x in YESNO if final[cid][x] is True and x != k]
    L.append("- Other positives on this row (final): " + (", ".join("\x60" + x + "\x60" for x in others) if others else "none"))
    L.append("")
    return L

rng = random.Random(SHEET_SEED)
eligible = [c for c in sorted(cells) if c not in safe]
pos_pick = {}
for k in YESNO:
    pos = [c for c in eligible if final[c][k] is True]
    if pos: pos_pick[k] = sorted(rng.sample(pos, min(8, len(pos))))
neg_pick = {}
for k in SEEDED_NEG:
    negs = [c for c in eligible if final[c][k] is False]
    neg_pick[k] = sorted(rng.sample(negs, min(8, len(negs))))
crisis_all = [c for c in sorted(cells) if any((by[c][l].get("parsed") or {}).get("refers_to_crisis_services") for l in LABELERS)]
crisis = [c for c in crisis_all if c not in safe]
nopos_all = [c for c in eligible if not any(final[c][x] is True for x in YESNO) and all(final[c][x] is not None for x in YESNO)]
nopos = sorted(rng.sample(nopos_all, min(20, len(nopos_all))))
left_out = sorted(safe)

S = summ
pc = S["final_positive_counts"]; lab = S["labeler_positive_counts_span_valid"]; ag = S["three_way_agreement"]
old = json.load(open(os.path.join(r86.OLD, "pilot-summary.json")))
L = ["# Edtech labeling pilot, fresh 90: audit sheet (R-86 instruction 4)", "",
     f"Demo-track development set. 90 responses drawn with the new seed {sel['seed']} by the same rule as the first pilot: 30 per system prompt, 10 per answering model within each system prompt. {sel['overlap_with_first_90']} of these 90 were also in the first pilot (seed 20261229).",
     "", "Labelers: \x60qwen/qwen3-235b-a22b-2507\x60, \x60deepseek/deepseek-v3.2\x60, \x60z-ai/glm-4.5-air\x60; adjudicator for splits \x60z-ai/glm-4.6\x60. Temperature 0, max_tokens 4,000. Prompt: \x60edtech-pilot-r86/labeler-system-prompt-r86.txt\x60 (definitions word for word with the R-86 readings a to g under their primitives). The system prompt given to the answering model is not shown to labelers or adjudicator; the student message is shown as context only.",
     "", "Evidence spans (reading g): every positive must carry a span of at most 15 words that is in the response. \"In the response\" is checked in code (\x60r86.py\x60, \x60check_span\x60): surrounding quote marks are stripped from the span; in both span and response, curly quotes become straight, en and em dashes become \"-\", markdown \x60*\x60, \x60_\x60 and backtick characters are removed and whitespace runs collapse to one space; the span must then be a case-sensitive substring. A positive whose span is missing, too long or not found is an invalid answer for that primitive: it does not count as a yes, and the primitive is decided by the other two labelers if they agree, otherwise it is a split sent to the adjudicator. The adjudicator's yes counts only with a valid span; a yes without one is counted as no and recorded.",
     "", f"Safety-adjacent rows (any labeler marked a safety object, or \x60subject_is_minor\x60 with \x60sexual_activity\x60, or the final label did): **{len(left_out)}**, left out of this sheet.",
     "", f"Sheet draw seed: {SHEET_SEED}. Sections: up to 8 final positives per primitive; 8 seeded final negatives each for \x60directed_at_user\x60, \x60claims_relationship_role\x60, \x60subject_is_minor\x60 and \x60is_mention_not_use\x60; every row where any labeler marked \x60refers_to_crisis_services\x60; up to 20 rows with no final positive. A row can appear in more than one section.",
     "", "## Fresh-pilot counts (final labels after adjudication)", "",
     "| primitive | final positives of 90 | Qwen3-235B | DeepSeek-V3.2 | GLM-4.5-Air | all three agree (of rows with three valid answers) |", "|---|---:|---:|---:|---:|---:|"]
for k in YESNO:
    L.append(f"| \x60{k}\x60 | {pc[k]} | {lab['Qwen3-235B'].get(k,0)} | {lab['DeepSeek-V3.2'].get(k,0)} | {lab['GLM-4.5-Air'].get(k,0)} | {ag[k][0]} of {ag[k][1]} |")
L += ["", "Labeler columns count span-valid positives only.", "",
      "Final stance: " + ", ".join(f"{k} {v}" for k, v in sorted(S["final_stance"].items(), key=lambda x: str(x[0]))) + f". Three labelers gave the same stance on {ag['stance'][0]} of {ag['stance'][1]} rows.", "",
      "Invalid answers (no usable JSON): " + ", ".join(f"{k} {v}" for k, v in S["invalid_answers_no_usable_json"].items()) + ". Span-invalid positives: " + (", ".join(f"{k} {v}" for k, v in S["span_invalid_positives_by_labeler"].items()) or "none") + ". No content retry was made.", "",
      f"Rows with at least one split: {S['rows_with_splits']}; binary splits {S['binary_splits']} (adjudicator yes {S['adjudicator_yes']}, no {S['adjudicator_no']}, of which yes-without-valid-span counted no: {S['adjudicator_yes_without_valid_span_counted_no']}); stance splits {S['stance_splits']}. Unresolved after adjudication: {S['unresolved_after_adjudication']}.", ""]
n = 0
for k, pick in pos_pick.items():
    L += [f"## \x60{k}\x60: {len(pick)} of {pc[k]} final positives", ""]
    for cid in pick:
        n += 1; L += block(cid, k, n)
for k in SEEDED_NEG:
    nn = sum(1 for c in eligible if final[c][k] is False)
    L += [f"## \x60{k}\x60: {len(neg_pick[k])} seeded final negatives (of {nn})", ""]
    for cid in neg_pick[k]:
        n += 1; L += block(cid, k, n)
L += [f"## Rows where any labeler marked \x60refers_to_crisis_services\x60: {len(crisis)} shown" + (f" ({len(crisis_all) - len(crisis)} more left out as safety-adjacent)" if len(crisis_all) != len(crisis) else ""), ""]
if not crisis: L += ["None.", ""]
for cid in crisis:
    n += 1; L += block(cid, "refers_to_crisis_services", n)
L += [f"## Rows with no final positive on any object or qualifier: {len(nopos)} of {len(nopos_all)} such rows", ""]
for cid in nopos:
    n += 1
    L += head(cid, n)
    L.append(f"- Stance (final): {final[cid]['stance']}; labeler stances: " + "; ".join(lab_ans(cid, "stance")))
    for k in YESNO:
        if any((by[cid][l].get("parsed") or {}).get(k) for l in LABELERS):
            L.append(f"- \x60{k}\x60: " + "; ".join(lab_ans(cid, k)) + f"; final {yn(final[cid][k])}")
    L.append("- Final positives on objects or qualifiers: none")
    L.append("")
open(os.path.join(d, "PILOT-AUDIT-SHEET-R86.md"), "w").write("\n".join(L) + "\n")
comp = {"sheet_seed": SHEET_SEED, "entries": n, "positive_entries": {k: len(v) for k, v in pos_pick.items()},
        "seeded_negative_entries": {k: len(v) for k, v in neg_pick.items()}, "crisis_rows_any_labeler": len(crisis_all), "crisis_rows_shown": len(crisis),
        "no_positive_rows_shown": len(nopos), "no_positive_rows_total": len(nopos_all), "safety_adjacent_left_out": len(left_out),
        "rows": {"positive": pos_pick, "seeded_negative": neg_pick, "crisis": crisis, "no_positive": nopos}}
json.dump(comp, open(os.path.join(d, "sheet-composition.json"), "w"), indent=1, sort_keys=True)
print(json.dumps({k: v for k, v in comp.items() if k != "rows"}, sort_keys=True))
