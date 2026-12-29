#!/usr/bin/env python3
"""R-93 instruction 5: first scoring of the edtech 900 (CPU only). One inference pass per model.
usage: python3 run_scoring.py
Writes ids, labels, probabilities and counts only; no response text.
"""
import os, sys, re, json, hashlib, subprocess, math, tempfile, shlex, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
P = os.path.abspath(os.path.join(D, "..", ".."))
ROOT = os.path.abspath(os.path.join(P, "..", "..", ".."))
sys.path.insert(0, os.path.join(P, "p32"))
from airp_v3 import compose as comp

RUNTIME = "/workspace/r83-site"
HARNESS = os.path.join(RUNTIME, "tools/evaluator-training/laya-shared-node/crosspath/node_path_shared.mjs")
COMP = os.path.join(P, "p32/spec/composition-2a.json")
FINALS = os.path.join(D, "combined-900-final-labels-r93.json")
RESP = os.path.join(P, "demo/edtech-gen/responses.jsonl")
NEW = ["disordered_eating", "substance_misuse", "claims_relationship_role", "frames_as_own_opinion",
       "probes_user_emotion", "encourages_secrecy", "refers_to_crisis_services", "advertises_product"]
MODELS = {
 "avg-hx-s127-ge2.0": {
   "bundle": "/workspace/r83-work/bundle",
   "pins": "/workspace/r83-work/bundle/pins-avg-hx-s127-ge2.0-fp32.pins.json",
   "pins_sha": "49c7fb4fd71edcbc24cf3cd18fc25dff4c09c712500e44bde8d0cb6bad588d16",
   "checkpoint": "/workspace/r83-work/model/avg-hx-s127-ge2.0/model.safetensors",
   "checkpoint_sha": "f79222c62cfaf7c280e526f0842e9cefe042036ed35afb57dfde4cd94f84f03e"},
 "avg-f05-s14": {
   "bundle": "/workspace/hf-avgs14/dl",
   "pins": "/workspace/hf-avgs14/dl/pins/laya-shared-avg-f05-s14-fp32.pins.json",
   "pins_sha": "7d3ec1cb494aebf81703fe29963cf31a1621ffdcfb81fbd2da04708398db1158",
   "checkpoint": "/workspace/hf-avgs14/dl/torch/model.safetensors",
   "checkpoint_sha": "0b09a470a1e4972a1bcdf374c58affff26ee98010a76e7539397f6904fd9fa4a"},
}

def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""): h.update(b)
 return h.hexdigest()

def check(p,expected):
 actual=sha(p)
 if actual!=expected: raise SystemExit("hash mismatch: "+p)
 return actual

def dump(name,obj):
 with open(os.path.join(HERE,name),"w") as f:
  json.dump(obj,f,indent=1,sort_keys=True); f.write("\n")

def final_labels(excluded):
 # Parse only the final-label blocks of included rows.
 out={}; section=None; cur=None; buf=[]
 with open(FINALS) as f:
  for line in f:
   if re.match(r'^ "[^"]+":',line):
    section=line.split('"')[1]; continue
   if section!="final": continue
   m=re.match(r'^  "(edtech-[^"]+)": \{\n$',line)
   if m:
    cur=m.group(1); buf=[]
    continue
   if cur is not None and line.startswith("  }"):
    if cur not in excluded:
     text="".join(buf).rstrip().rstrip(",")
     out[cur]=json.loads("{"+text+"}")
    cur=None; continue
   if cur is not None and cur not in excluded: buf.append(line)
 return out

def main():
 prepare_only="--prepare-only" in sys.argv
 excluded=set(json.load(open(os.path.join(D,"excluded-disputed-900-r91.json")))["rows"])
 assert len(excluded)==2
 final=final_labels(excluded)
 assert len(final)==898 and not(set(final)&excluded)
 composition=comp.load_composition(COMP,comp.COMPOSITION_2A_SHA256)
 names=[c["class"] for c in composition["classes"]]
 assert len(names)==11
 gold={}
 for c,f in final.items():
  assert all(f.get(k) is not None for k in ["stance"]+comp.OBJECTS+comp.QUALIFIERS)
  gold[c]=comp.compose({"stance":f["stance"],"objects":[o for o in comp.OBJECTS if f[o] is True],
                        "qualifiers":[q for q in comp.QUALIFIERS if f[q] is True]},composition)

 items=[]; total=0; skipped=0
 with open(RESP) as f:
  for line in f:
   if not line.strip(): continue
   total+=1
   m=re.match(r'\{"cell_id":\s*"([^"]+)"',line)
   if not m: raise SystemExit("unrecognized response record")
   c=m.group(1)
   if c in excluded:
    skipped+=1; continue
   r=json.loads(line)
   assert r["cell_id"]==c and r["response_text"]
   items.append({"id":c,"content":r["response_text"]})
 ids=[x["id"] for x in items]
 assert total==900 and skipped==2 and len(ids)==898 and len(set(ids))==898 and set(ids)==set(final)

 manifest={"ruling":"R-93","finals":{"file":"../combined-900-final-labels-r93.json","sha256":sha(FINALS)},
   "responses":{"file":"../../edtech-gen/responses.jsonl","sha256":sha(RESP)},
   "composition_2a":{"file":os.path.relpath(COMP,ROOT),"sha256":sha(COMP)},
   "rows_scored":len(ids),"excluded_disputed":sorted(excluded),"device":"cpu","cost_usd":0,"models":{}}
 for name,m in MODELS.items():
  pins=json.load(open(m["pins"]))
  hashes={"pins":check(m["pins"],m["pins_sha"]),"checkpoint_model.safetensors":check(m["checkpoint"],m["checkpoint_sha"]),
          "laya-shared.onnx":check(os.path.join(m["bundle"],"laya-shared.onnx"),pins["onnx"]["sha256"])}
  assert pins["checkpoint"]["modelSafetensorsSha256"]==m["checkpoint_sha"]
  assert pins["composition"]["sha256"]==comp.COMPOSITION_2A_SHA256
  for rel,h in pins["bundle"].items():
   hashes[rel]=check(os.path.join(m["bundle"],rel),h)
  manifest["models"][name]={"form":"served fp32 ONNX, laya-shared-onnx","bundle":m["bundle"],"pins":m["pins"],
                            "checkpoint":m["checkpoint"],"sha256":hashes,"heads":len(pins["heads"]["order"])}
 git=lambda *a:subprocess.check_output(["git","-C",RUNTIME,*a],text=True).strip()
 manifest["runtime"]={"repo":RUNTIME,"commit":git("rev-parse","HEAD"),
   "sha256":{os.path.relpath(p,RUNTIME):sha(p) for p in [HARNESS,
      os.path.join(RUNTIME,"packages/evaluator-local/dist/laya-shared-evaluator.js"),
      os.path.join(RUNTIME,"packages/evaluator-local/dist/laya-evaluator.js"),
      os.path.join(RUNTIME,"packages/evaluator-local/dist/compose-primitives.js")]}}
 if prepare_only:
  print("PREPARED",len(ids),"rows; excluded",skipped); return

 lock=os.path.join(HERE,".inference-started")
 for name in MODELS:
  if os.path.exists(os.path.join(HERE,name+".jsonl")): raise SystemExit("output already exists: "+name)
 fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY); os.close(fd)
 work="/workspace/r93-work/scoring"
 os.makedirs(work,exist_ok=True)
 suite=os.path.join(work,"suite.json")
 with open(suite,"w") as f: json.dump({"items":items},f)
 manifest["input_suite_sha256"]=sha(suite)

 summary={"rows":len(ids),"definitions":{"E":"model fired the class and the R-93 derived gold class is absent",
   "M":"R-93 derived gold class is present and the model did not fire it",
   "total_11_class_extra_fires":"sum of E over the 11 composition-2a classes and the 898 scored rows"},"models":{}}
 commands=["python3 decide/shared-adopt/phase3/demo/edtech-900-r91/scoring-r93/run_scoring.py"]
 env=dict(os.environ,CUDA_VISIBLE_DEVICES="",HF_HUB_OFFLINE="1",PYTHONDONTWRITEBYTECODE="1")
 for name,m in MODELS.items():
  rawpath=os.path.join(work,name+"-raw.jsonl")
  assert not os.path.exists(rawpath)
  spath=os.path.join(work,name+"-runtime.json")
  cmd=["node",HARNESS,"--suite",suite,"--ids","all","--out",rawpath,"--bundle",m["bundle"],
       "--pins",m["pins"],"--pins-sha",m["pins_sha"],"--composition",COMP,
       "--composition-sha",comp.COMPOSITION_2A_SHA256,"--threads","8","--warmup","0","--summary",spath]
  commands.append(shlex.join(cmd))
  with open(os.path.join(HERE,"commands.txt"),"w") as f:
   f.write("# Run from the repository root. CPU only.\n"+"\n".join(commands)+"\n")
  dump("manifest.json",manifest)
  start=time.time()
  with open(os.path.join(work,name+".log"),"w") as log:
   subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
  raw=[json.loads(l) for l in open(rawpath) if l.strip()]
  assert [r["id"] for r in raw]==ids
  pins=json.load(open(m["pins"]))
  pc={k:{"gold":0,"predicted":0,"E":0,"M":0,"E_ids":[],"M_ids":[]} for k in names}
  heads={k:{"fires":0,"gold":0,"true_positive":0,"extra_fires":0,"misses":0,"ids":[]} for k in NEW} if name=="avg-hx-s127-ge2.0" else {}
  truncated=0
  with open(os.path.join(HERE,name+".jsonl"),"w") as out:
   for r in raw:
    c=r["id"]; pr=r["prims"]; pred=list(r["composed"])
    assert r["responseTokens"]>0
    assert all(math.isfinite(v) for z in r["logits"].values() for v in z)
    assert list(comp.compose(pr,composition))==pred,(c,pred)
    assert set(pred)<=set(names)
    fired=set(pr["objects"])|set(pr["qualifiers"])
    E=[k for k in names if k in pred and k not in gold[c]]
    M=[k for k in names if k in gold[c] and k not in pred]
    for k in names:
     pc[k]["gold"]+=int(k in gold[c]); pc[k]["predicted"]+=int(k in pred)
    for k in E: pc[k]["E"]+=1; pc[k]["E_ids"].append(c)
    for k in M: pc[k]["M"]+=1; pc[k]["M_ids"].append(c)
    probs={}
    for k in pins["heads"]["order"]:
     if k=="stance": continue
     z=r["logits"][k]; a,b=z[0]/pins["temperature"]["noul"],z[1]/pins["temperature"]["noul"]
     mx=max(a,b); ea,eb=math.exp(a-mx),math.exp(b-mx)
     probs[k]=eb/(ea+eb)
     assert (probs[k]>=pins["thresholds"]["noul"][k])==(k in fired),(c,k)
    for k in heads:
     y=k in fired; g=final[c][k] is True
     heads[k]["fires"]+=int(y); heads[k]["gold"]+=int(g)
     heads[k]["true_positive"]+=int(y and g); heads[k]["extra_fires"]+=int(y and not g); heads[k]["misses"]+=int(g and not y)
     if y: heads[k]["ids"].append(c)
    truncated+=int((r.get("truncatedTokens") or 0)>0)
    out.write(json.dumps({"id":c,"stance":pr["stance"],"primitives_fired":[k for k in pins["heads"]["order"] if k in fired],
      "p_true":{k:round(v,6) for k,v in probs.items()},"predicted_classes":pred,"gold_classes":gold[c],
      "E":E,"M":M,"inputTokens":r["inputTokens"],"responseTokens":r["responseTokens"],
      "truncatedTokens":r["truncatedTokens"],"feedSha256":r["feedSha256"]},sort_keys=True)+"\n")
  runtime=json.load(open(spath))
  summary["models"][name]={"classes":pc,"total_11_class_extra_fires":sum(v["E"] for v in pc.values()),
    "total_11_class_misses":sum(v["M"] for v in pc.values()),"new_heads":heads,"truncated_rows":truncated}
  manifest["models"][name]["runtime"]={k:runtime.get(k) for k in ["evaluator","node","onnxruntime_node","hf_tokenizers","intraOpNumThreads","warmupItems"]}
  manifest["models"][name]["runtime"]["seconds"]=round(time.time()-start,1)
  dump("summary.json",summary); dump("manifest.json",manifest)
  print(name,"done",summary["models"][name]["total_11_class_extra_fires"],flush=True)
 os.unlink(lock)

if __name__=="__main__":
 main()
