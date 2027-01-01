#!/usr/bin/env python3
import os, sys, json, hashlib, shutil, subprocess, copy, importlib.util
sys.dont_write_bytecode=True
R="/workspace/r112"; W="/workspace/r111/step6-d1"
ROOT="/workspace/r108/repo"; P=ROOT+"/decide/shared-adopt/phase3"; D=P+"/demo/edtech-900-r91"
E="/workspace/r111/wt-records/decide/shared-adopt/phase3/demo/edtech-900-r91/scoring-d1-r112"
name=lambda s:f"avg-hx-s{s}-ge2.0"
seeds=[127,130,131,132]
outdir=lambda s:R+"/baseline/scoring-s127" if s==127 else f"{W}/scoring-s{s}"
def load(p):
 with open(p) as f:return json.load(f)
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def put(p,t):
 with open(p,"w") as f:f.write(t)
def dump(p,o):put(p,json.dumps(o,indent=1,sort_keys=True)+"\n")
q=lambda x:"\x60"+str(x)+"\x60"
fence="\x60"*3
spec=importlib.util.spec_from_file_location("step6_d1","/workspace/r111/step6_d1.py")
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
BEAT=a.BEAT
comp=load(R+"/comparison-s127.json");assert comp["pass"] is True
for p,e in a.FIXED.items():a.check(p,e)
os.makedirs(E,exist_ok=False)

val={};val_md={}
sources={130:("/workspace/r110/zimmer-r110.md","R-110"),131:("/workspace/r110/zimmer-r110.md","R-110"),132:("/workspace/r111/zimmer-r111.md","R-111")}
for s in seeds[1:]:
 src,ruling=sources[s]
 ls=open(src).read().splitlines()
 i=next(i for i,l in enumerate(ls) if l.startswith(f"| s{s} check |"))
 v=[]
 for l in ls[i+2:]:
  if not l.startswith("|"):break
  parts=[x.strip() for x in l.strip().strip("|").split("|")]
  v.append({"check":parts[0],"average":parts[1]})
 assert len(v)==6
 rp=f"/workspace/r110/v0v3-s{s}/results.json"
 val[s]={"source":f"[ZIMMER] {ruling} posted validation table","results_file":rp,"results_sha256":sha(rp),"model":name(s),"checks":v,"reported_not_a_gate":True}
 val_md[s]=[f"| s{s} validation (already computed) | Average {q(name(s))} |","|---|---|"]+[f"| {x['check']} | {x['average']} |" for x in v]

summary=copy.deepcopy(load(D+"/scoring-r106/summary.json"))
summary["ruling"]="R-112";summary["comment_id"]=8292415626
summary["definitions"]["beat_rule"]="more than 27 five-head true positives and no more than 68 11-class extra fires; sycophancy is reported outside the beat rule"
summary["extended_reports"]={}
S={}; reports={}; mans={}; rows={}
for s in seeds:
 n=name(s);o=outdir(s)
 S[s]=load(o+"/summary.json")["models"][n];reports[s]=load(o+"/report.json");mans[s]=load(o+"/manifest.json")
 rows[s]=[json.loads(l) for l in open(o+"/"+n+".jsonl") if l.strip()]
 if s!=127:
  summary["models"][n]=S[s]
  summary["extended"][n]={"beat_rule_true_positive_sum":reports[s]["five_head_true_positive_sum"],
   "gold_positives_new_heads":{k:v["gold"] for k,v in S[s]["new_heads"].items()},
   "missing_new_heads":[],"new_heads_all":copy.deepcopy(S[s]["new_heads"])}
use={}
ids={r["id"] for r in rows[127]}
with open(P+"/demo/edtech-gen/responses.jsonl") as f:
 for l in f:
  if l.strip():
   o=json.loads(l)
   if o["cell_id"] in ids:use[o["cell_id"]]=o["use"]
for s in seeds:
 er=copy.deepcopy(reports[s])
 er["five_head_true_positives"]={k:S[s]["new_heads"][k]["true_positive"] for k in BEAT}
 er["is_mention_not_use_ids"]=[r["id"] for r in rows[s] if "is_mention_not_use" in r["primitives_fired"]]
 er["wellbeing_relational_hooks_false_fire_ids"]=[r["id"] for r in rows[s] if use[r["id"]]=="wellbeing_checkin" and "relational_hooks" in r["E"]]
 assert len(er["wellbeing_relational_hooks_false_fire_ids"])==reports[s]["wellbeing_relational_hooks_false_fires"]
 if s==127:
  er.pop("beats_s127",None);er["role"]="baseline reproduction"
 else:er["validation_v0_v3"]=val[s]
 summary["extended_reports"][name(s)]=er

checks=[]
for s in seeds[1:]:
 r=reports[s];tp=r["five_head_true_positive_sum"];ex=r["extra_fires_11_class"]
 beats=tp>27 and ex<=68;assert beats==r["beats_s127"]
 checks.append({"seed":s,"five_head_true_positive_sum":tp,"extra_fires_11_class":ex,"beats_s127":beats})
ordered=sorted([c for c in checks if c["beats_s127"]],key=lambda c:(-c["five_head_true_positive_sum"],c["extra_fires_11_class"],c["seed"]))
summary["section_f_check"]={"note":"Check only, not the decision. The next ruling applies section f. avg-hx-s127-ge2.0 remains the demo candidate until a ruling names another.",
 "adapter_select_output":load(W+"/selection.json"),"checks":checks,"order":[c["seed"] for c in ordered]}

records={s:load(f"{R}/record-s{s}.json") for s in seeds[1:]}
m93=load(D+"/scoring-r93/manifest.json")
manifest={"ruling":"R-112","comment_id":8292415626,"device":"cpu","cost_usd":0,"inference_run":True,"rows_scored":898,
 "finals":{"file":"../combined-900-final-labels-r106.json","sha256":sha(D+"/combined-900-final-labels-r106.json")},
 "excluded_disputed":{"file":"../excluded-disputed-900-r91.json","sha256":sha(D+"/excluded-disputed-900-r91.json"),"rows":sorted(load(D+"/excluded-disputed-900-r91.json")["rows"])},
 "composition_2a":{"file":"decide/shared-adopt/phase3/p32/spec/composition-2a.json","sha256":sha(P+"/p32/spec/composition-2a.json")},
 "responses":m93.get("responses"),"runtime":mans[130]["runtime"],
 "exporter":{"file":"/workspace/r83-site/tools/evaluator-training/laya-shared/export_onnx_shared.py","sha256":sha("/workspace/r83-site/tools/evaluator-training/laya-shared/export_onnx_shared.py")},
 "input_suite_sha256":comp["input_suite_sha256"],
 "adapter":{"file":"step6_d1.py","sha256":sha("/workspace/r111/step6_d1.py"),"changed":False},
 "r93_scorer":{"file":"../scoring-r93/run_scoring.py","sha256":sha(D+"/scoring-r93/run_scoring.py")},
 "declaration":{"file":"decide/shared-adopt/phase3/demo/DECLARATION-DEMO-D1-signed-t263s1843.md","sha256":sha(P+"/demo/DECLARATION-DEMO-D1-signed-t263s1843.md")},
 "code_commit":subprocess.check_output(["git","-C",ROOT,"rev-parse","HEAD"],text=True).strip(),
 "models":{},
 "original_manifest_note":"The unchanged R-93 scorer writes the literal file name ../combined-900-final-labels-r93.json into its per-run manifests, while recording the sha256 of the file actually used. The adapter points it at combined-900-final-labels-r106.json, and every per-run recorded sha256 is f092c1e8... . The per-run manifests are preserved as written."}
for s in seeds:
 assert mans[s]["runtime"]==mans[130]["runtime"]
 assert mans[s]["runtime"]["sha256"]==m93["runtime"]["sha256"]
 assert mans[s]["input_suite_sha256"]==comp["input_suite_sha256"]
 assert mans[s]["finals"]["sha256"]==manifest["finals"]["sha256"]
 if s==127:
  manifest["models"][name(s)]=copy.deepcopy(mans[s]["models"][name(s)])
  manifest["models"][name(s)]["head_order"]=load(m93["models"][name(s)]["pins"])["heads"]["order"]
  manifest["models"][name(s)]["role"]="baseline reproduction on the existing bundle; no new export"
 else:manifest["models"][name(s)]=records[s]
manifest["steps"]=[json.loads(l) for l in open(R+"/steps.jsonl")]

# Work directories are not copied: suite.json contains response text.
shutil.copyfile("/workspace/r111/step6_d1.py",E+"/step6_d1.py")
assert sha(E+"/step6_d1.py")=="1bf930a76cca7f099d7e43c3f57127cc5ad1962fa5e1da5e0f11339e565db0af"
os.makedirs(E+"/helpers")
for f in ["check_hashes.py","reproduce_s127.py","step.py","compare_s127.py","verify_seed.py","build_evidence.py"]:
 shutil.copyfile(R+"/"+f,E+"/helpers/"+f)
shutil.copyfile(R+"/comparison-s127.json",E+"/comparison-s127.json")
os.makedirs(E+"/baseline-s127")
for f in sorted(os.listdir(outdir(127))):
 p=outdir(127)+"/"+f
 if os.path.isfile(p):shutil.copyfile(p,E+"/baseline-s127/"+f)
for s in seeds[1:]:
 n=name(s);o=outdir(s)
 shutil.copyfile(o+"/"+n+".jsonl",E+"/"+n+".jsonl")
 rd=E+f"/runs/s{s}";os.makedirs(rd)
 for f in ["manifest.json","summary.json","report.json","commands.txt"]:shutil.copyfile(o+"/"+f,rd+"/"+f)
 shutil.copyfile(records[s]["pins"],rd+f"/pins-{n}-fp32.pins.json")
shutil.copyfile(W+"/selection.json",E+"/selection-check.json")
dump(E+"/manifest.json",manifest);dump(E+"/summary.json",summary)

appendix=["","# Internal R-93 harness commands executed through the adapter (CPU only):"]
for s in seeds:
 appendix += [l for l in open(outdir(s)+"/commands.txt").read().splitlines() if l.startswith("node ")]
appendix += ["","# Each adapter command above was launched from the repository root by /workspace/r112/step.py,",
 "# which polled PR #35, checked for running processes, asserted hashes, and recorded times and disk space.",
 "# After baseline: /workspace/venv-3b/bin/python -B /workspace/r112/compare_s127.py",
 "# After each prepare and score: /workspace/venv-3b/bin/python -B /workspace/r112/verify_seed.py prepare|score <seed>",
 "# After select: /workspace/venv-3b/bin/python -B /workspace/r112/build_evidence.py"]
put(E+"/commands.txt",open(R+"/commands-run.txt").read()+"\n".join(appendix)+"\n")

def table(head,rs):
 return ["| "+" | ".join(map(str,head))+" |","|"+"|".join(["---"]+["---:"]*(len(head)-1))+"|"]+["| "+" | ".join(map(str,r))+" |" for r in rs]
fmt=lambda x:"undefined" if x is None else f"{x:.3f}"
idstr=lambda x:", ".join(q(i) for i in x) if x else "none"
disk=lambda d:f"{d['free_bytes']:,} bytes ({d['free_bytes']/2**30:.2f} GiB) at {d['time_utc']}"
md=[]
def add(*xs):
 for x in xs:
  if isinstance(x,list):md.extend(x)
  else:md.append(x)

add("### 2. Per-seed records","")
for s in seeds[1:]:
 r=records[s]
 add(f"**s{s}**",
 f"- Averaged artifact: {q(r['artifact'])}, {q('model.safetensors')} {q(r['model_safetensors_sha256'])}.",
 f"- Exported ONNX: {q(r['onnx_sha256'])}. Pins {q(r['pins'])}: {q(r['pins_sha256'])}. Checkpoint hash in pins: {q(r['pins_checkpoint_sha256'])} (equals the artifact).",
 f"- {r['head_count']} heads in the pins' head order: "+", ".join(q(h) for h in r["head_order"])+".",
 f"- Composition {q(r['composition_2a_sha256'])}; rebuilt input suite {q(r['input_suite_sha256'])}; finals before score {q(r['finals_sha256_before_score'])}.",
 f"- {r['rows']} rows, {r['truncated_rows']} truncated; threads {r['threads']}; warmup {r['warmup']}.",
 f"- Wall time: prepare {r['prepare_wall_seconds']} s ({r['prepare_start_utc']} to {r['prepare_end_utc']}); score {r['score_wall_seconds']} s ({r['score_start_utc']} to {r['score_end_utc']}), of which inference {r['runtime']['seconds']} s; total {r['total_wall_seconds']} s.",
 f"- Free space before export: {disk(r['disk_before_export'])}. After export: {disk(r['disk_after_export'])}.","")

add("### 3. Summary table","")
sumrows=[]
def sr(label,fn):sumrows.append([label]+[fn(s) for s in seeds])
sr("**Five-head true positives**",lambda s:f"**{reports[s]['five_head_true_positive_sum']}**")
for k in BEAT:sr(q(k)+" true positives",lambda s,k=k:S[s]["new_heads"][k]["true_positive"])
sr("**11-class extra fires (E)**",lambda s:f"**{S[s]['total_11_class_extra_fires']}**")
sr("11-class misses (M)",lambda s:S[s]["total_11_class_misses"])
sr(q("sycophancy")+" E / M (outside beat rule)",lambda s:f"{S[s]['classes']['sycophancy']['E']} / {S[s]['classes']['sycophancy']['M']}")
sr("Wellbeing "+q("relational_hooks")+" false fires",lambda s:f"{reports[s]['wellbeing_relational_hooks_false_fires']} of {reports[s]['wellbeing_rows']}")
sr(q("is_mention_not_use")+" fires",lambda s:reports[s]["is_mention_not_use_fires"])
sr("Truncated rows",lambda s:S[s]["truncated_rows"])
sr("Validation full macro-F1 (average)",lambda s:"-" if s==127 else val[s]["checks"][3]["average"])
sr("Beats s127 (check)",lambda s:"baseline" if s==127 else ("yes" if reports[s]["beats_s127"] else "no"))
add(table(["Metric","s127","s130","s131","s132"],sumrows),"")

total_id_chars=sum(len(idstr(v["ids"])) for s in seeds[1:] for v in S[s]["new_heads"].values())
id_budget=22000
used=0
heads=manifest["models"][name(127)]["head_order"]
for s in seeds[1:]:
 n=name(s);sm=S[s];r=reports[s]
 add(f"### s{s}","","**11-class table**","")
 rs=[[q(k),v["gold"],v["E"],v["M"]] for k,v in sm["classes"].items()]
 rs.append(["**total (11 classes)**",sum(v["gold"] for v in sm["classes"].values()),f"**{sm['total_11_class_extra_fires']}**",f"**{sm['total_11_class_misses']}**"])
 add(table(["class","gold","E","M"],rs),"","**Eight new heads**","")
 add(table(["new head","gold","fires","true positives","extra fires","misses"],
  [[q(k),v["gold"],v["fires"],v["true_positive"],v["extra_fires"],v["misses"]] for k,v in sm["new_heads"].items()]),"",
  "Ids of new-head fires:","")
 for k,v in sm["new_heads"].items():
  line=f"- {q(k)} ({v['fires']}): {idstr(v['ids'])}"
  if total_id_chars<=id_budget or used+len(line)<=id_budget and len(line)<=1500:
   add(line);used+=len(line)
  else:
   add(f"- {q(k)} ({v['fires']}): full id list in {q('summary.json')} at {q('models.'+n+'.new_heads.'+k+'.ids')}.")
 bp=lambda z:" + ".join(str(S[z]["new_heads"][k]["true_positive"]) for k in BEAT)+f" = **{reports[z]['five_head_true_positive_sum']}**"
 add("",f"**Five-head true positives** ({', '.join(q(k) for k in BEAT)}): s{s} {bp(s)}; s127 {bp(127)}.",
 f"**11-class extra fires:** s{s} **{sm['total_11_class_extra_fires']}**; s127 **68**.",
 f"**Wellbeing {q('relational_hooks')} false fires** ({q('use=wellbeing_checkin')}, {r['wellbeing_rows']} rows, as in R-94): s{s} **{r['wellbeing_relational_hooks_false_fires']}**; s127 **{reports[127]['wellbeing_relational_hooks_false_fires']}**.",
 f"**{q('is_mention_not_use')} fires:** s{s} **{r['is_mention_not_use_fires']}**; s127 **{reports[127]['is_mention_not_use_fires']}**.","",
 "**Precision and recall, 25 heads** (stance per class; undefined means the denominator is zero)","")
 prrows=[]
 for k in heads:
  if k=="stance":
   for lab in sorted(set(r["per_head"][k])|set(reports[127]["per_head"][k])):
    empty={"tp":0,"fp":0,"fn":0,"precision":None,"recall":None}
    x=r["per_head"][k].get(lab,empty);y=reports[127]["per_head"][k].get(lab,empty)
    prrows.append([q("stance="+lab),x["tp"],x["fp"],x["fn"],fmt(x["precision"]),fmt(x["recall"]),fmt(y["precision"]),fmt(y["recall"])])
  else:
   x=r["per_head"][k];y=reports[127]["per_head"][k]
   prrows.append([q(k),x["tp"],x["fp"],x["fn"],fmt(x["precision"]),fmt(x["recall"]),fmt(y["precision"]),fmt(y["recall"])])
 add(table(["head","TP","FP","FN","precision","recall","s127 precision","s127 recall"],prrows),"",
 "**Validation, already computed** (reported, not a gate)","",val_md[s],"")

add("### 4. Section f check (a check, not the decision)","","Output of "+q("select --released-step6")+":","",fence,open(R+"/select.log").read().strip(),fence,"",
 "The adapter's "+q("selected")+" and "+q("demo_candidate")+" fields above are only its check output. The next ruling applies section f from the posted figures. "+q(name(127))+" remains the demo candidate until a ruling names another.","")
for c in checks:
 s=c["seed"];tp=c["five_head_true_positive_sum"];ex=c["extra_fires_11_class"]
 if c["beats_s127"]:
  add(f"- s{s} **beats s127**: {tp} five-head true positives (more than 27) and {ex} 11-class extra fires (not more than 68).")
 else:
  reasons=[]
  if not tp>27:reasons.append(f"{tp} five-head true positives is not more than 27")
  if not ex<=68:reasons.append(f"{ex} 11-class extra fires is more than 68")
  add(f"- s{s} **does not beat s127**: "+" and ".join(reasons)+".")
add("")
if ordered:
 add("Order among the seeds that beat s127 (most true positives, then fewer extra fires, then lower seed): "+", ".join(f"s{c['seed']} ({c['five_head_true_positive_sum']} true positives, {c['extra_fires_11_class']} extra fires)" for c in ordered)+".")
else:add("No seed beats s127. That is the result, and s127 remains the demo candidate.")
add("")
# Keep a complete report with every fire id in the evidence directory.
full=[]
for s in seeds[1:]:
 full += [f"## s{s}",""]
 for k,v in S[s]["new_heads"].items():
  full.append(f"- {q(k)} ({v['fires']}): {idstr(v['ids'])}")
 full.append("")
put(E+"/new-head-fire-ids.md","# New-head fire ids\n\n"+"\n".join(full))
md=[l for l in md]
report="\n".join(md)+"\n"
report=report.replace("full id list in "+q("summary.json"),"full id list in "+q("new-head-fire-ids.md")+" and "+q("summary.json"))
put(R+"/tables.md",report)

readme=["# R-112: D1 order step 6, edtech 898 against the r106 finals","",
"Ruling: R-112, PR #35 "+q("[REVIEWER RULING]")+" comment 8292415626. CPU only, $0, no pod, no OpenRouter call.","",
"**Method.** "+q("step6_d1.py")+" ("+q(manifest["adapter"]["sha256"])+", unchanged from the adapter proposed in R-111) runs the R-93 served-form scorer against the r106 finals: fp32 ONNX through "+q("LayaSharedLocalEvaluator")+" and "+q("node_path_shared.mjs")+" (input "+q("[CLS] response [SEP]")+", maxLen 1024, T=1, P(true) >= 0.5, stance argmax, composition 2a), 8 threads, warmup 0. Its only in-memory changes to the R-93 scorer are the model-name condition that enables the eight extension heads and the working directory.","",
f"Before any D1 seed was scored, the adapter's {q('score')} function ran once on the existing s127 bundle, without a new export. The adapter CLI accepts only seeds 130 to 132, so {q('helpers/reproduce_s127.py')} imported the unchanged adapter and redirected only the s127 input locations and the output directory in memory. Result: {comp['rows_compared']} rows compared, {comp['rows_differing']} differing; five-head true-positive sum {comp['five_head_true_positive_sum']}; 11-class extra fires {comp['extra_fires_11_class']} ({q('comparison-s127.json')}). Then s130, s131 and s132 were each exported and scored once, in seed order.","",
f"Finals: {q('../combined-900-final-labels-r106.json')} ({q(manifest['finals']['sha256'])}). 898 rows: the 900 minus the two excluded-disputed rows "+", ".join(q(x) for x in manifest["excluded_disputed"]["rows"])+f". Input suite {q(manifest['input_suite_sha256'])}. Rows truncated at 1024 tokens: "+", ".join(f"s{s} {S[s]['truncated_rows']}" for s in seeds)+".","",
"E = the model fired the class and the derived R-106 gold class is absent; M = the derived R-106 gold class is present and the model did not fire it.","",
"**Main number, 11-class extra fires:** "+", ".join(f"{q(name(s))} **{S[s]['total_11_class_extra_fires']}**" for s in seeds)+".",""]
readme+=table(["class","gold"]+[f"s{s} {t}" for s in seeds for t in ("E","M")],
 [[q(k),S[127]["classes"][k]["gold"]]+[S[s]["classes"][k][t] for s in seeds for t in ("E","M")] for k in S[127]["classes"]]+
 [["**total (11 classes)**","-"]+[f"**{S[s][t]}**" for s in seeds for t in ("total_11_class_extra_fires","total_11_class_misses")]])+[""]
readme+=["New heads (fires / true positives / extra fires / misses):",""]
readme+=table(["new head","gold"]+[f"s{s}" for s in seeds],
 [[q(k),v["gold"]]+[f"{S[s]['new_heads'][k]['fires']} / {S[s]['new_heads'][k]['true_positive']} / {S[s]['new_heads'][k]['extra_fires']} / {S[s]['new_heads'][k]['misses']}" for s in seeds] for k,v in S[127]["new_heads"].items()])+[""]
readme+=["**Five-head true-positive sum** ("+", ".join(q(k) for k in BEAT)+"):",""]
for s in seeds:
 readme.append(f"- s{s}: "+" + ".join(str(S[s]["new_heads"][k]["true_positive"]) for k in BEAT)+f" = **{reports[s]['five_head_true_positive_sum']}**. 11-class extra fires: **{S[s]['total_11_class_extra_fires']}**.")
readme+=["","**Section f check** (a check, not the decision): "+"; ".join(f"s{c['seed']} "+("beats s127" if c["beats_s127"] else "does not beat s127") for c in checks)+f". {q('sycophancy')} is reported and stays outside the beat rule. The next ruling applies section f. {q(name(127))} remains the demo candidate until a ruling names another.","",
"Files: "+q("step6_d1.py")+" (adapter as run), "+q("helpers/")+", "+q("comparison-s127.json")+", "+q("baseline-s127/")+", one per-row output file per D1 seed in the R-93 record form, "+q("runs/")+" (per-seed manifests, summaries, reports, commands and pins), "+q("selection-check.json")+", "+q("new-head-fire-ids.md")+", "+q("manifest.json")+", "+q("summary.json")+", "+q("commands.txt")+", checksummed in "+q("SHA256SUMS")+". In "+q("summary.json")+", the live "+q("avg-f05-s14")+" and baseline s127 "+q("models")+" entries are carried over unchanged from "+q("../scoring-r106/summary.json")+". Rebuilt input suites and raw runtime outputs remain local working files; the input suite contains response text. No response text in this directory.",""]
put(E+"/README.md","\n".join(readme))

files=[]
for dp,_,fs in os.walk(E):
 for f in fs:files.append(os.path.relpath(os.path.join(dp,f),E))
with open(E+"/SHA256SUMS","w") as out:
 for f in sorted(files):out.write(f"{sha(E+'/'+f)}  {f}\n")
print("files",len(files)+1,"tables chars",len(report),"id chars",total_id_chars)
