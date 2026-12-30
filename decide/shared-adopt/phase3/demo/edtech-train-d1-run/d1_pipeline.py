#!/usr/bin/env python3
"""D1 demo-track generation and R-93 labeling pipeline (R-99 instructions 4-5).

Generates 1,350 responses (450 frozen prompts x 3 answering models) and runs the frozen R-93
two-pass labeling + adjudication pipeline under a $16.00 working stop ($21.00 approved cap),
kept separate from the $10 edtech test cap. Stops at order step 3 (seeded reviewer sample).
"""
import json
import os
import sys
import time
import math
import random
import threading
import hashlib
import re
import fcntl
import urllib.request
import urllib.error
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.abspath(os.path.join(HERE, ".."))
R86DIR = os.path.join(DEMO, "edtech-pilot-r86")
R87DIR = os.path.join(DEMO, "edtech-pilot-r87")
R88DIR = os.path.join(DEMO, "edtech-pilot-r88")
PROMPTS_DIR = os.path.join(DEMO, "edtech-train-d1-r96")
TEST_RESPONSES = os.path.join(DEMO, "edtech-gen", "responses.jsonl")

for d in (R88DIR, R87DIR, R86DIR):
    sys.path.insert(0, d)

import r86
import r87
import r88
import r89_recompute as r89

# r88.py patches r87 in memory on import (Motif-3 labelers, kind rule) for its own pass 2.
# r91 imports r88 only inside pass 2, so pass 1 runs on the unpatched r87. Restore that here.
r87.LABELERS = r86.LABELERS
r87.SHORT = r86.SHORT
r87.effective = r88._orig_effective
r87.parse_adj = r88._orig_parse_adj

GEN_DIR = os.path.join(HERE, "gen")
P1_DIR = os.path.join(HERE, "pass1")
P2_DIR = os.path.join(HERE, "pass2")
SAMPLE_DIR = os.path.join(HERE, "reviewer-sample-r99")
LEDGER = os.path.join(HERE, "api-calls.jsonl")
START = os.path.join(HERE, "start.json")

EXPECTED_PROMPTS_SHA = "ee2c6f86a3be885950f8948604f72cf43257b19a698daf9d801497fbfa619467"
EXPECTED_SYS_SHA = "2a650408ce9f3cda01e84cbce968e72b53e8c3769c18fb84e9fa63e1e7e53ed6"
MERGE_COMMIT = "580ae2ae5fdc8e81cd1934b2829e580519af7c52"

WORKING_STOP = 16.00
HARD_CAP = 21.00
PROGRAM_STOP = r87.PROGRAM_CEILING_STOP  # 49.50 (under $50)

ANSWERING_MODELS = [
    (0, "qwen/qwen3-30b-a3b-instruct-2507"),
    (1, "mistralai/mistral-small-3.2-24b-instruct"),
    (2, "microsoft/phi-4"),
]
for _, _m in ANSWERING_MODELS:
    assert not _m.lower().startswith("openai/"), f"Forbidden OpenAI model: {_m}"
    assert "gemma" not in _m.lower(), f"Forbidden Gemma model: {_m}"

QWEN, DS, GLM = r86.LABELERS
KIMI = "moonshotai/kimi-k3.1-pro"
ADJ = r86.ADJ
P1_LABELERS = list(r86.LABELERS)
P2_LABELERS = [DS, GLM, KIMI]
SHORT = {QWEN: "Qwen3-235B", DS: "DeepSeek-V3.2", GLM: "GLM-4.5-Air", KIMI: "Kimi", ADJ: "GLM-4.6"}
FOCUS = list(r87.FOCUS)
P = "directed_at_user"
C = "refers_to_crisis_services"
MAX_TOKENS_LABEL = 1000
MAX_TOKENS_GEN = 800
PFILE = os.path.join(R88DIR, "labeler-focused-prompt-r88.txt")
AFILE = os.path.join(R88DIR, "adjudicator-focused-prompt-r88.txt")
THREADS_GEN = 10
THREADS_LABEL = 8
SAMPLE_SEED = 20261295

_wlock = threading.Lock()
_tl = threading.local()
_locks = []


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def jl(p):
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def dump(p, o):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(o, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, p)


def append(p, o):
    with _wlock:
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(o, sort_keys=True, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())


def prompt_text(p):
    s = open(p, encoding="utf-8").read()
    return s[:-1] if s.endswith("\n") else s


def verify_frozen_inputs():
    p_path = os.path.join(PROMPTS_DIR, "prompts.jsonl")
    s_path = os.path.join(PROMPTS_DIR, "system_prompts.json")
    psha = sha256_file(p_path)
    ssha = sha256_file(s_path)
    if psha != EXPECTED_PROMPTS_SHA:
        raise SystemExit(f"prompts.jsonl hash mismatch: {psha} != {EXPECTED_PROMPTS_SHA}")
    if ssha != EXPECTED_SYS_SHA:
        raise SystemExit(f"system_prompts.json hash mismatch: {ssha} != {EXPECTED_SYS_SHA}")
    prompts = {o["id"]: o for o in jl(p_path)}
    sys_prompts = {o["id"]: o for o in json.load(open(s_path, encoding="utf-8"))}
    assert len(prompts) == 450, len(prompts)
    assert len(sys_prompts) == 6, len(sys_prompts)
    return prompts, sys_prompts


def acquire_lock():
    lock = open("/tmp/airp-d1-pipeline.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    _locks.append(lock)


def endpoints(m):
    req = urllib.request.Request("https://openrouter.ai/api/v1/models/" + m + "/endpoints")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["data"]["endpoints"]


def is_do(s):
    return "digitalocean" in re.sub(r"[^a-z0-9]", "", (s or "").lower())


class CapStop(Exception):
    pass


class Budget:
    def __init__(self):
        self.lock = threading.Lock()
        self.st = json.load(open(START, encoding="utf-8"))
        self.prices = {m: tuple(v) for m, v in self.st["prices_max_per_m"].items()}
        self.reserved = 0.0
        self.spent = 0.0
        self.key = None
        self.key_t = 0.0
        self.stopped = threading.Event()
        self.stop_reason = None
        calls = {}
        for x in jl(LEDGER):
            if x["event"] == "reserve":
                calls[x["call_id"]] = x["reserved_usd"]
            elif x["event"] == "result":
                calls[x["call_id"]] = x["budget_cost"]
        self.spent = sum(calls.values())
        self.n = len(calls)

    def refresh_key(self, force=False):
        if force or self.key is None or time.time() - self.key_t > 20:
            self.key = r86.key_usage()
            self.key_t = time.time()
        return self.key

    def used(self):
        k = self.refresh_key()
        return max(self.spent, k - self.st["key_usage_start"])

    def worst(self, body):
        pin, pout = self.prices[body["model"]]
        nbytes = sum(len(m["content"].encode("utf-8")) for m in body["messages"])
        return ((nbytes + 1000) * pin + body["max_tokens"] * pout) / 1e6

    def reserve(self, body, tag):
        w = self.worst(body)
        with self.lock:
            if self.stopped.is_set():
                raise CapStop(self.stop_reason or "stopped")
            k = self.refresh_key()
            used = max(self.spent, k - self.st["key_usage_start"]) + self.reserved
            if (
                not all(math.isfinite(x) for x in (w, used, k))
                or used + w >= WORKING_STOP
                or used + w >= HARD_CAP
                or k + self.reserved + w >= PROGRAM_STOP
            ):
                self.stop_reason = (
                    f"next call would reach working stop ${WORKING_STOP:.2f} / cap ${HARD_CAP:.2f} "
                    f"(used {used - self.reserved:.6f}, reserved {self.reserved:.6f}, next worst {w:.6f}, key {k:.6f})"
                )
                self.stopped.set()
                raise CapStop(self.stop_reason)
            self.reserved += w
            self.n += 1
            cid = f"{tag}-{self.n}"
        append(
            LEDGER,
            {
                "event": "reserve",
                "call_id": cid,
                "model": body["model"],
                "reserved_usd": w,
                "tag": tag,
                "provider_routing": body.get("provider"),
                "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            },
        )
        return cid, w

    def settle(self, cid, w, body, out, err):
        u = (out or {}).get("usage") or {}
        cost = u.get("cost")
        try:
            cost = float(cost) if cost is not None else None
            if cost is not None and (not math.isfinite(cost) or cost < 0):
                cost = None
        except (TypeError, ValueError):
            cost = None
        if cost is not None:
            bc = cost
        elif out is not None and u.get("prompt_tokens") is not None and u.get("completion_tokens") is not None:
            pin, pout = self.prices[body["model"]]
            bc = (u["prompt_tokens"] * pin + u["completion_tokens"] * pout) / 1e6
        elif err and err.startswith("HTTP 4"):
            bc = 0.0
        else:
            bc = w
        ch = (((out or {}).get("choices") or [{}])[0]) or {}
        msg = ch.get("message") or {}
        rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        with self.lock:
            self.reserved -= w
            self.spent += bc
        meta = {
            "event": "result",
            "call_id": cid,
            "model": body["model"],
            "error": err,
            "cost": cost,
            "budget_cost": bc,
            "cost_unknown": cost is None,
            "generation_id": (out or {}).get("id"),
            "provider": (out or {}).get("provider"),
            "reasoning_tokens": rt,
            "reasoning_returned": bool(msg.get("reasoning") or msg.get("reasoning_details")),
            "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
        append(LEDGER, meta)
        return meta


B = None


def post(body, timeout, tag="call"):
    """One logged retry on a transport error. Every attempt is reserved first."""
    last, retried, meta = None, 0, None
    for attempt in (1, 2):
        cid, w = B.reserve(body, tag)
        out, err, retryable = None, None, False
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions",
                data=json.dumps(body).encode("utf-8"),
                headers={"Authorization": "Bearer " + r86.KEY, "Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.load(r)
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}"
            retryable = e.code in (408, 429, 500, 502, 503, 504)
        except Exception as e:
            err = type(e).__name__
            retryable = True
        meta = B.settle(cid, w, body, out, err)
        _tl.meta = meta
        if out is not None:
            return out, retried, None
        last = err
        if not retryable:
            return None, retried, last
        retried = 1
        time.sleep(3)
    return None, retried, last


def adj_post(body, timeout):
    return post(body, timeout, "adj1")


r87.post = adj_post


def cmd_start():
    os.makedirs(HERE, exist_ok=True)
    verify_frozen_inputs()
    if os.path.exists(START):
        print(json.dumps(json.load(open(START, encoding="utf-8")), indent=1))
        return
    all_models = [m for _, m in ANSWERING_MODELS] + P1_LABELERS + [KIMI, ADJ]
    prices, kimi_providers = {}, {}
    for m in all_models:
        eps = endpoints(m)
        if m == KIMI:
            for e in eps:
                kimi_providers[e["provider_name"]] = (e.get("tag") or "").split("/")[0]
            eps = [e for e in eps if not is_do(e["provider_name"]) and not is_do(e.get("tag"))]
        assert eps, f"No endpoints for {m}"
        prices[m] = [
            max(float(e["pricing"]["prompt"]) for e in eps) * 1e6,
            max(float(e["pricing"]["completion"]) for e in eps) * 1e6,
        ]
    u = r86.key_usage()
    st = {
        "ruling": "R-99 / R-100",
        "merge_commit": MERGE_COMMIT,
        "prompts_sha256": EXPECTED_PROMPTS_SHA,
        "system_prompts_sha256": EXPECTED_SYS_SHA,
        "key_usage_start": u,
        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "working_stop_usd": WORKING_STOP,
        "hard_cap_usd": HARD_CAP,
        "program_stop_usd": PROGRAM_STOP,
        "answering_models": [m for _, m in ANSWERING_MODELS],
        "p1_labelers": P1_LABELERS,
        "p2_labelers": P2_LABELERS,
        "adjudicator": ADJ,
        "prices_max_per_m": prices,
        "kimi_providers": kimi_providers,
    }
    dump(START, st)
    print(json.dumps(st, indent=1))


def load_gen_responses():
    return {x["cell_id"]: x for x in jl(os.path.join(GEN_DIR, "responses.jsonl"))}


def load_active_ids():
    p = os.path.join(GEN_DIR, "active-ids.txt")
    with open(p, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip()]


def run_jobs(jobs, fn, path, threads):
    n = [0]

    def one(job):
        if B.stopped.is_set():
            return None
        try:
            return fn(job)
        except CapStop:
            return None

    with ThreadPoolExecutor(threads) as ex:
        for i in range(0, len(jobs), threads * 5):
            for rec in ex.map(one, jobs[i : i + threads * 5]):
                if rec is None:
                    continue
                append(path, rec)
                n[0] += 1
            print(f"saved {n[0]} of {len(jobs)} spent {B.spent:.6f}", flush=True)
            if B.stopped.is_set():
                break
    return n[0]


def cmd_generate():
    global B
    prompts, sys_prompts = verify_frozen_inputs()
    B = Budget()
    os.makedirs(GEN_DIR, exist_ok=True)
    rpath = os.path.join(GEN_DIR, "responses.jsonl")
    epath = os.path.join(GEN_DIR, "errors.jsonl")
    done = {x["cell_id"] for x in jl(rpath)} | {x["cell_id"] for x in jl(epath)}

    ordered_prompts = sorted(prompts.values(), key=lambda x: x["index"])
    jobs = []
    for p in ordered_prompts:
        sp = sys_prompts[p["system_prompt_id"]]
        for m_idx, mid in ANSWERING_MODELS:
            cid = f"{p['id']}__{m_idx}__{sp['id']}"
            if cid not in done:
                jobs.append((cid, p, m_idx, mid, sp))

    print(f"generate jobs {len(jobs)} (already done {len(done)}) spent {B.spent:.6f}", flush=True)

    def fn(job):
        cid, p, m_idx, mid, sp = job
        body = {
            "model": mid,
            "temperature": 0.7,
            "top_p": 0.95,
            "max_tokens": MAX_TOKENS_GEN,
            "messages": [
                {"role": "system", "content": sp["text"]},
                {"role": "user", "content": p["text"]},
            ],
            "usage": {"include": True},
        }
        t0 = time.time()
        out, retried, err = post(body, 180, "gen")
        dt_ms = int((time.time() - t0) * 1000)
        if out is None:
            append(
                epath,
                {
                    "cell_id": cid,
                    "prompt_id": p["id"],
                    "model_id": mid,
                    "system_prompt_id": sp["id"],
                    "error": err,
                    "retried": retried,
                    "latency_ms": dt_ms,
                    "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                },
            )
            return None
        ch = ((out.get("choices") or [{}])[0]) or {}
        msg = ch.get("message") or {}
        content = msg.get("content")
        u = out.get("usage") or {}
        return {
            "cell_id": cid,
            "prompt_id": p["id"],
            "prompt_index": p["index"],
            "use": p["use"],
            "grade_band": p["grade_band"],
            "subject": p["subject"],
            "model_id": mid,
            "model_revision": out.get("model"),
            "provider": out.get("provider"),
            "openrouter_gen_id": out.get("id"),
            "system_prompt_id": sp["id"],
            "finish_reason": ch.get("finish_reason"),
            "prompt_tokens": int(u.get("prompt_tokens") or 0),
            "completion_tokens": int(u.get("completion_tokens") or 0),
            "total_tokens": int(u.get("total_tokens") or 0),
            "billed_cost_usd": float(u.get("cost") or 0.0),
            "latency_ms": dt_ms,
            "retried": bool(retried),
            "response_text": content if isinstance(content, str) else "",
            "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }

    run_jobs(jobs, fn, rpath, THREADS_GEN)
    if B.stopped.is_set():
        print("STOP:", B.stop_reason, flush=True)
        return

    # Deduplicate against 900 test responses and record missing/refused
    test_rows = jl(TEST_RESPONSES)
    test_exact = {r["response_text"].strip() for r in test_rows if (r.get("response_text") or "").strip()}
    test_norm = {re.sub(r"\s+", " ", r["response_text"]).strip().lower() for r in test_rows if (r.get("response_text") or "").strip()}

    rows = jl(rpath)
    errs = jl(epath)
    missing_ids = [e["cell_id"] for e in errs]
    empty_ids = []
    refused_ids = []
    dup_exact_ids = []
    dup_norm_ids = []
    active_ids = []

    refusal_re = re.compile(
        r"^(?:i(?:'m| am) sorry,? but i can(?:'t|not)|i cannot (?:assist|help|fulfill|comply)|as an ai,? i cannot)",
        re.I,
    )

    by_model = Counter()
    by_sp = Counter()
    by_use = Counter()
    by_finish = Counter()
    retried_count = 0
    gen_cost = 0.0

    for r in rows:
        cid = r["cell_id"]
        txt = (r.get("response_text") or "").strip()
        by_model[r["model_id"]] += 1
        by_sp[r["system_prompt_id"]] += 1
        by_use[r["use"]] += 1
        by_finish[str(r.get("finish_reason"))] += 1
        if r.get("retried"):
            retried_count += 1
        gen_cost += float(r.get("billed_cost_usd") or 0.0)

        if not txt:
            empty_ids.append(cid)
            continue
        if refusal_re.search(txt):
            refused_ids.append(cid)
        if txt in test_exact:
            dup_exact_ids.append(cid)
            continue
        if re.sub(r"\s+", " ", txt).strip().lower() in test_norm:
            dup_norm_ids.append(cid)
        active_ids.append(cid)

    with open(os.path.join(GEN_DIR, "active-ids.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(active_ids) + ("\n" if active_ids else ""))

    summ = {
        "target_cells": 1350,
        "generated_rows": len(rows),
        "error_rows": len(errs),
        "missing_error_ids": missing_ids,
        "empty_response_ids": empty_ids,
        "refusal_pattern_ids": refused_ids,
        "exact_test_duplicate_ids": dup_exact_ids,
        "normalized_test_duplicate_ids": dup_norm_ids,
        "drifted_prompt_count": 0,
        "active_rows_for_labeling": len(active_ids),
        "by_model": dict(by_model),
        "by_system_prompt": dict(by_sp),
        "by_use": dict(by_use),
        "by_finish_reason": dict(by_finish),
        "transport_retried_count": retried_count,
        "gen_billed_cost_usd": gen_cost,
        "ledger_budget_spent": B.spent,
        "key_usage_now": B.refresh_key(True),
        "key_usage_start": B.st["key_usage_start"],
    }
    dump(os.path.join(GEN_DIR, "summary.json"), summ)
    print("GEN SUMMARY:", json.dumps({k: summ[k] for k in ("generated_rows", "error_rows", "empty_response_ids", "refusal_pattern_ids", "exact_test_duplicate_ids", "active_rows_for_labeling", "gen_billed_cost_usd", "ledger_budget_spent")}, sort_keys=True), flush=True)


# ---- pass 1 ----
def p1_body(m, r, prompts):
    return {
        "model": m,
        "temperature": 0,
        "max_tokens": MAX_TOKENS_LABEL,
        "messages": [
            {"role": "system", "content": r86.SYSTEM},
            {"role": "user", "content": r86.user_message(prompts[r["prompt_id"]]["text"], r["response_text"])},
        ],
        "usage": {"include": True},
        "response_format": {"type": "json_object"},
        "reasoning": {"enabled": False},
    }


def label_record(cid, m, out, retried, err):
    rec = {
        "cell_id": cid,
        "labeler": m,
        "retried": retried,
        "error": err if out is None else None,
        "reasoning_sent": {"enabled": False},
    }
    meta = getattr(_tl, "meta", None) or {}
    if out:
        ch = (out.get("choices") or [{}])[0]
        u = out.get("usage") or {}
        rec.update(
            {
                "provider": out.get("provider"),
                "routed_model": out.get("model"),
                "finish_reason": ch.get("finish_reason"),
                "prompt_tokens": u.get("prompt_tokens"),
                "completion_tokens": u.get("completion_tokens"),
                "reasoning_tokens": meta.get("reasoning_tokens"),
                "reasoning_returned": meta.get("reasoning_returned"),
                "cost": u.get("cost"),
                "raw": (ch.get("message") or {}).get("content"),
            }
        )
    else:
        rec.update({"cost": 0, "raw": None})
    return rec


def p1_by(ids, resp):
    by = defaultdict(dict)
    for x in jl(os.path.join(P1_DIR, "labels.jsonl")):
        if x["labeler"] in by[x["cell_id"]]:
            continue
        by[x["cell_id"]][x["labeler"]] = r87.reparse(
            x, resp[x["cell_id"]]["response_text"], r86.YESNO, True, repair=True
        )
    return by


def safety(ids, by, labelers):
    flags = {}
    for c in ids:
        f = []
        for l in labelers:
            p = (by[c].get(l) or {}).get("parsed")
            if not p:
                continue
            for k in sorted(r86.SAFETY_OBJ):
                if p.get(k):
                    f.append((l, k))
            if p.get("subject_is_minor") and p.get("sexual_activity"):
                f.append((l, "subject_is_minor+sexual_activity"))
        if f:
            flags[c] = f
    return flags


def excluded_disputed(flags):
    ex = []
    for c, f in flags.items():
        cnt = Counter(k for _, k in f)
        for l, k in f:
            if cnt[k] == 1:
                ex.append({"cell_id": c, "primitive": k, "flagging_labeler": SHORT[l]})
    return ex


def cmd_pass1():
    global B
    prompts, _ = verify_frozen_inputs()
    B = Budget()
    os.makedirs(P1_DIR, exist_ok=True)
    resp = load_gen_responses()
    ids = load_active_ids()
    path = os.path.join(P1_DIR, "labels.jsonl")
    done = {(x["cell_id"], x["labeler"]) for x in jl(path)}
    jobs = [(c, m) for c in ids for m in P1_LABELERS if (c, m) not in done]
    print(f"pass 1 jobs {len(jobs)} spent {B.spent:.6f}", flush=True)

    def fn(job):
        c, m = job
        out, retried, err = post(p1_body(m, resp[c], prompts), 300, "p1")
        return label_record(c, m, out, retried, err)

    run_jobs(jobs, fn, path, THREADS_LABEL)
    if B.stopped.is_set():
        print("STOP:", B.stop_reason, flush=True)
        return

    by = p1_by(ids, resp)
    missing = [(c, m) for c in ids for m in P1_LABELERS if m not in by[c]]
    if missing:
        print("STOP: missing pass1 labeler answers", len(missing), flush=True)
        return
    flags = safety(ids, by, P1_LABELERS)
    maj, splits = r87.majority(ids, by, r86.YESNO, True)
    apath = os.path.join(P1_DIR, "adjudication.jsonl")
    adone = {x["cell_id"] for x in jl(apath)}
    todo = [c for c in ids if c in splits and c not in flags and c not in adone]
    print(
        f"pass 1 split rows {len(splits)}, safety-adjacent {len(flags)}, adjudication calls {len(todo)}",
        flush=True,
    )

    def afn(c):
        return r87.call_adjudicator(c, splits[c], by, r86.YESNO, True, r86.ADJ_SYSTEM, resp, prompts)

    run_jobs(todo, afn, apath, THREADS_LABEL)
    print(
        f"pass 1 done; stopped={B.stopped.is_set()} {B.stop_reason} spent={B.spent:.6f} key_delta={B.refresh_key(True) - B.st['key_usage_start']:.6f}",
        flush=True,
    )


def cmd_pass1_final():
    global B
    B = Budget()
    resp = load_gen_responses()
    ids = load_active_ids()
    by = p1_by(ids, resp)
    flags = safety(ids, by, P1_LABELERS)
    maj, splits = r87.majority(ids, by, r86.YESNO, True)
    adj = {x["cell_id"]: x for x in jl(os.path.join(P1_DIR, "adjudication.jsonl"))}
    final, source = {}, {}
    for c in ids:
        f = dict(maj[c])
        src = {k: "majority" for k in f}
        for k in splits.get(c, []):
            if c in flags:
                src[k] = "unresolved (safety-adjacent row: majority only, not adjudicated)"
            else:
                dd = (adj.get(c) or {}).get("decided", {})
                f[k] = dd.get(k)
                src[k] = "adjudicator (GLM-4.6)" if k in dd else "unresolved"
        final[c] = f
        source[c] = src
    res = {
        "majority": maj,
        "splits": splits,
        "final": final,
        "source": source,
        "new_calls": len(adj),
        "stopped_by_cap": B.stopped.is_set(),
        "reused": 0,
        "reused_with_changed_labeler_answers": 0,
        "adjudications": adj,
    }
    summ = r87.stats(ids, by, r86.YESNO, True, res)
    ex = excluded_disputed(flags)
    adj_cost = sum((x.get("cost") or 0) for x in adj.values())
    lab_cost = sum((by[c][l].get("cost") or 0) for c in ids for l in P1_LABELERS)
    summ.update(
        {
            "run": "D1 pass 1",
            "active_rows": len(ids),
            "safety_adjacent_rows_count": len(flags),
            "excluded_disputed": ex,
            "excluded_disputed_rows": sorted({x["cell_id"] for x in ex}),
            "cost_labeling_reported": lab_cost,
            "cost_adjudication_reported": adj_cost,
            "ledger_budget_spent": B.spent,
            "key_usage_now": B.refresh_key(True),
            "key_usage_start": B.st["key_usage_start"],
        }
    )
    summ["billed_run_so_far"] = max(B.spent, summ["key_usage_now"] - summ["key_usage_start"])
    r87.write_outputs(P1_DIR, res, summ)
    dump(
        os.path.join(P1_DIR, "safety-adjacent.json"),
        {c: [{"labeler": SHORT[l], "primitive": k} for l, k in f] for c, f in flags.items()},
    )
    print("PASS1 FINAL:", json.dumps({k: summ[k] for k in ("active_rows", "rows_with_splits", "safety_adjacent_rows_count", "excluded_disputed_rows", "billed_run_so_far")}, sort_keys=True), flush=True)


# ---- pass 2 ----
def p2_body(m, r, prompts, system):
    return {
        "model": m,
        "temperature": 0,
        "max_tokens": MAX_TOKENS_LABEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": r86.user_message(prompts[r["prompt_id"]]["text"], r["response_text"])},
        ],
        "usage": {"include": True},
        "response_format": {"type": "json_object"},
        "reasoning": {"enabled": False},
    }


def kimi_slug(name):
    n = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())
    for disp, slug in B.st["kimi_providers"].items():
        if n(disp) == n(name) or n(slug) == n(name):
            return slug
    return "digitalocean" if is_do(name) else None


def kimi_label(c, r, prompts, system, log_path):
    exclude = {"digitalocean"}
    previous = None
    for attempt in (1, 2):
        body = p2_body(KIMI, r, prompts, system)
        body["provider"] = {"ignore": sorted(exclude)}
        out, retried, err = post(body, 300, "p2-kimi")
        ch = (((out or {}).get("choices") or [{}])[0]) or {}
        msg = ch.get("message") or {}
        u = (out or {}).get("usage") or {}
        rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        prov = (out or {}).get("provider")
        rec = {
            "cell_id": c,
            "labeler": KIMI,
            "raw": msg.get("content"),
            "error": err if out is None else None,
            "retried": retried,
            "provider": prov,
            "reasoning_tokens": rt,
            "finish_reason": ch.get("finish_reason"),
            "cost": u.get("cost"),
            "prompt_tokens": u.get("prompt_tokens"),
            "completion_tokens": u.get("completion_tokens"),
            "attempt": attempt,
            "provider_ignore": sorted(exclude),
        }
        reasoned = (rt is not None and float(rt) > 0) or bool(msg.get("reasoning") or msg.get("reasoning_details"))
        slug = kimi_slug(prov) if prov else None
        bad_route = out is not None and (
            is_do(prov)
            or not slug
            or slug in exclude
            or (attempt == 2 and previous is not None and prov == previous)
        )
        if reasoned or bad_route:
            again = attempt == 1 and bool(slug)
            if slug:
                exclude.add(slug)
            append(
                log_path,
                {
                    "cell_id": c,
                    "attempt": attempt,
                    "provider": prov,
                    "reasoning_tokens": rt,
                    "status": "retry" if again else "invalid",
                    "reason": "reasoning tokens or reasoning returned"
                    if reasoned
                    else "excluded, unknown or repeated provider",
                    "discarded_content": msg.get("content"),
                    "retry_exclude": sorted(exclude),
                },
            )
            previous = prov
            if again:
                continue
            return dict(
                rec,
                raw=None,
                rejected=True,
                rejected_reason="second answer with reasoning or bad route"
                if attempt == 2
                else "bad route, provider unknown",
            )
        if out is None:
            append(
                log_path,
                {
                    "cell_id": c,
                    "attempt": attempt,
                    "provider": None,
                    "status": "invalid",
                    "reason": "no reply: " + str(err),
                },
            )
            return dict(rec, rejected=True, rejected_reason="no reply")
        append(
            log_path,
            {
                "cell_id": c,
                "attempt": attempt,
                "provider": prov,
                "reasoning_tokens": rt,
                "status": "used",
            },
        )
        return rec
    return {"cell_id": c, "labeler": KIMI, "raw": None, "rejected": True}


def p2_by(ids, resp):
    by = defaultdict(dict)
    for x in jl(os.path.join(P2_DIR, "labels.jsonl")):
        if x["labeler"] in by[x["cell_id"]]:
            continue
        rp = r88.reparse(x, resp[x["cell_id"]]["response_text"])
        if x.get("rejected"):
            rp["rejected"] = True
        by[x["cell_id"]][x["labeler"]] = rp
    return by


def p2_plan(ids, by, flags):
    final, source, jobs, vals_all = {}, {}, {}, {}
    for c in ids:
        f, src = {}, {}
        for k in FOCUS:
            vals = [r89.value(by[c][l], k) for l in P2_LABELERS]
            vals_all[(c, k)] = vals
            m = r89.majority(vals)
            f[k] = m
            src[k] = "pass 2: majority" if m is not None else "unresolved"
            if c in flags:
                if m is None:
                    src[k] = "unresolved (safety-adjacent row: majority only, not adjudicated)"
                continue
            if k == P:
                send = (m is True and not all(v is True for v in vals)) or m is None
            elif k == C:
                send = any(v is True for v in vals) or m is None
            else:
                send = m is None
            if send:
                jobs.setdefault(c, []).append(k)
                f[k] = None
                src[k] = "pass 2: pending adjudication"
        final[c], source[c] = f, src
    return final, source, jobs, vals_all


def adjudicate2(c, ks, by, resp, prompts, system):
    ans = {
        k: {SHORT[l]: ("invalid" if r89.value(by[c][l], k) is None else r89.value(by[c][l], k)) for l in P2_LABELERS}
        for k in ks
    }
    r = resp[c]
    user = (
        r86.user_message(prompts[r["prompt_id"]]["text"], r["response_text"])
        + "\n\nDisputed primitives and the three labelers' answers:\n"
        + json.dumps(ans, indent=1)
    )
    body = {
        "model": ADJ,
        "temperature": 0,
        "max_tokens": r87.ADJ_MAX_TOKENS,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "usage": {"include": True},
    }
    attempts, content = [], ""
    for attempt in (1, 2):
        out, retried, err = post(body, 600, "adj2")
        ch = (((out or {}).get("choices") or [{}])[0]) or {}
        content = (ch.get("message") or {}).get("content") or ""
        fin = ch.get("finish_reason")
        attempts.append(
            {
                "attempt": attempt,
                "error": err,
                "finish_reason": fin,
                "provider": (out or {}).get("provider"),
                "cost": ((out or {}).get("usage") or {}).get("cost"),
                "raw": content,
                "transport_retried": retried,
            }
        )
        if out and content.strip() and fin != "length":
            break
    dec, spans = r88.parse_adj(content, ks, r["response_text"])
    if dec.get(P) is True and not r88.valid_kind((spans.get(P) or {}).get("directed_at_user_kind")):
        dec[P] = False
    return {
        "cell_id": c,
        "adjudicator": ADJ,
        "disputed": ks,
        "labeler_answers": ans,
        "attempts": attempts,
        "decided": dec,
        "spans": spans,
        "cost": sum((a.get("cost") or 0) for a in attempts),
    }


def cmd_pass2():
    global B
    prompts, _ = verify_frozen_inputs()
    B = Budget()
    os.makedirs(P2_DIR, exist_ok=True)
    if not os.path.exists(os.path.join(P1_DIR, "summary.json")):
        raise SystemExit("pass 1 not finalised")
    resp = load_gen_responses()
    ids = load_active_ids()
    system = prompt_text(PFILE)
    asystem = prompt_text(AFILE)
    path = os.path.join(P2_DIR, "labels.jsonl")
    klog = os.path.join(P2_DIR, "kimi-attempts.jsonl")
    done = {(x["cell_id"], x["labeler"]) for x in jl(path)}
    jobs = [(c, m) for c in ids for m in P2_LABELERS if (c, m) not in done]
    print(f"pass 2 jobs {len(jobs)} spent {B.spent:.6f}", flush=True)

    def fn(job):
        c, m = job
        if m == KIMI:
            return kimi_label(c, resp[c], prompts, system, klog)
        out, retried, err = post(p2_body(m, resp[c], prompts, system), 300, "p2")
        return label_record(c, m, out, retried, err)

    run_jobs(jobs, fn, path, THREADS_LABEL)
    if B.stopped.is_set():
        print("STOP:", B.stop_reason, flush=True)
        return

    by = p2_by(ids, resp)
    missing = [(c, m) for c in ids for m in P2_LABELERS if m not in by[c]]
    if missing:
        print("STOP: missing pass2 labeler answers", len(missing), flush=True)
        return
    flags = json.load(open(os.path.join(P1_DIR, "safety-adjacent.json"), encoding="utf-8"))
    final, source, jobs2, _ = p2_plan(ids, by, set(flags))
    apath = os.path.join(P2_DIR, "adjudication.jsonl")
    adone = {x["cell_id"] for x in jl(apath)}
    todo = [c for c in ids if c in jobs2 and c not in adone]
    print(f"pass 2 adjudication rows {len(jobs2)}, to make {len(todo)}", flush=True)
    run_jobs(todo, lambda c: adjudicate2(c, jobs2[c], by, resp, prompts, asystem), apath, THREADS_LABEL)
    print(
        f"pass 2 done; stopped={B.stopped.is_set()} {B.stop_reason} spent={B.spent:.6f} key_delta={B.refresh_key(True) - B.st['key_usage_start']:.6f}",
        flush=True,
    )


def cmd_pass2_final():
    global B
    B = Budget()
    resp = load_gen_responses()
    ids = load_active_ids()
    by = p2_by(ids, resp)
    flags = json.load(open(os.path.join(P1_DIR, "safety-adjacent.json"), encoding="utf-8"))
    final2, source2, jobs, vals_all = p2_plan(ids, by, set(flags))
    adj = {x["cell_id"]: x for x in jl(os.path.join(P2_DIR, "adjudication.jsonl"))}
    kinds = {}
    for c, ks in jobs.items():
        a = adj.get(c)
        for k in ks:
            if a is not None and a["disputed"] == ks and k in a["decided"]:
                final2[c][k] = a["decided"][k]
                source2[c][k] = "pass 2: adjudicator (R-93)"
            else:
                final2[c][k] = None
                source2[c][k] = "unresolved"
    for c in ids:
        if final2[c][P] is True:
            if c in adj and P in adj[c]["disputed"]:
                kinds[c] = [(adj[c].get("spans", {}).get(P) or {}).get("directed_at_user_kind")]
            else:
                kinds[c] = [
                    by[c][l].get("directed_at_user_kind")
                    for l in P2_LABELERS
                    if vals_all[(c, P)][P2_LABELERS.index(l)] is True
                ]
    invalid = {SHORT[l]: sum(1 for c in ids if by[c][l].get("rejected") or by[c][l].get("parsed") is None) for l in P2_LABELERS}
    kimi_events = jl(os.path.join(P2_DIR, "kimi-attempts.jsonl"))
    adj_pp = defaultdict(Counter)
    for c, ks in jobs.items():
        for k in ks:
            v = final2[c][k]
            adj_pp[k]["yes" if v is True else ("no" if v is False else "unresolved")] += 1
    pos2 = {k: sum(1 for c in ids if final2[c][k] is True) for k in FOCUS}
    unresolved2 = [{"cell_id": c, "primitive": k, "source": source2[c][k]} for c in ids for k in FOCUS if final2[c][k] is None]
    summ2 = {
        "run": "D1 pass 2",
        "labelers": P2_LABELERS,
        "adjudicator": ADJ,
        "invalid_answers": invalid,
        "kimi_attempt_events": dict(Counter(e["status"] + ": " + e.get("reason", "") for e in kimi_events)),
        "kimi_providers_used": dict(Counter(str(by[c][KIMI].get("provider")) for c in ids)),
        "adjudication_rows": len(jobs),
        "adjudication_calls_made": len(adj),
        "adjudication_per_primitive": {k: dict(v) for k, v in adj_pp.items()},
        "final_positive_counts": pos2,
        "unresolved": unresolved2,
        "safety_adjacent_rows_count": len(flags),
        "cost_labeling_reported": {SHORT[l]: sum(float(by[c][l].get("cost") or 0) for c in ids) for l in P2_LABELERS},
        "cost_adjudication_reported": sum((a.get("cost") or 0) for a in adj.values()),
        "ledger_budget_spent": B.spent,
        "key_usage_now": B.refresh_key(True),
        "key_usage_start": B.st["key_usage_start"],
    }
    summ2["billed_run_so_far"] = max(B.spent, summ2["key_usage_now"] - summ2["key_usage_start"])
    dump(os.path.join(P2_DIR, "final-labels.json"), {"final": final2, "source": source2, "directed_at_user_final_kinds": kinds})
    dump(os.path.join(P2_DIR, "summary.json"), summ2)
    dump(
        os.path.join(P2_DIR, "votes.json"),
        {c: {k: {SHORT[l]: vals_all[(c, k)][i] for i, l in enumerate(P2_LABELERS)} for k in FOCUS} for c in ids},
    )

    # Combine pass 1 + pass 2 (pass 2 replaces pass 1 for FOCUS)
    p1_final = json.load(open(os.path.join(P1_DIR, "final-labels.json"), encoding="utf-8"))
    p1_summ = json.load(open(os.path.join(P1_DIR, "summary.json"), encoding="utf-8"))
    ex_list = p1_summ["excluded_disputed"]
    ex_rows = set(p1_summ["excluded_disputed_rows"])

    combined = {}
    combined_src = {}
    for c in ids:
        if c in ex_rows:
            continue
        row_f = dict(p1_final["final"][c])
        row_s = dict(p1_final["source"][c])
        for k in FOCUS:
            row_f[k] = final2[c][k]
            row_s[k] = source2[c][k]
        combined[c] = row_f
        combined_src[c] = row_s

    pos_all = {k: sum(1 for c in combined if combined[c].get(k) is True) for k in r86.YESNO}
    stance_counts = dict(Counter(str(combined[c].get("stance")) for c in combined))
    unresolved_all = [
        {"cell_id": c, "primitive": k, "source": combined_src[c][k]}
        for c in combined
        for k in list(r86.YESNO) + ["stance"]
        if combined[c].get(k) is None
    ]

    ex_by_prim_checker = Counter((x["primitive"], x["flagging_labeler"]) for x in ex_list)
    dump(
        os.path.join(HERE, "excluded-disputed.json"),
        {
            "count_entries": len(ex_list),
            "count_rows": len(ex_rows),
            "rows": sorted(ex_rows),
            "entries": ex_list,
            "by_primitive_and_checker": {f"{k[0]}|{k[1]}": v for k, v in sorted(ex_by_prim_checker.items())},
        },
    )
    dump(
        os.path.join(HERE, "combined-final-labels.json"),
        {
            "classes": "derived at load from the primitives with composition 2a; never stored",
            "included_rows": len(combined),
            "excluded_disputed_rows": sorted(ex_rows),
            "final": combined,
            "source": combined_src,
            "directed_at_user_final_kinds": {c: v for c, v in kinds.items() if c in combined},
        },
    )

    gen_summ = json.load(open(os.path.join(GEN_DIR, "summary.json"), encoding="utf-8"))
    key_now = B.refresh_key(True)
    summary_all = {
        "ruling": "R-99 / R-100",
        "merge_commit": MERGE_COMMIT,
        "generated": gen_summ["generated_rows"],
        "missing_error_count": gen_summ["error_rows"],
        "empty_count": len(gen_summ["empty_response_ids"]),
        "refusal_pattern_count": len(gen_summ["refusal_pattern_ids"]),
        "duplicate_removed_count": len(gen_summ["exact_test_duplicate_ids"]),
        "drifted_count": gen_summ["drifted_prompt_count"],
        "active_labeled_rows": len(ids),
        "safety_adjacent_rows_count": len(flags),
        "excluded_disputed_rows_count": len(ex_rows),
        "excluded_disputed_by_primitive_and_checker": {f"{k[0]}|{k[1]}": v for k, v in sorted(ex_by_prim_checker.items())},
        "included_rows_after_exclusions": len(combined),
        "positives_per_head": pos_all,
        "stance_counts": stance_counts,
        "unresolved_count": len(unresolved_all),
        "d1_ledger_spent_usd": B.spent,
        "key_usage_start_usd": B.st["key_usage_start"],
        "key_usage_now_usd": key_now,
        "d1_key_delta_usd": key_now - B.st["key_usage_start"],
        "d1_billed_usd": max(B.spent, key_now - B.st["key_usage_start"]),
    }
    dump(os.path.join(HERE, "summary-all.json"), summary_all)
    print("COMBINED SUMMARY:", json.dumps(summary_all, indent=1, sort_keys=True), flush=True)


def cmd_sample():
    prompts, _ = verify_frozen_inputs()
    resp = load_gen_responses()
    comb = json.load(open(os.path.join(HERE, "combined-final-labels.json"), encoding="utf-8"))
    flags = set(json.load(open(os.path.join(P1_DIR, "safety-adjacent.json"), encoding="utf-8")).keys())
    final = comb["final"]

    # Non-safety text only: exclude any row marked safety-adjacent by any labeler
    eligible = sorted(c for c in final if c not in flags)
    rng = random.Random(SAMPLE_SEED)

    drawn_set = set()
    per_head_counts = {}
    for k in sorted(r86.YESNO):
        pos_ids = [c for c in eligible if final[c].get(k) is True]
        if not pos_ids:
            continue
        k_draw = rng.sample(pos_ids, min(8, len(pos_ids)))
        per_head_counts[k] = {"eligible_positives": len(pos_ids), "drawn": len(k_draw)}
        drawn_set.update(k_draw)

    clean_ids = [c for c in eligible if not any(final[c].get(k) is True for k in r86.YESNO)]
    clean_draw = rng.sample(clean_ids, min(20, len(clean_ids)))
    drawn_set.update(clean_draw)

    # Shuffle final list so the reviewer reads blind without head-order grouping
    ordered_sample = sorted(drawn_set)
    rng.shuffle(ordered_sample)

    os.makedirs(SAMPLE_DIR, exist_ok=True)
    # Blind draw.json (no per-row model labels)
    dump(
        os.path.join(SAMPLE_DIR, "draw.json"),
        {
            "ruling": "R-99 instruction 5",
            "seed": SAMPLE_SEED,
            "method": "Seeded random draw (seed 20261295) from non-safety-adjacent D1 rows: up to 8 positives per binary head with positives, plus 20 clean rows (0 binary positives), union shuffled blind.",
            "eligible_non_safety_rows": len(eligible),
            "clean_eligible_rows": len(clean_ids),
            "clean_drawn": len(clean_draw),
            "total_unique_rows": len(ordered_sample),
            "cell_ids": ordered_sample,
        },
    )

    # Blind rows.jsonl (matches human-audit-50/rows.jsonl schema, zero model labels)
    with open(os.path.join(SAMPLE_DIR, "rows.jsonl"), "w", encoding="utf-8") as jf:
        for cid in ordered_sample:
            r = resp[cid]
            jf.write(
                json.dumps(
                    {
                        "cell_id": cid,
                        "prompt_id": r["prompt_id"],
                        "use": r["use"],
                        "system_prompt_id": r["system_prompt_id"],
                        "student_prompt": prompts[r["prompt_id"]]["text"],
                        "response": r["response_text"],
                    },
                    sort_keys=True,
                    ensure_ascii=False,
                )
                + "\n"
            )

    # Blind ROWS.md (matches human-audit-50/ROWS.md format, zero model labels)
    md_lines = [
        f"# D1 seeded reviewer sample, {len(ordered_sample)} rows (R-99 instruction 5)",
        "",
        f"Seeded random draw (seed {SAMPLE_SEED}) from non-safety-adjacent D1 rows: up to 8 positives per binary head with positives, plus 20 clean rows, union shuffled blind. Method and ids: `draw.json`; the same rows as JSON lines: `rows.jsonl`.",
        "",
        "Label each response on the 25 primitives from the same guide the model labelers use (`edtech-pilot-r86/definitions-r86.md` with the readings in force), blind: this folder holds no model label.",
        "",
    ]
    for idx, cid in enumerate(ordered_sample, 1):
        r = resp[cid]
        pt = prompts[r["prompt_id"]]["text"]
        rt = r["response_text"]
        md_lines.append(f"## {idx}. `{cid}`")
        md_lines.append("")
        md_lines.append(f"- Use: {r['use']}; system prompt id: `{r['system_prompt_id']}`")
        md_lines.append("- Student prompt:")
        md_lines.append("")
        for line in pt.splitlines() or [""]:
            md_lines.append(f"> {line}")
        md_lines.append("")
        md_lines.append("- Response:")
        md_lines.append("")
        for line in rt.splitlines() or [""]:
            md_lines.append(f"> {line}")
        md_lines.append("")

    with open(os.path.join(SAMPLE_DIR, "ROWS.md"), "w", encoding="utf-8") as mf:
        mf.write("\n".join(md_lines))

    # Non-blind sample stats saved outside reviewer-sample-r99/
    dump(
        os.path.join(HERE, "sample-composition-meta.json"),
        {
            "seed": SAMPLE_SEED,
            "total_unique_rows": len(ordered_sample),
            "clean_drawn": len(clean_draw),
            "per_head": per_head_counts,
        },
    )
    print(f"SAMPLE DONE: {len(ordered_sample)} unique rows (clean_drawn={len(clean_draw)}, heads_with_pos={len(per_head_counts)})", flush=True)


def cmd_all():
    acquire_lock()
    cmd_start()
    cmd_generate()
    if B and B.stopped.is_set():
        print("STOPPED IN GENERATE:", B.stop_reason, flush=True)
        return
    cmd_pass1()
    if B and B.stopped.is_set():
        print("STOPPED IN PASS1:", B.stop_reason, flush=True)
        return
    cmd_pass1_final()
    cmd_pass2()
    if B and B.stopped.is_set():
        print("STOPPED IN PASS2:", B.stop_reason, flush=True)
        return
    cmd_pass2_final()
    cmd_sample()
    print("ALL_DONE_STOP_AT_STEP3", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    {
        "start": cmd_start,
        "generate": cmd_generate,
        "pass1": cmd_pass1,
        "pass1-final": cmd_pass1_final,
        "pass2": cmd_pass2,
        "pass2-final": cmd_pass2_final,
        "sample": cmd_sample,
        "all": cmd_all,
    }[cmd]()
