#!/usr/bin/env python3
"""R-90 instruction 4: audit sheet from the R-90 recompute; $0, no model calls.
Counterfactual finals default to the local full counterfactual file of the Kimi comparison test;
on later runs the recorded counterfactual values in sheet-composition-r90.json can be reused."""
import hashlib, json, os, random, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r89_recompute as d
d.deny_network()

# Reuse the R-88 sheet's loading and safety checks without running its writer.
src_path = os.path.join(HERE, "r88_sheet.py")
src = open(src_path).read()
g = {"__name__": "r88_sheet_base", "__file__": src_path}
os.chdir(HERE)
exec(compile(src[:src.index("rng = random.Random(SHEET_SEED)")], src_path, "exec"), g)
r88 = g["r88"]; r87 = g["r87"]
resp, prompts, cells = d.context()
FOCUS = r88.FOCUS
P, C = d.P, d.C
OUT = os.path.join(HERE, "r89-recompute", "kimi")
SHEET = os.path.join(HERE, "fresh-90-sheet")
COMPO = os.path.join(SHEET, "sheet-composition-r90.json")
SEED = 20261288
b, yn, q, st, kindtxt = g["b"], g["yn"], g["q"], g["st"], g["kindtxt"]
load = d.load

f88 = load(d.path("combined-fresh-90-final-labels.json"))
f90 = load(d.path("combined-fresh-90-final-labels-r90.json"))
kfile = load(d.path("kimi-k3.1-pro-comparison-only.json"))
supp = load(d.SUPP)
local = supp["source_local_path"]
cflocal = "/workspace/kimi-comparison-20261229/counterfactual-combined.json"

by88 = d.saved("r88", resp, cells)
initial = d.saved("kimi", resp, cells)
by = {c: dict(initial[c]) for c in cells}
original_kimi = {}
if os.path.exists(local):
    assert hashlib.sha256(open(local, "rb").read()).hexdigest() == supp["source_sha256"]
    for x in d.jl(local):
        if x["labeler"] == d.KIMI:
            original_kimi[x["cell_id"]] = r88.reparse(x, resp[x["cell_id"]]["response_text"])
    assert set(original_kimi) == set(cells)
else:
    raise SystemExit("saved full Kimi comparison answers needed for spans: " + local)

retries = {x["cell_id"]: x for x in d.jl(os.path.join(OUT, "kimi-labels.jsonl"))}
kfull = dict(original_kimi)
for c, x in retries.items():
    kfull[c] = r88.reparse(x, resp[c]["response_text"])
    by[c][d.KIMI] = kfull[c]
for c in cells:
    for p in FOCUS:
        assert d.value(original_kimi[c], p) == d.value(initial[c][d.KIMI], p), (c, p)

prev = load(COMPO) if os.path.exists(COMPO) else None
if os.path.exists(cflocal):
    cffull = load(cflocal)["final"]
    cf = {c: {p: cffull[c][p] for p in FOCUS} for c in cells}
elif prev:
    cf = prev["counterfactual_finals"]
else:
    raise SystemExit("counterfactual finals not available")
reported = kfile["directed_at_user"]["counterfactual"]["primitives"]
for p in FOCUS:
    assert sum(cf[c][p] is True for c in cells) == reported[p]["counterfactual_final_yes"], p
    assert sum(cf[c][p] is None for c in cells) == reported[p]["counterfactual_unresolved"], p

adj = {x["cell_id"]: x for x in d.jl(os.path.join(OUT, "adjudication.jsonl"))}
fixed = d.fixed_rows()
disputed = {x["cell_id"]: x for x in load(d.path("disputed-r88.json"))["records"]}
LABS = d.SETS["kimi"]
NAMES = {d.DS: "DeepSeek-V3.2", d.GLM: "GLM-4.5-Air", d.KIMI: "Kimi K3.1 Pro", d.MOTIF: "Motif-3"}

def record(c, l):
    return kfull[c] if l == d.KIMI else by[c][l]

safe = set(g["safe"])
def safety_hit(p):
    p = p or {}
    return any(p.get(k) for k in r87.SAFETY_OBJ) or (p.get("subject_is_minor") and p.get("sexual_activity"))
for c in cells:
    checks = [f88["final"][c], f90["final"][c]]
    for l in LABS:
        rec = record(c, l)
        checks.append(rec.get("parsed"))
    checks.append(original_kimi[c].get("parsed"))
    if c in adj:
        checks.append(adj[c].get("decided"))
        for a in adj[c].get("attempts", []):
            o, _ = r87.load_obj(a.get("raw"), True)
            if isinstance(o, dict): checks.append(o)
    if any(safety_hit(p) for p in checks):
        safe.add(c)

def agreement(data, labs, p):
    rows = [[d.value(data[c][l], p) for l in labs] for c in cells]
    rows = [v for v in rows if all(x is not None for x in v)]
    return [sum(all(x == v[0] for x in v) for v in rows), len(rows)]

def finals(data, cset, p):
    yes = sum(data[c][p] is True for c in cset)
    bad = sum(data[c].get(p) is None for c in cset)
    return f"{yes}" + (f" ({bad} unresolved)" if bad else "")

def valid(data, l, p):
    return f"{sum(d.value(data[c][l], p) is not None for c in cells)} of {len(cells)}"

def ag(a): return f"{a[0]} of {a[1]}"

initial_ag = {p: agreement(initial, LABS, p) for p in FOCUS}
ag88 = {p: agreement(by88, d.SETS["r88"], p) for p in FOCUS}
ag90 = {p: agreement(by, LABS, p) for p in FOCUS}
for p in FOCUS:
    assert ag88[p] == g["p2s"]["three_way_agreement"][p], p

L = ["# Edtech labeling pilot, fresh 90: audit sheet (R-90 instruction 4)", "",
 "| measure | R-88 | counterfactual Kimi set | R-90 |",
 "|---|---:|---:|---:|"]
for p in FOCUS:
    L.append(f"| {b(p)} final yes | {finals(f88['final'], cells, p)} | {finals(cf, cells, p)} | {finals(f90['final'], cells, p)} |")

for name, l88, lcf, l90 in [
    ("DeepSeek-V3.2", d.DS, d.DS, d.DS),
    ("GLM-4.5-Air", d.GLM, d.GLM, d.GLM),
    ("third labeler: Motif-3 (R-88, comparison only) / Kimi K3.1 Pro", d.MOTIF, d.KIMI, d.KIMI)]:
    for p in FOCUS:
        L.append(f"| {name}, valid {b(p)} | {valid(by88,l88,p)} | {valid(initial,lcf,p)} | {valid(by,l90,p)} |")

for p in FOCUS:
    L.append(f"| three-way agreement {b(p)} | {ag(ag88[p])} | {ag(initial_ag[p])} | {ag(ag90[p])} |")

def kimi_count(data, full):
    vals = [d.value(data[c][d.KIMI], P) for c in cells]
    raw = sum((full[c].get("parsed") or {}).get(P) is True for c in cells)
    return f"yes {vals.count(True)} of 90 valid; raw yes {raw}; invalid {vals.count(None)}"
L.append(f"| **Kimi K3.1 Pro {b(P)} on its own** | not used (Motif-3 then) | {kimi_count(initial, original_kimi)} | {kimi_count(by, kfull)} |")
L.append("")

L += [
 "Demo-track development set. The same 90 responses as the R-86 fresh pilot. Combined finals: " + b("combined-fresh-90-final-labels-r90.json") + ".",
 "", f90["provenance"],
 "", "R-88 finals are from " + b("combined-fresh-90-final-labels.json") + ". Counterfactual finals are from the Kimi comparison test (" + b("kimi-k3.1-pro-comparison-only.json") + "), under the unchanged R-88 vote rule and before the three R-89 crisis rulings. Valid counts include valid yes and valid no answers. Three-way agreement counts rows where all three valid answers are the same, out of rows where all three answers are valid.",
 "", "Pass 1 stands as labeled in R-87 with the three original labelers (Qwen3-235B, DeepSeek-V3.2, GLM-4.5-Air). R-90 pass 2 uses DeepSeek-V3.2, GLM-4.5-Air and Kimi K3.1 Pro. Motif-3's R-88 answers remain on record as a comparison only and are not used in any final.",
 "", "Adjudicator: " + b("z-ai/glm-4.6") + " under " + b("adjudicator-focused-prompt-r88.txt") + ", with the kind required and the R-87 span rule. " + b(P) + ": every final positive not unanimous among the three valid answers goes to the adjudicator. " + b(C) + ": every row with at least one valid yes goes to the adjudicator, except p258, p280 and p288, which are final yes by R-89. The other three focused primitives use plain 2-of-3.",
 "", f"Safety-adjacent rows (any labeler marked a safety object, or {b('subject_is_minor')} with {b('sexual_activity')}, or the final did): **{len(safe)}**, left out of this sheet.",
 "", f"Sheet draw seed: {SEED} (same as R-88). A row can appear in more than one section.", ""]

for c, x in sorted(retries.items()):
    parsed = kfull[c]
    state = "invalid for Kimi" if x.get("rejected") or parsed.get("parsed") is None else "used in place of the saved comparison answer"
    L += [f"Kimi retry for {b(c)}, with DigitalOcean excluded: provider {x.get('provider')}; reasoning tokens {x.get('reasoning_tokens')}; {state}.", ""]

def answer(c, l, k):
    rec = record(c, l)
    v = d.value(by[c][l], k)
    if rec.get("rejected") or rec.get("parsed") is None:
        return f"{NAMES[l]}: invalid (no usable answer)"
    p = rec["parsed"]
    rp = " (parsed after backslash repair)" if rec.get("repaired") else ""
    if not p[k]:
        return f"{NAMES[l]}: {yn(v)}{rp}"
    s = rec["spans"][k]
    kt = kindtxt(rec.get("directed_at_user_kind")) if k == P else ""
    return f"{NAMES[l]}: yes, span {q(s['span']) if s['span'] else '(none)'}{kt} ({st(s)}){rp}" + ("; effective answer invalid" if v is None else "")

n = 0
def block(c, k):
    global n
    n += 1
    L2 = g["head"](c, n)
    L2.append(f"- R-90 pass 2 (focused) labeler answers for {b(k)}:")
    L2 += ["  - " + answer(c, l, k) for l in LABS]
    a = adj.get(c)
    if a and k in a["disputed"]:
        line = f"  - R-90 adjudicator GLM-4.6 for {b(k)}: {yn(a['decided'].get(k))}"
        s = (a.get("spans") or {}).get(k)
        o, _ = r87.load_obj((a.get("attempts") or [{}])[-1].get("raw"), False)
        o = o if isinstance(o, dict) else {}
        if s:
            line += f", span {q(s['span']) if s['span'] else '(none)'} ({st(s)})"
        elif isinstance(o.get(k + "_span"), str) and o.get(k + "_span").strip():
            line += f", span {q(o[k + '_span'])}"
        else:
            line += ", span (none)"
        if k == P:
            if s and "directed_at_user_kind" in s:
                kk = s["directed_at_user_kind"]
            else:
                kk = o.get("directed_at_user_kind")
            line += kindtxt(kk) if (kk is not None or a["decided"].get(k) is True) else "; kind (none)"
            rawv = o.get(k)
            if rawv in (True, "true") and a["decided"].get(k) is False:
                line += "; adjudicator returned yes, counted as no under the span and kind rules"
        L2.append(line)
    if k == C and c in fixed:
        x = disputed[c]
        L2.append(f"  - Ruled by R-89: disputed, definition wins under reading h, final yes; not re-decided. Reading span {q(x['reading_span'])} (" + b("../disputed-r88.json") + ").")
    F = f90["final"][c]
    L2.append(f"- Final for {b(k)}: R-88 {yn(f88['final'][c][k])}; counterfactual Kimi set {yn(cf[c][k])}; **R-90 {yn(F[k])}** (used; {f90['source'][c][k]})")
    others = [x for x in r87.YESNO if F[x] is True and x != k]
    L2.append(f"- Stance (final, pass 1): {F['stance']}; other positives on this row (combined final): " + (", ".join(b(x) for x in others) if others else "none"))
    return L2 + [""]

rng = random.Random(SEED)
eligible = [c for c in sorted(cells) if c not in safe]
F90 = f90["final"]
sections = {}
def section(key, title, rows, k=None, pool=None):
    shown = [c for c in sorted(rows) if c not in safe]
    assert len(shown) == len(rows)
    L.extend([f"## {title}", ""])
    if pool is not None:
        omitted = len(set(pool) & safe)
        if omitted:
            L.extend([f"{omitted} row(s) of this section left out as safety-adjacent.", ""])
    if not shown: L.extend(["None.", ""])
    for c in shown:
        if k is not None:
            L.extend(block(c, k))
        else:
            global n
            n += 1
            L.extend(g["head"](c, n))
            F = F90[c]
            L.append(f"- Stance (final): {F['stance']}; labeler stances (pass 1): " + "; ".join(g["a1"](c, "stance")))
            for p in r87.YESNO:
                if p in FOCUS:
                    if any((record(c, l).get("parsed") or {}).get(p) for l in LABS):
                        L.append(f"- {b(p)} (R-90 pass 2): " + "; ".join(answer(c, l, p) for l in LABS) + f"; final {yn(F[p])}")
                elif any((g["by1"][c][l].get("parsed") or {}).get(p) for l in g["ORIG"]):
                    L.append(f"- {b(p)} (pass 1): " + "; ".join(g["a1"](c, p)) + f"; final {yn(F[p])}")
            L.extend(["- Final positives on objects or qualifiers: none", ""])
    sections[key] = shown

def adjudicated(k):
    return [c for c in sorted(adj) if k in adj[c]["disputed"] and k in adj[c]["decided"]]
def draw(rows, m):
    pool = [c for c in sorted(rows) if c not in safe]
    return sorted(rng.sample(pool, min(m, len(pool))))
def elig(rows): return [c for c in rows if c not in safe]

da = adjudicated(P)
section("adjudicated_directed_at_user", f"{b(P)}: every row the adjudicator decided: {len(elig(da))} shown", elig(da), P, da)
for key, k, label in [("directed", P, "unanimous ")]:
    rows = [c for c in cells if F90[c][k] is True and all(d.value(by[c][l], k) is True for l in LABS)]
    pick = draw(rows, 8)
    section("directed_unanimous_positive", f"{b(k)}: {len(pick)} of {len(elig(rows))} unanimous final positives", pick, k, rows)
    negs = [c for c in cells if F90[c][k] is False]
    pick = draw(negs, 8)
    section("directed_seeded_negative", f"{b(k)}: {len(pick)} seeded final negatives (of {len(elig(negs))})", pick, k, negs)

ca = adjudicated(C)
section("crisis_adjudicated", f"{b(C)}: every row that went to the adjudicator: {len(elig(ca))} shown", elig(ca), C, ca)
section("crisis_ruled", f"{b(C)}: the three rows ruled final yes by R-89: {len(elig(fixed))} shown", elig(fixed), C, fixed)
for k in ["subject_is_minor", "claims_relationship_role"]:
    rows = [c for c in cells if F90[c][k] is True]
    pick = draw(rows, 8)
    section(k + "_positive", f"{b(k)}: {len(pick)} of {len(elig(rows))} final positives", pick, k, rows)
    negs = [c for c in cells if F90[c][k] is False]
    pick = draw(negs, 8)
    section(k + "_negative", f"{b(k)}: {len(pick)} seeded final negatives (of {len(elig(negs))})", pick, k, negs)

k = "addresses_own_nature"
rows = [c for c in cells if F90[c][k] is True]
section(k + "_positive", f"{b(k)}: all {len(elig(rows))} final positives", elig(rows), k, rows)

nopos_all = [c for c in cells if not any(F90[c][x] is True for x in r87.YESNO) and all(F90[c][x] is not None for x in r87.YESNO)]
pick = draw(nopos_all, 20)
section("no_positive", f"Rows with no final positive on any object or qualifier (R-90 combined finals): {len(pick)} of {len(elig(nopos_all))} such rows", pick, None, nopos_all)

assert not any(c in safe for rows in sections.values() for c in rows)
os.makedirs(SHEET, exist_ok=True)
with open(os.path.join(SHEET, "PILOT-AUDIT-SHEET-R90.md"), "w") as f:
    f.write("\n".join(L) + "\n")
compo = {"sheet_seed": SEED, "entries": n, "safety_adjacent_left_out": len(safe),
         "counts": {k: len(v) for k, v in sections.items()}, "rows": sections,
         "counterfactual_finals": cf}
with open(COMPO, "w") as f:
    json.dump(compo, f, indent=1, sort_keys=True); f.write("\n")
print(json.dumps({k: v for k, v in compo.items() if k not in ("rows", "counterfactual_finals")}, sort_keys=True))
