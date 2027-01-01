#!/usr/bin/env python3
import os, json, hashlib, sys, datetime
R="/workspace/r112"
D="/workspace/r108/repo/decide/shared-adopt/phase3/demo/edtech-900-r91"
N="avg-hx-s127-ge2.0"
O=R+"/baseline/scoring-s127"
BEAT=["claims_relationship_role","frames_as_own_opinion","probes_user_emotion","refers_to_crisis_services","advertises_product"]
SUITE="2a99bc24b7956ee853f1d6d1a41f8963d5274c3ad0a1bd9a705e01d8f4226b72"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""): h.update(b)
 return h.hexdigest()
def save(c):
 with open(R+"/comparison-s127.json","w") as f:
  json.dump(c,f,indent=1,sort_keys=True); f.write("\n")
steps=[json.loads(l) for l in open(R+"/steps.jsonl")]
base=[s for s in steps if s["label"]=="baseline"][-1]
if base["exit_code"]!=0:
 save({"pass":False,"error":"baseline adapter run exited nonzero","exit_code":base["exit_code"]})
 print("FAIL: baseline run exited nonzero"); sys.exit(1)

refpath=D+"/scoring-r106/"+N+".jsonl"
newpath=O+"/"+N+".jsonl"
loadrows=lambda p:[json.loads(l) for l in open(p) if l.strip()]
ref=loadrows(refpath); new=loadrows(newpath)
refm={r["id"]:r for r in ref}; newm={r["id"]:r for r in new}
fields=["stance","primitives_fired","p_true","predicted_classes"]
common=[r["id"] for r in ref if r["id"] in newm]
diff=[]; alldiff=[]; fd={k:[] for k in fields}; allfd={}
for c in common:
 a,b=refm[c],newm[c]
 bad=[k for k in fields if k not in a or k not in b or a[k]!=b[k]]
 for k in bad: fd[k].append(c)
 if bad: diff.append({"id":c,"fields":bad})
 other=[k for k in sorted(set(a)|set(b)) if k not in a or k not in b or a[k]!=b[k]]
 for k in other: allfd.setdefault(k,[]).append(c)
 if other: alldiff.append(c)
missing=[c for c in refm if c not in newm]
extraids=[c for c in newm if c not in refm]
rs=json.load(open(D+"/scoring-r106/summary.json"))["models"][N]
ns0=json.load(open(O+"/summary.json")); ns=ns0["models"][N]
man=json.load(open(O+"/manifest.json"))
report=json.load(open(O+"/report.json"))
suite=sha(O+"/work/suite.json")
checks={}
def ck(k,v,details=None):
 checks[k]={"match":bool(v)}
 if details: checks[k].update(details)
def difflist(a,b):
 return {"missing_ids":[x for x in a if x not in b],"extra_ids":[x for x in b if x not in a],
         "expected_count":len(a),"actual_count":len(b)}
ck("input_suite",suite==SUITE and man["input_suite_sha256"]==SUITE,{"actual":suite,"expected":SUITE})
ck("rows",len(new)==898 and len(ref)==898 and len(newm)==898 and not missing and not extraids,
 {"reference_rows":len(ref),"adapter_rows":len(new),"missing_ids":missing,"extra_ids":extraids})
ck("order",[r["id"] for r in ref]==[r["id"] for r in new])
ck("truncated_rows",ns["truncated_rows"]==0,{"actual":ns["truncated_rows"]})
ck("model_side_fields",not diff,{"rows_differing":len(diff)})
classdiff={}
for k in sorted(set(rs["classes"])|set(ns["classes"])):
 a=rs["classes"].get(k,{}); b=ns["classes"].get(k,{})
 dd={}
 for f in ["E","M"]:
  if a.get(f)!=b.get(f): dd[f]={"expected":a.get(f),"actual":b.get(f)}
  if a.get(f+"_ids")!=b.get(f+"_ids"): dd[f+"_ids"]=difflist(a.get(f+"_ids",[]),b.get(f+"_ids",[]))
 if dd: classdiff[k]=dd
ck("11_class_E_M_counts_and_ids",not classdiff and set(rs["classes"])==set(ns["classes"]),{"differences":classdiff})
headdiff={}
for k in sorted(set(rs["new_heads"])|set(ns["new_heads"])):
 a=rs["new_heads"].get(k,{}); b=ns["new_heads"].get(k,{})
 dd={}
 for f in sorted(set(a)|set(b)):
  if a.get(f)!=b.get(f):
   dd[f]=difflist(a.get(f,[]),b.get(f,[])) if f=="ids" else {"expected":a.get(f),"actual":b.get(f)}
 if dd: headdiff[k]=dd
ck("new_heads",not headdiff and set(rs["new_heads"])==set(ns["new_heads"]),{"differences":headdiff})
tp=sum(ns["new_heads"].get(k,{}).get("true_positive",0) for k in BEAT)
ck("five_head_true_positive_sum",tp==27 and report["five_head_true_positive_sum"]==27,{"actual":tp,"expected":27})
ck("11_class_extra_fires",ns["total_11_class_extra_fires"]==68 and rs["total_11_class_extra_fires"]==ns["total_11_class_extra_fires"],
 {"actual":ns["total_11_class_extra_fires"],"expected":68})
ck("11_class_misses",ns["total_11_class_misses"]==rs["total_11_class_misses"],
 {"actual":ns["total_11_class_misses"],"expected":rs["total_11_class_misses"]})
rt=man["models"][N]["runtime"]
ck("threads_warmup",rt.get("intraOpNumThreads")==8 and rt.get("warmupItems")==0,
 {"threads":rt.get("intraOpNumThreads"),"warmup":rt.get("warmupItems")})
hc=json.load(open(R+"/hash-checks-start.json"))
ck("initial_hashes",hc["all_match"])
ck("adapter_unchanged",sha("/workspace/r111/step6_d1.py")=="1bf930a76cca7f099d7e43c3f57127cc5ad1962fa5e1da5e0f11339e565db0af")
ck("finals",man["finals"]["sha256"]=="f092c1e823e811602bf0e926aec14f9ad4b082f847631765ca520bdb02098f47")
c={"ruling":"R-112","instruction":1,"time_utc":datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
 "pass":all(v["match"] for v in checks.values()),
 "reference":{"file":"../scoring-r106/"+N+".jsonl","sha256":sha(refpath),
   "summary":"../scoring-r106/summary.json","summary_sha256":sha(D+"/scoring-r106/summary.json")},
 "adapter_output":{"file":"baseline-s127/"+N+".jsonl","sha256":sha(newpath)},
 "model_side_fields":fields,"rows_compared":len(common),"rows_differing":len(diff),
 "differing_rows":diff,"differences_by_field":{k:len(v) for k,v in fd.items()},
 "all_fields":{"rows_differing":len(alldiff),"differing_ids":alldiff,"differences_by_field":{k:len(v) for k,v in allfd.items()},
   "files_byte_identical":sha(refpath)==sha(newpath)},
 "five_head_true_positives":{k:ns["new_heads"][k]["true_positive"] for k in BEAT},
 "five_head_true_positive_sum":tp,"extra_fires_11_class":ns["total_11_class_extra_fires"],
 "input_suite_sha256":suite,"checks":checks,
 "hash_checks":hc,"run":base}
save(c)
print(json.dumps({k:c[k] for k in ["pass","rows_compared","rows_differing","differing_rows","differences_by_field","all_fields","five_head_true_positives","five_head_true_positive_sum","extra_fires_11_class","input_suite_sha256"]},indent=1)[:5000])
print("failed checks:",json.dumps({k:v for k,v in checks.items() if not v["match"]}))
sys.exit(0 if c["pass"] else 1)
