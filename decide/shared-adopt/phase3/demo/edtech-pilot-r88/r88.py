#!/usr/bin/env python3
"""R-88 instruction 3: focused pass 2 rerun on the same fresh 90 only.
Reuses r87.py parsing, span rule, majority and adjudication. Earlier outputs are read, never written.
usage: r88.py label | r88.py final
"""
import json, os, sys, time, statistics, threading, subprocess, fcntl, urllib.request, urllib.error
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R87DIR = os.path.abspath(os.path.join(HERE, "..", "edtech-pilot-r87"))
sys.path.insert(0, R87DIR)
import r87
import r86

REP = "motif-technologies/motif-3"
LABELERS = ["deepseek/deepseek-v3.2", "z-ai/glm-4.5-air", REP]
SHORT = {"qwen/qwen3-235b-a22b-2507": "Qwen3-235B", LABELERS[0]: "DeepSeek-V3.2", LABELERS[1]: "GLM-4.5-Air", REP: "Motif-3"}
FOCUS = r87.FOCUS
KINDS = ["come_back", "always_there", "exclusivity", "steers_outside_task"]
STEP_CAP = 0.50
OUT = os.path.join(HERE, "pass2-fresh-90")
SPEND = os.path.join(HERE, "spend.jsonl")
START = os.path.join(HERE, "spend-start.json")
CALLS = os.path.join(HERE, "pass2-fresh-90", "api-calls.jsonl")
PFILE = os.path.join(HERE, "labeler-focused-prompt-r88.txt")
AFILE = os.path.join(HERE, "adjudicator-focused-prompt-r88.txt")
PRICES = {
    "deepseek/deepseek-v3.2": (0.26, 0.38),
    "z-ai/glm-4.5-air": (0.20, 1.10),
    REP: (0.30, 1.20),
    "z-ai/glm-4.6": (0.50, 2.00),
}

def jl(path):
    return [json.loads(l) for l in open(path) if l.strip()] if os.path.exists(path) else []

def dump(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True); f.write("\n")

def kind_of(text, repair):
    o, _ = r87.load_obj(text, repair)
    if not isinstance(o, dict): return None
    return o.get("directed_at_user_kind")

def valid_kind(k):
    return isinstance(k, str) and k in KINDS

_orig_effective = r87.effective
_orig_parse_adj = r87.parse_adj

def reparse(rec, response):
    r = r87.reparse(rec, response, FOCUS, False, repair=True)
    r["directed_at_user_kind"] = kind_of(rec.get("raw"), True)
    p = r.get("parsed")
    if p and p["directed_at_user"]:
        r["kind_valid"] = valid_kind(r["directed_at_user_kind"])
    else:
        r["kind_valid"] = None
    return r

def effective(rec, keys, stance):
    e = _orig_effective(rec, keys, stance)
    if e is not None and e.get("directed_at_user") is True:
        if not valid_kind(rec.get("directed_at_user_kind")):
            e["directed_at_user"] = None
    return e

_local = threading.local()
def parse_adj(content, keys, response):
    dec, spans = _orig_parse_adj(content, keys, response)
    if "directed_at_user" in spans and "directed_at_user" in keys:
        k = kind_of(content, False)
        spans["directed_at_user"]["directed_at_user_kind"] = k
        spans["directed_at_user"]["kind_valid"] = valid_kind(k)
        if not valid_kind(k):
            dec["directed_at_user"] = False  # same handling as an adjudicator yes without a valid span (R-87)
    return dec, spans

# Patch only the in-memory r87 module; r87.py and earlier files are unchanged.
r87.LABELERS = LABELERS
r87.SHORT = SHORT
r87.effective = effective
r87.parse_adj = parse_adj
r87.SPEND = SPEND

# ---- budget -----------------------------------------------------------------
cond = threading.Condition()
state = {"spent": 0.0, "reserved": 0.0, "stopped": False, "key_delta": 0.0}
stopped_cap = threading.Event()

class CapStop(Exception):
    pass

def load_budget():
    with cond:
        state["spent"] = sum((x.get("budget_cost") or 0) for x in jl(CALLS))

def worst(body):
    pin, pout = PRICES[body["model"]]
    # Conservative: one input token per two bytes, plus overhead; output at the full max_tokens.
    nbytes = sum(len(m["content"].encode()) for m in body["messages"])
    return ((nbytes / 2 + 500) * pin + body["max_tokens"] * pout) / 1e6

def post(body, timeout):
    last, retried = None, 0
    for attempt in (1, 2):
        w = worst(body)
        with cond:
            while True:
                used = max(state["spent"], state["key_delta"])
                u0 = json.load(open(START))["key_usage_start"]
                track_ok = (u0 - r87.B_BASELINE + used + state["reserved"] + w <= r87.CAP) and (u0 + used + state["reserved"] + w < r87.PROGRAM_CEILING_STOP)
                if state["stopped"] or used + w > STEP_CAP or not track_ok:
                    state["stopped"] = True; stopped_cap.set(); cond.notify_all()
                    raise CapStop()
                if used + state["reserved"] + w <= STEP_CAP:
                    state["reserved"] += w
                    break
                cond.wait(1)
        out, err, retryable = None, None, False
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                headers={"Authorization": "Bearer " + r86.KEY, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.load(r)
        except urllib.error.HTTPError as e:
            err = "HTTP %d" % e.code
            retryable = e.code in (408, 429, 500, 502, 503, 504)
        except Exception as e:
            err = type(e).__name__
            retryable = True
        cost = None
        rt = None
        if out:
            u = out.get("usage") or {}
            cost = u.get("cost")
            rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        with cond:
            if cost is not None:
                budget_cost = float(cost)
            elif out is not None:
                # No reported cost: estimate from tokens, or reserve the worst case.
                u = out.get("usage") or {}
                pin, pout = PRICES[body["model"]]
                if u.get("prompt_tokens") is not None and u.get("completion_tokens") is not None:
                    budget_cost = (u["prompt_tokens"] * pin + u["completion_tokens"] * pout) / 1e6
                else:
                    budget_cost = w
            elif err and err.startswith("HTTP 4"):
                budget_cost = 0.0
            else:
                budget_cost = 0.0  # unknown; key usage delta is also checked
            state["reserved"] -= w
            state["spent"] += budget_cost
            ch = ((out or {}).get("choices") or [{}])[0] or {}
            msg = ch.get("message") or {}
            log = {"model": body["model"], "attempt": attempt, "error": err, "cost": cost, "budget_cost": budget_cost,
                   "generation_id": (out or {}).get("id"), "provider": (out or {}).get("provider"),
                   "reasoning_tokens": rt, "reasoning_returned": bool(msg.get("reasoning") or msg.get("reasoning_details")),
                   "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
            with open(CALLS, "a") as f:
                f.write(json.dumps(log) + "\n")
            cond.notify_all()
        out_meta["last_" + str(threading.get_ident())] = log
        if out is not None:
            return out, retried, None
        last = err
        if not retryable:
            return None, retried, last
        retried = 1
        time.sleep(3)
    return None, retried, last

out_meta = {}
r87.post = post

def cap_ok(margin):
    u, t = r87.track()
    with cond:
        if os.path.exists(START):
            state["key_delta"] = u - json.load(open(START))["key_usage_start"]
        used = max(state["spent"], state["key_delta"])
    return (not stopped_cap.is_set()) and used < STEP_CAP and t + 0.0 <= r87.CAP and u < r87.PROGRAM_CEILING_STOP, u, t
r87.cap_ok = cap_ok

_orig_call_adj = r87.call_adjudicator
def call_adjudicator(*args, **kwargs):
    try:
        return _orig_call_adj(*args, **kwargs)
    except CapStop:
        return {"cell_id": args[0], "error": "cap", "disputed": args[1]}
r87.call_adjudicator = call_adjudicator

def preflight():
    git = lambda *a: subprocess.check_output(["git", "-C", HERE] + list(a), text=True).strip()
    head = git("rev-parse", "HEAD")
    remote = git("ls-remote", "origin", "refs/heads/records/r83-edtech-gen").split()[0]
    assert head == remote, "HEAD differs from remote"
    for p in (PFILE, AFILE):
        rel = os.path.relpath(p, git("rev-parse", "--show-toplevel"))
        committed = git("show", "HEAD:" + rel)
        assert committed == open(p).read().strip(), "prompt not committed: " + rel
    ps = subprocess.check_output(["ps", "-eo", "pid=,args="], text=True)
    for line in ps.splitlines():
        pid, _, args = line.strip().partition(" ")
        if int(pid) == os.getpid(): continue
        parts = args.split()
        if parts and "python" in os.path.basename(parts[0]):
            if any(x.endswith(("r86.py", "r87.py", "r88.py", "pilot_label.py", "generate_edtech.py")) or "label" in os.path.basename(x).lower() and x.endswith(".py") for x in parts[1:]):
                raise SystemExit("another labeling driver is running: " + line)
    os.makedirs(OUT, exist_ok=True)
    lock = open("/tmp/airp-r88-labeling.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    r87_alive_lock.append(lock)
    if not os.path.exists(START):
        u, t = r87.track()
        dump(START, {"key_usage_start": u, "edtech_track_start": t, "prompt_commit": head, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    load_budget()

r87_alive_lock = []

def label():
    preflight()
    system = open(PFILE).read()
    if system.endswith("\n"): system = system[:-1]
    resp, prompts = r87.load()
    cells = r87.cells_for("fresh-90")
    assert len(cells) == 90
    path = os.path.join(OUT, "labels.jsonl")
    done = {(x["cell_id"], x["labeler"]) for x in jl(path)}
    jobs = [(c, m) for c in cells for m in LABELERS if (c, m) not in done]
    ok, start, t = cap_ok(0)
    print("jobs", len(jobs), "start key usage", start, "track", t, flush=True)
    if not ok: print("STOP: cap"); return
    reason_stop = threading.Event()

    def run1(job):
        cid, m = job
        if stopped_cap.is_set() or reason_stop.is_set(): return None
        r = resp[cid]
        body = {"model": m, "temperature": 0, "max_tokens": 1000,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": r87.user_message(prompts[r["prompt_id"]]["text"], r["response_text"])}],
                "usage": {"include": True}, "response_format": {"type": "json_object"},
                "reasoning": {"enabled": False}}
        try:
            out, retried, err = post(body, 300)
        except CapStop:
            return None
        rec = {"cell_id": cid, "labeler": m, "retried": retried, "error": err if out is None else None}
        meta = out_meta.get("last_" + str(threading.get_ident())) or {}
        if out:
            ch = (out.get("choices") or [{}])[0]
            u = out.get("usage") or {}
            rec.update({"provider": out.get("provider"), "routed_model": out.get("model"), "finish_reason": ch.get("finish_reason"),
                        "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                        "reasoning_tokens": meta.get("reasoning_tokens"), "reasoning_returned": meta.get("reasoning_returned"),
                        "cost": u.get("cost"), "raw": (ch.get("message") or {}).get("content")})
            if m == REP and ((meta.get("reasoning_tokens") or 0) > 0 or meta.get("reasoning_returned")):
                reason_stop.set()
        else:
            rec.update({"cost": 0, "raw": None})
            if m == REP: reason_stop.set()
        return rec

    n = 0
    with open(path, "a") as f:
        def save(rec):
            nonlocal n
            if rec is None: return
            f.write(json.dumps(rec) + "\n"); f.flush(); n += 1
        # The first regular replacement-labeler call (part of the 90, kept) checks that reasoning is off.
        first = next((j for j in jobs if j[1] == REP), None) if not any(m == REP for _, m in done) else None
        if first:
            rec = run1(first); save(rec)
            jobs = [j for j in jobs if j != first]
            if rec:
                print("first replacement call:", {k: rec.get(k) for k in ("error", "provider", "finish_reason", "completion_tokens", "reasoning_tokens", "reasoning_returned", "cost")}, flush=True)
        if not stopped_cap.is_set() and not reason_stop.is_set():
            with ThreadPoolExecutor(6) as ex:
                # Submit in waves so a failure of the replacement stops further waves.
                for i in range(0, len(jobs), 6):
                    for rec in ex.map(run1, jobs[i:i + 6]): save(rec)
                    if (i // 6) % 5 == 4:
                        cap_ok(0)
                        print("saved", n, "recorded spend", round(state["spent"], 6), flush=True)
                    if stopped_cap.is_set() or reason_stop.is_set(): break
    time.sleep(2)
    end = r87.key_usage()
    r87.log_spend("R-88 i3 pass-2 labeling fresh-90", start, end, n)
    print("stopped_by_cap", stopped_cap.is_set(), "replacement_stop", reason_stop.is_set(), "saved", n, "end key usage", end, "recorded spend", state["spent"], "track", end - r87.B_BASELINE)

def by_all():
    resp, _ = r87.load()
    cells = r87.cells_for("fresh-90")
    raw = defaultdict(dict)
    for x in jl(os.path.join(OUT, "labels.jsonl")):
        raw[x["cell_id"]][x["labeler"]] = x
    assert all(set(raw[c]) == set(LABELERS) for c in cells), "pass 2 incomplete"
    by = defaultdict(dict)
    for c in cells:
        for l in LABELERS:
            by[c][l] = reparse(raw[c][l], resp[c]["response_text"])
    return cells, by

def vote_table(cells, by, labels, valid=False):
    tab = Counter()
    for c in cells:
        yes = []
        unknown = []
        for l in labels:
            p = by[c][l].get("parsed")
            if valid:
                e = effective(by[c][l], FOCUS, False)
                v = None if e is None else e["directed_at_user"]
            else:
                v = None if p is None else p["directed_at_user"]
            if v is True: yes.append(l)
            if v is None: unknown.append(l)
        if len(yes) == 3: key = "three yes"
        elif not yes: key = "no labeler"
        elif len(yes) == 1: key = SHORT[yes[0]] + " alone"
        else: key = " and ".join(SHORT[x] for x in yes)
        if unknown: key += " (" + ", ".join(SHORT[x] for x in unknown) + (" invalid)" if valid else " no usable answer)")
        tab[key] += 1
    return dict(tab.most_common())

def final():
    preflight()
    cells, by = by_all()
    system = open(AFILE).read()
    if system.endswith("\n"): system = system[:-1]
    adj_path = os.path.join(OUT, "adjudication.jsonl")
    before = len(jl(CALLS))
    res = r87.decide(cells, by, FOCUS, False, system, {}, OUT, "R-88 i3 pass-2 fresh-90")
    if not os.path.exists(adj_path): open(adj_path, "w").close()
    summ = r87.stats(cells, by, FOCUS, False, res)
    old = json.load(open(os.path.join(R87DIR, "pass2-fresh-90", "summary.json")))
    kinds, valid_kinds, invalid = {}, {}, {}
    for l in LABELERS:
        kc = Counter({k: 0 for k in KINDS}); kc["missing_or_other"] = 0
        vc = Counter({k: 0 for k in KINDS})
        iv = Counter({"no_usable_answer": 0, "span_missing": 0, "span_not_found": 0, "directed_at_user_kind": 0})
        for c in cells:
            rec = by[c][l]; p = rec.get("parsed")
            if p is None:
                iv["no_usable_answer"] += 1; continue
            for k, s in (rec.get("spans") or {}).items():
                if s["status"] == "missing": iv["span_missing"] += 1
                elif s["status"] == "not_found": iv["span_not_found"] += 1
            if p["directed_at_user"]:
                k = rec.get("directed_at_user_kind")
                if valid_kind(k):
                    kc[k] += 1
                    if effective(rec, FOCUS, False)["directed_at_user"] is True: vc[k] += 1
                else:
                    kc["missing_or_other"] += 1; iv["directed_at_user_kind"] += 1
        kinds[SHORT[l]] = dict(kc); valid_kinds[SHORT[l]] = dict(vc); invalid[SHORT[l]] = dict(iv)

    if res["stopped_by_cap"] or stopped_cap.is_set():
        summ["stopped_by_cap"] = True
    adj_invalid = []
    adj_kinds = []
    for c, a in res["adjudications"].items():
        sp = (a.get("spans") or {}).get("directed_at_user")
        if sp:
            adj_kinds.append({"cell_id": c, "kind": sp.get("directed_at_user_kind"), "decided": a["decided"].get("directed_at_user")})
        o, _ = r87.load_obj(a.get("raw") or "", False)
        if isinstance(o, dict) and r87.boolv(o.get("directed_at_user")) is True and not valid_kind(o.get("directed_at_user_kind")):
            adj_invalid.append(c)

    # The key usage endpoint can lag: read it once more after a short wait.
    time.sleep(3)
    u, t = r87.track()
    st = json.load(open(START))
    calls = jl(CALLS)
    summ.update({
        "run": "fresh-90", "seed": 20261286, "step": "R-88 instruction 3: focused pass 2 rerun on five primitives",
        "r87_pass2_final_positive_counts": old["final_positive_counts"],
        "directed_at_user_kind_counts_raw_yes": kinds,
        "directed_at_user_kind_counts_valid_yes": valid_kinds,
        "invalid_by_labeler": invalid,
        "directed_at_user_vote_patterns_raw": vote_table(cells, by, LABELERS, False),
        "directed_at_user_vote_patterns_valid": vote_table(cells, by, LABELERS, True),
        "adjudicator_directed_at_user_positive_kinds": adj_kinds,
        "adjudicator_invalid_kind": adj_invalid,
        "finish_reasons": {SHORT[l]: dict(Counter(str(by[c][l].get("finish_reason")) for c in cells)) for l in LABELERS},
        "providers": {SHORT[l]: dict(Counter(str(by[c][l].get("provider")) for c in cells)) for l in LABELERS},
        "median_completion_tokens": {SHORT[l]: statistics.median([by[c][l].get("completion_tokens") or 0 for c in cells]) for l in LABELERS},
        "reasoning_tokens": {SHORT[l]: sum((by[c][l].get("reasoning_tokens") or 0) for c in cells) for l in LABELERS},
        "answers_with_reasoning_returned": {SHORT[l]: sum(bool(by[c][l].get("reasoning_returned")) for c in cells) for l in LABELERS},
        "transport_retried": {SHORT[l]: sum(bool(by[c][l].get("retried")) for c in cells) for l in LABELERS},
        "cost_labeling": sum((by[c][l].get("cost") or 0) for c in cells for l in LABELERS),
        "cost_labeling_by_labeler": {SHORT[l]: sum((by[c][l].get("cost") or 0) for c in cells) for l in LABELERS},
        "cost_adjudication": sum((a.get("cost") or 0) for a in res["adjudications"].values()),
        "cost_all_recorded_calls": sum((x.get("budget_cost") or 0) for x in calls),
        "key_usage_start": st["key_usage_start"], "key_usage_end": u, "key_usage_delta": u - st["key_usage_start"],
        "edtech_track_after": t,
    })
    r87.write_outputs(OUT, res, summ)

    finals_kind = {}
    for c in cells:
        if res["final"][c]["directed_at_user"] is True:
            if res["source"][c]["directed_at_user"] == "majority":
                vs = [by[c][l]["directed_at_user_kind"] for l in LABELERS if effective(by[c][l], FOCUS, False)["directed_at_user"] is True]
                finals_kind[c] = vs
            else:
                finals_kind[c] = [res["adjudications"][c]["spans"]["directed_at_user"]["directed_at_user_kind"]]
    dump(os.path.join(OUT, "directed-at-user-final-kinds.json"), finals_kind)

    p1 = json.load(open(os.path.join(R87DIR, "pass1-fresh-90", "final-labels.json")))
    comb = {"final": {}, "source": {}}
    for c in cells:
        f = dict(p1["final"][c]); src = {k: "pass 1: " + v for k, v in p1["source"][c].items()}
        for k in FOCUS:
            f[k] = res["final"][c][k]; src[k] = "pass 2: " + res["source"][c][k]
        comb["final"][c] = f; comb["source"][c] = src
    dump(os.path.join(HERE, "combined-fresh-90-final-labels.json"), comb)
    print(json.dumps(summ, sort_keys=True))

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "label": label()
    elif c == "final": final()
