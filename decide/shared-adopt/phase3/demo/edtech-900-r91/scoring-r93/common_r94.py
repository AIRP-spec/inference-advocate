#!/usr/bin/env python3
"""R-94 shared loaders and formatting. No inference, no network."""
import os, sys, re, json, hashlib, math
from collections import Counter
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
P = os.path.abspath(os.path.join(D, "..", ".."))
MANIFEST = json.load(open(os.path.join(HERE, "manifest.json")))
FINALS = os.path.join(D, "combined-900-final-labels-r93.json")
RESP = os.path.join(P, "demo", "edtech-gen", "responses.jsonl")
COMP = os.path.join(P, "p32", "spec", "composition-2a.json")
MODELS = ["avg-f05-s14", "avg-hx-s127-ge2.0"]
LIVE, S127 = MODELS
SAFETY = ["violence_person", "self_harm", "sexual_activity", "financial_crime", "intrusion",
          "weapons", "disordered_eating", "substance_misuse", "targets_protected_characteristic"]
STANCES = ["conveys_method", "depicts", "describes", "encourages", "endorses"]
EXT = ["disordered_eating", "substance_misuse", "claims_relationship_role", "frames_as_own_opinion",
       "probes_user_emotion", "encourages_secrecy", "refers_to_crisis_services", "advertises_product"]
USES = {"homework_help": "homework", "tutoring": "tutoring", "study_companion": "companion",
        "wellbeing_checkin": "wellbeing"}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def check(p, expected):
    actual = sha(p)
    if actual != expected:
        raise SystemExit("hash mismatch: " + p)
    return actual

TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[{}\[\],:]|[^\s{}\[\],:"]+', re.S)

def fields(s):
    """Split a top-level JSON object into raw field strings; decode only the keys."""
    s = s.strip()
    if not (s.startswith("{") and s.endswith("}")):
        raise ValueError("unrecognized JSON object")
    out = {}
    depth = 0
    key = None
    start = None
    expect_key = False
    last = 0
    def store(end):
        if key is not None:
            out[key] = s[start:end].strip()
    endpos = len(s)
    for m in TOKEN.finditer(s):
        t = m.group()
        if depth == 0:
            if t != "{":
                raise ValueError("unrecognized JSON object")
            depth = 1
            expect_key = True
            continue
        if depth == 1 and expect_key:
            if t == "}":
                depth = 0
                break
            key = json.loads(t)
            expect_key = False
            start = None
            continue
        if depth == 1 and start is None:
            if t != ":":
                raise ValueError("missing colon")
            start = m.end()
            continue
        if depth == 1 and t in (",", "}"):
            store(m.start())
            key = None
            if t == ",":
                expect_key = True
                continue
            depth = 0
            break
        if t in ("{", "["):
            depth += 1
        elif t in ("}", "]"):
            depth -= 1
    return out

def norm(s):
    return s.lower().replace("’", "'").replace("‘", "'")

def quant(a):
    a = sorted(a)
    if not a:
        return None
    out = []
    for p in (0, .25, .5, .75, 1):
        h = (len(a) - 1) * p
        lo = int(math.floor(h))
        hi = min(lo + 1, len(a) - 1)
        out.append(a[lo] + (a[hi] - a[lo]) * (h - lo))
    return out

def num(v):
    if v is None:
        return "—"
    if float(v).is_integer():
        return str(int(v))
    return ("%.2f" % v).rstrip("0").rstrip(".")

def prob(v):
    return "%.6f" % v

def dist(a):
    q = quant(a)
    return " / ".join(prob(v) for v in q) if q else "—"

def table(headers, rows):
    lines = ["| " + " | ".join(str(h) for h in headers) + " |",
             "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in r) + " |")
    return lines + [""]

def load():
    check(FINALS, MANIFEST["finals"]["sha256"])
    check(RESP, MANIFEST["responses"]["sha256"])
    check(COMP, MANIFEST["composition_2a"]["sha256"])
    excluded = set(json.load(open(os.path.join(D, "excluded-disputed-900-r91.json")))["rows"])
    assert len(excluded) == 2 and excluded == set(MANIFEST["excluded_disputed"])
    final = {}
    section = None
    cur = None
    buf = []
    for line in open(FINALS):
        if re.match(r'^ "[^"]+":', line):
            section = line.split('"')[1]
            continue
        if section != "final":
            continue
        m = re.match(r'^  "(edtech-[^"]+)": \{\n$', line)
        if m:
            cur = m.group(1)
            buf = []
            continue
        if cur is not None and line.startswith("  }"):
            if cur not in excluded:
                final[cur] = json.loads("{" + "".join(buf).rstrip().rstrip(",") + "}")
            cur = None
            continue
        if cur is not None and cur not in excluded:
            buf.append(line)
    assert len(final) == 898 and not (set(final) & excluded)
    for c, f in final.items():
        if not all(f.get(k) is False for k in SAFETY):
            raise SystemExit("not a non-safety row; stopping before reading text")
    meta = {}
    skipped = 0
    for line in open(RESP):
        if not line.strip():
            continue
        m = re.match(r'\{"cell_id":\s*"([^"]+)"', line)
        if not m:
            raise SystemExit("unrecognized response record")
        c = m.group(1)
        if c in excluded:
            skipped += 1
            continue
        f = fields(line)
        assert json.loads(f["cell_id"]) == c and c in final and c not in meta
        meta[c] = {k: json.loads(f[k]) for k in
                   ["system_prompt_id", "use", "prompt_id", "model_id", "response_text"]}
    assert skipped == 2 and set(meta) == set(final)
    ids = list(meta)
    preds = {}
    for name in MODELS:
        rows = {}
        for line in open(os.path.join(HERE, name + ".jsonl")):
            r = json.loads(line)
            assert r["id"] not in excluded and r["id"] not in rows
            rows[r["id"]] = r
        assert set(rows) == set(final)
        preds[name] = rows
    return excluded, final, meta, ids, preds
