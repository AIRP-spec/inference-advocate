"""R-51 instruction 2: one s113 inspection pod (non-training), cap $1.50. Read-only on /vol.
Create path, A32 on-demand check, box watchdog and in-pod wd.sh exactly as the pinned training driver
(headext_pod_train.py, pin 1015984051a6...) does them. Steps (a)-(g) only."""
import json, os, shlex, subprocess, sys, time, traceback
sys.path.insert(0, "/workspace/wt-p3/decide/shared-adopt/phase3/headext")
import headext_pod_train as T   # pinned driver: constants, create assertions, helpers
import headext_pod_a25 as A
import pod_guard as PG
import rp

NAME = "hx-t22-s113-inspect"
ROOT = "/workspace/hx-s113-inspect"
OUT = "/workspace/headext-train/hx-t22/out"
D113 = f"{OUT}/hx-s113"
CAP_USD = 1.50
VOLID = "jq8pseh4f0"
SIGNED = "43877e67e7732a982b02fa870a2a914e160922a0"
LOGF = open(f"{ROOT}/inspect.log", "a")
RES = {"steps": {}, "b": {}}

def log(*a):
    s = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + " ".join(str(x) for x in a)
    print(s, flush=True); LOGF.write(s + "\n"); LOGF.flush()

def save():
    json.dump(RES, open(f"{ROOT}/inspect-result.json", "w"), indent=1, default=str)

def pods():
    return A.gq("query { myself { pods { id name } } }")["myself"]["pods"]

def psh(S, cmd, timeout=600, check=False):
    r = subprocess.run(S + [cmd], capture_output=True, text=True, timeout=timeout)
    if check and r.returncode: raise RuntimeError(f"pod cmd rc={r.returncode}: {cmd[:120]} :: {r.stderr[-300:]}")
    return r

pid = None; S = None; t0 = None; deadline = None; bal0 = None; rate = None; t_created_wall = None
try:
    if pods(): raise SystemExit("ABORT: a pod is already running")
    bal0 = A.balance()["clientBalance"]
    RES["bal0"] = bal0
    pub = open(A.KEY + ".pub").read().strip()
    inp = {"cloudType": "SECURE", "gpuCount": 1, "volumeInGb": 0, "containerDiskInGb": 60, "minVcpuCount": 8, "minMemoryInGb": 30,
           "gpuTypeId": T.GPU, "name": NAME, "imageName": T.IMAGE, "ports": "22/tcp", "startSsh": True, "env": [{"key": "PUBLIC_KEY", "value": pub}],
           "dataCenterId": T.DC, "networkVolumeId": VOLID, "volumeMountPath": T.VOL_MOUNT}
    T.assert_on_demand_request(T.CREATE_MUTATION, inp)
    pod = None
    for k in range(T.CREATE_TRIES):
        try:
            pod = rp.gql("mutation($i: PodFindAndDeployOnDemandInput) { " + T.CREATE_MUTATION + "(input: $i) { id name costPerHr machine { gpuTypeId } } }", {"i": inp})[T.CREATE_MUTATION]
            break
        except Exception as e:
            log(f"create attempt {k + 1}/{T.CREATE_TRIES} failed:", repr(e)[:160])
            msg = repr(e)
            supply = ("SUPPLY_CONSTRAINT" in msg or "does not have the resources" in msg or "try a different machine" in msg)
            if not supply or k == T.CREATE_TRIES - 1: raise SystemExit("ABORT: no GPU; nothing created")
            if pods(): raise SystemExit("ABORT: a pod appeared during retries")
            time.sleep(60)
    pid, rate = pod["id"], float(pod["costPerHr"]); t0 = time.time()
    t_created_wall = time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(t0))
    cap_s = min(T.CAP_MIN * 60, CAP_USD / rate * 3600); deadline = t0 + cap_s
    RES.update({"pod": pid, "rate": rate, "t0": t0, "deadline": deadline, "created": t_created_wall, "gpu": pod["machine"]["gpuTypeId"]})
    json.dump({"pod": pid, "rate": rate, "t0": t0, "deadline": deadline, "bal0": bal0, "signed": SIGNED}, open(f"{ROOT}/state.json", "w"))
    log(f"POD CREATED {pid} gpu={pod['machine']['gpuTypeId']} rate=${rate}/h cap={cap_s/60:.1f}min (${CAP_USD}) deadline={time.strftime('%H:%M:%SZ', time.gmtime(deadline))}")
    # box watchdog first, so the pod is covered even if the A32 check or ssh fails
    subprocess.Popen(["nohup", "python3", "/workspace/v3collect/watchdog.py", pid, str(deadline)],
                     stdout=open(f"{ROOT}/watchdog.log", "a"), stderr=subprocess.STDOUT, start_new_session=True)
    log("BOX WATCHDOG started (prepared fix, sha", A.sha("/workspace/v3collect/watchdog.py")[:12] + ")")
    try:
        ptype = T.assert_on_demand_pod(pid); log(f"ON-DEMAND CHECK OK podType={ptype[0]} secureCloud={ptype[1]} dc={T.DC} volume={VOLID}")
        RES["a32"] = [ptype[0], ptype[1]]
    except Exception as e:
        log("ON-DEMAND CHECK FAILED:", repr(e)[:300]); rp.terminate(pid); log(f"TERMINATED {pid} (not on-demand)"); raise SystemExit("ABORT: not on-demand")
    try:
        rec = A.gq('query { pod(input:{podId:"%s"}) { id networkVolumeId machine { dataCenterId } } }' % pid)["pod"]
        log("POD RECORD:", json.dumps(rec)); RES["pod_record"] = rec
    except Exception as e:
        log("POD RECORD unavailable:", repr(e)[:160])
    guard = PG.PodGuard(pid, deadline, rp.terminate, rp.pods, log=log).start()
    save()

    ip = port = None
    for _ in range(90):
        s = T.rstatus(pid)
        for p in ((s or {}).get("runtime") or {}).get("ports") or []:
            if p["privatePort"] == 22 and p["isIpPublic"]: ip, port = p["ip"], p["publicPort"]
        if ip: break
        time.sleep(10)
    if not ip: raise RuntimeError("no ssh port after 15 min")
    S = A.ssh_base(ip, port)
    for _ in range(30):
        if A.sh(S + ["true"], check=False).returncode == 0: break
        time.sleep(10)
    log("SSH OK")
    # in-pod watchdog, exactly as the driver writes and starts it
    remain = int(deadline - time.time() - 60)
    A.sh(S + [f"cat > /root/wd.sh <<'EOF'\n. /etc/rp_environment\nsleep {remain}\nrunpodctl remove pod $RUNPOD_POD_ID\nEOF"])
    wd = A.sh(S + ["nohup bash /root/wd.sh >/root/wd.log 2>&1 & sleep 1; pgrep -f 'bash /root/wd.sh' >/dev/null && echo wd_running; "
                   ". /etc/rp_environment; [ -n \"$RUNPOD_POD_ID\" ] && echo has_pod_id; which runpodctl >/dev/null && echo has_runpodctl; "
                   "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; df -BG --output=avail / | tail -1"]).stdout
    log(f"IN-POD WATCHDOG (sleep {remain}s):", wd.replace("\n", " | "))
    RES["inpod_wd"] = wd
    if "wd_running" not in wd or "has_runpodctl" not in wd: raise RuntimeError("in-pod watchdog not running")
    mp = psh(S, "mountpoint /vol; findmnt -no SOURCE,FSTYPE,OPTIONS /vol; echo RUNPOD_POD_ID=$RUNPOD_POD_ID").stdout
    log("MOUNT:", mp.replace("\n", " | ")); RES["mount"] = mp
    if "is a mountpoint" not in mp: raise RuntimeError("/vol is not a mountpoint")

    # (a)
    a = psh(S, "date -u +%FT%TZ; ls -la /vol /vol/hx-t22; df -h /vol; echo '--- recursive'; find /vol/hx-t22 -printf '%y %s %TY-%Tm-%TdT%TH:%TM:%S %TZ %p\\n' | sort -k5", timeout=300)
    open(f"{ROOT}/a-listing.txt", "w").write(a.stdout + a.stderr)
    log("(a) listing saved, rc", a.returncode, len(a.stdout.splitlines()), "lines")
    RES["steps"]["a"] = a.returncode

    # (b)
    ex = psh(S, "test -d /vol/hx-t22/hx-s113 && echo S113_DIR_PRESENT || echo S113_DIR_ABSENT").stdout.strip()
    log("(b) ", ex); RES["b"]["dir"] = ex
    allb = False
    if "S113_DIR_PRESENT" in ex:
        b = {}
        r = psh(S, "test -f /vol/hx-t22/hx-s113/MANIFEST.sha256 && echo PRESENT || echo ABSENT"); b["manifest_present"] = r.stdout.strip()
        r = psh(S, "cd /vol/hx-t22/hx-s113 && wc -l < MANIFEST.sha256; sha256sum -c MANIFEST.sha256 2>&1 | grep -vc ': OK$'; sha256sum -c --quiet MANIFEST.sha256 && echo MANIFEST_PASS || echo MANIFEST_FAIL; sha256sum MANIFEST.sha256")
        b["manifest_check"] = r.stdout.strip()
        r = psh(S, "cd /vol/hx-t22/hx-s113 && test -f out/hx-s113.sha256 && wc -l < out/hx-s113.sha256; sha256sum -c --quiet out/hx-s113.sha256 && echo OUT_SHA_PASS || echo OUT_SHA_FAIL")
        b["out_sha"] = r.stdout.strip()
        r = psh(S, "cd /vol/hx-t22/hx-s113/keep && test -f hx-s113-final.sha256 && wc -l < hx-s113-final.sha256; sha256sum -c --quiet hx-s113-final.sha256 && echo KEEP_SHA_PASS || echo KEEP_SHA_FAIL")
        b["keep_sha"] = r.stdout.strip()
        r = psh(S, "test -f /vol/hx-t22/hx-s113/out/raw-avg/hx-s113/.done && echo DONE_PRESENT || echo DONE_ABSENT"); b["done"] = r.stdout.strip()
        r = psh(S, "cat /vol/hx-t22/hx-s113/logs/training-meta-hx-s113.json"); b["training_meta_raw"] = r.stdout
        try:
            m = json.loads(r.stdout); b["global_steps"] = m.get("global_steps"); b["skipped_nonfinite"] = m.get("skipped_nonfinite")
        except Exception as e: b["global_steps"] = None; b["skipped_nonfinite"] = None; b["meta_err"] = repr(e)[:100]
        r = psh(S, "cat /vol/hx-t22/hx-s113/out/avg-meta/avg-hx-s113-ge2.0.average-meta.json"); b["avg_meta_raw"] = r.stdout
        try:
            am = json.loads(r.stdout); b["avg_members"] = len(am.get("sources") or []); b["avg_sources"] = [s.get("ckpt") for s in am.get("sources") or []]
        except Exception as e: b["avg_members"] = None; b["avg_err"] = repr(e)[:100]
        r = psh(S, "cd /vol/hx-t22/hx-s113 && find . -type f ! -name MANIFEST.sha256 | sort"); names = [x for x in r.stdout.splitlines() if x]
        open(f"{ROOT}/s113-names.txt", "w").write("\n".join(names) + "\n")
        ref = [x for x in open(f"{ROOT}/s112-41-names.txt").read().splitlines() if x]
        b["name_count"] = len(names); b["names_equal_s112_41"] = (names == ref)
        b["names_only_s113"] = sorted(set(names) - set(ref)); b["names_only_s112"] = sorted(set(ref) - set(names))
        r = psh(S, "cd /vol/hx-t22/hx-s113 && find . -type f | wc -l; du -sb /vol/hx-t22/hx-s113"); b["files_total_and_bytes"] = r.stdout.strip()
        crit = {
            "manifest_present_and_passing": b["manifest_present"] == "PRESENT" and "MANIFEST_PASS" in b["manifest_check"],
            "out_sha_passing": "OUT_SHA_PASS" in b["out_sha"],
            "keep_sha_passing": "KEEP_SHA_PASS" in b["keep_sha"],
            "done_present": b["done"] == "DONE_PRESENT",
            "global_steps_1208": b["global_steps"] == 1208,
            "skipped_nonfinite_0": b["skipped_nonfinite"] == 0,
            "avg_five_members": b["avg_members"] == 5,
            "names_equal_s112_41": b["names_equal_s112_41"],
        }
        b["criteria"] = crit; allb = all(crit.values())
        RES["b"].update(b)
        for k, v in b.items():
            if k not in ("training_meta_raw", "avg_meta_raw"): log("(b)", k, "=", v)
        log("(b) ALL CRITERIA HOLD:", allb)
    RES["b"]["all"] = allb
    save()

    # (c)
    c = psh(S, "ls -la /vol/hx-t22/hx-s112; cd /vol/hx-t22/hx-s112 && test -f MANIFEST.sha256 && wc -l < MANIFEST.sha256 && sha256sum MANIFEST.sha256 && (sha256sum -c --quiet MANIFEST.sha256 && echo S112_MANIFEST_PASS || echo S112_MANIFEST_FAIL); (sha256sum -c --quiet out/hx-s112.sha256 && cd keep && sha256sum -c --quiet hx-s112-final.sha256 && echo S112_SHA_FILES_PASS || echo S112_SHA_FILES_FAIL)", timeout=600)
    open(f"{ROOT}/c-s112-crosscheck.txt", "w").write(c.stdout + c.stderr)
    log("(c)", " | ".join(l for l in (c.stdout + c.stderr).splitlines() if "PASS" in l or "FAIL" in l or len(l.split()) == 2 or l.strip().isdigit()))
    RES["steps"]["c"] = c.stdout

    # (d)
    d = psh(S, "find /vol/hx-t22 -type f \\( -name '*.log' -o -name 'pipe.log' -o -name 'wd.log' -o -name '*.out' \\) ! -path '*/logs/train-*' ! -path '*/logs/infer*' ! -path '*/logs/avg-*' -printf '%s %TY-%Tm-%TdT%TH:%TM:%S %p\\n'; echo '--- all files directly under /vol and /vol/hx-t22'; find /vol /vol/hx-t22 -maxdepth 1 -type f -printf '%s %p\\n'")
    open(f"{ROOT}/d-logsearch.txt", "w").write(d.stdout + d.stderr)
    log("(d) log search:", (d.stdout + d.stderr).replace("\n", " | "))
    logs = [l.split(" ", 3)[3] for l in d.stdout.splitlines() if l and not l.startswith("---") and len(l.split(" ", 3)) == 4 and l.split(" ", 3)[3].startswith("/vol/")]
    # logs directly under /vol or /vol/hx-t22
    top = psh(S, "find /vol /vol/hx-t22 -maxdepth 1 -type f -printf '%p\\n'").stdout.split()
    logs = sorted(set(logs) | set(top))
    RES["steps"]["d_found"] = logs
    if logs:
        os.makedirs(f"{ROOT}/podlogs", exist_ok=True)
        rel = " ".join(shlex.quote(p[len("/vol/"):]) for p in logs)
        r = subprocess.run(" ".join(shlex.quote(x) for x in S) + f" 'cd /vol && tar cf - {rel}' | tar xf - -C {ROOT}/podlogs", shell=True, capture_output=True, text=True, timeout=300)
        log("(d) copied pod-side logs to box rc", r.returncode, os.listdir(f"{ROOT}/podlogs"))
    else:
        log("(d) no pod-side pipe.log / wd.log / other log under /vol/hx-t22: none")

    # (e)
    if allb:
        os.makedirs(OUT, exist_ok=True)
        if os.path.exists(D113): raise RuntimeError(f"{D113} already exists; not overwriting")
        r = subprocess.run(" ".join(shlex.quote(x) for x in S) + f" 'tar cf - -C /vol/hx-t22 hx-s113' | tar xf - -C {OUT}", shell=True, capture_output=True, text=True, timeout=2400)
        log("(e) tar hx-s113 -> box rc", r.returncode, r.stderr[-300:])
        if r.returncode: raise RuntimeError("tar to box failed")
        v = {}
        for label, cmd in (("MANIFEST", f"cd {D113} && sha256sum -c --quiet MANIFEST.sha256 && echo OK"),
                           ("out_sha", f"cd {D113} && sha256sum -c --quiet out/hx-s113.sha256 && echo OK"),
                           ("keep_sha", f"cd {D113}/keep && sha256sum -c --quiet hx-s113-final.sha256 && echo OK")):
            rr = subprocess.run(cmd, shell=True, capture_output=True, text=True); v[label] = ("OK" in rr.stdout, rr.returncode, rr.stderr[-300:])
        log("(e) box sha256sum -c:", v); RES["steps"]["e_verify"] = v
        if not all(x[0] for x in v.values()): raise RuntimeError("box sha256sum -c failed for s113")
        files = sorted(os.path.relpath(os.path.join(dp, f), D113) for dp, _, fs in os.walk(D113) for f in fs if not f.startswith("SHA256SUMS"))
        small = [f for f in files if not f.startswith("keep/")]; big = [f for f in files if f.startswith("keep/")]
        open(f"{D113}/SHA256SUMS", "w").write("".join(f"{A.sha(f'{D113}/{f}')}  {f}\n" for f in small))
        open(f"{D113}/SHA256SUMS.weights", "w").write("".join(f"{A.sha(f'{D113}/{f}')}  {f}\n" for f in big))
        log(f"(e) SHA256SUMS written as the driver writes them: {len(small)} small, {len(big)} weights, {len(files)} files total")
        RES["steps"]["e_sums"] = [len(small), len(big), len(files)]
    else:
        log("(e) skipped: not every (b) criterion holds; nothing copied")
    RES["steps"]["e_copied"] = allb

    # (f)
    r = subprocess.run(S + ["cat /root/wd.log; echo '--- wd.sh'; cat /root/wd.sh; echo '--- ls /root'; ls -la /root; echo '--- /root/hx'; ls -la /root/hx 2>&1"], capture_output=True, text=True, timeout=120)
    open(f"{ROOT}/f-inpod-wd.log", "w").write(r.stdout + r.stderr)
    log("(f) in-pod wd.log copied:", repr(r.stdout[:400]))
    # listing after the steps, to show nothing under /vol changed (compare with (a))
    a2 = psh(S, "find /vol/hx-t22 -printf '%y %s %TY-%Tm-%TdT%TH:%TM:%S %TZ %p\\n' | sort -k5", timeout=300)
    open(f"{ROOT}/a2-listing-after.txt", "w").write(a2.stdout)
    before = [l for l in open(f"{ROOT}/a-listing.txt").read().split("--- recursive\n")[-1].splitlines()]
    RES["listing_unchanged_after_steps"] = (before == a2.stdout.splitlines())
    log("listing under /vol/hx-t22 unchanged after steps:", RES["listing_unchanged_after_steps"])
    save()
except SystemExit as e:
    log("EXIT:", e); RES["error"] = str(e)
except Exception as e:
    log("FAILURE:", repr(e)[:400]); log(traceback.format_exc()[-1500:]); RES["error"] = repr(e)[:400]
finally:
    # (g) terminate, pods [] by GraphQL, ledger row
    if pid:
        t_term = None
        for i in range(12):
            try: rp.terminate(pid); log(f"terminate {pid}: requested")
            except Exception as e: log("terminate:", repr(e)[:200])
            time.sleep(5)
            try:
                if not any(p["id"] == pid for p in pods()): t_term = time.time(); break
            except Exception as e: log("pods poll error", repr(e)[:120])
        time.sleep(3)
        allp = pods()
        RES["terminated_at"] = t_term; RES["pods_after"] = allp
        log(f"TERMINATED {pid} gone_at={time.strftime('%H:%M:%SZ', time.gmtime(t_term)) if t_term else None} pods(gql)={allp}")
        bal1 = None
        for i in range(6):
            try: bal1 = A.balance()["clientBalance"]; break
            except Exception: time.sleep(5)
        t1 = time.time()
        t_end = t_term or t1
        minutes = (t_end - t0) / 60
        delta = (bal0 - bal1) if (bal0 is not None and bal1 is not None) else 0.0
        cost = max(rate * minutes / 60, delta)
        RES.update({"bal1": bal1, "t1": t1, "minutes": minutes, "balance_delta": delta, "cost": cost})
        log(f"COST: minutes={minutes:.1f} rate x minutes=${rate * minutes / 60:.3f} balance {bal0}->{bal1} delta=${delta:.3f} cost=${cost:.3f} (cap ${CAP_USD})")
        complete = bool(RES.get("steps", {}).get("e_copied")) and all(x[0] for x in (RES.get("steps", {}).get("e_verify") or {}).values()) if RES.get("steps", {}).get("e_verify") else False
        row = "\t".join(str(x) for x in [NAME, pid, RES.get("gpu"), rate, t_created_wall, time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(t1)),
                        f"{bal0:.3f}", f"{bal1:.3f}" if bal1 is not None else "", f"{cost:.3f}",
                        f"headext s113 inspection pod (R-51 instruction 2; read-only on vol {VOLID}); s113_copied:{complete}; error:{RES.get('error') is not None}"])
        open(f"{ROOT}/ledger-row.tsv", "w").write(row + "\n")
        try:
            A.vps(f"echo {shlex.quote(row)} >> {A.LEDGER}")
            log("LEDGER ROW appended:", row)
            RES["ledger_row"] = row
        except Exception as e:
            log("LEDGER append failed:", repr(e)[:200])
    RES["finished"] = time.time()
    save()
    log("INSPECT DONE")
