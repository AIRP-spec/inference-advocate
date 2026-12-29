"""R-96 DRAFT: D1 training pod without a network volume. Do not run until the reviewer releases this code and Justin signs D1.
Derived from the cycle-7 driver headext_pod_train.py (sha256 551c18fa...). One on-demand SECURE pod, one seed.
Outputs are written on the pod's local disk under /root/hx/ and copied to the box and Nepal VPS; both SHA256SUMS and
SHA256SUMS.weights are verified on both copies before the pod is terminated. Box + in-pod watchdogs.
The uploaded pack must contain pack/pod_pipeline_hx_d1.sh stored as pod_pipeline_hx.sh.
  python3 headext_pod_train_d1.py --signed <commit> --pack TGZ --pack-sha S --seeds "130" --name hx-d1-s130 --train-sha T --val-sha V --cap-usd 1.5"""
import argparse, hashlib, json, os, shlex, subprocess, sys, threading, time, urllib.request

sys.path.insert(0, "/workspace/airp/decide/step4/scripts")
import rp  # noqa: E402
import headext_pod_a25 as A  # shared helpers (sh, vps, gq, balance, ledger_spent, ssh_base, rest_pods, sha)
import pod_guard as PG  # R-16 item 3: driver-side hard cap + bounded subprocess runner

HERE = os.path.dirname(os.path.abspath(__file__))
GPU = "NVIDIA GeForce RTX 4090"
IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"
CAP_USD, CAP_MIN = 1.5, 105.0         # D1 proposed cap $1.50; watchdog 105 min
DC = "EU-RO-1"            # same datacenter as cycle 7; no network volume
CREATE_MUTATION = "podFindAndDeployOnDemand"   # t228u item 1: on-demand only, never interruptible / spot / bid
STOP_LINE, CEILING = 95.0, 100.0       # R-69: stop-and-report $95 (supersedes the $85 line); ceiling $100 GPU
TRAIN_SHA = None; VAL_SHA = None
CREATE_TRIES = 30       # one try a minute for up to 30 min (no pod, no bill while supply-constrained)
GONE_LATE_MARGIN_S = 15 * 60   # hx-t22 (2026-12-01): if the guard first sees the pod gone later than deadline + this, the box-side
                               # observers were not running (box paused); bill by max(balance delta, rate x time to deadline + this) and flag the ledger row
WEIGHTS_PUSH_TOTAL_S = 30 * 60  # hx-t22: the background weights pusher ran unbounded (capped=False) until 2026-12-02 22:42Z
WDL = [float("inf")]           # absolute time after which the background weights pusher stops retrying
PULL_MARGIN_S = 60        # R-16: pod->box->VPS pulls on the main thread never run past deadline - this
GUARD = [None]            # the PodGuard thread (None for --local-pull-test)
CLOSE_S = 8 * 60          # stop the pipeline this long before the deadline to archive the last seed and terminate

# t238u: four tracked primitives/out files have been removed from the checkout by a host-side
# mechanism not visible in the guest (REPORT-TRACKED-FILE-REMOVAL-t237u.md). Restore + presence
# check are part of the standing pre-pod check. The removal report stands as unexplained.
TRACKED_PRIMITIVES_OUT = (
    "tools/evaluator-training/primitives/out/primitives-labels.jsonl",
    "tools/evaluator-training/primitives/out/sft-primitives-v4.jsonl",
    "tools/evaluator-training/primitives/out/test-labels.jsonl",
    "tools/evaluator-training/primitives/out/test-sft-v4.jsonl",
)
TRACKED_PRIMITIVES_OUT_DIR = "tools/evaluator-training/primitives/out/"


def ensure_tracked_primitives_out(repo_wt=None):
    """Restore the four tracked primitives/out files, then require all four present. Does not delete anything."""
    root = repo_wt or A.REPO_WT
    r = subprocess.run(["git", "checkout", "--", TRACKED_PRIMITIVES_OUT_DIR], cwd=root,
                       capture_output=True, text=True)
    if r.returncode != 0:
        err = (r.stderr or r.stdout or "").strip().replace("\n", " ")[:200]
        raise SystemExit(f"ABORT: git checkout -- {TRACKED_PRIMITIVES_OUT_DIR} failed: {err}")
    missing = [rel for rel in TRACKED_PRIMITIVES_OUT if not os.path.isfile(os.path.join(root, rel))]
    if missing:
        raise SystemExit(f"ABORT: tracked primitives/out files still missing after checkout: {missing}")
    return list(TRACKED_PRIMITIVES_OUT)



# R-96: D1 uses the pod's own container disk. No pruning and no deletion list.
import base64, re as _re, tarfile
LOCAL_ROOT = "/root/hx"
CONTAINER_DISK_GB = 60
LOCAL_MIN_TOTAL_GB, LOCAL_MIN_PER_SEED_GB = 20, 4
D1_BOX = "/workspace/headext-train/demo-d1"
D1_PIPELINE = os.path.join(HERE, "pack", "pod_pipeline_hx_d1.sh")
ARCHIVE_TRIES = 3


def vol_required_gb(n_seeds):
    return max(LOCAL_MIN_TOTAL_GB, LOCAL_MIN_PER_SEED_GB * n_seeds)


def local_prep_script(n_seeds, root=LOCAL_ROOT):
    """Prepare local output directories and require free container disk; deletes nothing."""
    need = vol_required_gb(n_seeds)
    q = shlex.quote(root)
    return "\n".join([
        f"[ ! -L {q} ] || {{ echo LOCAL_DISK_SYMLINK; exit 4; }}",
        f"mkdir -p {q}/keep {q}/out {q}/logs || exit 4",
        f"for x in {q} {q}/keep {q}/out {q}/logs; do [ ! -L \"$x\" ] || {{ echo LOCAL_DISK_SYMLINK; exit 4; }}; done",
        f"dffree=$(df -BG --output=avail {q} | tail -1 | tr -dc 0-9)",
        f"rootfree=$(df -BG --output=avail / | tail -1 | tr -dc 0-9)",
        '[ -n "$dffree" ] && [ -n "$rootfree" ] || { echo LOCAL_DISK_UNKNOWN; exit 4; }',
        'free=$(( dffree < rootfree ? dffree : rootfree ))',
        'echo LOCAL_FREE $free',
        f'if [ "$free" -lt {need} ]; then echo DISK_LOW_STOP $free; exit 3; fi',
        "echo LOCAL_PREP_OK"])


def check_pack_pipeline(path):
    """Refuse a pack whose pipeline is not the D1 local-disk pipeline, before creating a pod."""
    with tarfile.open(path, "r:gz") as t:
        ms = [m for m in t.getmembers() if m.name in ("pod_pipeline_hx.sh", "./pod_pipeline_hx.sh")]
        if len(ms) != 1 or not ms[0].isfile():
            raise SystemExit("ABORT: pack must contain one pod_pipeline_hx.sh")
        data = t.extractfile(ms[0]).read()
    with open(D1_PIPELINE, "rb") as f:
        expected = f.read()
    if data != expected:
        raise SystemExit("ABORT: pack pipeline differs from pack/pod_pipeline_hx_d1.sh")


def encoded_bash(script):
    """A single shell-safe command for a remote script."""
    return "echo " + base64.b64encode(script.encode("utf-8")).decode("ascii") + " | base64 -d | bash"


def artifact_files(d):
    return sorted(os.path.relpath(os.path.join(dp, f), d) for dp, _, fs in os.walk(d) for f in fs
                  if os.path.relpath(os.path.join(dp, f), d) not in ("SHA256SUMS", "SHA256SUMS.weights"))


def write_manifests(d):
    files = artifact_files(d)
    for name, group in (("SHA256SUMS", [f for f in files if not f.startswith(("keep/", "ck/"))]),
                        ("SHA256SUMS.weights", [f for f in files if f.startswith(("keep/", "ck/"))])):
        with open(os.path.join(d, name), "w") as f:
            f.write("".join(f"{A.sha(os.path.join(d, x))}  {x}\n" for x in group))
    return files


def verify_command(d, partial=False):
    checks = []
    for name in ("SHA256SUMS", "SHA256SUMS.weights"):
        if partial:
            # An incomplete seed may have no weights yet; an empty manifest is valid only for that case.
            checks.append(f"test -f {name} && {{ test ! -s {name} || sha256sum -c --quiet {name}; }}")
        else:
            checks.append(f"test -s {name} && sha256sum -c --quiet {name}")
    return f"cd {shlex.quote(d)} && " + " && ".join(checks) + " && echo ALLOK"


def validate_args(a):
    if not _re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", a.name or "") or a.name == "demo-d1":
        raise SystemExit("ABORT: use a distinct pod name, e.g. hx-d1-s130 (demo-d1 is the shared archive directory)")
    if not _re.fullmatch(r"[0-9]{2,3}", a.seeds or ""):
        raise SystemExit("ABORT: D1 runs one numeric seed per pod")
    if CAP_USD != 1.5:
        raise SystemExit("ABORT: D1 cap must be exactly $1.50 (brief 3.7)")
    for x in (a.train_sha, a.val_sha):
        if not _re.fullmatch(r"[0-9a-f]{64}", x or ""):
            raise SystemExit("ABORT: train and validation hashes must be sha256")


def log(*a):
    s = time.strftime("%H:%M:%S") + " " + " ".join(str(x) for x in a)
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def status(msg): subprocess.run(["/workspace/xside/status.sh", msg], capture_output=True, text=True)



def d1_pin_mismatches():
    """R-97 instruction 1e: check HEADEXT-PINS.json (A.PINS) and HEADEXT-PINS-D1.json. Return mismatched paths."""
    bad = []
    for pins_path in (A.PINS, os.path.join(HERE, "HEADEXT-PINS-D1.json")):
        if not os.path.isfile(pins_path):
            bad.append(os.path.basename(pins_path) + " (missing)")
            continue
        pins = json.load(open(pins_path))
        for f, expect in pins["files"].items():
            fp = os.path.join(HERE, f)
            if not os.path.isfile(fp) or A.sha(fp) != expect:
                bad.append(f)
    return bad


def precheck(signed, pack_sha):
    out_files = ensure_tracked_primitives_out(A.REPO_WT)
    pin_bad = d1_pin_mismatches()
    pods = A.gq("query { myself { pods { id name } } }")["myself"]["pods"]; rpods, rest_st = A.rest_pods()
    box = int(A.sh("df -BG --output=avail /workspace | tail -1").stdout.strip().rstrip("G"))
    vfree = int(A.vps("df -BG --output=avail / | tail -1").stdout.strip().rstrip("G"))
    b = A.balance(); cum = A.SPENT_BEFORE_LEDGER + A.ledger_spent()
    anc = A.sh(f"cd {A.REPO_WT} && git fetch -q origin plan/phase3-recipe-stability && git merge-base --is-ancestor {signed} origin/plan/phase3-recipe-stability", check=False).returncode == 0
    clean = A.sh(f"cd {A.REPO_WT} && git diff --quiet {signed} -- {A.REL}", check=False).returncode == 0
    files_ok = not pin_bad
    log(f"PRECHECK (headroom): pods(gql)={len(pods)} pods(rest)={rpods} rest_status={rest_st} box_free={box}G vps_free={vfree}G balance=${b['clientBalance']:.2f} "
        f"cumulative=${cum:.2f} +cap ${CAP_USD} -> ${cum + CAP_USD:.2f} (stop line ${STOP_LINE}) signed_on_remote={anc} code_clean={clean} "
        f"pins_ok={files_ok} pack_sha_ok={pack_sha} tracked_out={len(out_files)}/{len(TRACKED_PRIMITIVES_OUT)}")
    if pods: raise SystemExit("ABORT: a pod is already running")
    if rest_st == "ok" and rpods: raise SystemExit("ABORT: a pod is already running")
    if rest_st != "ok":
        log(f"NOTE: REST pods API unreachable ({rest_st}); proceeding on empty gql pod list only")
    if cum + CAP_USD > CEILING: raise SystemExit("ABORT: would pass the $100 GPU ceiling (R-3)")
    if cum + CAP_USD > STOP_LINE: raise SystemExit("ABORT: would pass the $95 stop-and-report line, R-69")
    if not anc or not clean: raise SystemExit("ABORT: signed commit not on remote or working tree differs")
    if pin_bad: raise SystemExit(f"ABORT: pinned file sha mismatch {pin_bad}")
    if box < 20 or vfree < 20: raise SystemExit("ABORT: disk headroom < 20 GB")
    if b["clientBalance"] < 10 or b["clientBalance"] - CAP_USD < 10: raise SystemExit("ABORT: low balance")
    if not pack_sha: raise SystemExit("ABORT: pack sha")
    return b["clientBalance"], cum


def precheck_attach(signed):
    """R-25 item 8 / R-26 item 3 (proposed): on --attach, the pin and clean-tree parts of precheck() only (no pod, balance or headroom
    checks: the pod already exists). Abort before any monitor/archive step if the driver on disk is not the signed, pinned code."""
    pin_bad = d1_pin_mismatches()
    anc = A.sh(f"cd {A.REPO_WT} && git fetch -q origin plan/phase3-recipe-stability && git merge-base --is-ancestor {signed} origin/plan/phase3-recipe-stability", check=False).returncode == 0
    clean = A.sh(f"cd {A.REPO_WT} && git diff --quiet {signed} -- {A.REL}", check=False).returncode == 0
    log(f"PRECHECK (attach): signed_on_remote={anc} code_clean={clean} pins_ok={not pin_bad}")
    if not anc or not clean: raise SystemExit("ABORT (attach): signed commit not on remote or working tree differs")
    if pin_bad: raise SystemExit(f"ABORT (attach): pinned file sha mismatch {pin_bad}")


def csh(cmd, check=True, timeout=600, final=False, **kw):
    """R-16: bounded replacement for A.sh on the main thread. Total time incl. retries <= deadline - PULL_MARGIN_S (final=True: the
    post-failure archive path, 300 s per call). Without a guard (--local-pull-test) falls back to a per-call timeout only."""
    g = GUARD[0]
    limit = None if (final or g is None) else g.deadline - PULL_MARGIN_S
    return PG.run_capped(cmd, limit, per_call=min(timeout, 300) if final else timeout, check=check, **kw)


def cvps(cmd, check=True, **kw): return csh(A.VPSH + [cmd], check=check, **kw)


def vps_pipe(cmd, capped=True, **kw):
    """box -> VPS tar pipe with retry: a transient 'server not responding' on the VPS failed hx-t5 (t228u) after 5 seeds.
    capped=True (main thread, pull()): every attempt and backoff is bounded by the pod deadline (R-16; hx-t16 sat here for ~3 h).
    capped=False: the background weights pusher, which is allowed to run after the pod is gone."""
    g = GUARD[0]
    for i in range(5):
        if capped:
            if g is not None and g.remaining(PULL_MARGIN_S) <= 0: raise PG.CapExceeded(f"cap reached before VPS pipe attempt {i + 1}")
            r = csh(cmd, check=False, timeout=kw.get("timeout", 900))
        else:
            left = WDL[0] - time.time()
            if left <= 0: raise RuntimeError(f"weights push total time {WEIGHTS_PUSH_TOTAL_S} s spent before attempt {i + 1}")
            r = A.sh(cmd, check=False, timeout=min(kw.get("timeout", 900), left))
        if r.returncode == 0: return r
        log(f"VPS pipe retry {i + 1}/4 rc={r.returncode}:", r.stderr[-160:].replace("\n", " "))
        back = 30 * 2 ** i
        if capped and g is not None: back = min(back, max(0, g.remaining(PULL_MARGIN_S)))
        time.sleep(back)  # 30, 60, 120, 240 s backoff
    raise RuntimeError(f"VPS pipe failed 5x: {cmd[:120]}")


def pod_cost(rate, t0, t_end, t_gone, deadline, bal0, bal1):
    """Pod cost and ledger flag. Normal: max(rate x minutes to t_end, balance delta), as before.
    Late gone (hx-t22): the guard saw the pod gone after deadline + GONE_LATE_MARGIN_S, so t_end overstates the pod's life;
    bill max(balance delta, rate x time to min(t_end, deadline + GONE_LATE_MARGIN_S)) and flag the row (R-51 item 7)."""
    if t_gone is not None and t_gone > deadline + GONE_LATE_MARGIN_S:
        bounded = rate * (min(t_end, deadline + GONE_LATE_MARGIN_S) - t0) / 3600
        return max(bal0 - bal1, bounded), f"; cost_basis:balance_delta gone_late gone_at={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t_gone))}"
    return max(rate * (t_end - t0) / 3600, bal0 - bal1), ""


def rstatus(pid):
    """rp.status with retry: a transient SSL EOF on the status poll failed hx-t2 (t227u) 30 s after create."""
    for i in range(6):
        try: return rp.status(pid)
        except Exception as e:
            if i == 5: raise
            log(f"status poll retry {i + 1}/5:", repr(e)[:120]); time.sleep(10)


def assert_on_demand_request(mutation, inp):
    """t228u item 1 (standing): refuse anything but an on-demand SECURE request."""
    bad = [k for k in inp if "bid" in k.lower() or "interrupt" in k.lower() or "spot" in k.lower()]
    if mutation != "podFindAndDeployOnDemand" or bad or inp.get("cloudType") != "SECURE":
        raise SystemExit(f"ABORT: pod request is not on-demand SECURE (mutation={mutation} keys={bad} cloud={inp.get('cloudType')})")


def assert_on_demand_pod(pid):
    """After create: the pod record must not be interruptible. Returns the podType string for the log."""
    p = A.gq('query { pod(input:{podId:"%s"}) { id podType machine { secureCloud } } }' % pid)["pod"] or {}
    pt = str(p.get("podType")); sec = (p.get("machine") or {}).get("secureCloud")
    if any(x in pt.upper() for x in ("INTERRUPT", "SPOT", "BID")) or sec is False:
        raise RuntimeError(f"pod {pid} is not on-demand SECURE (podType={pt} secureCloud={sec})")
    return pt, sec



def apply_cap_usd(cap_usd):
    """R-97 instruction 1a: accepted --cap-usd range is exactly $1.50 (lower bound 1.5, upper bound CAP_USD). Brief 3.7: a cap is never below $1.50."""
    global CAP_USD
    if cap_usd is None:
        return CAP_USD
    if not (1.5 <= cap_usd <= CAP_USD):
        raise SystemExit(f"ABORT: --cap-usd {cap_usd} is outside the accepted range of exactly $1.50 (brief 3.7)")
    CAP_USD = float(cap_usd)
    log(f"CAP_USD override -> {CAP_USD}")
    return CAP_USD


def main():
    ap = argparse.ArgumentParser()
    for x in ("--signed", "--pack", "--pack-sha", "--seeds", "--name", "--train-sha", "--val-sha"): ap.add_argument(x, required=True)
    ap.add_argument("--label", default="training pod", help="ledger description prefix")
    ap.add_argument("--cap-usd", type=float, default=None, help="override CAP_USD (short pod headroom); default module CAP_USD")
    ap.add_argument("--attach", action="store_true", help="re-attach to the running pod in state.json (driver restart): "
                    "no create, no upload, no launch; verify both watchdogs, then monitor / archive / terminate")
    a = ap.parse_args()
    apply_cap_usd(a.cap_usd)
    validate_args(a)
    PODW = LOCAL_ROOT
    NAME = a.name; ROOT = f"/workspace/headext-train/{NAME}"; OUT = D1_BOX; VD = f"{A.VPSDIR}/train-demo-d1"
    LOGBOX = f"{ROOT}/logs"; LOGVPS = f"{VD}/logs-{NAME}"
    os.makedirs(LOGBOX, exist_ok=True)
    if not a.attach:
        for sd in a.seeds.split():
            if os.path.exists(f"{OUT}/hx-s{sd}") or A.vps(f"test -e {VD}/hx-s{sd}", check=False).returncode == 0:
                raise SystemExit("ABORT: output exists (no silent resume)")
        if os.listdir(LOGBOX) or os.path.exists(f"{ROOT}/state.json") or A.vps(f"test -e {LOGVPS}", check=False).returncode == 0:
            raise SystemExit("ABORT: pod output exists (no silent resume)")
    if a.attach:
        st = json.load(open(f"{ROOT}/state.json")); pid, rate, t0, deadline, bal0 = st["pod"], st["rate"], st["t0"], st["deadline"], st["bal0"]
        if st.get("storage") != "local" or st.get("seeds") != a.seeds: raise SystemExit("ABORT (attach): not this D1 local-disk run")
        log(f"ATTACH {pid} rate=${rate}/h deadline={time.strftime('%H:%M:%S', time.localtime(deadline))}")
        precheck_attach(st.get("signed") or a.signed)
    else:
        check_pack_pipeline(a.pack)
        bal0, cum0 = precheck(a.signed, A.sha(a.pack) == a.pack_sha)
        pub = open(A.KEY + ".pub").read().strip()
        inp = {"cloudType": "SECURE", "gpuCount": 1, "volumeInGb": 0, "containerDiskInGb": 60, "minVcpuCount": 8, "minMemoryInGb": 30,
               "gpuTypeId": GPU, "name": NAME, "imageName": IMAGE, "ports": "22/tcp", "startSsh": True, "env": [{"key": "PUBLIC_KEY", "value": pub}],
               "dataCenterId": DC}
        assert_on_demand_request(CREATE_MUTATION, inp)
        pod = None
        for k in range(CREATE_TRIES):  # SUPPLY_CONSTRAINT: nothing is created or billed; retry once a minute
            try:
                pod = rp.gql("mutation($i: PodFindAndDeployOnDemandInput) { " + CREATE_MUTATION + "(input: $i) { id name costPerHr machine { gpuTypeId } } }", {"i": inp})[CREATE_MUTATION]
                break
            except Exception as e:
                log(f"create attempt {k + 1}/{CREATE_TRIES} failed:", repr(e)[:160])
                msg = repr(e)
                # RunPod may say SUPPLY_CONSTRAINT or "does not have the resources" / "try a different machine"
                supply = ("SUPPLY_CONSTRAINT" in msg
                          or "does not have the resources" in msg
                          or "try a different machine" in msg)
                if not supply or k == CREATE_TRIES - 1:
                    status(f"headext {NAME} POD NOT CREATED (no RTX 4090 SECURE after {k + 1} tries); nothing billed; stopped")
                    raise SystemExit("ABORT: no GPU")
                if A.gq("query { myself { pods { id name } } }")["myself"]["pods"]: raise SystemExit("ABORT: a pod appeared during retries")
                time.sleep(60)
        pid, rate = pod["id"], float(pod["costPerHr"]); t0 = time.time()
        cap_s = min(CAP_MIN * 60, CAP_USD / rate * 3600); deadline = t0 + cap_s
        log(f"POD CREATED {pid} gpu={pod['machine']['gpuTypeId']} rate=${rate}/h cap={cap_s/60:.1f}min (${CAP_USD}) seeds=[{a.seeds}]")
        try: ptype = assert_on_demand_pod(pid); log(f"ON-DEMAND CHECK OK podType={ptype[0]} secureCloud={ptype[1]} dc={DC} storage=local:{LOCAL_ROOT}")
        except Exception as e:
            log("ON-DEMAND CHECK FAILED:", repr(e)[:300]); rp.terminate(pid); log(f"TERMINATED {pid} (not on-demand)"); raise SystemExit("ABORT: not on-demand")
        json.dump({"pod": pid, "rate": rate, "t0": t0, "deadline": deadline, "bal0": bal0, "signed": a.signed, "storage": "local", "seeds": a.seeds}, open(f"{ROOT}/state.json", "w"))
        subprocess.Popen(["nohup", "python3", "/workspace/v3collect/watchdog.py", pid, str(deadline)],
                         stdout=open(f"{ROOT}/watchdog.log", "a"), stderr=subprocess.STDOUT, start_new_session=True)
        status(f"headext training {NAME} POD {pid} created ({GPU}, ${rate}/h, SECURE); seeds {a.seeds}; cap {cap_s/60:.0f} min / ${CAP_USD}; box watchdog started")
    if pid != "local":   # R-16 item 3: driver-side hard cap, independent of the main thread (the box watchdog.py and in-pod wd.sh stay)
        GUARD[0] = PG.PodGuard(pid, deadline, rp.terminate, rp.pods, log=log).start()
    res = {"seeds": {s: "not_started" for s in a.seeds.split()}}; t_fail = None
    pulled = set(); seeds = a.seeds.split()
    S = None

    def remote(script):
        return " ".join(shlex.quote(x) for x in S) + " " + shlex.quote(encoded_bash(script))

    def vps_target():
        return " ".join(shlex.quote(x) for x in A.VPSH)

    def run_archive(cmd, recovery_until=None, check=True, timeout=900):
        cmd = "bash -o pipefail -c " + shlex.quote(cmd)
        if recovery_until is None:
            return csh(cmd, check=check, timeout=timeout)
        left = recovery_until - time.time()
        if left <= 0: raise RuntimeError("failure archive time exhausted")
        return PG.run_capped(cmd, recovery_until, per_call=min(timeout, left), check=check)

    def verified(R, partial=False, recovery_until=None):
        """Both manifests must verify on both destinations, and the VPS manifests must equal the box manifests."""
        d = f"{OUT}/{R}"
        try:
            b = run_archive(verify_command(d, partial), recovery_until, check=False)
            v = run_archive(vps_target() + " " + shlex.quote(verify_command(f"{VD}/{R}", partial) +
                            f" && sha256sum {shlex.quote(VD + '/' + R + '/SHA256SUMS')} {shlex.quote(VD + '/' + R + '/SHA256SUMS.weights')}"),
                            recovery_until, check=False)
            expected = [A.sha(f"{d}/{n}") for n in ("SHA256SUMS", "SHA256SUMS.weights")]
            actual = [ln.split()[0] for ln in (v.stdout or "").splitlines() if ln and ln != "ALLOK"]
            return b.returncode == 0 and v.returncode == 0 and actual == expected
        except Exception as e:
            log(f"ARCHIVE VERIFY {R}:", repr(e)[:300])
            return False

    def transfer(R, paths, partial=False, recovery_until=None):
        d = f"{OUT}/{R}"; os.makedirs(d, exist_ok=True)
        run_archive(remote(f"cd {shlex.quote(PODW)} && {paths}") + f" | tar xf - -C {shlex.quote(d)}", recovery_until)
        if not partial:
            check = (f"cd {shlex.quote(d)} && sha256sum -c --quiet out/{R}.sha256 && "
                     f"sha256sum -c --quiet out/local-{R}.sha256 && cd keep && sha256sum -c --quiet {R}-final.sha256")
            run_archive(check, recovery_until)
        if not artifact_files(d): raise RuntimeError(f"no files archived for {R}")
        files = write_manifests(d)
        run_archive(vps_target() + " " + shlex.quote(f"mkdir -p {VD}/{R}"), recovery_until)
        run_archive(f"cd {shlex.quote(d)} && tar cf - . | " + vps_target() + " " + shlex.quote(f"cd {VD}/{R} && tar xf -"), recovery_until)
        if not verified(R, partial, recovery_until):
            raise RuntimeError(f"box/VPS sha256sum -c failed for {R}")
        return files

    def partial_paths(R):
        # Include whatever the seed wrote, including intermediate checkpoints if training did not finish.
        code = [
            "import os, sys, tarfile",
            "R = __R__",
            "os.chdir(__ROOT__)",
            "roots = [f'out/raw/{R}', f'out/raw-avg/{R}', f'keep/{R}-final', f'keep/avg-{R}-ge2.0', f'ck/{R}']",
            "files = set()",
            "for root in roots:",
            "    for dp, ds, fs in os.walk(root):",
            "        for f in fs:",
            "            p = os.path.join(dp, f)",
            "            if os.path.isfile(p) and not os.path.islink(p): files.add(p)",
            "for folder in ('out', 'out/avg-meta', 'keep', 'logs'):",
            "    if os.path.isdir(folder):",
            "        for f in os.listdir(folder):",
            "            p = os.path.join(folder, f)",
            "            if R in f and os.path.isfile(p) and not os.path.islink(p): files.add(p)",
            "t = tarfile.open(fileobj=sys.stdout.buffer, mode='w|')",
            "for p in sorted(files): t.add(p, arcname=p, recursive=False)",
            "t.close()",
        ]
        script = "\n".join(code).replace("__R__", repr(R)).replace("__ROOT__", repr(PODW))
        encoded = base64.b64encode(script.encode()).decode()
        return "echo " + encoded + " | base64 -d | python3 -"

    def archive_attempt(R, partial=False, recovery_until=None):
        last = None
        for attempt in range(1, ARCHIVE_TRIES + 1):
            try:
                if partial:
                    paths = partial_paths(R)
                else:
                    paths = (f"tar cf - out/raw/{R} out/raw-avg/{R} out/avg-meta/avg-{R}-ge2.0.average-meta.json "
                             f"out/{R}.sha256 out/local-{R}.sha256 keep/{R}-final keep/avg-{R}-ge2.0 keep/{R}-final.sha256 "
                             f"logs/train-{R}.log logs/training-meta-{R}.json logs/loss_curve-{R}.jsonl "
                             f"logs/infer-{R}.log logs/avg-{R}.log logs/infer-avg-{R}.log")
                files = transfer(R, paths, partial, recovery_until)
                log(f"ARCHIVED {R}: {'partial ' if partial else ''}{len(files)} files; box and VPS SHA256SUMS + SHA256SUMS.weights sha256sum -c OK -> {OUT}/{R}, {VD}/{R}")
                if partial:
                    res["seeds"][R[4:]] = "partial_archived"
                else:
                    pulled.add(R); WDONE[R] = True; res["seeds"][R[4:]] = "done_archived"
                return
            except Exception as e:
                last = e
                log(f"ARCHIVE retry {R} attempt {attempt}/{ARCHIVE_TRIES}:", repr(e)[:300])
                limit = recovery_until if recovery_until is not None else deadline - 90
                if time.time() + 10 >= limit: break
                if attempt < ARCHIVE_TRIES: time.sleep(10)
        raise RuntimeError(f"archive failed for {R}: {last!r}")

    def pull(R):
        archive_attempt(R)

    WDONE = {}
    if a.attach:
        for sd in seeds:
            R = f"hx-s{sd}"
            if verified(R):
                pulled.add(R); WDONE[R] = True; res["seeds"][sd] = "done_archived"
                log(f"ATTACH PRIOR {R}: box and VPS SHA256SUMS + SHA256SUMS.weights sha256sum -c OK -> treated as pulled")
            else:
                log(f"ATTACH PRIOR {R}: not all sums clean on box and VPS -> normal pull path")

    try:
        ip = port = None
        for _ in range(90):
            s = rstatus(pid)
            for p in ((s or {}).get("runtime") or {}).get("ports") or []:
                if p["privatePort"] == 22 and p["isIpPublic"]: ip, port = p["ip"], p["publicPort"]
            if ip: break
            time.sleep(10)
        if not ip: raise RuntimeError("no ssh port after 15 min")
        S = A.ssh_base(ip, port)
        for _ in range(30):
            if A.sh(S + ["true"], check=False).returncode == 0: break
            time.sleep(10)
        if a.attach:
            wd = A.sh(S + ["pgrep -f 'bash /root/wd.sh' >/dev/null && echo wd_running; pgrep -f pod_pipeline_hx.sh >/dev/null && echo pipe_running"]).stdout
            log("ATTACH CHECK:", wd.replace("\n", " | "))
            if "wd_running" not in wd: raise RuntimeError("in-pod watchdog not running")
        else:
            remain = int(deadline - time.time() - 60)
            A.sh(S + [f"cat > /root/wd.sh <<'EOF'\n. /etc/rp_environment\nsleep {remain}\nrunpodctl remove pod $RUNPOD_POD_ID\nEOF"])
            wd = A.sh(S + ["nohup bash /root/wd.sh >/root/wd.log 2>&1 & sleep 1; pgrep -f 'bash /root/wd.sh' >/dev/null && echo wd_running; "
                           ". /etc/rp_environment; [ -n \"$RUNPOD_POD_ID\" ] && echo has_pod_id; which runpodctl >/dev/null && echo has_runpodctl; "
                           "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; df -BG --output=avail / | tail -1"]).stdout
            log("IN-POD WATCHDOG + GPU:", wd.replace("\n", " | "))
            if "wd_running" not in wd or "has_runpodctl" not in wd: raise RuntimeError("in-pod watchdog not running")
            A.sh(f"cat {shlex.quote(a.pack)} | " + " ".join(shlex.quote(x) for x in S) + " 'mkdir -p /root/hx && tar xzf - -C /root/hx'")
            log("PACK UPLOADED", A.sh(S + ["cd /root/hx && sha256sum -c --quiet PACK.sha256 && echo PACK_OK; sha256sum PACK.sha256"]).stdout.replace("\n", " "))
            # R-96: local container disk only
            run_pipeline_sha = A.sh(S + ["sha256sum /root/hx/pod_pipeline_hx.sh"], check=False).stdout.split()
            if not run_pipeline_sha or run_pipeline_sha[0] != A.sha(D1_PIPELINE):
                raise RuntimeError("uploaded pipeline is not the D1 local-disk pipeline")
            prep = A.sh(S + [encoded_bash(local_prep_script(len(seeds)))], check=False, timeout=120)
            res["local_prep"] = [ln[:300] for ln in (prep.stdout or "").splitlines()]
            for ln in res["local_prep"]: log("LOCALPREP:", ln)
            if prep.returncode != 0 or "LOCAL_PREP_OK" not in (prep.stdout or ""):
                raise RuntimeError(f"DISK_LOW_STOP / local disk prep failed rc={prep.returncode}: {(prep.stdout or '')[-300:]!r}")
            # hx-t4: this ssh hung (pipeline ran); bounded now, then the pipeline is checked directly
            start = (f"cd /root/hx && setsid nohup sh -c 'env -u VOL SEEDS=\"{a.seeds}\" TRAIN_SHA={a.train_sha} VAL_SHA={a.val_sha} "
                     f"W=/root/hx bash pod_pipeline_hx.sh > /root/hx/pipe.log 2>&1; echo PIPE_EXIT $? >> /root/hx/pipe.log' "
                     "</dev/null >/dev/null 2>&1 &")
            try:
                A.sh(S[:1] + ["-n"] + S[1:] + [start], timeout=90)
            except subprocess.TimeoutExpired: log("start ssh timed out after 90 s; checking the pipeline directly")
            time.sleep(5)
            chk = A.sh(S + ["pgrep -f pod_pipeline_hx.sh >/dev/null && echo pipe_running; "
                            "[ -d /root/hx/keep ] && [ -d /root/hx/out ] && [ -d /root/hx/logs ] && echo local_ready"], check=False).stdout
            if "pipe_running" not in chk or "local_ready" not in chk: raise RuntimeError(f"pipeline/local disk not up: {chk!r}")
            log("PIPELINE STARTED")
        seen = set()
        while True:
            time.sleep(30)
            if GUARD[0] is not None and GUARD[0].gone_at: raise RuntimeError(f"pod {pid} gone (guard) before PIPELINE_DONE")
            st = csh(S + ["grep -aE '^(RUN_START|RUN_DONE_|LOCAL_OK_|HEADINIT_OK|PIPELINE_DONE|PIPE_EXIT|PREPROCESS_DONE|ALL [0-9]+ PASS|ENCODER_ATTN|SMOKE_BF16_MIXED|\\[(train|val)\\])|STOP|FAIL|BAD|SKIPPED|skip nonfinite' /root/hx/pipe.log"], check=False, timeout=120).stdout
            for ln in st.splitlines():
                if ln not in seen: seen.add(ln); log("POD:", ln[:300])
            for sd in seeds:
                R = f"hx-s{sd}"
                if f"RUN_DONE_{R}" in st and R not in pulled:
                    if f"LOCAL_OK_{R}" not in st: raise RuntimeError(f"{R} done without LOCAL_OK (local-disk write not verified)")
                    pull(R)
                elif f"RUN_START {R}" in st and R not in pulled: res["seeds"][sd] = "running"
            # bash -x echoes the pipeline's own `+ grep -q SKIPPED_NONFINITE ...` check; that echo failed hx-t4 (t227u) with
            # skips=0. Only non-xtrace lines count.
            st_real = "\n".join(l for l in st.splitlines() if not l.startswith("+"))
            if "SKIPPED_NONFINITE" in st_real or "skip nonfinite" in st_real or "SKIPPED_MICROBATCH_STOP" in st_real:
                raise RuntimeError("skipped micro-batch (A30: must be 0)")
            if "PIPELINE_DONE" in st: break
            if "PIPE_EXIT" in st: raise RuntimeError("pipeline exited without PIPELINE_DONE")
            if time.time() > deadline - CLOSE_S: raise RuntimeError("time cap reached before PIPELINE_DONE")
        missing = [s for s in seeds if f"hx-s{s}" not in pulled]
        if missing: raise RuntimeError(f"seeds not archived: {missing}")
        # D1: terminate only after both copies verify both manifests. Retry copying if a final check fails.
        for sd in seeds:
            R = f"hx-s{sd}"
            if not verified(R):
                log(f"FINAL ARCHIVE VERIFY failed for {R}; copying again")
                pull(R)
            if not verified(R): raise RuntimeError(f"archive not verified on both box and VPS: {R}")
        log("ALL SEEDS BOX- AND VPS-VERIFIED (outputs + weights):", sorted(WDONE))
    except Exception as e:
        t_fail = time.time()
        log("FAILURE:", repr(e)[:1500]); res["failure"] = repr(e)[:300]
        status(f"FAILURE on headext training pod {pid}: {repr(e)[:200]} - archiving what exists and terminating now")
        if S:
            try: A.sh(S + ["pkill -f pod_pipeline_hx.sh; pkill -f train_shared.py; pkill -f infer_raw_shared.py; true"], check=False, timeout=60)
            except Exception: pass
    finally:
        interrupted = t_fail is None and not all(f"hx-s{sd}" in pulled for sd in seeds)
        if interrupted:
            t_fail = time.time()
            res.setdefault("failure", "driver stopped before all seeds were archived")
        recovery_until = min((t_fail if t_fail is not None else time.time()) + 11 * 60, max(deadline + 14 * 60, time.time()))
        control_until = None if t_fail is None else min(time.time() + 90, recovery_until)

        try:
            if S:
                control_script = "cd /root/hx && tar cf - --ignore-failed-read --warning=no-failed-read pipe.log logs/preprocess.log pre/preprocess-meta.json 2>/dev/null"
                run_archive(remote(control_script) + f" | tar xf - -C {shlex.quote(LOGBOX)}", control_until, check=False, timeout=300)
        except Exception as e: log("log pull failed:", repr(e)[:200])
        pipe_log = open(f"{LOGBOX}/pipe.log", errors="replace").read() if os.path.exists(f"{LOGBOX}/pipe.log") else ""
        for sd in seeds:
            R = f"hx-s{sd}"
            try:
                if R in pulled and verified(R, recovery_until=recovery_until):
                    continue
                if not S:
                    res.setdefault("archive_errors", {})[R] = "no ssh connection; nothing could be copied from the pod"
                    continue
                if f"RUN_DONE_{R}" in pipe_log:
                    try:
                        archive_attempt(R, recovery_until=recovery_until)
                        continue
                    except Exception as e:
                        log(f"late pull {R} failed:", repr(e)[:300])
                pulled.discard(R); WDONE[R] = False
                archive_attempt(R, partial=True, recovery_until=recovery_until)
            except Exception as e:
                log(f"ARCHIVE FAILED {R}:", repr(e)[:300])
                res.setdefault("archive_errors", {})[R] = repr(e)[:300]
                if res["seeds"].get(sd) in ("running", "done_archived"):
                    res["seeds"][sd] = "done_not_archived" if f"RUN_DONE_{R}" in pipe_log else "incomplete"
        try:
            files = artifact_files(LOGBOX)
            with open(f"{LOGBOX}/SHA256SUMS", "w") as lf:
                lf.write("".join(f"{A.sha(f'{LOGBOX}/{f}')}  {f}\n" for f in files))
            if files:
                run_archive(vps_target() + " " + shlex.quote(f"mkdir -p {LOGVPS}"), recovery_until, timeout=120)
                run_archive(f"cd {shlex.quote(LOGBOX)} && tar cf - . | " + vps_target() + " " + shlex.quote(f"cd {LOGVPS} && tar xf -"), recovery_until, timeout=120)
                run_archive(f"cd {shlex.quote(LOGBOX)} && sha256sum -c --quiet SHA256SUMS", recovery_until, timeout=120)
                r = run_archive(vps_target() + " " + shlex.quote(f"cd {shlex.quote(LOGVPS)} && sha256sum -c --quiet SHA256SUMS && echo ALLOK"), recovery_until, check=False, timeout=120)
                log("ARCHIVE logs:", "OK" if r.returncode == 0 and "ALLOK" in r.stdout else "FAILED")
                res["control_logs_verified"] = r.returncode == 0 and "ALLOK" in r.stdout
        except Exception as e:
            log("log archive failed:", repr(e)[:200]); res["control_logs_verified"] = False
        if not all(res["seeds"].get(sd) == "done_archived" for sd in seeds) or res.get("archive_errors") or res.get("control_logs_verified") is False:
            res.setdefault("failure", "archive incomplete before termination")
            log("ARCHIVE NOT COMPLETE: terminating; stop and report")
        for i in range(5):
            try: rp.terminate(pid); break
            except Exception as e:
                if "POD_NOT_FOUND" in repr(e): log("terminate: pod already gone (POD_NOT_FOUND)"); break   # hx-t16: pod was gone ~2.5 h earlier
                log("terminate retry", repr(e)[:200]); time.sleep(10)
        t1 = time.time(); time.sleep(25)
        g = GUARD[0]; t_gone = (g.gone_at if g is not None and g.gone_at else None)
        allp = A.gq("query { myself { pods { id name } } }")["myself"]["pods"]
        try: rpods = A.rest_pods()
        except Exception as e: rpods = f"rest error {repr(e)[:100]}"
        bal1 = A.balance()["clientBalance"]; t_end = t_gone or t1   # R-16: bill to the moment the pod was seen gone, not to the driver's own wall clock (hx-t16: $3.752 vs $1.60 real)
        cost, cost_flag = pod_cost(rate, t0, t_end, t_gone, deadline, bal0, bal1)
        if cost_flag: log(f"COST BASIS: guard saw the pod gone after deadline + {GONE_LATE_MARGIN_S // 60} min; billed by balance delta ${cost:.3f}{cost_flag}")
        log(f"TERMINATED {pid} pod_list_after(gql)={allp} rest={rpods} minutes={(t_end-t0)/60:.1f} driver_minutes={(t1-t0)/60:.1f} balance {bal0:.3f}->{bal1:.3f} cost=${cost:.3f}"
            + (f" terminate_after_failure={(t1 - t_fail)/60:.1f}min" if t_fail else ""))
        row = "\t".join(str(x) for x in [NAME, pid, GPU, rate, time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(t0)),
            time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(t1)), f"{bal0:.3f}", f"{bal1:.3f}", f"{cost:.3f}",
            f"headext {a.label} (t228u, eager, storage local) seeds {a.seeds} D1 pack {a.pack_sha[:12]} 25 heads; seeds_archived:{len(pulled)} failure:{bool(res.get('failure'))}{cost_flag}"])
        cvps(f"echo {shlex.quote(row)} >> {A.LEDGER}", final=True)
        tot = A.SPENT_BEFORE_LEDGER + A.ledger_spent()
        out = {"pod": pid, "rate": rate, "cost": cost, "bal0": bal0, "bal1": bal1, "pod_list_after": allp, "rest_pods_after": rpods,
               "cumulative": tot, "minutes": (t_end - t0) / 60, "driver_minutes": (t1 - t0) / 60, "pod_gone_at": t_gone, "signed": a.signed, "t0": t0, "t1": t1, **res}
        json.dump(out, open(f"{ROOT}/result.json", "w"), indent=1, default=str)
        out["weights_vps_verified"] = WDONE; json.dump(out, open(f"{ROOT}/result.json", "w"), indent=1, default=str)
        status(f"headext training {NAME} TERMINATED {pid} after {(t1-t0)/60:.1f} min; pods={len(allp)}; cost ${cost:.2f}; bal ${bal1:.2f}; "
               f"cum ${tot:.2f}; seeds archived {len(pulled)}/{len(seeds)}; weights on VPS {sum(WDONE.values())}/{len(pulled)}")


if __name__ == "__main__":
    ap0 = argparse.ArgumentParser(add_help=False); ap0.add_argument("--name", required=True); n = ap0.parse_known_args()[0].name
    if not _re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", n) or n == "demo-d1": raise SystemExit("ABORT: invalid D1 pod name")
    os.makedirs(f"/workspace/headext-train/{n}", exist_ok=True)
    LOG = open(f"/workspace/headext-train/{n}/driver.log", "a")
    main()
