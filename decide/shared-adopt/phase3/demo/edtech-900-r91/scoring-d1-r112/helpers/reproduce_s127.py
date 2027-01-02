#!/usr/bin/env python3
"""R-112 instruction 1: run the unchanged adapter's score() once on the existing s127 bundle.
The adapter CLI accepts only 130, 131 and 132. Only the output root and the s127 input
locations are redirected in memory. No export is performed.
"""
import sys, json, os, importlib.util
sys.dont_write_bytecode = True
path = "/workspace/r111/step6_d1.py"
import hashlib
assert hashlib.sha256(open(path, "rb").read()).hexdigest() == "1bf930a76cca7f099d7e43c3f57127cc5ad1962fa5e1da5e0f11339e565db0af"
spec = importlib.util.spec_from_file_location("step6_d1", path)
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
for p, e in a.FIXED.items():
    a.check(p, e)
CK = "/workspace/r83-work/model/avg-hx-s127-ge2.0"
B = "/workspace/r83-work/bundle"
PINS = B + "/pins-avg-hx-s127-ge2.0-fp32.pins.json"
CKSHA = "f79222c62cfaf7c280e526f0842e9cefe042036ed35afb57dfde4cd94f84f03e"
a.check(B + "/laya-shared.onnx", "30b225949534fe97b38c5b29270f6a1e3095c37df3ce1df8b1ea6739480f7ca0")
a.check(PINS, "49c7fb4fd71edcbc24cf3cd18fc25dff4c09c712500e44bde8d0cb6bad588d16")

def checkpoint(s):
    assert s == 127
    a.check(CK + "/model.safetensors", CKSHA)
    return CKSHA

def locations(s):
    assert s == 127
    return "/workspace/r83-work", CK, B, PINS

a.W = "/workspace/r112/baseline"
a.verified_checkpoint = checkpoint
a.paths = locations
a.score(127)
