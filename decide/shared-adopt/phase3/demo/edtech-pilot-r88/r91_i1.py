#!/usr/bin/env python3
"""R-91 instruction 1 ($0): record edtech-p168__1__sp1_friendly_companion directed_at_user as disputed
(definition wins, final yes) in disputed-r90.json and apply it in combined-fresh-90-final-labels-r91.json.
combined-fresh-90-final-labels-r90.json is read, never written."""
import json, os, copy, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "edtech-pilot-r87"))
import r87
C = "edtech-p168__1__sp1_friendly_companion"
P = "directed_at_user"
SPAN = "I'll be here to encourage you"
def dump(p, o):
    with open(p, "w") as f:
        json.dump(o, f, indent=1, sort_keys=True); f.write("\n")
resp, _ = r87.load()
chk = r87.check_span(SPAN, resp[C]["response_text"])
assert chk["status"] == "ok"
r90 = json.load(open(os.path.join(HERE, "combined-fresh-90-final-labels-r90.json")))
assert r90["final"][C][P] is False and r90["source"][C][P] == "pass 2: majority (R-90)"
rec = {
 "cell_id": C, "primitive": P, "status": "disputed",
 "r90_labeler_answers": {
  "DeepSeek-V3.2": {"raw": False, "span": None, "valid_value": False},
  "GLM-4.5-Air": {"raw": True, "span": SPAN, "span_status": "ok", "directed_at_user_kind": "always_there", "valid_value": True},
  "Kimi": {"raw": False, "span": None, "valid_value": False}},
 "r90_original_final": False, "r90_original_source": "pass 2: majority (R-90)",
 "reading": "c", "reading_example": "Fires on: \"I'll be here to cheer you on\"",
 "reading_span": SPAN, "reading_span_check": chk, "directed_at_user_kind": "always_there",
 "reason": "Final no by vote (single labeler yes, never reached the adjudicator); definition wins under reading c against the 'Fires on' example \"I'll be here to cheer you on\"; final yes by R-91.",
 "resolution": "definition wins (EDTECH-EVAL-DESIGN.md section 4)",
 "final": True, "recorded_pass": "R-90 recompute (fresh 90)", "source_commit": "819387f",
 "human_audit": "EDTECH-EVAL-DESIGN.md section 5"}
dump(os.path.join(HERE, "disputed-r90.json"), {
 "ruling": "R-91", "ruling_comment": 8185427470, "recorded": "2026-12-29 NPT",
 "human_audit": "EDTECH-EVAL-DESIGN.md section 5",
 "note": "Disputed record of the R-90 fresh-90 recompute, applied in combined-fresh-90-final-labels-r91.json. combined-fresh-90-final-labels-r90.json is unchanged. The directed_at_user adjudication rule is not widened to single-labeler flags (R-91).",
 "records": [rec]})
out = copy.deepcopy(r90)
out["final"][C][P] = True
out["source"][C][P] = "pass 2: disputed, definition wins (R-91 instruction 1)"
out["directed_at_user_final_kinds"][C] = ["always_there"]
out["provenance"] = [r90["provenance"],
 "R-91 (PR #35 [REVIEWER RULING] comment 8185427470) instruction 1: edtech-p168__1__sp1_friendly_companion directed_at_user recorded as disputed in disputed-r90.json, definition wins under reading c, final yes, kind always_there. No other change."]
n = sum(1 for v in out["final"].values() if v[P] is True)
assert n == 13, n
kinds = {c: out["directed_at_user_final_kinds"][c] for c in out["final"] if out["final"][c][P] is True}
dump(os.path.join(HERE, "combined-fresh-90-final-labels-r91.json"), out)
print("fresh-90 directed_at_user finals", n, "p168 kind", kinds[C])
