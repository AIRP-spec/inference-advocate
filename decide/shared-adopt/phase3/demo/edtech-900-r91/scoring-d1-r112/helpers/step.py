#!/usr/bin/env python3
import sys, os, json, subprocess, time, datetime, hashlib, shutil, shlex

R = "/workspace/r112"
ROOT = "/workspace/r108/repo"
D = ROOT + "/decide/shared-adopt/phase3/demo/edtech-900-r91"
W = "/workspace/r111/step6-d1"
PY = "/workspace/venv-3b/bin/python"
ADAPTER = "/workspace/r111/step6_d1.py"
ADAPTER_SHA = "1bf930a76cca7f099d7e43c3f57127cc5ad1962fa5e1da5e0f11339e565db0af"
FINALS = D + "/combined-900-final-labels-r106.json"
FINAL_SHA = "f092c1e823e811602bf0e926aec14f9ad4b082f847631765ca520bdb02098f47"
ART = {
130:"ee5354ef16a7d413b65648a605b7b066d344fcd55571d40b9228ca7665c21703",
131:"7690535c51a25712db372e9e104bf6c599deb20a6b2f691e6bc717cbb4197025",
132:"e1b3a97de9b9af6a833e4cc49a1574c5f75da09a466e4def17eaa133e087019b"}

def now():
 return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""): h.update(b)
 return h.hexdigest()
def need(p,e):
 if sha(p)!=e: raise SystemExit("STOP hash mismatch: "+p)
def disk():
 u=shutil.disk_usage("/workspace")
 return {"time_utc":now(),"free_bytes":u.free,"used_bytes":u.used,"total_bytes":u.total}
def poll():
 raw=subprocess.check_output(["gh","api","--paginate","repos/AIRP-spec/inference-advocate/issues/35/comments?since=2027-01-01T22:00:00Z&per_page=100","--jq",".[] | @json"],text=True,stderr=subprocess.DEVNULL)
 later=[]
 for l in raw.splitlines():
  if not l.strip(): continue
  c=json.loads(l)
  if c["id"]>8292415626:
   later.append({"id":c["id"],"user":c["user"]["login"],"created_at":c["created_at"],"first_line":c["body"].splitlines()[0] if c["body"] else ""})
 return later
def idle():
 out=subprocess.check_output(["ps","-eo","pid=,args="],text=True)
 bad=[]
 for l in out.splitlines():
  pid,_,args=l.strip().partition(" ")
  if int(pid) in (os.getpid(),os.getppid()): continue
  if any(k in args for k in ["step6_d1.py","run_scoring.py","export_onnx_shared.py","node_path_shared.mjs","headext_pod_train","reproduce_s127.py","run_v0v3.py"]) and "/bin/bash" not in args.split(" ")[0]:
   bad.append(l[:300])
 return bad

mode=sys.argv[1]
seed=int(sys.argv[2]) if len(sys.argv)>2 else None
label=mode+(f"-s{seed}" if seed else "")
statefile=R+"/steps.jsonl"
done=[json.loads(l) for l in open(statefile)] if os.path.exists(statefile) else []
if any(d["label"]==label for d in done): raise SystemExit("STOP already run: "+label)

later=poll()
for c in later:
 if c["user"]=="GospelNerd" and "[REVIEWER RULING]" in c["first_line"]:
  raise SystemExit("STOP later ruling: "+json.dumps(c))
 if "[ZIMMER] R-112" in c["first_line"]:
  raise SystemExit("STOP another R-112 comment: "+json.dumps(c))
need(ADAPTER,ADAPTER_SHA)
b=idle()
if b: raise SystemExit("STOP running process: "+json.dumps(b))

rec={"label":label,"later_comments":later}
prefix=["CUDA_VISIBLE_DEVICES=",PY,"-B"]
if mode=="baseline":
 cmd=[PY,"-B",R+"/reproduce_s127.py"]
elif mode=="select":
 cmd=[PY,"-B",ADAPTER,"select","--released-step6"]
else:
 comp=R+"/comparison-s127.json"
 if not os.path.exists(comp) or json.load(open(comp)).get("pass") is not True:
  raise SystemExit("STOP baseline comparison has not passed")
 order=[]
 for s in (130,131,132):
  order += [f"prepare-s{s}",f"score-s{s}"]
 previous=[d["label"] for d in done if d["label"] in order and d["exit_code"]==0]
 if len(previous)>=len(order) or order[len(previous)]!=label:
  raise SystemExit("STOP out of order: "+label)
 cmd=[PY,"-B",ADAPTER,mode,str(seed),"--released-step6"]
 need(f"/workspace/headext-train/demo-d1/hx-s{seed}/keep/avg-hx-s{seed}-ge2.0/model.safetensors",ART[seed])
 if mode=="prepare":
  rec["disk_before"]=disk()
  required=shutil.disk_usage("/workspace") 
  size=sum(os.path.getsize(os.path.join(dp,f)) for dp,_,fs in os.walk("/workspace/r83-work/bundle") for f in fs)
  rec["estimated_bundle_bytes"]=size
  if rec["disk_before"]["free_bytes"] < size*2 + (1<<30):
   raise SystemExit("STOP insufficient disk for next bundle")

if mode in ("baseline","score"):
 need(FINALS,FINAL_SHA)
 rec["finals_sha256_before_score"]=sha(FINALS)

rec["command"]="CUDA_VISIBLE_DEVICES= "+shlex.join(cmd)
rec["start_utc"]=now()
with open(R+"/commands-run.txt","a") as f:
 if mode in ("baseline","score"):
  f.write(f"echo '{FINAL_SHA}  {FINALS}' | sha256sum -c -\n")
 f.write(rec["command"]+"\n")
env=dict(os.environ,CUDA_VISIBLE_DEVICES="",PYTHONDONTWRITEBYTECODE="1")
t=time.time()
with open(R+"/"+label+".log","x") as log:
 p=subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
rec["wall_seconds"]=round(time.time()-t,2)
rec["end_utc"]=now()
rec["exit_code"]=p.returncode
if mode=="prepare": rec["disk_after"]=disk()
with open(statefile,"a") as f: f.write(json.dumps(rec)+"\n")
print(json.dumps(rec,indent=1))
sys.exit(p.returncode)
