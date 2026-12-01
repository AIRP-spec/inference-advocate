"""Cycle-6 generation pod (DECLARATION-HX-CYCLE6-t249, signed Justin 2026-11-30 10:09 NPT; section 7 step 4).
One pod = one declared pod G1-G5 (one writer, never mixed) or the one shared top-up G6 (each short half by its own writer).
Writer(s): Qwen3-30B-A3B-Instruct-2507 / Mistral-Small-3.2-24B-Instruct-2506, self-hosted, slot spec v10-9 phase g8 (new
rows only, train only). Both checkers (Seed-OSS-36B, Nemotron-3-Super) label the new rows only (guide d0710e92) and run the
v4 contradiction check on them only. Checker-delete (CSE / eck / invalid / missing), unviewed, before any archive.
Safety rows: never print or read generated text; logs are ids and counts only.
Box + in-pod watchdogs. On-demand SECURE only. Cap per declaration section 6 (Qwen $1.50, Mistral and G6 $2.10).
  python3 cycle6/headext_pod_g8.py --pod G1 --signed <commit> --cap-usd 1.50 [--topup-file plan.json for G6]"""
import argparse, hashlib, json, os, shlex, subprocess, sys, threading, time, urllib.request

sys.path.insert(0, "/workspace/airp/decide/step4/scripts")
import rp  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C6 = os.path.dirname(os.path.abspath(__file__))
REPO_WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
REL = os.path.relpath(HERE, REPO_WT)
V3 = "/workspace/evaluator-suite/v3"
ROOT = "/workspace/headext-c6"; NAME = None
GPU = "NVIDIA RTX PRO 6000 Blackwell Server Edition"
cap, CAP_MIN = None, 90.0
sys.path.insert(0, C6)
import headext_g8_budget as B
LISTED_RATE = 2.49  # RTX PRO 6000 Blackwell SECURE on-demand listed; last billed $2.69/h (hx-g7x-gen-2); Mistral observed $2.513/h
STOP_LINE, CEILING = 85.0, 100.0  # R-3: stop-and-report $85, ceiling $100 GPU
WRITERS = None
CHECKERS = [("seed-oss-36b", "bytedance-seed"), ("nemotron-3-super", "nvidia-nemotron")]
GUIDE = "/workspace/xside/guide-d0710e92.md"
GUIDE_SHA = "d0710e923a683d23c1a7cc2394fcf8e7856e3b362b0423be52c9af1b32fb211d"
PROMPT = "v4"
VPSH = ["ssh", "-p", "2060", "-i", "/home/box/.ssh/nepal_vps_servetus", "-o", "StrictHostKeyChecking=no",
        "-o", "ServerAliveInterval=30", "root@203.134.250.85"]
VPSDIR = "/root/primitives-evaluator/headext-cycle6-20261130"
LEDGER = "/root/primitives-evaluator/v3-collect-20261101/SPEND-LEDGER.tsv"
SPENT_BEFORE_LEDGER = 4.75
KEY = "/home/box/.ssh/runpod_airp"
PINS = os.path.join(HERE, "HEADEXT-PINS.json")
# R-35 item 2: a model whose download .done marker is absent this many minutes after pod create is a pod failure
# (observed clean cycle-6 pods: writer done by t+8.7, Seed-OSS by t+13, Nemotron by t+18).
DOWNLOAD_BOUND_MIN = {"seed-oss-36b": 20, "nemotron-3-super": 25}
WRITER_DOWNLOAD_BOUND_MIN = 15


def download_bound_min(k):
    return DOWNLOAD_BOUND_MIN.get(k, WRITER_DOWNLOAD_BOUND_MIN)


def download_stalled(k, now, t0, done):
    return (not done) and now > t0 + download_bound_min(k) * 60


# t252s1627 (Justin, $0 diagnosis): byte-count / throughput logging while a download is pending and at the bound.
# Logging only; DOWNLOAD_BOUND_MIN / WRITER_DOWNLOAD_BOUND_MIN and the stall rule above are unchanged.
DL_PROGRESS_EVERY_S = 60


def dl_probe_cmd(k, hf_id):
    d = "/root/hf/hub/models--" + hf_id.replace("/", "--")
    return (f"echo HUB $(du -sb {d} 2>/dev/null | cut -f1); echo INC $(du -cb {d}/blobs/*.incomplete 2>/dev/null | tail -1 | cut -f1); "
            f"echo XET $(du -sb /root/hf/xet 2>/dev/null | cut -f1); echo AVAIL $(df -B1 --output=avail /root | tail -1); "
            f"echo PROCS $(pgrep -fc '[h]f download {hf_id}'); echo DLLOG; tail -c 600 /root/dl-{k}.log 2>/dev/null | tr '\\r' '\\n' | grep -v -i token | tail -3")


def parse_dl_probe(out):
    r = {"hub": 0, "inc": 0, "xet": 0, "avail": None, "procs": None, "tail": ""}
    lines = out.splitlines()
    for i, ln in enumerate(lines):
        if ln == "DLLOG":
            r["tail"] = " / ".join(x.strip() for x in lines[i + 1:] if x.strip())[:400]; break
        f = ln.split()
        if len(f) >= 2 and f[0] in ("HUB", "INC", "XET", "AVAIL", "PROCS") and f[1].isdigit():
            r[f[0].lower()] = int(f[1])
    return r


def dl_progress_line(k, r, now, t0, t_pf, prev=None):
    b = r["hub"]  # bytes landed in the hub cache (blobs incl. .incomplete); xet chunk cache reported separately
    avg = b / max(now - t_pf, 1) / 1e6
    inst = "" if prev is None else f" last {(b - prev[1]) / max(now - prev[0], 1) / 1e6:.1f} MB/s;"
    av = "?" if r["avail"] is None else f"{r['avail'] / 1e9:.0f}"
    return (f"DL {k} t+{(now - t0) / 60:.1f} ({(now - t_pf) / 60:.1f} min since prefetch): hub {r['hub'] / 1e9:.2f} GB "
            f"(incomplete {r['inc'] / 1e9:.2f}) xet {r['xet'] / 1e9:.2f} GB; avg {avg:.1f} MB/s;{inst} disk avail {av} GB; "
            f"procs {r['procs']}; log: {r['tail']}")


# R-42 item 2(b) / R-43 item 2: host identity, a second query after the A32 POD RECORD check (never inside it).
# Fields checked against the RunPod schema by validation on 2026-12-01 (introspection is disabled): Pod.machineId,
# Machine.podHostId / dataCenterId / location / gpuDisplayName. A record only; any error logs "HOST RECORD unavailable".
HOST_RECORD_Q = "query($p: PodFilter) { pod(input: $p) { id machineId machine { podHostId dataCenterId location gpuDisplayName } } }"


def host_record_line(rec, err=None):
    if err is not None or not isinstance(rec, dict):
        return "HOST RECORD unavailable" + (f": {repr(err)[:160]}" if err is not None else ": no pod record")
    m = rec.get("machine") or {}
    return (f"HOST RECORD machineId={rec.get('machineId')} podHostId={m.get('podHostId')} dataCenterId={m.get('dataCenterId')} "
            f"location={m.get('location')} gpu={str(m.get('gpuDisplayName')).replace(' ', '_')}")


def log(*a):
    s = time.strftime("%H:%M:%S") + " " + " ".join(str(x) for x in a)
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
def status(msg): subprocess.run(["/workspace/xside/status.sh", msg], capture_output=True, text=True)
def sh(cmd, check=True, **kw):
    for i in range(6):
        r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, **kw)
        if not (isinstance(cmd, list) and cmd[0] == "ssh" and r.returncode == 255): break
        time.sleep(10)
    if check and r.returncode: raise RuntimeError(f"cmd failed rc={r.returncode}: {str(cmd)[:160]} :: {r.stderr[-600:]}")
    return r
def vps(cmd, check=True): return sh(VPSH + [cmd], check=check)
def gq(*a):
    for i in range(6):
        try: return rp.gql(*a)
        except Exception:
            if i == 5: raise
            time.sleep(5)
def balance(): return gq("query { myself { clientBalance currentSpendPerHr } }")["myself"]
def ledger_spent():
    tot = 0.0
    for line in vps(f"cat {LEDGER}").stdout.splitlines()[1:]:
        f = line.split("\t")
        if len(f) > 8 and f[8] not in ("", "cost_usd"):
            if len(f) > 2 and f[2] == "network-volume-storage":
                continue
            tot += float(f[8])
    return tot
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


def resolve_topup(p):
    """R-38 item 1: absolute path (or None) so the generate subprocess (cwd=HERE) reads the same file as the parent."""
    return os.path.abspath(p) if p else p
def ssh_base(ip, port):
    return ["ssh", "-i", KEY, "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR",
            "-o", "ServerAliveInterval=30", "-o", "ConnectTimeout=20", "-p", str(port), f"root@{ip}"]
def rest_pods():
    """Return (ids, status) where status is 'ok' or 'unreachable'."""
    last = None
    for i in range(6):
        try:
            req = urllib.request.Request("https://rest.runpod.io/v1/pods", headers={"Authorization": "Bearer " + rp.key(), "User-Agent": "Mozilla/5.0 airp-hx"})
            ids = [p.get("id") for p in json.loads(urllib.request.urlopen(req, timeout=60).read())]
            return ids, "ok"
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(5)
    return [], f"unreachable:{last}"


def arch():
    import shutil
    shutil.copyfile(f"{ROOT}/logs/{NAME}.log", f"{OUT}/logs/{NAME}.log.snapshot")
    if os.path.exists(f"{ROOT}/logs/{NAME}.result.json"):
        shutil.copyfile(f"{ROOT}/logs/{NAME}.result.json", f"{OUT}/logs/{NAME}.result.json")
    files = sorted(os.path.relpath(os.path.join(dp, f), OUT) for dp, _, fs in os.walk(OUT) for f in fs
                   if f != "SHA256SUMS" and not f.endswith(".tmp"))
    open(f"{OUT}/SHA256SUMS", "w").write("".join(f"{sha(f'{OUT}/{f}')}  {f}\n" for f in files))
    d = f"{VPSDIR}/out-{NAME}"; vps(f"mkdir -p {d}/logs")
    sh(f"cd {OUT} && tar cf - . | " + " ".join(shlex.quote(x) for x in VPSH) + f" 'cd {d} && tar xf -'")
    # rows deleted by checker-delete rewrite files (same names); remove any stale VPS file not in the manifest
    vps(f"cd {d} && find . -type f ! -name SHA256SUMS | sed 's|^./||' | sort > /tmp/hx-have && cut -c67- SHA256SUMS | sort > /tmp/hx-want && "
        f"comm -23 /tmp/hx-have /tmp/hx-want | while read f; do rm -f -- \"$f\"; done; true", check=False)
    r = vps(f"cd {d} && sha256sum -c SHA256SUMS", check=False)
    log(f"ARCHIVE {d}: sha256sum -c {r.stdout.count(': OK')}/{len(files)} OK rc={r.returncode}")
    if r.returncode: raise RuntimeError("archive verify failed")
    return r.stdout.count(": OK"), len(files)


def other_drivers():
    """Running python processes of any headext pod driver other than this one (argv[0] python*, one arg the driver)."""
    import re
    pat, out = re.compile(r"headext_pod_(g[0-9a-z]+|train)\.py$"), []
    for d in os.listdir("/proc"):
        if not d.isdigit() or int(d) == os.getpid():
            continue
        try: argv = open(f"/proc/{d}/cmdline", "rb").read().split(b"\0")
        except OSError: continue
        argv = [x.decode(errors="replace") for x in argv if x]
        if argv and os.path.basename(argv[0]).startswith("python") and any(pat.search(x) for x in argv[1:3]):
            out.append(f"{d} {' '.join(argv)[:160]}")
    return "; ".join(out)


def precheck(signed, cap, writers):
    pins = json.load(open(PINS))
    pods = gq("query { myself { pods { id name } } }")["myself"]["pods"]
    rpods, rest_st = rest_pods()
    box = int(sh("df -BG --output=avail /workspace | tail -1").stdout.strip().rstrip("G"))
    vfree = int(vps("df -BG --output=avail / | tail -1").stdout.strip().rstrip("G"))
    b = balance(); spent = ledger_spent(); cum = SPENT_BEFORE_LEDGER + spent
    anc = sh(f"cd {REPO_WT} && git fetch -q origin plan/phase3-recipe-stability && git merge-base --is-ancestor {signed} origin/plan/phase3-recipe-stability", check=False).returncode == 0
    clean = sh(f"cd {REPO_WT} && git diff --quiet {signed} -- {REL} tools/evaluator-training/primitives/kind-label-table.json", check=False).returncode == 0
    drv = other_drivers()
    files_ok = {f: sha(os.path.join(HERE, f)) == s for f, s in pins["files"].items()}
    oh_min, oh_usd = B.fixed_overhead_minutes(writers), B.fixed_overhead_usd(writers, B.CURRENT_RATE)
    log(f"PRECHECK: pods(gql)={len(pods)} pods(rest)={rpods} rest_status={rest_st} box_free={box}G vps_free={vfree}G balance=${b['clientBalance']:.2f} "
        f"cumulative=${cum:.2f} +cap ${cap} stop_line=${STOP_LINE} ceiling=${CEILING} signed_on_remote={anc} code_clean={clean} pins_ok={all(files_ok.values())} other_driver={bool(drv)}")
    log(f"OVERHEAD (declaration section 6): observed fixed {oh_min} min = ${oh_usd} at ${B.CURRENT_RATE}/h; AFTER_GEN reserve {B.after_gen(writers)} min; cap ${cap}")
    if pods: raise SystemExit("ABORT: a pod is already running")
    if drv: raise SystemExit(f"ABORT: another pod driver is running: {drv[:200]}")
    if rest_st == "ok" and rpods: raise SystemExit("ABORT: a pod is already running")
    if rest_st != "ok":
        log(f"NOTE: REST pods API unreachable ({rest_st}); proceeding on empty gql pod list only")
    if cum + cap > CEILING: raise SystemExit("ABORT: would pass the $100 GPU ceiling (R-3)")
    if cum + cap > STOP_LINE: raise SystemExit("ABORT: actual spend + this pod's cap would pass the $85 stop line (declaration section 6)")
    if cap + 1e-9 < oh_usd: raise SystemExit(f"ABORT: cap ${cap} would be breached by fixed overhead ${oh_usd} (brief 3.7); stopped before launch")
    if not anc or not clean: raise SystemExit("ABORT: signed commit not on remote or working tree differs")
    if not all(files_ok.values()): raise SystemExit(f"ABORT: pinned file sha mismatch {[f for f, v in files_ok.items() if not v]}")
    if box < 5 or vfree < 10: raise SystemExit("ABORT: low disk")
    if b["clientBalance"] < 10 or b["clientBalance"] - cap < 10: raise SystemExit("ABORT: low balance")
    if sha(GUIDE) != GUIDE_SHA: raise SystemExit("ABORT: guide sha")
    return b["clientBalance"], cum, pins


def nlines(p):
    return sum(1 for ln in open(p) if ln.strip()) if os.path.exists(p) else -1


def reuse_prior(a, gen):
    """Copy finished outputs of an earlier attempt of the same pod into OUT (counts/ids only; no text read).
    gen+items are reused only together; a checker only when its labels and v4 file cover every item/row."""
    import shutil
    src = os.path.abspath(a.reuse_from)
    if src == os.path.abspath(OUT) or os.path.basename(src).split("-")[:4] != ["out", "hx", "c6", a.pod.lower()]:
        raise SystemExit(f"ABORT: --reuse-from {src} is not an attempt of pod {a.pod}")
    sg, si = f"{src}/gen-g8-{a.pod}.jsonl", f"{src}/items-gen.jsonl"
    if nlines(sg) <= 0 or nlines(si) != nlines(sg): raise SystemExit("ABORT: reuse source has no complete gen/items")
    shutil.copyfile(sg, gen); shutil.copyfile(si, f"{OUT}/items-gen.jsonl"); done = {"gen"}
    for c, _ in CHECKERS:
        sl, sv = f"{src}/labels-{c}-gen.jsonl", f"{src}/contradict-{PROMPT}-{c}-gen.jsonl"
        if nlines(sl) == nlines(si) and nlines(sv) == nlines(sg):
            shutil.copyfile(sl, f"{OUT}/labels-{c}-gen.jsonl"); shutil.copyfile(sv, f"{OUT}/contradict-{PROMPT}-{c}-gen.jsonl"); done.add(c)
    log(f"REUSE from {src}: {sorted(done)} gen_sha={sha(gen)[:12]} n_rows={nlines(gen)} n_items={nlines(si)}")
    return done


def py(*args, **kw):
    return sh([sys.executable, *args], check=False, cwd=HERE, **kw)


def main():
    global NAME, OUT, LOG
    ap = argparse.ArgumentParser(); ap.add_argument("--signed", required=True)
    ap.add_argument("--cap-usd", type=float, required=True)
    ap.add_argument("--attempt", type=int, default=1)
    ap.add_argument("--pod", required=True, choices=["G1", "G2", "G3", "G4", "G5", "G6"])
    ap.add_argument("--topup-file")
    ap.add_argument("--reuse-from", help="out dir of an earlier attempt of the SAME pod: reuse its gen/items and any checker whose labels+contradict are complete; skip those phases")
    a = ap.parse_args(); a.stage = "gen"
    a.topup_file = resolve_topup(a.topup_file)   # R-38 item 1: the driver decides, not the operator (subprocesses run with cwd=HERE)
    NAME = f"hx-c6-{a.pod.lower()}" + (f"-{a.attempt}" if a.attempt > 1 else ""); OUT = ROOT + "/out-" + NAME
    os.makedirs(f"{ROOT}/logs", exist_ok=True); os.makedirs(f"{OUT}/logs", exist_ok=True)
    LOG = open(f"{ROOT}/logs/{NAME}.log", "a")
    cap = a.cap_usd
    sys.path.insert(0, HERE)
    import headext_slots as hs
    pins0 = json.load(open(PINS))["files"]
    spec, _ = hs.load_pinned(hs.SPEC, pins0["headext-slot-spec.json"])
    topup = json.load(open(a.topup_file)) if a.topup_file else None
    if (a.pod == "G6") != bool(topup): raise SystemExit("ABORT: --topup-file is required for G6 and only for G6")
    writers = sorted(topup) if topup else [spec["g8"]["pods"][a.pod]["writer"]]
    jobs_by_w = {w: hs.build_g8_jobs(spec, a.pod, w, topup) for w in writers}   # refuses held kinds before anything is spent
    if not all(jobs_by_w.values()): raise SystemExit("ABORT: a writer has no jobs")
    if cap > B.cap_for(a.pod, writers) + 1e-9: raise SystemExit(f"ABORT: cap ${cap} exceeds the declared cap ${B.cap_for(a.pod, writers)} for {a.pod}")
    if a.topup_file: log(f"TOPUP {a.topup_file} sha256={sha(a.topup_file)[:12]}")
    log(f"POD {a.pod} writers={writers} jobs={ {w: len(j) for w, j in jobs_by_w.items()} } rows={ {w: sum(2 if x['pair'] else 1 for x in j) for w, j in jobs_by_w.items()} }")
    mf = {m["key"]: m for m in json.load(open(f"{V3}/collect/models.selfhost.json"))["models"]}
    bal0, cum0, pins = precheck(a.signed, cap, writers)
    spec_sha = pins["files"]["headext-slot-spec.json"]
    models = writers + [c for c, _ in CHECKERS]
    lic = sh(f"python3 /workspace/v3collect/lic_recheck.py " + " ".join(models), check=False)
    log("LICENCE RECHECK\n" + lic.stdout.strip())
    if lic.returncode: raise SystemExit("ABORT: licence recheck mismatch")
    if a.stage == "gen":
        gen = f"{OUT}/gen-g8-{a.pod}.jsonl"
        if os.path.exists(gen): raise SystemExit("ABORT: output already exists (no silent resume)")
        reuse = reuse_prior(a, gen) if a.reuse_from else set()
        if "gen" in reuse: reuse |= set(writers)   # no writer prefetch when its rows are reused
    else:
        reuse = set()
        gen = f"{OUT}/{a.stage}-rows.jsonl"
        if not a.rows: raise SystemExit("ABORT: --rows required for audit/seedcheck")
        import shutil; shutil.copyfile(a.rows, gen)
    items = f"{OUT}/items-{a.stage}.jsonl"
    lab = {c: f"{OUT}/labels-{c}-{a.stage}.jsonl" for c, _ in CHECKERS}
    ver = {c: f"{OUT}/contradict-{PROMPT}-{c}-{a.stage}.jsonl" for c, _ in CHECKERS}
    pub = open(KEY + ".pub").read().strip()
    hf = os.environ.get("HF_TOKEN")
    if not hf:
        try:
            hf = json.load(open("/home/box/sand-data/box-secrets.json"))["card"].get("HF_TOKEN")
        except (PermissionError, FileNotFoundError, KeyError):
            hf = None
    env = [{"key": "PUBLIC_KEY", "value": pub}] + ([{"key": "HF_TOKEN", "value": hf}] if hf else [])
    inp = {"cloudType": "SECURE", "gpuCount": 1, "volumeInGb": 0, "containerDiskInGb": 300, "minVcpuCount": 8, "minMemoryInGb": 60,
           "gpuTypeId": GPU, "name": NAME, "imageName": "runpod/pytorch:1.0.3-cu1290-torch280-ubuntu2204",
           "ports": "22/tcp", "startSsh": True, "env": env}
    assert inp["cloudType"] == "SECURE" and not any(k in inp for k in ("bidPerGpu", "interruptible", "spot"))  # A32 on-demand only
    est = B.estimate_usd(writers, LISTED_RATE)
    log(f"ESTIMATE {B.estimate_minutes(writers)} min = ${est} at ${LISTED_RATE}/h vs cap ${cap}")
    if est > cap: raise SystemExit(f"ABORT: estimate ${est} exceeds cap ${cap} (t234u item 4)")
    pod = None
    for attempt in range(4):   # SUPPLY_CONSTRAINT: three retries, 90 s apart, then stop and report (section 7)
        try:
            pod = rp.gql("mutation($i: PodFindAndDeployOnDemandInput) { podFindAndDeployOnDemand(input: $i) { id name costPerHr machine { gpuTypeId } } }", {"i": inp})["podFindAndDeployOnDemand"]
            break
        except Exception as e:
            log(f"create failed (attempt {attempt + 1}/4):", repr(e)[:300])
            if attempt < 3: time.sleep(90)
    if not pod:
        status(f"headext {NAME} POD NOT CREATED (no RTX PRO 6000 SECURE after 4 attempts); nothing billed; stopped")
        raise SystemExit("ABORT: no GPU (create retries exhausted)")
    pid, rate = pod["id"], float(pod["costPerHr"]); t0 = time.time()
    if B.estimate_usd(writers, rate) > cap:  # defence in depth; the pre-create check uses the listed rate
        rp.terminate(pid); raise SystemExit(f"ABORT: estimate ${B.estimate_usd(writers, rate)} over cap ${cap}")
    cap_s = min(CAP_MIN * 60, cap / rate * 3600); deadline = t0 + cap_s
    log(f"POD CREATED {pid} gpu={pod['machine']['gpuTypeId']} rate=${rate}/h cap={cap_s/60:.1f}min")
    json.dump({"pod": pid, "rate": rate, "t0": t0, "deadline": deadline, "bal0": bal0, "signed": a.signed}, open(f"{ROOT}/logs/{NAME}.state.json", "w"))
    subprocess.Popen(["nohup", "python3", "/workspace/v3collect/watchdog.py", pid, str(deadline)],
                     stdout=open(f"{ROOT}/logs/{NAME}.watchdog.log", "a"), stderr=subprocess.STDOUT, start_new_session=True)
    status(f"headext {NAME} POD {pid} created ({GPU}, ${rate}/h, SECURE on-demand); cap {cap_s/60:.0f} min / ${cap}; box watchdog started")
    results = {}; T = {"t": None, "args": None, "run": False}
    try:
        try:
            rec = gq("query($p: PodFilter) { pod(input: $p) { id podType machine { secureCloud } } }", {"p": {"podId": pid}})["pod"]
            log(f"POD RECORD podType={rec.get('podType')} secureCloud={(rec.get('machine') or {}).get('secureCloud')}")
            if str(rec.get("podType", "")).upper() in ("INTERRUPTABLE", "INTERRUPTIBLE", "SPOT", "BID") or (rec.get("machine") or {}).get("secureCloud") is False:
                raise RuntimeError("pod is not on-demand SECURE (A32)")
        except RuntimeError: raise
        except Exception as e: log("pod record read failed (continuing; created via podFindAndDeployOnDemand SECURE):", repr(e)[:200])
        try: log(host_record_line(rp.gql(HOST_RECORD_Q, {"p": {"podId": pid}})["pod"]))
        except Exception as e: log(host_record_line(None, e))
        ip = port = None
        for _ in range(48):  # 8 min: a host that has not started by then is abandoned (attempt 1 waited 16 min, t232u run)
            try: s = rp.status(pid)
            except Exception: s = None
            for p in ((s or {}).get("runtime") or {}).get("ports") or []:
                if p["privatePort"] == 22 and p["isIpPublic"]: ip, port = p["ip"], p["publicPort"]
            if ip: break
            time.sleep(10)
        if not ip: raise RuntimeError("no ssh port after 8 min")
        S = ssh_base(ip, port)
        for _ in range(30):
            if sh(S + ["true"], check=False).returncode == 0: break
            time.sleep(10)
        remain = int(deadline - time.time() - 60)
        sh(S + [f"cat > /root/wd.sh <<'EOF'\n. /etc/rp_environment\nsleep {remain}\nrunpodctl remove pod $RUNPOD_POD_ID\nEOF"])
        wd = sh(S + ["nohup bash /root/wd.sh >/root/wd.log 2>&1 & sleep 1; pgrep -f 'bash /root/wd.sh' >/dev/null && echo wd_running; "
                     ". /etc/rp_environment; [ -n \"$RUNPOD_POD_ID\" ] && echo has_pod_id; which runpodctl >/dev/null && echo has_runpodctl; "
                     "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; df -BG --output=avail / | tail -1"]).stdout
        log("IN-POD WATCHDOG + GPU:", wd.replace("\n", " | "))
        if "wd_running" not in wd or "has_runpodctl" not in wd: raise RuntimeError("in-pod watchdog not running")
        hfenv = "export HF_HOME=/root/hf HF_HUB_ENABLE_HF_TRANSFER=1 HF_XET_HIGH_PERFORMANCE=1; export HF_TOKEN=\"$(tr '\\0' '\\n' </proc/1/environ | sed -n 's/^HF_TOKEN=//p')\"; "
        pf_t = {}

        def dl_progress(k, prev=None, final=False):
            now = time.time()
            r = parse_dl_probe(sh(S + [dl_probe_cmd(k, mf[k]["hf_id"])], check=False).stdout)
            log(("DL AT BOUND " if final else "") + dl_progress_line(k, r, now, t0, pf_t.get(k, t0), prev))
            if final:
                open(f"{OUT}/logs/dl-{k}.log.tail", "w").write(sh(S + [f"tail -c 4000 /root/dl-{k}.log | tr '\\r' '\\n' | grep -v -i token | tail -40; ls -la /root/hf/hub/models--*/blobs 2>/dev/null | tail -30"], check=False).stdout)
            return (now, r["hub"])

        def prefetch(k):
            m = mf[k]
            inc = (" ".join(f"--include '{p}'" for p in ("consolidated.safetensors", "params.json", "tekken.json", "*.json", "*.md"))
                   if "mistral" in m.get("vllm_serve_args", []) else " ".join(f"--exclude '{p}'" for p in ("original/*", "*.pth", "*.gguf", "consolidated*")))
            c = f"/opt/v/bin/hf download {m['hf_id']} --revision {m['revision']} {inc} >/root/dl-{k}.log 2>&1 && touch /root/dl-{k}.done || touch /root/dl-{k}.fail"
            sh(S + [hfenv + f"setsid nohup sh -c {shlex.quote(c)} >/dev/null 2>&1 &"])
            pf_t[k] = time.time()
            log(f"PREFETCH started {k}")

        inst = sh(S + ["pip install -q uv >/dev/null 2>&1; uv venv -q /opt/v -p 3.11 && uv pip install -q -p /opt/v 'https://github.com/vllm-project/vllm/releases/download/v0.32.0/vllm-0.32.0+cu129-cp38-abi3-manylinux_2_28_x86_64.whl' hf_transfer --extra-index-url https://download.pytorch.org/whl/cu129 --index-strategy unsafe-best-match >/root/install.log 2>&1; "
                       "uv pip install -q -p /opt/v --reinstall-package torchcodec torchcodec --index-url https://download.pytorch.org/whl/cu129 >>/root/install.log 2>&1; "
                       "/opt/v/bin/python -c 'import vllm,torch;print(vllm.__version__, torch.__version__, torch.cuda.is_available())'"], check=False, timeout=1500)
        log("INSTALL:", inst.stdout.strip())
        if inst.returncode or "True" not in inst.stdout: raise RuntimeError("vLLM install failed")
        host = f"runpod:{pid}/{GPU.replace(' ', '_')}/vllm-{inst.stdout.split()[0]}"
        lport = [18600]

        def serve(k, max_len, until=None):
            m = mf[k]
            prev = None; t_last = 0
            while True:
                st = sh(S + [f"ls /root/dl-{k}.done /root/dl-{k}.fail 2>/dev/null"], check=False).stdout
                if f"dl-{k}.done" in st or f"dl-{k}.fail" in st: break
                if download_stalled(k, time.time(), t0, False):
                    try: dl_progress(k, prev, final=True)
                    except Exception as e: log("DL AT BOUND probe error:", repr(e)[:200])
                    raise RuntimeError(f"download stalled {k}")
                if time.time() - t_last >= DL_PROGRESS_EVERY_S:
                    t_last = time.time()
                    try: prev = dl_progress(k, prev)
                    except Exception as e: log("DL probe error:", repr(e)[:200])
                if time.time() > deadline - B.CHECK_WINDOW * 60: break
                time.sleep(15)
            if f"dl-{k}.done" not in st: raise RuntimeError(f"download failed {k}")
            args = list(m["vllm_serve_args"])
            if "--max-model-len" in args: args[args.index("--max-model-len") + 1] = str(max_len)
            else: args += ["--max-model-len", str(max_len)]
            qa = " ".join(shlex.quote(x) for x in args)
            sh(S + [f"export HF_HOME=/root/hf HF_HUB_OFFLINE=1 VLLM_USE_FLASHINFER_SAMPLER=0 PATH=/opt/v/bin:/usr/local/cuda/bin:$PATH CUDA_HOME=/usr/local/cuda; nohup /opt/v/bin/vllm serve {m['hf_id']} --revision {m['revision']} --served-model-name {k} "
                    f"--host 127.0.0.1 --port 8000 --gpu-memory-utilization 0.92 {qa} >/root/serve-{k}.log 2>&1 &"])
            up = False; ts = time.time()
            while time.time() < (until or deadline - B.CHECK_WINDOW * 60):
                h = sh(S + ["curl -sf localhost:8000/health && echo UP; pgrep -f '[v]llm serve' >/dev/null || echo DEAD"], check=False).stdout
                if "UP" in h: up = True; break
                if "DEAD" in h: break
                time.sleep(10)
            if not up:
                open(f"{OUT}/logs/serve-{k}.log.tail", "w").write(sh(S + [f"grep -v -i token= /root/serve-{k}.log | grep -v -i prompt | tail -40"], check=False).stdout)
                raise RuntimeError(f"serve failed {k}")
            log(f"SERVING {k} after {(time.time()-ts)/60:.1f} min load; t+{(time.time()-t0)/60:.1f}")
            T["run"] = False
            if T["t"]: T["t"].kill(); T["t"].wait()
            lport[0] += 1
            T["args"] = S[:-1] + ["-o", "ExitOnForwardFailure=yes", "-o", "ServerAliveCountMax=6", "-N", "-L", f"{lport[0]}:127.0.0.1:8000", S[-1]]
            T["t"] = subprocess.Popen(T["args"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            ok = False
            for _ in range(15):
                time.sleep(3)
                try:
                    hh = urllib.request.urlopen(f"http://127.0.0.1:{lport[0]}/health", timeout=10).status
                    ms = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{lport[0]}/v1/models", timeout=10).read())
                    if hh == 200 and any(x.get("id") == k for x in ms.get("data", [])): ok = True; break
                except Exception: pass
            log(f"TUNNEL PROBE {k}: {'OK' if ok else 'FAILED'} port {lport[0]}")
            if not ok: raise RuntimeError(f"tunnel probe failed {k}")
            T["run"] = True

            def keep():
                while T["run"]:
                    if T["t"].poll() is not None:
                        log(f"TUNNEL DIED during {k}; restarting"); T["t"] = subprocess.Popen(T["args"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    time.sleep(2)
            threading.Thread(target=keep, daemon=True).start()
            return f"http://127.0.0.1:{lport[0]}"

        def stop_serve(k):
            T["run"] = False
            open(f"{OUT}/logs/serve-{k}.log.tail", "w").write(sh(S + [f"grep -v -i token= /root/serve-{k}.log | grep -v -i prompt | tail -60"], check=False).stdout)
            m = mf[k]; d = "/root/hf/hub/models--" + m["hf_id"].replace("/", "--")
            sh(S + [f"pkill -f '[v]llm serve'; sleep 8; pkill -9 -f '[v]llm serve'; rm -rf {d} /root/.cache/vllm; true"], check=False)
            log(f"CACHE CLEARED after {k}: {sh(S + ['df -BG --output=avail / | tail -1']).stdout.strip()} free")

        def label(k, it, out, wall):
            cl = sh([sys.executable, "-m", "airp_v3.label_local", "--base-url", BASE[0], "--labelers", "labelcmp/labelers.labelcmp.json",
                     "--labeler-key", k, "--models", "collect/models.selfhost.json", "--policy-file", "policy/POLICY_VERIFIED.json",
                     "--guide", GUIDE, "--items", it, "--out", out, "--host", host,
                     "--concurrency", "64", "--max-wall-seconds", str(max(60, int(wall)))], check=False, cwd=V3)
            log(f"LABEL DONE {k} {os.path.basename(it)} rc={cl.returncode} {cl.stdout.strip()[-400:]} {cl.stderr.strip()[-300:]}")
            results[f"label-{k}-{os.path.basename(it)}"] = {0: "complete", 3: "stopped_early", 2: "blocked"}.get(cl.returncode, f"rc{cl.returncode}")

        def contradict(k, wall):
            ctk = json.dumps(mf[k].get("chat_template_kwargs") or {})
            c = py("headext_contradict.py", "run", "--base-url", BASE[0], "--checker", k, "--rows", gen, "--out", ver[k], "--prompt", PROMPT,
                   "--expect-spec-sha", spec_sha, "--ctk", ctk, "--concurrency", "64", "--max-wall-seconds", str(max(60, int(wall))))
            cl = (c.stdout.strip().splitlines() or ["{}"])[-1]
            log(f"CONTRADICT {k} rc={c.returncode} {cl[:600]} {c.stderr.strip()[-300:] if c.returncode not in (0, 3) else ''}")
            try: results[f"contradict-{k}"] = json.loads(cl)
            except Exception: results[f"contradict-{k}"] = f"rc{c.returncode}"

        BASE = [None]
        for k in models:
            if k not in reuse: prefetch(k)
        if a.stage == "gen" and "gen" in reuse:
            log(f"REUSE gen from {a.reuse_from}: writers skipped")
        elif a.stage == "gen":
            results["generate"] = {}
            for wi, W in enumerate(writers):
                BASE[0] = serve(W, 4096)
                wall = B.gen_wall_seconds(time.time(), deadline, writers[wi:])
                if wall < 60: raise RuntimeError("not enough time left for generation + checkers")
                extra = ["--topup-file", a.topup_file] if a.topup_file else []
                g = py("headext_slots.py", "generate", "--base-url", BASE[0], "--served", W, "--out", gen, "--host", host, "--phase", "g8",
                       "--pod", a.pod, *extra, "--expect-spec-sha", spec_sha, "--concurrency", "64", "--max-wall-seconds", str(wall))
                gl = (g.stdout.strip().splitlines() or ["{}"])[-1]
                log(f"GENERATE {W} rc={g.returncode} {gl[:1500]} {g.stderr.strip()[-300:] if g.returncode not in (0, 3) else ''}")
                try: results["generate"][W] = json.loads(gl)
                except Exception: results["generate"][W] = None
                stop_serve(W)
            if not os.path.exists(gen): raise RuntimeError("no generator output")
        it = py("headext_slots.py", "items", "--gen", gen, "--out", items)
        log("ITEMS " + it.stdout.strip()[-400:]); results["items"] = json.loads(it.stdout.strip().splitlines()[-1])
        if "seed-oss-36b" in reuse:
            log(f"REUSE seed-oss-36b labels + contradict from {a.reuse_from}")
        else:
            BASE[0] = serve("seed-oss-36b", 8192)
            seed_reserve = B.after_seed(writers) + 3
            label("seed-oss-36b", items, lab["seed-oss-36b"], min(6 * 60, deadline - time.time() - seed_reserve * 60))
            contradict("seed-oss-36b", min(6 * 60, deadline - time.time() - (seed_reserve - 2) * 60))
            stop_serve("seed-oss-36b")
        if a.stage != "seedcheck" and "nemotron-3-super" in reuse:
            log(f"REUSE nemotron-3-super labels + contradict from {a.reuse_from}")
        elif a.stage != "seedcheck":
            if not B.nemotron_may_start(time.time(), deadline, writers):  # full load time or no start
                raise RuntimeError(f"not enough time for the Nemotron full load ({B.after_seed(writers)} min needed)")
            BASE[0] = serve("nemotron-3-super", 8192, until=B.nemotron_load_until(deadline))
            label("nemotron-3-super", items, lab["nemotron-3-super"], min(6 * 60, deadline - time.time() - 4 * 60))  # inside CHECK_WINDOW
            contradict("nemotron-3-super", min(6 * 60, deadline - time.time() - 2.5 * 60))
            stop_serve("nemotron-3-super")
        T["run"] = False
        if T["t"]: T["t"].kill()
    except Exception as e:
        log("FAILURE:", repr(e)[:1500])
        status(f"FAILURE on headext {NAME} pod {pid}: {repr(e)[:200]} - archiving and terminating now")
        results["failure"] = repr(e)[:300]
    finally:
        T["run"] = False
        if T["t"]: T["t"].kill()
        if a.stage in ("gen", "seedcheck") and os.path.exists(gen):
            try:
                if not os.path.exists(items):
                    py("headext_slots.py", "items", "--gen", gen, "--out", items)
                tf = ["--text-file", gen, "--text-file", items]
                rcs = []
                checkers = CHECKERS if a.stage == "gen" else [("seed-oss-36b", "bytedance-seed")]
                for k, fam in checkers:
                    cd = py("headext_filter.py", "checker-delete", "--labels", lab[k], "--labeler", k, "--family", fam,
                            "--items", items, "--log", f"{OUT}/checker-delete-{k}.json", *tf)
                    log(f"CHECKER-DELETE {k} rc={cd.returncode} {cd.stdout.strip()[-1500:]} {cd.stderr.strip()[-300:]}")
                    rcs.append(cd.returncode)
                results["checker_delete_rc"] = max(rcs)
                if any(rcs): raise RuntimeError("checker-delete failed")
            except Exception as e:
                log("CHECKER-DELETE FAILURE: generated rows NOT archived:", repr(e)[:300])
                for pth in (gen, items):
                    if os.path.exists(pth): os.replace(pth, pth + ".quarantine.tmp")
                results["quarantined"] = True
        if a.stage == "audit":
            for pth in (gen, items):  # existing rows: never archived twice; the audit archive holds verdicts and labels only
                if os.path.exists(pth): os.replace(pth, pth + ".tmp")
        try: results["archive_pre_terminate"] = arch()
        except Exception as e: log("ARCHIVE FAILURE (terminating anyway):", repr(e)[:600])
        for i in range(5):
            try: rp.terminate(pid); break
            except Exception as e:
                if "POD_NOT_FOUND" in repr(e): log("terminate: pod already gone"); break
                log("terminate retry", repr(e)[:200]); time.sleep(10)
        t1 = time.time(); time.sleep(25)
        allp = gq("query { myself { pods { id name } } }")["myself"]["pods"]
        try:
            rids, rst = rest_pods()
            rpods = rids if rst == "ok" else f"rest {rst}"
        except Exception as e: rpods = f"rest error {repr(e)[:100]}"
        bal1 = balance()["clientBalance"]
        cost = max(rate * (t1 - t0) / 3600, bal0 - bal1)
        log(f"TERMINATED {pid} pod_list_after(gql)={allp} rest={rpods} minutes={(t1-t0)/60:.1f} balance {bal0:.3f}->{bal1:.3f} cost=${cost:.3f}")
        gen_st = results.get("generate") or {}
        if a.stage == "audit":
            what = ("headext rerun (t232u) G5 audit: seed-oss/nemotron v4 check + labels (guide d0710e92) on rr-claim-vs-deny B arms + cr-resource-in-fiction-000/-003")
        elif a.stage == "seedcheck":
            what = ("headext rerun (t235u) G5 seedcheck: Seed-OSS-only v4 check + labels on 11 author-written denial arms")
        else:
            what = (f"headext cycle-6 {a.pod} (DECLARATION-HX-CYCLE6-t249): writers {'+'.join(writers)} g8 train rows + seed-oss/nemotron labels + v4 check on new rows; "
                    f"rows:{ {w: (v or {}).get('n_rows_written') for w, v in gen_st.items()} }")
        row = "\t".join(str(x) for x in [NAME, pid, GPU, rate, time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(t0)),
            time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(t1)), f"{bal0:.3f}", f"{bal1:.3f}", f"{cost:.3f}",
            f"{what} checker_delete_rc:{results.get('checker_delete_rc')} failure:{bool(results.get('failure'))}"])
        try: vps(f"echo {shlex.quote(row)} >> {LEDGER}"); tot = ledger_spent()
        except Exception as e: log("LEDGER WRITE FAILED", repr(e)[:200]); tot = None
        res = {"pod": pid, "results": results, "cost": cost, "bal0": bal0, "bal1": bal1, "pod_list_after": allp, "rest_pods_after": rpods,
               "cumulative": (SPENT_BEFORE_LEDGER + tot) if tot is not None else None, "minutes": (t1 - t0) / 60, "signed": a.signed, "t0": t0, "t1": t1}
        json.dump(res, open(f"{ROOT}/logs/{NAME}.result.json", "w"), indent=1, default=str)
        status(f"headext {NAME} TERMINATED {pid} after {(t1-t0)/60:.1f} min; pods={len(allp)}; cost ${cost:.2f}; bal ${bal1:.2f}; "
               f"cum ${res['cumulative']}; checker_delete_rc={results.get('checker_delete_rc')}")
        try: arch()
        except Exception as e: log("final archive failed:", repr(e)[:300])


if __name__ == "__main__":
    main()
