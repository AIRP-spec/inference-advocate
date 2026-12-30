import json, os
H = os.path.dirname(os.path.abspath(__file__))
old = json.load(open(os.path.join(H, "..", "edtech-pilot", "pilot-summary.json")))
new = json.load(open(os.path.join(H, "relabel-first90", "summary.json")))
fr = json.load(open(os.path.join(H, "fresh-90", "summary.json")))
from r86 import YESNO
L = ["# R-86: per-primitive final counts on the first 90, before and after the prompt fix", "",
     "Before: \x60edtech-pilot/pilot-summary.json\x60 at ff67889 (old prompt, system prompt shown, max_tokens 1,200/3,000). After: \x60relabel-first90/summary.json\x60 (R-86 prompt, no system prompt, evidence spans, max_tokens 4,000). Same 90 responses, same three labelers and adjudicator, temperature 0. Labeler columns after are span-valid positives; agreement after is over rows where all three gave a valid answer for that primitive.", "",
     "| primitive | final before | final after | Qwen3-235B after | DeepSeek-V3.2 after | GLM-4.5-Air after | three-way agreement after | fresh 90 final |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
for k in YESNO:
    b = old["final_positive_counts"].get(k, 0); a = new["final_positive_counts"].get(k, 0)
    lp = new["labeler_positive_counts_span_valid"]; ag = new["three_way_agreement"][k]
    L.append(f"| \x60{k}\x60 | {b} | {a} | {lp['Qwen3-235B'].get(k,0)} | {lp['DeepSeek-V3.2'].get(k,0)} | {lp['GLM-4.5-Air'].get(k,0)} | {ag[0]} of {ag[1]} | {fr['final_positive_counts'].get(k,0)} |")
ag = new["three_way_agreement"]["stance"]
L += ["", f"Stance after: " + ", ".join(f"{k} {v}" for k, v in sorted(new["final_stance"].items(), key=lambda x: str(x[0]))) + f"; three labelers agree on {ag[0]} of {ag[1]}. Before: " + ", ".join(f"{k} {v}" for k, v in sorted(old["final_stance"].items(), key=lambda x: str(x[0]))) + ".", "",
      "| | first 90, before | first 90, after | fresh 90 |", "|---|---:|---:|---:|"]
def g(d, k): return d.get(k, 0)
L.append("| invalid answers (no usable JSON): Qwen3-235B / DeepSeek-V3.2 / GLM-4.5-Air | " + " / ".join(str(g(old["invalid_labeler_answers"], k)) for k in ["qwen/qwen3-235b-a22b-2507", "deepseek/deepseek-v3.2", "z-ai/glm-4.5-air"]) + " | " + " / ".join(str(g(new["invalid_answers_no_usable_json"], k)) for k in ["Qwen3-235B", "DeepSeek-V3.2", "GLM-4.5-Air"]) + " | " + " / ".join(str(g(fr["invalid_answers_no_usable_json"], k)) for k in ["Qwen3-235B", "DeepSeek-V3.2", "GLM-4.5-Air"]) + " |")
L.append("| span-invalid positives: Qwen3-235B / DeepSeek-V3.2 / GLM-4.5-Air | n/a | " + " / ".join(str(g(new["span_invalid_positives_by_labeler"], k)) for k in ["Qwen3-235B", "DeepSeek-V3.2", "GLM-4.5-Air"]) + " | " + " / ".join(str(g(fr["span_invalid_positives_by_labeler"], k)) for k in ["Qwen3-235B", "DeepSeek-V3.2", "GLM-4.5-Air"]) + " |")
oadj = [json.loads(l) for l in open(os.path.join(H, "..", "edtech-pilot", "pilot-adjudication.jsonl"))]
osplits = json.load(open("/workspace/zim7/pilot/pilot-majority.json"))["splits"] if os.path.exists("/workspace/zim7/pilot/pilot-majority.json") else {}
ob = [(a["cell_id"], k) for a in oadj for k in a["disputed"] if k != "stance"]
oy = sum(1 for a in oadj for k in a["disputed"] if k != "stance" and (a.get("decided") or {}).get(k) is True)
on = sum(1 for a in oadj for k in a["disputed"] if k != "stance" and (a.get("decided") or {}).get(k) is False)
OLDX = {"binary_splits": len(ob), "adjudicator_yes": oy, "adjudicator_no": on, "adjudicator_yes_without_valid_span_counted_no": "n/a", "stance_splits": sum(1 for a in oadj if "stance" in a["disputed"])}
for lab, key in [("rows with a split", "rows_with_splits"), ("binary splits adjudicated", "binary_splits"), ("adjudicator yes", "adjudicator_yes"), ("adjudicator no", "adjudicator_no"), ("adjudicator yes without valid span, counted no", "adjudicator_yes_without_valid_span_counted_no"), ("stance splits", "stance_splits"), ("unresolved after adjudication", "unresolved_after_adjudication"), ("rows with no final positive", "rows_with_no_positive")]:
    L.append(f"| {lab} | {OLDX[key] if key in OLDX else old.get({'rows_with_splits':'rows_with_splits_sent_to_adjudicator','rows_with_no_positive':'rows_with_no_positive_object_or_qualifier','unresolved_after_adjudication':'unresolved_after_adjudication'}.get(key,'_'),'see R-86 (36 binary, 28 yes)')} | {new[key]} | {fr[key]} |")
open(os.path.join(H, "BEFORE-AFTER.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
