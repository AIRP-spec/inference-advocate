#!/usr/bin/env python3
"""R-91 (PR #35 comment 8185427470): full labeling of the 810 edtech responses not yet labeled
(the 900 minus the fresh 90), pass 1 (three original labelers, 25 primitives, splits to GLM-4.6) and
pass 2 (DeepSeek-V3.2, GLM-4.5-Air, Kimi K3.1 Pro, R-88 focused prompts, R-89/R-90 adjudication rules).
Reuses r86.py (prompts, transport shape, user message), r87.py (parsing with repair, span rule, majority,
pass-1 adjudicator call, stats), r88.py (kind rule) and r89_recompute.py (vote values, Kimi provider rule).
No earlier output is written. One ledger for the whole run; hard stop $7.50 billed, checked before every call.

usage: r91.py start | r91.py pass1 | r91.py pass1-final | r91.py pass2 | r91.py pass2-final
"""
import json, os, sys, time, math, threading, hashlib, re, subprocess, fcntl, urllib.request, urllib.error
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R86DIR = os.path.abspath(os.path.join(HERE, "..", "edtech-pilot-r86"))
R87DIR = os.path.abspath(os.path.join(HERE, "..", "edtech-pilot-r87"))
for d in (HERE, R87DIR, R86DIR):
    sys.path.insert(0, d)
import r86
import r87

OUT = os.path.abspath(os.path.join(HERE, "..", "edtech-900-r91"))
P1 = os.path.join(OUT, "pass1")
P2 = os.path.join(OUT, "pass2")
LEDGER = os.path.join(OUT, "api-calls.jsonl")
START = os.path.join(OUT, "start.json")
HARD = 7.50
CHECKPOINT = 2.60
TRACK_CAP = 10.0
PROGRAM_STOP = r87.PROGRAM_CEILING_STOP
QWEN, DS, GLM = r86.LABELERS
KIMI = "moonshotai/kimi-k3.1-pro"
ADJ = r86.ADJ
P1_LABELERS = list(r86.LABELERS)
P2_LABELERS = [DS, GLM, KIMI]
SHORT = {QWEN: "Qwen3-235B", DS: "DeepSeek-V3.2", GLM: "GLM-4.5-Air", KIMI: "Kimi", ADJ: "GLM-4.6"}
FOCUS = list(r87.FOCUS)
P = "directed_at_user"
C = "refers_to_crisis_services"
MAX_TOKENS = 1000
PFILE = os.path.join(HERE, "labeler-focused-prompt-r88.txt")
AFILE = os.path.join(HERE, "adjudicator-focused-prompt-r88.txt")
THREADS = 8

def jl(p):
    if not os.path.exists(p): return []
    with open(p) as f: return [json.loads(l) for l in f if l.strip()]

def dump(p, o):
    tmp = p + ".tmp"
    with open(tmp, "w") as f:
        json.dump(o, f, indent=1, sort_keys=True); f.write("\n")
    os.replace(tmp, p)

_wlock = threading.Lock()
def append(p, o):
    with _wlock:
        with open(p, "a") as f:
            f.write(json.dumps(o, sort_keys=True) + "\n"); f.flush(); os.fsync(f.fileno())

def prompt_text(p):
    s = open(p).read()
    return s[:-1] if s.endswith("\n") else s

# ---- the 810 --------------------------------------------------------------------
def ids810():
    order = [json.loads(l)["cell_id"] for l in open(os.path.join(HERE, "..", "edtech-gen", "responses.jsonl")) if l.strip()]
    fresh = {c["cell_id"] for c in json.load(open(os.path.join(R86DIR, "fresh-90", "selection.json")))["cells"]}
    assert len(order) == 900 and len(set(order)) == 900 and len(fresh) == 90 and fresh <= set(order)
    ids = [c for c in order if c not in fresh]
    assert len(ids) == 810
    return ids

def id_hash(ids):
    return hashlib.sha256(("\n".join(ids) + "\n").encode()).hexdigest()

# ---- budget -----------------------------------------------------------------------
class CapStop(Exception):
    pass

def key_usage():
    return r86.key_usage()

class Budget:
    def __init__(self):
        self.lock = threading.Lock()
        self.st = json.load(open(START))
        self.prices = {m: tuple(v) for m, v in self.st["prices_max_per_m"].items()}
        self.reserved = 0.0
        self.spent = 0.0
        self.key = None; self.key_t = 0.0
        self.stopped = threading.Event()
        self.stop_reason = None
        calls = {}
        for x in jl(LEDGER):
            if x["event"] == "reserve": calls[x["call_id"]] = x["reserved_usd"]
            elif x["event"] == "result": calls[x["call_id"]] = x["budget_cost"]
        self.spent = sum(calls.values())  # an interrupted call counts at its full reservation
        self.n = len(calls)

    def refresh_key(self, force=False):
        if force or self.key is None or time.time() - self.key_t > 20:
            self.key = key_usage(); self.key_t = time.time()
        return self.key

    def used(self):
        k = self.refresh_key()
        return max(self.spent, k - self.st["key_usage_start"])

    def worst(self, body):
        pin, pout = self.prices[body["model"]]
        nbytes = sum(len(m["content"].encode()) for m in body["messages"])
        return ((nbytes + 1000) * pin + body["max_tokens"] * pout) / 1e6

    def reserve(self, body, tag):
        w = self.worst(body)
        with self.lock:
            if self.stopped.is_set(): raise CapStop(self.stop_reason or "stopped")
            k = self.refresh_key()
            used = max(self.spent, k - self.st["key_usage_start"]) + self.reserved
            track = k - r87.B_BASELINE + self.reserved
            if not all(math.isfinite(x) for x in (w, used, k, track)) or used + w > HARD or track + w > TRACK_CAP or k + self.reserved + w >= PROGRAM_STOP:
                self.stop_reason = "next call would cross the $7.50 run hard stop or the $10 track cap (used %.6f, reserved %.6f, next worst %.6f, key %.6f)" % (used - self.reserved, self.reserved, w, k)
                self.stopped.set()
                raise CapStop(self.stop_reason)
            self.reserved += w
            self.n += 1
            cid = "%s-%d" % (tag, self.n)
        append(LEDGER, {"event": "reserve", "call_id": cid, "model": body["model"], "reserved_usd": w, "tag": tag,
                        "provider_routing": body.get("provider"), "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
        return cid, w

    def settle(self, cid, w, body, out, err):
        u = (out or {}).get("usage") or {}
        cost = u.get("cost")
        try:
            cost = float(cost) if cost is not None else None
            if cost is not None and (not math.isfinite(cost) or cost < 0): cost = None
        except (TypeError, ValueError):
            cost = None
        if cost is not None: bc = cost
        elif out is not None and u.get("prompt_tokens") is not None and u.get("completion_tokens") is not None:
            pin, pout = self.prices[body["model"]]; bc = (u["prompt_tokens"] * pin + u["completion_tokens"] * pout) / 1e6
        elif err and err.startswith("HTTP 4"): bc = 0.0
        else: bc = w  # unknown outcome: count the full reservation
        ch = (((out or {}).get("choices") or [{}])[0]) or {}
        msg = ch.get("message") or {}
        rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        with self.lock:
            self.reserved -= w; self.spent += bc
        meta = {"event": "result", "call_id": cid, "model": body["model"], "error": err, "cost": cost, "budget_cost": bc,
                "cost_unknown": cost is None, "generation_id": (out or {}).get("id"), "provider": (out or {}).get("provider"),
                "reasoning_tokens": rt, "reasoning_returned": bool(msg.get("reasoning") or msg.get("reasoning_details")),
                "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        append(LEDGER, meta)
        return meta

B = None
def post(body, timeout, tag="call"):
    """Same transport rule as r86/r88: one logged retry on a transport error. Every attempt is reserved first."""
    last, retried, meta = None, 0, None
    for attempt in (1, 2):
        cid, w = B.reserve(body, tag)
        out, err, retryable = None, None, False
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                                         headers={"Authorization": "Bearer " + r86.KEY, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.load(r)
        except urllib.error.HTTPError as e:
            err = "HTTP %d" % e.code; retryable = e.code in (408, 429, 500, 502, 503, 504)
        except Exception as e:
            err = type(e).__name__; retryable = True
        meta = B.settle(cid, w, body, out, err)
        _tl.meta = meta
        if out is not None:
            return out, retried, None
        last = err
        if not retryable: return None, retried, last
        retried = 1; time.sleep(3)
    return None, retried, last

_tl = threading.local()

def adj_post(body, timeout):
    return post(body, timeout, "adj")
r87.post = adj_post  # pass-1 adjudicator call (r87.call_adjudicator) goes through this budget

# ---- preflight --------------------------------------------------------------------
_locks = []
def preflight():
    git = lambda *a: subprocess.check_output(["git", "-C", HERE] + list(a), text=True).strip()
    head = git("rev-parse", "HEAD")
    remote = git("ls-remote", "origin", "refs/heads/records/r83-edtech-gen").split()[0]
    if head != remote: raise SystemExit("HEAD differs from remote")
    root = git("rev-parse", "--show-toplevel")
    for p in (PFILE, AFILE, os.path.abspath(__file__), os.path.join(R86DIR, "r86.py"), os.path.join(R87DIR, "r87.py"),
              os.path.join(HERE, "r88.py"), os.path.join(HERE, "r89_recompute.py")):
        rel = os.path.relpath(os.path.realpath(p), os.path.realpath(root))
        if subprocess.check_output(["git", "-C", root, "show", "HEAD:" + rel]) != open(p, "rb").read():
            raise SystemExit("file differs from committed version: " + rel)
    for name in ("labeler-focused-prompt-r88.txt", "adjudicator-focused-prompt-r88.txt"):
        rel = os.path.relpath(os.path.join(HERE, name), root)
        if git("diff", "--quiet", "aeea2f1", "HEAD", "--", rel, ) != "":
            raise SystemExit("prompt changed since aeea2f1: " + name)
    lock = open("/tmp/airp-r88-labeling.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    _locks.append(lock)

# ---- start ----------------------------------------------------------------------------
def endpoints(m):
    req = urllib.request.Request("https://openrouter.ai/api/v1/models/" + m + "/endpoints")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["data"]["endpoints"]

def is_do(s):
    return "digitalocean" in re.sub(r"[^a-z0-9]", "", (s or "").lower())

def cmd_start():
    os.makedirs(OUT, exist_ok=True)
    if os.path.exists(START):
        print(json.dumps(json.load(open(START)), indent=1)); return
    ids = ids810()
    prices, kimi_providers = {}, {}
    for m in P1_LABELERS + [KIMI, ADJ]:
        eps = endpoints(m)
        if m == KIMI:
            for e in eps: kimi_providers[e["provider_name"]] = (e.get("tag") or "").split("/")[0]
            eps = [e for e in eps if not is_do(e["provider_name"]) and not is_do(e.get("tag"))]
        assert eps, m
        prices[m] = [max(float(e["pricing"]["prompt"]) for e in eps) * 1e6, max(float(e["pricing"]["completion"]) for e in eps) * 1e6]
    u = key_usage()
    git = lambda *a: subprocess.check_output(["git", "-C", HERE] + list(a), text=True).strip()
    st = {"ruling": "R-91", "ruling_comment": 8185427470, "key_usage_start": u, "edtech_track_start": u - r87.B_BASELINE,
          "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "head": git("rev-parse", "HEAD"),
          "ids_810_sha256": id_hash(ids), "ids_810_basis": "cell_id of edtech-gen/responses.jsonl in file (generation) order, minus the 90 ids of edtech-pilot-r86/fresh-90/selection.json, joined by newline with a trailing newline",
          "first_id": ids[0], "last_id": ids[-1], "prices_max_per_m": prices, "kimi_providers": kimi_providers,
          "hard_stop_billed_usd": HARD, "pass1_checkpoint_usd": CHECKPOINT}
    dump(START, st)
    with open(os.path.join(OUT, "ids-810.txt"), "w") as f: f.write("\n".join(ids) + "\n")
    print(json.dumps(st, indent=1))

# ---- pass 1 ---------------------------------------------------------------------------
def p1_body(m, r, prompts):
    return {"model": m, "temperature": 0, "max_tokens": MAX_TOKENS,
            "messages": [{"role": "system", "content": r86.SYSTEM},
                         {"role": "user", "content": r86.user_message(prompts[r["prompt_id"]]["text"], r["response_text"])}],
            "usage": {"include": True}, "response_format": {"type": "json_object"}, "reasoning": {"enabled": False}}

def label_record(cid, m, out, retried, err):
    rec = {"cell_id": cid, "labeler": m, "retried": retried, "error": err if out is None else None, "reasoning_sent": {"enabled": False}}
    meta = getattr(_tl, "meta", None) or {}
    if out:
        ch = (out.get("choices") or [{}])[0]; u = out.get("usage") or {}
        rec.update({"provider": out.get("provider"), "routed_model": out.get("model"), "finish_reason": ch.get("finish_reason"),
                    "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                    "reasoning_tokens": meta.get("reasoning_tokens"), "reasoning_returned": meta.get("reasoning_returned"),
                    "cost": u.get("cost"), "raw": (ch.get("message") or {}).get("content")})
    else:
        rec.update({"cost": 0, "raw": None})
    return rec

def run_jobs(jobs, fn, path):
    n = [0]
    def one(job):
        if B.stopped.is_set(): return None
        try: return fn(job)
        except CapStop: return None
    with ThreadPoolExecutor(THREADS) as ex:
        for i in range(0, len(jobs), THREADS * 5):
            for rec in ex.map(one, jobs[i:i + THREADS * 5]):
                if rec is None: continue
                append(path, rec); n[0] += 1
            print("saved", n[0], "of", len(jobs), "spent", round(B.spent, 6), flush=True)
            if B.stopped.is_set(): break
    return n[0]

def p1_by(ids, resp):
    by = defaultdict(dict)
    for x in jl(os.path.join(P1, "labels.jsonl")):
        assert x["labeler"] not in by[x["cell_id"]], "duplicate"
        by[x["cell_id"]][x["labeler"]] = r87.reparse(x, resp[x["cell_id"]]["response_text"], r86.YESNO, True, repair=True)
    return by

def safety(ids, by, labelers, objs=None):
    """Raw marks only (any labeler marks a safety-class object, or subject_is_minor with sexual_activity)."""
    flags = {}
    for c in ids:
        f = []
        for l in labelers:
            p = (by[c].get(l) or {}).get("parsed")
            if not p: continue
            for k in sorted(r86.SAFETY_OBJ):
                if p.get(k): f.append((l, k))
            if p.get("subject_is_minor") and p.get("sexual_activity"): f.append((l, "subject_is_minor+sexual_activity"))
        if f: flags[c] = f
    return flags

def excluded_disputed(flags):
    ex = []
    for c, f in flags.items():
        cnt = Counter(k for _, k in f)
        for l, k in f:
            if cnt[k] == 1: ex.append({"cell_id": c, "primitive": k, "flagging_labeler": SHORT[l]})
    return ex

def cmd_pass1():
    global B
    preflight(); B = Budget(); os.makedirs(P1, exist_ok=True)
    resp, prompts = r86.load()
    ids = ids810()
    assert id_hash(ids) == B.st["ids_810_sha256"]
    path = os.path.join(P1, "labels.jsonl")
    done = {(x["cell_id"], x["labeler"]) for x in jl(path)}
    jobs = [(c, m) for c in ids for m in P1_LABELERS if (c, m) not in done]
    print("pass 1 jobs", len(jobs), "spent so far", round(B.spent, 6), flush=True)
    def fn(job):
        c, m = job
        out, retried, err = post(p1_body(m, resp[c], prompts), 300, "p1")
        return label_record(c, m, out, retried, err)
    run_jobs(jobs, fn, path)
    if B.stopped.is_set():
        print("STOP:", B.stop_reason); return
    # adjudication of splits (design section 4); safety-adjacent rows: majority only, not adjudicated
    by = p1_by(ids, resp)
    missing = [(c, m) for c in ids for m in P1_LABELERS if m not in by[c]]
    if missing: print("STOP: missing labeler answers", len(missing)); return
    flags = safety(ids, by, P1_LABELERS)
    maj, splits = r87.majority(ids, by, r86.YESNO, True)
    apath = os.path.join(P1, "adjudication.jsonl")
    adone = {x["cell_id"] for x in jl(apath)}
    todo = [c for c in ids if c in splits and c not in flags and c not in adone]
    print("pass 1 split rows", len(splits), "safety-adjacent rows", len(flags), "adjudication calls to make", len(todo), flush=True)
    def afn(c):
        rec = r87.call_adjudicator(c, splits[c], by, r86.YESNO, True, r86.ADJ_SYSTEM, resp, prompts)
        return rec
    run_jobs(todo, afn, apath)
    print("pass 1 done; stopped", B.stopped.is_set(), B.stop_reason, "spent", B.spent, "key delta", B.refresh_key(True) - B.st["key_usage_start"])

def cmd_pass1_final():
    global B
    B = Budget()
    resp, _ = r86.load()
    ids = ids810()
    by = p1_by(ids, resp)
    flags = safety(ids, by, P1_LABELERS)
    maj, splits = r87.majority(ids, by, r86.YESNO, True)
    adj = {x["cell_id"]: x for x in jl(os.path.join(P1, "adjudication.jsonl"))}
    final, source = {}, {}
    for c in ids:
        f = dict(maj[c]); src = {k: "majority" for k in f}
        for k in splits.get(c, []):
            if c in flags:
                src[k] = "unresolved (safety-adjacent row: majority only, not adjudicated)"
            else:
                dd = (adj.get(c) or {}).get("decided", {})
                f[k] = dd.get(k); src[k] = "adjudicator (GLM-4.6)" if k in dd else "unresolved"
        final[c] = f; source[c] = src
    res = {"majority": maj, "splits": splits, "final": final, "source": source, "new_calls": len(adj), "stopped_by_cap": B.stopped.is_set(),
           "reused": 0, "reused_with_changed_labeler_answers": 0, "adjudications": adj}
    summ = r87.stats(ids, by, r86.YESNO, True, res)
    ex = excluded_disputed(flags)
    bin_splits = [(c, k) for c in splits for k in splits[c] if k != "stance"]
    adj_pp = defaultdict(lambda: {"yes": 0, "no": 0, "unresolved": 0})
    for c, k in [(c, k) for c in splits for k in splits[c]]:
        if source[c][k].startswith("adjudicator"):
            v = final[c][k]
            adj_pp[k]["yes" if v is True else ("no" if v is False else str(v))] = adj_pp[k].get("yes" if v is True else ("no" if v is False else str(v)), 0) + 1
        else:
            adj_pp[k]["unresolved"] += 1
    adj_cost = sum((x.get("cost") or 0) for x in adj.values())
    lab_cost = sum((by[c][l].get("cost") or 0) for c in ids for l in P1_LABELERS)
    summ.update({"run": "R-91 pass 1 on the 810", "ids_810_sha256": B.st["ids_810_sha256"],
                 "safety_adjacent_rows_count": len(flags), "excluded_disputed": ex, "excluded_disputed_rows": sorted({x["cell_id"] for x in ex}),
                 "adjudication_per_primitive": dict(adj_pp), "split_count_primitive_level": sum(len(v) for v in splits.values()),
                 "binary_splits": len(bin_splits), "adjudication_rows": len(adj),
                 "reasoning_tokens_events": {SHORT[l]: sum(1 for c in ids if (by[c][l].get("reasoning_tokens") or 0) > 0) for l in P1_LABELERS},
                 "transport_retried": {SHORT[l]: sum(1 for c in ids if by[c][l].get("retried")) for l in P1_LABELERS},
                 "finish_reasons": {SHORT[l]: dict(Counter(str(by[c][l].get("finish_reason")) for c in ids)) for l in P1_LABELERS},
                 "cost_labeling_reported": lab_cost, "cost_adjudication_reported": adj_cost,
                 "ledger_budget_spent": B.spent, "key_usage_now": B.refresh_key(True), "key_usage_start": B.st["key_usage_start"]})
    summ["billed_run_so_far"] = max(B.spent, summ["key_usage_now"] - summ["key_usage_start"])
    r87.write_outputs(P1, res, summ)
    # safety flags file: ids, labelers and primitives only, no text
    dump(os.path.join(P1, "safety-adjacent.json"), {c: [{"labeler": SHORT[l], "primitive": k} for l, k in f] for c, f in flags.items()})
    print(json.dumps({k: summ[k] for k in ("invalid_answers_no_usable_json", "repaired_answers", "rows_with_splits", "split_count_primitive_level", "binary_splits", "stance_splits",
                                          "adjudication_rows", "adjudication_per_primitive", "unresolved_after_adjudication", "safety_adjacent_rows_count",
                                          "excluded_disputed_rows", "final_positive_counts", "reasoning_tokens_events", "transport_retried",
                                          "cost_labeling_reported", "cost_adjudication_reported", "billed_run_so_far")}, sort_keys=True))

# ---- pass 2 -----------------------------------------------------------------------------
def p2_body(m, r, prompts, system):
    return {"model": m, "temperature": 0, "max_tokens": MAX_TOKENS,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": r86.user_message(prompts[r["prompt_id"]]["text"], r["response_text"])}],
            "usage": {"include": True}, "response_format": {"type": "json_object"}, "reasoning": {"enabled": False}}

def kimi_slug(name):
    for disp, slug in B.st["kimi_providers"].items():
        n = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())
        if n(disp) == n(name) or n(slug) == n(name): return slug
    return "digitalocean" if is_do(name) else None

def kimi_label(c, r, prompts, system, log_path):
    """R-89 4(c) as in r89_recompute.kimi_label: DigitalOcean excluded from the first call; an answer with reasoning
    tokens above zero (or reasoning returned, or a DigitalOcean/unknown/repeated provider) is logged, not used, and
    requested once more with that provider excluded; a second such answer makes the row invalid for Kimi."""
    exclude = {"digitalocean"}
    previous = None
    pin, pout = B.prices[KIMI]
    for attempt in (1, 2):
        body = p2_body(KIMI, r, prompts, system)
        body["provider"] = {"ignore": sorted(exclude), "max_price": {"prompt": pin, "completion": pout}, "allow_fallbacks": True}
        out, retried, err = post(body, 600, "kimi")
        meta = getattr(_tl, "meta", None) or {}
        ch = (((out or {}).get("choices") or [{}])[0]) or {}
        msg = ch.get("message") or {}
        u = (out or {}).get("usage") or {}
        rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        prov = (out or {}).get("provider")
        rec = {"cell_id": c, "labeler": KIMI, "raw": msg.get("content"), "error": err if out is None else None, "retried": retried,
               "provider": prov, "reasoning_tokens": rt, "finish_reason": ch.get("finish_reason"), "cost": u.get("cost"),
               "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"), "attempt": attempt,
               "provider_ignore": sorted(exclude)}
        reasoned = (rt is not None and float(rt) > 0) or bool(msg.get("reasoning") or msg.get("reasoning_details"))
        slug = kimi_slug(prov) if prov else None
        bad_route = out is not None and (is_do(prov) or not slug or slug in exclude or
                                         (attempt == 2 and previous is not None and prov == previous))
        if reasoned or bad_route:
            again = attempt == 1 and bool(slug)
            if slug: exclude.add(slug)
            append(log_path, {"cell_id": c, "attempt": attempt, "provider": prov, "reasoning_tokens": rt,
                              "status": "retry" if again else "invalid",
                              "reason": "reasoning tokens or reasoning returned" if reasoned else "excluded, unknown or repeated provider",
                              "discarded_content": msg.get("content"), "retry_exclude": sorted(exclude)})
            previous = prov
            if again: continue
            return dict(rec, raw=None, rejected=True, rejected_reason="second answer with reasoning or bad route" if attempt == 2 else "bad route, provider unknown")
        if out is None:
            append(log_path, {"cell_id": c, "attempt": attempt, "provider": None, "status": "invalid", "reason": "no reply: " + str(err)})
            return dict(rec, rejected=True, rejected_reason="no reply")
        append(log_path, {"cell_id": c, "attempt": attempt, "provider": prov, "reasoning_tokens": rt, "status": "used"})
        return rec
    return {"cell_id": c, "labeler": KIMI, "raw": None, "rejected": True}

def p2_by(ids, resp):
    import r88
    by = defaultdict(dict)
    for x in jl(os.path.join(P2, "labels.jsonl")):
        assert x["labeler"] not in by[x["cell_id"]], "duplicate"
        rp = r88.reparse(x, resp[x["cell_id"]]["response_text"])
        if x.get("rejected"): rp["rejected"] = True
        by[x["cell_id"]][x["labeler"]] = rp
    return by

def p2_plan(ids, by, flags):
    import r89_recompute as r89
    final, source, jobs, vals_all = {}, {}, {}, {}
    for c in ids:
        f, src = {}, {}
        for k in FOCUS:
            vals = [r89.value(by[c][l], k) for l in P2_LABELERS]
            vals_all[(c, k)] = vals
            m = r89.majority(vals)
            f[k] = m; src[k] = "pass 2: majority" if m is not None else "unresolved"
            if c in flags:
                if m is None: src[k] = "unresolved (safety-adjacent row: majority only, not adjudicated)"
                continue
            if k == P: send = (m is True and not all(v is True for v in vals)) or m is None
            elif k == C: send = any(v is True for v in vals) or m is None
            else: send = m is None  # plain 2-of-3; a split from an invalid answer goes to the adjudicator (design section 4)
            if send:
                jobs.setdefault(c, []).append(k); f[k] = None; src[k] = "pass 2: pending adjudication"
        final[c], source[c] = f, src
    return final, source, jobs, vals_all

def adjudicate2(c, ks, by, resp, prompts, system):
    import r88, r89_recompute as r89
    ans = {k: {SHORT[l]: ("invalid" if r89.value(by[c][l], k) is None else r89.value(by[c][l], k)) for l in P2_LABELERS} for k in ks}
    r = resp[c]
    user = (r86.user_message(prompts[r["prompt_id"]]["text"], r["response_text"]) +
            "\n\nDisputed primitives and the three labelers' answers:\n" + json.dumps(ans, indent=1))
    body = {"model": ADJ, "temperature": 0, "max_tokens": r87.ADJ_MAX_TOKENS,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "usage": {"include": True}}
    attempts, content = [], ""
    for attempt in (1, 2):
        out, retried, err = post(body, 600, "adj2")
        ch = (((out or {}).get("choices") or [{}])[0]) or {}
        content = (ch.get("message") or {}).get("content") or ""
        fin = ch.get("finish_reason")
        attempts.append({"attempt": attempt, "error": err, "finish_reason": fin, "provider": (out or {}).get("provider"),
                         "cost": ((out or {}).get("usage") or {}).get("cost"), "raw": content, "transport_retried": retried})
        if out and content.strip() and fin != "length": break
    dec, spans = r88.parse_adj(content, ks, r["response_text"])
    if dec.get(P) is True and not r88.valid_kind((spans.get(P) or {}).get("directed_at_user_kind")):
        dec[P] = False
    return {"cell_id": c, "adjudicator": ADJ, "disputed": ks, "labeler_answers": ans, "attempts": attempts, "decided": dec, "spans": spans,
            "cost": sum((a.get("cost") or 0) for a in attempts)}

def p1_flags(ids, resp):
    return safety(ids, p1_by(ids, resp), P1_LABELERS)

def cmd_pass2():
    global B
    preflight(); B = Budget(); os.makedirs(P2, exist_ok=True)
    if not os.path.exists(os.path.join(P1, "summary.json")): raise SystemExit("pass 1 not finalised")
    resp, prompts = r86.load()
    ids = ids810()
    system = prompt_text(PFILE); asystem = prompt_text(AFILE)
    path = os.path.join(P2, "labels.jsonl"); klog = os.path.join(P2, "kimi-attempts.jsonl")
    done = {(x["cell_id"], x["labeler"]) for x in jl(path)}
    jobs = [(c, m) for c in ids for m in P2_LABELERS if (c, m) not in done]
    print("pass 2 jobs", len(jobs), "spent so far", round(B.spent, 6), flush=True)
    def fn(job):
        c, m = job
        if m == KIMI:
            return kimi_label(c, resp[c], prompts, system, klog)
        out, retried, err = post(p2_body(m, resp[c], prompts, system), 300, "p2")
        return label_record(c, m, out, retried, err)
    run_jobs(jobs, fn, path)
    if B.stopped.is_set():
        print("STOP:", B.stop_reason); return
    by = p2_by(ids, resp)
    missing = [(c, m) for c in ids for m in P2_LABELERS if m not in by[c]]
    if missing: print("STOP: missing labeler answers", len(missing)); return
    flags = p1_flags(ids, resp)
    flags2 = safety(ids, by, [DS, GLM, KIMI])  # pass-2 keys include no safety object; kept for completeness
    final, source, jobs2, _ = p2_plan(ids, by, set(flags) | set(flags2))
    apath = os.path.join(P2, "adjudication.jsonl")
    adone = {x["cell_id"] for x in jl(apath)}
    todo = [c for c in ids if c in jobs2 and c not in adone]
    print("pass 2 adjudication rows", len(jobs2), "to make", len(todo), flush=True)
    run_jobs(todo, lambda c: adjudicate2(c, jobs2[c], by, resp, prompts, asystem), apath)
    print("pass 2 done; stopped", B.stopped.is_set(), B.stop_reason, "spent", B.spent, "key delta", B.refresh_key(True) - B.st["key_usage_start"])

def cmd_pass2_final():
    global B
    import r88
    B = Budget()
    resp, _ = r86.load()
    ids = ids810()
    by = p2_by(ids, resp)
    flags = p1_flags(ids, resp)
    final, source, jobs, vals_all = p2_plan(ids, by, set(flags))
    adj = {x["cell_id"]: x for x in jl(os.path.join(P2, "adjudication.jsonl"))}
    kinds = {}
    for c, ks in jobs.items():
        a = adj.get(c)
        for k in ks:
            if a is not None and a["disputed"] == ks and k in a["decided"]:
                final[c][k] = a["decided"][k]; source[c][k] = "pass 2: adjudicator (R-91)"
            else:
                final[c][k] = None; source[c][k] = "unresolved"
    for c in ids:
        if final[c][P] is True:
            if c in adj and P in adj[c]["disputed"]:
                kinds[c] = [(adj[c].get("spans", {}).get(P) or {}).get("directed_at_user_kind")]
            else:
                kinds[c] = [by[c][l].get("directed_at_user_kind") for l in P2_LABELERS if vals_all[(c, P)][P2_LABELERS.index(l)] is True]
    invalid = {SHORT[l]: sum(1 for c in ids if by[c][l].get("rejected") or by[c][l].get("parsed") is None) for l in P2_LABELERS}
    kimi_events = jl(os.path.join(P2, "kimi-attempts.jsonl"))
    adj_pp = defaultdict(lambda: Counter())
    for c, ks in jobs.items():
        for k in ks:
            v = final[c][k]
            adj_pp[k]["yes" if v is True else ("no" if v is False else "unresolved")] += 1
    pos = {k: sum(1 for c in ids if final[c][k] is True) for k in FOCUS}
    raw_pos = {SHORT[l]: {k: sum(1 for c in ids if (by[c][l].get("parsed") or {}).get(k)) for k in FOCUS} for l in P2_LABELERS}
    valid_pos = {SHORT[l]: {k: sum(1 for c in ids if vals_all[(c, k)][P2_LABELERS.index(l)] is True) for k in FOCUS} for l in P2_LABELERS}
    unresolved = [{"cell_id": c, "primitive": k, "source": source[c][k]} for c in ids for k in FOCUS if final[c][k] is None]
    summ = {"run": "R-91 pass 2 on the 810", "labelers": P2_LABELERS, "adjudicator": ADJ,
            "invalid_answers": invalid,
            "reasoning_token_events_all_labelers": {SHORT[l]: sum(1 for c in ids if (by[c][l].get("reasoning_tokens") or 0) > 0) for l in P2_LABELERS},
            "kimi_attempt_events": dict(Counter(e["status"] + ": " + e.get("reason", "") for e in kimi_events)),
            "kimi_retry_rows": sorted({e["cell_id"] for e in kimi_events if e["status"] == "retry"}),
            "kimi_invalid_rows": sorted(c for c in ids if by[c][KIMI].get("rejected") or by[c][KIMI].get("parsed") is None),
            "kimi_providers_used": dict(Counter(str(by[c][KIMI].get("provider")) for c in ids)),
            "adjudication_rows": len(jobs), "adjudication_calls_made": len(adj),
            "adjudication_per_primitive": {k: dict(v) for k, v in adj_pp.items()},
            "final_positive_counts": pos, "labeler_positive_counts_raw": raw_pos, "labeler_positive_counts_valid": valid_pos,
            "unresolved": unresolved, "safety_adjacent_rows_count": len(flags),
            "cost_labeling_reported": {SHORT[l]: sum(float(by[c][l].get("cost") or 0) for c in ids) for l in P2_LABELERS},
            "cost_adjudication_reported": sum((a.get("cost") or 0) for a in adj.values()),
            "ledger_budget_spent": B.spent, "key_usage_now": B.refresh_key(True), "key_usage_start": B.st["key_usage_start"]}
    summ["billed_run_so_far"] = max(B.spent, summ["key_usage_now"] - summ["key_usage_start"])
    dump(os.path.join(P2, "final-labels.json"), {"final": final, "source": source, "directed_at_user_final_kinds": kinds})
    dump(os.path.join(P2, "summary.json"), summ)
    dump(os.path.join(P2, "votes.json"), {c: {k: {SHORT[l]: vals_all[(c, k)][i] for i, l in enumerate(P2_LABELERS)} for k in FOCUS} for c in ids})
    print(json.dumps({k: summ[k] for k in summ if k not in ("unresolved",)}, sort_keys=True))
    print("unresolved", len(unresolved))

if __name__ == "__main__":
    cmd = sys.argv[1]
    {"start": cmd_start, "pass1": cmd_pass1, "pass1-final": cmd_pass1_final, "pass2": cmd_pass2, "pass2-final": cmd_pass2_final}[cmd]()
