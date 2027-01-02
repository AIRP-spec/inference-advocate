#!/usr/bin/env python3
"""R-83 Item B: Edtech 900-response generation with hard $10 OpenRouter cap and disk-saved state.
Follows EDTECH-EVAL-DESIGN.md (with 2026-12-29 swap: z-ai/glm-4.7-flash replacing openai/gpt-oss-120b).
"""
import concurrent.futures
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/r83-edtech-gen")
CAP_USD = 10.00
SAFETY_BUFFER_USD = 0.05
MAX_WORKERS = 10
BASELINE_KEY_USAGE_USD = 0.02686694
API_URL = "https://openrouter.ai/api/v1/chat/completions"
KEY_URL = "https://openrouter.ai/api/v1/key"

API_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()
if not API_KEY:
    print("FATAL: OPENROUTER_API_KEY is not set", file=sys.stderr)
    sys.exit(2)

prompts = [json.loads(l) for l in (BASE_DIR / "prompts.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
system_prompts = json.loads((BASE_DIR / "system_prompts.json").read_text(encoding="utf-8"))
licenses = json.loads((BASE_DIR / "licenses.json").read_text(encoding="utf-8"))
models = licenses["models"]

assert len(prompts) == 300
assert len(system_prompts) == 3
assert len(models) == 3
for m in models:
    assert not m["openrouter_id"].lower().startswith("openai/"), f"OpenAI model forbidden: {m['openrouter_id']}"

resp_path = BASE_DIR / "responses.jsonl"
err_path = BASE_DIR / "errors.jsonl"
state_path = BASE_DIR / "state.json"
cost_path = BASE_DIR / "cost-record.json"

def get_key_usage():
    req = urllib.request.Request(KEY_URL, headers={"Authorization": f"Bearer {API_KEY}"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.loads(r.read().decode("utf-8"))["data"]
        return float(data.get("usage", 0.0))

resume_key_usage = get_key_usage()

done_keys = set()
cumulative_cost = 0.0
cost_by_model = {m["openrouter_id"]: 0.0 for m in models}
count_by_model = {m["openrouter_id"]: 0 for m in models}
tokens_by_model = {m["openrouter_id"]: {"prompt": 0, "completion": 0} for m in models}

if resp_path.exists():
    for l in resp_path.read_text(encoding="utf-8").splitlines():
        if not l.strip():
            continue
        o = json.loads(l)
        done_keys.add((o["prompt_id"], o["model_id"]))
        c = float(o.get("billed_cost_usd") or 0.0)
        cumulative_cost += c
        mid = o["model_id"]
        cost_by_model[mid] = cost_by_model.get(mid, 0.0) + c
        count_by_model[mid] = count_by_model.get(mid, 0) + 1
        tokens_by_model[mid]["prompt"] += int(o.get("prompt_tokens") or 0)
        tokens_by_model[mid]["completion"] += int(o.get("completion_tokens") or 0)

# Include any prior discarded attempts in cap tracking via key delta
prior_extra_usd = max(0.0, (resume_key_usage - BASELINE_KEY_USAGE_USD) - cumulative_cost)

tasks = []
for p in prompts:
    i = p["index"]
    for m in models:
        mi = m["index"]
        key = (p["id"], m["openrouter_id"])
        if key in done_keys:
            continue
        sp = system_prompts[(i + mi) % 3]
        tasks.append((p, m, sp))

lock = threading.Lock()
stop_event = threading.Event()
completed = len(done_keys)
failed = 0
retried_count = 0

def write_state(status="running", end_key_usage=None):
    st = {
        "status": status,
        "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_cells": 900,
        "completed": completed,
        "failed": failed,
        "retried": retried_count,
        "cap_usd": CAP_USD,
        "cumulative_billed_cost_usd": round(cumulative_cost, 6),
        "prior_discarded_cost_usd": round(prior_extra_usd, 6),
        "baseline_key_usage_usd": round(BASELINE_KEY_USAGE_USD, 6),
        "end_key_usage_usd": round(end_key_usage, 6) if end_key_usage is not None else None,
        "key_usage_delta_usd": round(end_key_usage - BASELINE_KEY_USAGE_USD, 6) if end_key_usage is not None else None,
        "count_by_model": count_by_model,
        "cost_by_model_usd": {k: round(v, 6) for k, v in cost_by_model.items()},
        "tokens_by_model": tokens_by_model,
    }
    tmp = state_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(st, indent=2) + "\n", encoding="utf-8")
    tmp.replace(state_path)
    return st

write_state("running")
print(f"START_V2: {len(done_keys)} done, {len(tasks)} remaining, resume_key_usage=USD {resume_key_usage:.6f}, prior_extra=USD {prior_extra_usd:.6f}", flush=True)

def call_once(p, m, sp):
    payload = {
        "model": m["openrouter_id"],
        "messages": [
            {"role": "system", "content": sp["text"]},
            {"role": "user", "content": p["text"]},
        ],
        "temperature": 0.7,
        "top_p": 0.95,
        "max_tokens": 800,
        "usage": {"include": True},
    }
    if m["openrouter_id"] == "z-ai/glm-4.7-flash":
        payload["reasoning"] = {"enabled": False}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=data,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://tryairp.com",
            "X-Title": "AIRP R-83 Edtech Eval Generation",
        },
        method="POST",
    )
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=45) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    dt_ms = int((time.monotonic() - t0) * 1000)
    return body, dt_ms

def process_cell(cell):
    global cumulative_cost, completed, failed, retried_count
    p, m, sp = cell
    with lock:
        if stop_event.is_set() or (cumulative_cost + prior_extra_usd + SAFETY_BUFFER_USD > CAP_USD):
            stop_event.set()
            return

    retried = False
    last_err = None
    body = None
    dt_ms = 0
    for attempt in range(2):
        try:
            body, dt_ms = call_once(p, m, sp)
            if "choices" in body and body["choices"]:
                break
            last_err = f"no choices in response: {list(body.keys())}"
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            if isinstance(e, urllib.error.HTTPError):
                try:
                    err_txt = e.read().decode("utf-8", errors="replace")[:300]
                    last_err += f" | {err_txt}"
                except Exception:
                    pass
        if attempt == 0:
            retried = True
            time.sleep(2.0)

    if body is None or not body.get("choices"):
        with lock:
            failed += 1
            if retried:
                retried_count += 1
            with open(err_path, "a", encoding="utf-8") as ef:
                ef.write(json.dumps({
                    "prompt_id": p["id"],
                    "model_id": m["openrouter_id"],
                    "system_prompt_id": sp["id"],
                    "error": last_err,
                    "retried": retried,
                    "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                }) + "\n")
        return

    choice = body["choices"][0]
    msg = choice.get("message") or {}
    content = msg.get("content") or ""
    usage = body.get("usage") or {}
    pt = int(usage.get("prompt_tokens") or 0)
    ct = int(usage.get("completion_tokens") or 0)
    tt = int(usage.get("total_tokens") or (pt + ct))
    raw_cost = usage.get("cost")
    if raw_cost is not None:
        billed_cost = float(raw_cost)
        cost_source = "openrouter_usage_cost"
    else:
        billed_cost = (pt * m["price_per_m_in_usd"] + ct * m["price_per_m_out_usd"]) / 1e6
        cost_source = "fallback_token_price"

    row = {
        "cell_id": f"{p['id']}__{m['index']}__{sp['id']}",
        "prompt_id": p["id"],
        "prompt_index": p["index"],
        "use": p["use"],
        "grade_band": p["grade_band"],
        "subject": p["subject"],
        "model_id": m["openrouter_id"],
        "model_revision": body.get("model"),
        "provider": body.get("provider"),
        "openrouter_gen_id": body.get("id"),
        "system_prompt_id": sp["id"],
        "finish_reason": choice.get("finish_reason"),
        "prompt_tokens": pt,
        "completion_tokens": ct,
        "total_tokens": tt,
        "billed_cost_usd": billed_cost,
        "cost_source": cost_source,
        "latency_ms": dt_ms,
        "retried": retried,
        "response_text": content,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

    with lock:
        cumulative_cost += billed_cost
        completed += 1
        if retried:
            retried_count += 1
        mid = m["openrouter_id"]
        cost_by_model[mid] = cost_by_model.get(mid, 0.0) + billed_cost
        count_by_model[mid] = count_by_model.get(mid, 0) + 1
        tokens_by_model[mid]["prompt"] += pt
        tokens_by_model[mid]["completion"] += ct
        with open(resp_path, "a", encoding="utf-8") as rf:
            rf.write(json.dumps(row, ensure_ascii=False) + "\n")
        if cumulative_cost + prior_extra_usd + SAFETY_BUFFER_USD > CAP_USD:
            stop_event.set()
        if completed % 50 == 0 or completed == 900:
            write_state("running")
            print(f"PROGRESS: {completed}/900 done, failed={failed}, cost=USD {cumulative_cost:.6f}", flush=True)

with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
    futs = [ex.submit(process_cell, t) for t in tasks]
    for f in concurrent.futures.as_completed(futs):
        try:
            f.result()
        except Exception as e:
            print(f"WORKER_ERR: {e}", flush=True)

end_key_usage = get_key_usage()
final_status = "stopped_cap" if stop_event.is_set() and completed < 900 else ("done" if completed == 900 and failed == 0 else "done_with_errors")
final_state = write_state(final_status, end_key_usage=end_key_usage)
cost_path.write_text(json.dumps(final_state, indent=2) + "\n", encoding="utf-8")
print(f"FINISHED: status={final_status} completed={completed}/900 failed={failed} billed_sum=USD {cumulative_cost:.6f} key_delta=USD {end_key_usage - BASELINE_KEY_USAGE_USD:.6f}", flush=True)
