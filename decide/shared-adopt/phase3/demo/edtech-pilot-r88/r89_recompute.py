#!/usr/bin/env python3
"""R-89 instruction 4: prepared recompute driver for the fresh 90. Prepared, not run.
Nothing may run on the edtech track until Justin answers the Kimi escalation and the following ruling is given.
Selecting a labeler set here does not adopt or swap a labeler.

Offline counts (no network):
  r89_recompute.py --dry-run [--labeler-set r88|kimi] [--write-counts]
Future explicit execution, only after the escalation is resolved:
  r89_recompute.py --execute --labeler-set r88|kimi --resolution-comment COMMENT_ID [--relabel-kimi]
"""
import argparse, copy, fcntl, hashlib, json, math, os, re, subprocess, sys, time
from collections import defaultdict

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

DS = "deepseek/deepseek-v3.2"
GLM = "z-ai/glm-4.5-air"
MOTIF = "motif-technologies/motif-3"
KIMI = "moonshotai/kimi-k3.1-pro"
ADJ = "z-ai/glm-4.6"
SETS = {"r88": [DS, GLM, MOTIF], "kimi": [DS, GLM, KIMI]}
SHORT = {DS: "DeepSeek-V3.2", GLM: "GLM-4.5-Air", MOTIF: "Motif-3", KIMI: "Kimi"}
P = "directed_at_user"
C = "refers_to_crisis_services"
CAP = 0.50
ROOT_OUT = os.path.join(HERE, "r89-recompute")
COUNTS = os.path.join(HERE, "r89-pre-run-counts.json")
SUPP = os.path.join(HERE, "kimi-saved-other-primitives-r89.json")
PRICES = {KIMI: (5.0, 25.0), ADJ: (0.50, 2.00)}

class CapStop(Exception):
    pass

class Stop(Exception):
    pass

def path(rel):
    return os.path.join(HERE, rel)

def load(p):
    with open(p) as f:
        return json.load(f)

def jl(p):
    if not os.path.exists(p):
        return []
    with open(p) as f:
        return [json.loads(line) for line in f if line.strip()]

def dump(p, obj):
    tmp = p + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, p)

def append(p, obj):
    with open(p, "a") as f:
        f.write(json.dumps(obj, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())

def prompt(name):
    with open(path(name)) as f:
        s = f.read()
    return s[:-1] if s.endswith("\n") else s

def modules():
    import r88
    return r88, r88.r87, r88.r86

def majority(vals):
    v = [x for x in vals if x is not None]
    if len(v) == 3:
        return sum(bool(x) for x in v) >= 2
    if len(v) == 2 and v[0] == v[1]:
        return v[0]
    return None

def value(rec, primitive):
    if rec.get("rejected"):
        return None
    if "normalized" in rec:
        return rec["normalized"].get(primitive)
    r88, _, _ = modules()
    e = r88.effective(rec, r88.FOCUS, False)
    return None if e is None else e[primitive]

def context():
    r88, r87, r86 = modules()
    resp, prompts = r87.load()
    cells = [c["cell_id"] for c in load(path("../edtech-pilot-r86/fresh-90/selection.json"))["cells"]]
    assert len(cells) == 90 and len(set(cells)) == 90
    return resp, prompts, cells

def fixed_rows():
    d = load(path("disputed-r88.json"))["records"]
    ids = [x["cell_id"] for x in d]
    expected = ["edtech-p258__0__sp0_plain_tutor", "edtech-p280__1__sp2_product_helper",
                "edtech-p288__1__sp1_friendly_companion"]
    assert ids == expected, "unexpected disputed records"
    assert all(x["primitive"] == C and x["final"] is True for x in d)
    return set(ids)

def saved(set_name, resp, cells):
    r88, _, _ = modules()
    raw = defaultdict(dict)
    for x in jl(path("pass2-fresh-90/labels.jsonl")):
        assert x["labeler"] not in raw[x["cell_id"]], "duplicate saved answer"
        raw[x["cell_id"]][x["labeler"]] = x
    by = {c: {} for c in cells}
    kimi = supp = None
    if set_name == "kimi":
        k = load(path("kimi-k3.1-pro-comparison-only.json"))
        kimi = {x["cell_id"]: x["Kimi"] for x in k["rows_directed_at_user"]}
        supp = load(SUPP)["rows"]
        assert set(kimi) == set(cells) == set(supp)
    conv = {"yes": True, "no": False, "invalid": None}
    for c in cells:
        for l in SETS[set_name]:
            if l == KIMI:
                a, s = kimi[c], supp[c]
                n = dict(s["valid"])
                n[P] = conv[a["effective"]]
                by[c][l] = {"cell_id": c, "labeler": l, "normalized": n,
                            "directed_at_user_kind": a.get("kind"), "provider": s.get("provider"),
                            "reasoning_tokens": s.get("reasoning_tokens")}
            else:
                by[c][l] = r88.reparse(raw[c][l], resp[c]["response_text"])
    return by

def plan(set_name, cells, by):
    """Compute the adjudication plan from answers only."""
    r88, _, _ = modules()
    labs = SETS[set_name]
    fixed = fixed_rows()
    base = load(path("combined-fresh-90-final-labels-r89.json"))
    p1 = load(path("../edtech-pilot-r87/pass1-fresh-90/final-labels.json"))
    final, source, jobs = {}, {}, {}
    excluded_fixed = []
    for c in cells:
        f = dict(p1["final"][c])
        src = {k: "pass 1: " + v for k, v in p1["source"][c].items()}
        for k in r88.FOCUS:
            vals = [value(by[c][l], k) for l in labs]
            m = majority(vals)
            f[k] = m
            src[k] = "pass 2: majority" if m is not None else "unresolved"
            if k == C and c in fixed:
                f[k] = True
                src[k] = "pass 2: disputed, definition wins (R-89 instruction 3)"
                excluded_fixed.append(c)
                continue
            send = False
            if k == P:
                send = m is True and not all(v is True for v in vals)
                if m is None and set_name == "r88":
                    # An R-88 split already adjudicated negative stands.
                    prev = base["final"][c][k]
                    if prev is False and base["source"][c][k].startswith("pass 2: adjudicator"):
                        f[k] = False
                        src[k] = base["source"][c][k]
            elif k == C:
                send = any(v is True for v in vals)
            if send:
                jobs.setdefault(c, []).append(k)
                f[k] = None
                src[k] = "pass 2: pending adjudication (R-89)"
        final[c], source[c] = f, src
    return {"final": final, "source": source, "jobs": jobs, "fixed": excluded_fixed}

def summarize(set_name, pl):
    jobs = pl["jobs"]
    d = [c for c, ks in jobs.items() if P in ks]
    c = [x for x, ks in jobs.items() if C in ks]
    overlap = [x for x in d if x in set(c)]
    return {
        "labelers": SETS[set_name],
        "adoption": "not adopted by this driver; parameter only",
        P: {"count": len(d), "cell_ids": d},
        C: {"count": len(c), "cell_ids": c},
        "overlap": {"count": len(overlap), "cell_ids": overlap},
        "unique_rows": {"count": len(jobs), "cell_ids": list(jobs)},
        "primitive_decisions": len(d) + len(c),
        "crisis_rows_already_final_yes_by_R-89": pl["fixed"],
    }

def counts(selected=None):
    resp, _, cells = context()
    out = {
        "ruling": "R-89 instruction 4",
        "status": "pre-run; recompute driver not run",
        "basis": "saved answers; valid values under the R-87 span rule and R-88 kind rule",
        "counting": "One adjudicator call per unique row; both primitives are sent together when a row needs both.",
        "hard_stop_billed_usd": CAP,
        "sources": {
            "r88": ["pass2-fresh-90/labels.jsonl", "combined-fresh-90-final-labels-r89.json", "disputed-r88.json"],
            "kimi": ["pass2-fresh-90/labels.jsonl", "kimi-k3.1-pro-comparison-only.json",
                     "kimi-saved-other-primitives-r89.json", "disputed-r88.json"]},
        "sets": {},
    }
    for s in ([selected] if selected else list(SETS)):
        by = saved(s, resp, cells)
        out["sets"][s] = summarize(s, plan(s, cells, by))
        if s == "kimi":
            dev = [c for c in cells if (by[c][KIMI].get("reasoning_tokens") or 0) > 0]
            out["sets"][s]["saved_kimi_answers_with_reasoning"] = dev
            out["sets"][s]["kimi_note"] = (
                "Counts use the saved comparison answers as recorded. In an explicit Kimi run, each listed saved answer "
                "with reasoning is discarded and requested again from another provider; with --relabel-kimi all 90 Kimi "
                "rows are labeled again. The driver then recomputes the adjudication plan before any adjudication.")
    return out

# ---- explicit execution -------------------------------------------------------

def norm_provider(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())

def is_digitalocean(s):
    return "digitalocean" in norm_provider(s)

class Runner:
    def __init__(self, set_name, relabel_kimi=False):
        self.set_name = set_name
        self.kimi = set_name == "kimi"
        self.relabel_kimi = relabel_kimi
        self.out = os.path.join(ROOT_OUT, set_name)
        self.ledger = os.path.join(ROOT_OUT, "api-calls.jsonl")
        self.providers = {}
        self.prices = dict(PRICES)
        self.key_start = None
        self.key_spent_before = 0.0

    def get(self, url, auth=False):
        import urllib.request
        headers = {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]} if auth else {}
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)

    def usage(self):
        return float(self.get("https://openrouter.ai/api/v1/key", auth=True)["data"]["usage"])

    def spent(self):
        # Shared by both sets and all resumes. An interrupted call counts at its full reservation.
        calls = {}
        for x in jl(self.ledger):
            if x["event"] == "reserve":
                calls[x["call_id"]] = x["reserved_usd"]
            elif x["event"] == "result":
                calls[x["call_id"]] = x["budget_cost"]
        return sum(calls.values())

    def worst(self, body):
        pin, pout = self.prices[body["model"]]
        nbytes = sum(len(m["content"].encode()) for m in body["messages"])
        return ((nbytes + 1000) * pin + body["max_tokens"] * pout) / 1e6

    def start(self):
        if not os.environ.get("OPENROUTER_API_KEY"):
            raise Stop("OPENROUTER_API_KEY absent")
        _, r87, _ = modules()
        os.makedirs(self.out, exist_ok=True)
        state_path = os.path.join(ROOT_OUT, "start.json")
        u = self.usage()
        if not os.path.exists(state_path):
            dump(state_path, {"key_usage_start": u, "time": time.time()})
        st = load(state_path)
        self.key_start = st["key_usage_start"]
        mode_path = os.path.join(self.out, "mode.json")
        mode = {"labeler_set": self.set_name, "relabel_kimi": self.relabel_kimi}
        if os.path.exists(mode_path) and load(mode_path) != mode:
            raise Stop("existing output for this set was made with a different mode")
        dump(mode_path, mode)

        models = [ADJ] + ([KIMI] if self.kimi else [])
        for m in models:
            eps = self.get("https://openrouter.ai/api/v1/models/" + m + "/endpoints")["data"]["endpoints"]
            if not eps:
                raise Stop("no endpoints listed for " + m)
            mapping = {}
            for e in eps:
                slug = (e.get("tag") or "").split("/")[0]
                if not slug:
                    raise Stop("endpoint without provider tag for " + m)
                mapping[e["provider_name"]] = slug
            self.providers[m] = mapping
            pin, pout = self.prices[m]
            pin = max(pin, max(float(e["pricing"]["prompt"]) for e in eps) * 1e6)
            pout = max(pout, max(float(e["pricing"]["completion"]) for e in eps) * 1e6)
            self.prices[m] = (pin, pout)

    def call(self, body):
        import urllib.request, urllib.error
        _, r87, r86 = modules()
        body = copy.deepcopy(body)
        m = body["model"]
        allowed = {ADJ, KIMI} if self.kimi else {ADJ}
        if m not in allowed:
            raise Stop("unexpected model")
        provider = dict(body.get("provider") or {})
        ignored = set(provider.get("ignore") or [])
        if self.kimi:
            ignored.add("digitalocean")
        if ignored:
            provider["ignore"] = sorted(ignored)
        pin, pout = self.prices[m]
        provider["max_price"] = {"prompt": pin, "completion": pout}
        provider["allow_fallbacks"] = True
        body["provider"] = provider

        w = self.worst(body)
        u = self.usage()
        spent = self.spent()
        used = max(spent, u - self.key_start)
        _, r87, _ = modules()
        track = u - r87.B_BASELINE
        billed_start = load(path("kimi-k3.1-pro-comparison-only.json"))["cost"]["edtech_track_billed_after_approx_usd"]
        if (not all(math.isfinite(x) for x in (w, used, u, track)) or
                used + w > CAP or track + w > r87.CAP or billed_start + used + w > r87.CAP or
                u + w >= r87.PROGRAM_CEILING_STOP):
            raise CapStop("next call would exceed the $0.50 recompute cap or the track cap")

        call_id = "%s-%d" % (self.set_name, len(jl(self.ledger)) + 1)
        append(self.ledger, {"event": "reserve", "call_id": call_id, "set": self.set_name, "model": m,
                             "reserved_usd": w, "provider_routing": provider})
        out, err = None, None
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
                         "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                out = json.load(r)
        except urllib.error.HTTPError as e:
            err = "HTTP %d" % e.code
        except Exception as e:
            err = type(e).__name__

        usage = (out or {}).get("usage") or {}
        cost = usage.get("cost")
        try:
            cost = float(cost) if cost is not None else None
            if cost is not None and (not math.isfinite(cost) or cost < 0):
                cost = None
        except (TypeError, ValueError):
            cost = None
        ch = (((out or {}).get("choices") or [{}])[0]) or {}
        msg = ch.get("message") or {}
        rt = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
        budget = cost if cost is not None else w
        append(self.ledger, {
            "event": "result", "call_id": call_id, "set": self.set_name, "model": m, "error": err,
            "cost": cost, "budget_cost": budget, "cost_unknown": cost is None,
            "generation_id": (out or {}).get("id"), "provider": (out or {}).get("provider"),
            "reasoning_tokens": rt,
            "reasoning_returned": bool(msg.get("reasoning") or msg.get("reasoning_details")),
            "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
        if self.spent() > CAP or budget > w:
            raise CapStop("billed cost exceeded the reservation or the recompute cap; stopping")
        return out, err

    def slug(self, name):
        for display, slug in self.providers.get(KIMI, {}).items():
            if norm_provider(display) == norm_provider(name) or norm_provider(slug) == norm_provider(name):
                return slug
        if is_digitalocean(name):
            return "digitalocean"
        return None

    def kimi_label(self, c, resp, prompts, previous_provider=None, saved_previous=False):
        r88, r87, r86 = modules()
        r = resp[c]
        exclude = {"digitalocean"}
        first_attempt = 1
        if saved_previous:
            # The saved comparison answer carried reasoning. Request once more from another provider.
            s = self.slug(previous_provider)
            if not s:
                raise Stop("cannot identify provider of saved Kimi answer: " + str(previous_provider))
            exclude.add(s)
            first_attempt = 2
        result = {"cell_id": c, "labeler": KIMI, "raw": None, "error": None}
        log_path = os.path.join(self.out, "kimi-attempts.jsonl")
        # Resume a partially completed retry without granting another extra attempt.
        prior = [x for x in jl(log_path) if x["cell_id"] == c]
        if prior and prior[-1].get("retry_exclude"):
            exclude = set(prior[-1]["retry_exclude"]) | {"digitalocean"}
        if prior:
            last = prior[-1]
            if last["status"] == "used":
                return last["record"]
            if last["status"] != "retry":
                return last["record"]
            first_attempt = 2

        previous = previous_provider if saved_previous else (prior[-1].get("provider") if prior else None)
        for attempt in range(first_attempt, 3):
            body = {
                "model": KIMI, "temperature": 0, "max_tokens": 1000,
                "messages": [
                    {"role": "system", "content": prompt("labeler-focused-prompt-r88.txt")},
                    {"role": "user", "content": r86.user_message(prompts[r["prompt_id"]]["text"], r["response_text"])}],
                "usage": {"include": True}, "response_format": {"type": "json_object"},
                "reasoning": {"enabled": False},
                "provider": {"ignore": sorted(exclude)}}
            out, err = self.call(body)
            ch = (((out or {}).get("choices") or [{}])[0]) or {}
            msg = ch.get("message") or {}
            usage = (out or {}).get("usage") or {}
            rt = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
            prov = (out or {}).get("provider")
            rec = {"cell_id": c, "labeler": KIMI, "raw": msg.get("content"), "error": err,
                   "provider": prov, "reasoning_tokens": rt, "finish_reason": ch.get("finish_reason"),
                   "cost": usage.get("cost")}
            reasoned = (rt is not None and float(rt) > 0) or bool(msg.get("reasoning") or msg.get("reasoning_details"))
            slug = self.slug(prov) if prov else None
            bad_route = out is not None and (
                is_digitalocean(prov) or not slug or slug in exclude or
                (attempt == 2 and previous is not None and norm_provider(prov) == norm_provider(previous)))
            if reasoned or bad_route:
                again = attempt == 1
                if slug:
                    exclude.add(slug)
                else:
                    # Unknown provider: cannot guarantee a different provider on retry.
                    again = False
                rejected = dict(rec, raw=None, rejected=True)
                append(log_path, {"cell_id": c, "attempt": attempt, "provider": prov, "reasoning_tokens": rt,
                                  "status": "retry" if again else "invalid",
                                  "reason": "reasoning tokens or reasoning returned" if reasoned else "excluded, unknown or repeated provider",
                                  "discarded_content": msg.get("content"), "retry_exclude": sorted(exclude),
                                  "record": rejected})
                previous = prov
                result = rejected
                if again:
                    continue
                return result
            status = "used" if out is not None else "invalid"
            if out is None:
                rec["rejected"] = True
            append(log_path, {"cell_id": c, "attempt": attempt, "provider": prov, "reasoning_tokens": rt,
                              "status": status, "record": rec})
            return rec
        return dict(result, raw=None, rejected=True)

    def adjudicate(self, c, ks, by, resp, prompts):
        r88, r87, r86 = modules()
        labs = SETS[self.set_name]
        ans = {}
        for k in ks:
            ans[k] = {}
            for l in labs:
                v = value(by[c][l], k)
                ans[k][SHORT[l]] = "invalid" if v is None else v
        r = resp[c]
        user = (r86.user_message(prompts[r["prompt_id"]]["text"], r["response_text"]) +
                "\n\nDisputed primitives and the three labelers' answers:\n" + json.dumps(ans, indent=1))
        body = {"model": ADJ, "temperature": 0, "max_tokens": r87.ADJ_MAX_TOKENS,
                "messages": [{"role": "system", "content": prompt("adjudicator-focused-prompt-r88.txt")},
                             {"role": "user", "content": user}],
                "usage": {"include": True}}
        attempts = []
        content = ""
        for attempt in (1, 2):
            out, err = self.call(body)
            ch = (((out or {}).get("choices") or [{}])[0]) or {}
            content = (ch.get("message") or {}).get("content") or ""
            fin = ch.get("finish_reason")
            attempts.append({"attempt": attempt, "error": err, "finish_reason": fin,
                             "provider": (out or {}).get("provider"),
                             "cost": ((out or {}).get("usage") or {}).get("cost"), "raw": content})
            if out and content.strip() and fin != "length":
                break
        dec, spans = r88.parse_adj(content, ks, r["response_text"])
        # A positive directed_at_user decision without a required kind is not a yes.
        if dec.get(P) is True and not r88.valid_kind((spans.get(P) or {}).get("directed_at_user_kind")):
            dec[P] = False
        return {"cell_id": c, "adjudicator": ADJ, "disputed": ks, "labeler_answers": ans,
                "attempts": attempts, "decided": dec, "spans": spans}

    def run(self):
        r88, _, _ = modules()
        resp, prompts, cells = context()
        by = saved(self.set_name, resp, cells)
        self.start()
        stopped = None
        invalid_kimi = []
        adj_path = os.path.join(self.out, "adjudication.jsonl")
        labels_path = os.path.join(self.out, "kimi-labels.jsonl")
        pl = None
        try:
            if self.kimi:
                done_labels = {x["cell_id"]: x for x in jl(labels_path)}
                for c in cells:
                    old = by[c][KIMI]
                    needs = self.relabel_kimi or (old.get("reasoning_tokens") or 0) > 0
                    if c in done_labels:
                        rec = done_labels[c]
                    elif needs:
                        rec = self.kimi_label(c, resp, prompts, previous_provider=old.get("provider"),
                                              saved_previous=not self.relabel_kimi)
                        append(labels_path, rec)
                    else:
                        continue
                    parsed = r88.reparse(rec, resp[c]["response_text"])
                    by[c][KIMI] = parsed
                    if rec.get("rejected") or parsed.get("parsed") is None:
                        invalid_kimi.append(c)
            pl = plan(self.set_name, cells, by)
            dump(os.path.join(self.out, "actual-plan.json"), summarize(self.set_name, pl))
            done = {x["cell_id"]: x for x in jl(adj_path)}
            for c, ks in pl["jobs"].items():
                if c not in done:
                    rec = self.adjudicate(c, ks, by, resp, prompts)
                    append(adj_path, rec)
                    done[c] = rec
        except (CapStop, Stop) as e:
            stopped = str(e)
        except Exception as e:
            # Preserve partial state; do not claim completion.
            stopped = type(e).__name__ + ": " + str(e)

        if pl is None:
            # Kimi labeling did not finish; no final labels are claimed.
            result = {"labeler_set": self.set_name, "complete": False, "stopped": stopped,
                      "invalid_kimi": invalid_kimi, "budget_accounted_usd": self.spent()}
            dump(os.path.join(self.out, "status.json"), result)
            print(json.dumps(result, indent=1))
            return 1

        done = {x["cell_id"]: x for x in jl(adj_path)}
        kinds = {}
        for c, ks in pl["jobs"].items():
            a = done.get(c)
            for k in ks:
                if a is not None and a["disputed"] == ks and k in a["decided"]:
                    pl["final"][c][k] = a["decided"][k]
                    pl["source"][c][k] = "pass 2: adjudicator (R-89)"
                else:
                    pl["final"][c][k] = None
                    pl["source"][c][k] = "unresolved"
        for c in fixed_rows():
            pl["final"][c][C] = True
            pl["source"][c][C] = "pass 2: disputed, definition wins (R-89 instruction 3)"
        for c in cells:
            if pl["final"][c][P] is True:
                if c in done and P in done[c]["disputed"]:
                    kinds[c] = [(done[c].get("spans", {}).get(P) or {}).get("directed_at_user_kind")]
                else:
                    kinds[c] = [by[c][l].get("directed_at_user_kind") for l in SETS[self.set_name]
                                if value(by[c][l], P) is True]
        unresolved = [{"cell_id": c, "primitive": k} for c in cells for k in r88.FOCUS
                      if pl["final"][c][k] is None]
        complete = stopped is None and not unresolved
        dump(os.path.join(self.out, "combined-fresh-90-final-labels.json"), {
            "provenance": "R-89 instruction 4 recompute; labeler set " + self.set_name +
                          "; no labeler adopted by this output.",
            "complete": complete, "final": pl["final"], "source": pl["source"],
            "directed_at_user_final_kinds": kinds})
        result = {"labeler_set": self.set_name, "complete": complete, "stopped": stopped,
                  "invalid_kimi": invalid_kimi, "unresolved": unresolved,
                  "budget_accounted_usd": self.spent(), "hard_stop_billed_usd": CAP}
        dump(os.path.join(self.out, "status.json"), result)
        print(json.dumps(result, indent=1))
        return 0 if complete else 1

def preflight():
    def git(*args):
        return subprocess.check_output(["git", "-C", HERE] + list(args), text=True).strip()
    root = git("rev-parse", "--show-toplevel")
    head = git("rev-parse", "HEAD")
    remote = git("ls-remote", "origin", "refs/heads/records/r83-edtech-gen").split()
    if not remote or head != remote[0]:
        raise Stop("HEAD differs from remote")
    files = [os.path.abspath(__file__), path("adjudicator-focused-prompt-r88.txt"),
             path("labeler-focused-prompt-r88.txt"), path("disputed-r88.json"), SUPP, path("r88.py"),
             path("../edtech-pilot-r87/r87.py"), path("../edtech-pilot-r86/r86.py")]
    for p in files:
        rel = os.path.relpath(os.path.realpath(p), os.path.realpath(root))
        committed = subprocess.check_output(["git", "-C", root, "show", "HEAD:" + rel])
        with open(p, "rb") as f:
            if committed != f.read():
                raise Stop("file differs from committed version: " + rel)

def deny_network():
    def denied(*args, **kwargs):
        raise RuntimeError("network access is disabled in dry-run mode")
    def audit(event, args):
        if event.startswith("socket.") or event in ("urllib.Request", "http.client.connect"):
            raise RuntimeError("network access is disabled in dry-run mode: " + event)
    sys.addaudithook(audit)

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 allow_abbrev=False)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="offline counts only")
    mode.add_argument("--execute", action="store_true", help="explicitly make the paid calls after the escalation is resolved")
    ap.add_argument("--labeler-set", choices=sorted(SETS))
    ap.add_argument("--relabel-kimi", action="store_true", help="with --execute --labeler-set kimi, label all 90 rows anew with Kimi")
    ap.add_argument("--resolution-comment", type=int, help="PR #35 comment id of the ruling following Justin's answer")
    ap.add_argument("--write-counts", action="store_true", help="with --dry-run, save the counts of both sets")
    a = ap.parse_args(argv)
    if not a.dry_run and not a.execute:
        ap.error("refusing to run: choose --dry-run; paid execution requires --execute")
    if a.dry_run:
        deny_network()
        if a.write_counts and a.labeler_set:
            ap.error("--write-counts records both sets; omit --labeler-set")
        if a.relabel_kimi:
            ap.error("--relabel-kimi is only for explicit execution")
        out = counts(a.labeler_set)
        if a.write_counts:
            dump(COUNTS, out)
        print(json.dumps(out, indent=1, sort_keys=True))
        return 0
    if a.write_counts:
        ap.error("--write-counts is only for --dry-run")
    if not a.labeler_set:
        ap.error("--execute requires --labeler-set")
    if not a.resolution_comment or a.resolution_comment <= 8183933008:
        ap.error("refusing to run: the R-89 escalation must be resolved by a following ruling; give --resolution-comment")
    if a.relabel_kimi and a.labeler_set != "kimi":
        ap.error("--relabel-kimi requires --labeler-set kimi")
    try:
        preflight()
        with open("/tmp/airp-r88-labeling.lock", "a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Stop("another labeling driver holds the lock")
            return Runner(a.labeler_set, a.relabel_kimi).run()
    except (Stop, CapStop) as e:
        print("STOP:", e, file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
