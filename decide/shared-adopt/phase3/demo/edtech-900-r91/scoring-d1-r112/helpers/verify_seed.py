#!/usr/bin/env python3
import sys, os, json, hashlib
R="/workspace/r112"; W="/workspace/r111/step6-d1"
P="/workspace/r108/repo/decide/shared-adopt/phase3"
EXP={130:"ee5354ef16a7d413b65648a605b7b066d344fcd55571d40b9228ca7665c21703",
131:"7690535c51a25712db372e9e104bf6c599deb20a6b2f691e6bc717cbb4197025",
132:"e1b3a97de9b9af6a833e4cc49a1574c5f75da09a466e4def17eaa133e087019b"}
COMP="59ddf1f630ec2dcd81d40dd01f2adb53f1310fe42128d3ccc9b90de61e28ab9e"
SUITE="2a99bc24b7956ee853f1d6d1a41f8963d5274c3ad0a1bd9a705e01d8f4226b72"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""): h.update(b)
 return h.hexdigest()
def assert_eq(a,b,what):
 if a!=b: raise SystemExit(f"STOP {what}: {a!r} != {b!r}")
mode=sys.argv[1]; s=int(sys.argv[2])
n=f"avg-hx-s{s}-ge2.0"
art=f"/workspace/headext-train/demo-d1/hx-s{s}/keep/{n}/model.safetensors"
b=f"{W}/bundle-s{s}"; pp=f"{b}/pins-{n}-fp32.pins.json"
p=json.load(open(pp))
steps={d["label"]:d for d in map(json.loads,open(R+"/steps.jsonl"))}
prep=steps[f"prepare-s{s}"]
assert_eq(prep["exit_code"],0,"prepare exit")
ah=sha(art); assert_eq(ah,EXP[s],"artifact")
oh=sha(b+"/laya-shared.onnx"); assert_eq(p["onnx"]["sha256"],oh,"onnx")
ph=sha(pp)
assert_eq(p["checkpoint"]["modelSafetensorsSha256"],ah,"pin checkpoint")
heads=p["heads"]["order"]; assert_eq(len(heads),25,"head count")
assert_eq(len(set(heads)),25,"unique heads")
assert_eq(heads,json.load(open(b+"/shared_config.json"))["qids"],"head order")
assert_eq(p["composition"]["sha256"],COMP,"pins composition")
assert_eq(sha(P+"/p32/spec/composition-2a.json"),COMP,"composition")
for f,h in p["bundle"].items(): assert_eq(sha(b+"/"+f),h,"bundle "+f)
rec={"seed":s,"model":n,"artifact":art,"model_safetensors_sha256":ah,
 "bundle":b,"onnx_sha256":oh,"pins":pp,"pins_sha256":ph,
 "pins_checkpoint_sha256":p["checkpoint"]["modelSafetensorsSha256"],
 "head_count":len(heads),"head_order":heads,"composition_2a_sha256":COMP,
 "bundle_file_sha256":p["bundle"],
 "disk_before_export":prep["disk_before"],"disk_after_export":prep["disk_after"],
 "prepare_start_utc":prep["start_utc"],"prepare_end_utc":prep["end_utc"],
 "prepare_wall_seconds":prep["wall_seconds"]}
if mode=="score":
 o=f"{W}/scoring-s{s}"; sc=steps[f"score-s{s}"]
 assert_eq(sc["exit_code"],0,"score exit")
 m=json.load(open(o+"/manifest.json")); sm=json.load(open(o+"/summary.json"))["models"][n]
 assert_eq(sha(o+"/work/suite.json"),SUITE,"rebuilt input suite")
 assert_eq(m["input_suite_sha256"],SUITE,"manifest input suite")
 assert_eq(m["composition_2a"]["sha256"],COMP,"manifest composition")
 assert_eq(m["finals"]["sha256"],"f092c1e823e811602bf0e926aec14f9ad4b082f847631765ca520bdb02098f47","finals")
 rows=[json.loads(l) for l in open(o+"/"+n+".jsonl") if l.strip()]
 assert_eq(len(rows),898,"rows")
 rt=m["models"][n]["runtime"]
 assert_eq(rt["intraOpNumThreads"],8,"threads")
 assert_eq(rt["warmupItems"],0,"warmup")
 rec.update({"input_suite_sha256":SUITE,"rows":len(rows),"truncated_rows":sm["truncated_rows"],
 "truncated_ids":[r["id"] for r in rows if (r["truncatedTokens"] or 0)>0],
 "threads":rt["intraOpNumThreads"],"warmup":rt["warmupItems"],"runtime":rt,
 "finals_sha256_before_score":sc["finals_sha256_before_score"],
 "score_start_utc":sc["start_utc"],"score_end_utc":sc["end_utc"],
 "score_wall_seconds":sc["wall_seconds"],
 "total_wall_seconds":round(prep["wall_seconds"]+sc["wall_seconds"],2),
 "per_row_sha256":sha(o+"/"+n+".jsonl")})
 with open(f"{R}/record-s{s}.json","x") as f:
  json.dump(rec,f,indent=1,sort_keys=True); f.write("\n")
print(json.dumps({k:v for k,v in rec.items() if k not in ("head_order","bundle_file_sha256")},indent=1))
