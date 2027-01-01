import sys, json, os, subprocess, importlib.util, datetime
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("step6_d1","/workspace/r111/step6_d1.py")
a=importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
expected={"/workspace/r111/step6_d1.py":"1bf930a76cca7f099d7e43c3f57127cc5ad1962fa5e1da5e0f11339e565db0af"}
expected.update(a.FIXED)
expected.update({
"/workspace/r83-work/bundle/laya-shared.onnx":"30b225949534fe97b38c5b29270f6a1e3095c37df3ce1df8b1ea6739480f7ca0",
"/workspace/r83-work/bundle/pins-avg-hx-s127-ge2.0-fp32.pins.json":"49c7fb4fd71edcbc24cf3cd18fc25dff4c09c712500e44bde8d0cb6bad588d16",
"/workspace/r83-work/model/avg-hx-s127-ge2.0/model.safetensors":"f79222c62cfaf7c280e526f0842e9cefe042036ed35afb57dfde4cd94f84f03e"})
res=[]; ok=True
for p,e in expected.items():
 actual=a.sha(p) if os.path.isfile(p) else None
 res.append({"path":p,"expected":e,"actual":actual,"match":actual==e})
 ok &= actual==e
m=json.load(open(a.D+"/scoring-r93/manifest.json"))
for rel,e in m["runtime"]["sha256"].items():
 p=os.path.join(a.RT,rel); actual=a.sha(p)
 res.append({"path":p,"expected":e,"actual":actual,"match":actual==e,"source":"R-93 manifest runtime.sha256"})
 ok &= actual==e
commit=subprocess.check_output(["git","-C",a.RT,"rev-parse","HEAD"],text=True).strip()
runtime={"expected":"a7cdd2a299760a5742424ae6145ac3a898c29a2d","actual":commit}
ok &= commit==runtime["expected"]
runtime["match"]=commit==runtime["expected"]
pins=json.load(open("/workspace/r83-work/bundle/pins-avg-hx-s127-ge2.0-fp32.pins.json"))
for rel,e in pins["bundle"].items():
 p=os.path.join("/workspace/r83-work/bundle",rel); actual=a.sha(p) if os.path.isfile(p) else None
 res.append({"path":p,"expected":e,"actual":actual,"match":actual==e,"source":"s127 pins bundle"})
 ok &= actual==e
out={"time_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"all_match":ok,"runtime":runtime,"checks":res}
with open(sys.argv[1],"w") as f: json.dump(out,f,indent=1); f.write("\n")
for r in res: print("OK" if r["match"] else "FAIL",r["actual"],r["path"])
print("runtime",runtime,"ALL",ok)
sys.exit(0 if ok else 1)
