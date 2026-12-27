"""R-55 instruction 2: one copy pod hx-c6-vol-restore (non-training), cap $1.50. Read-only on /vol.
copy_s113.py (R-52 instruction 2, committed c6f05f01...) generalised to the eight seeds s110..s117: the seed list, the
per-seed loop over (b), (c) and (d), the box paths from the pinned scorer's seed_root, the committed-sums install in (d),
and identifiers. Create path, A32 on-demand check, box watchdog and in-pod wd.sh exactly as copy_s113.py (and the pinned
training driver, pin 551c18fa0e85...) does them. Pod steps (a)-(f) of R-55 instruction 2 only. The ledger row is written
locally only (nothing is pushed to the VPS under R-55)."""
import json, os, shlex, shutil, subprocess, sys, time, traceback
sys.path.insert(0, "/workspace/wt-p3/decide/shared-adopt/phase3/headext")
import headext_pod_train as T   # pinned driver: constants, create assertions, helpers
import headext_pod_a25 as A
import pod_guard as PG
import rp
import score_hx_v0v3 as SC      # pinned scorer (b1dc2a1f...): seed_root only

NAME = "hx-c6-vol-restore"
ROOT = "/workspace/hx-c6-vol-restore"
EV = "/workspace/wt-p3/decide/shared-adopt/phase3/headext/evidence"
SEEDS = [110, 111, 112, 113, 114, 115, 116, 117]
VOLDIR = {110: "hx-t21", 111: "hx-t21", 112: "hx-t22", 113: "hx-t22", 114: "hx-t23", 115: "hx-t23", 116: "hx-t24", 117: "hx-t24"}
SUMSRC = {110: "t21", 111: "t21", 112: "t22", 113: "t22-s113-copy", 114: "t23", 115: "t23", 116: "t24", 117: "t24"}
R52_A = f"{EV}/t22-s113-copy/a-listing.txt"
CAP_USD = 1.50
VOLID = "jq8pseh4f0"
SIGNED = open("/workspace/hx-c6-vol-restore/SIGNED").read().strip()
LOGF = open(f"{ROOT}/copy.log", "a")
RES = {"steps": {}, "seeds": {}}

def log(*a):
    s = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + " ".join(str(x) for x in a)
    print(s, flush=True); LOGF.write(s + "\n"); LOGF.flush()

def save():
    json.dump(RES, open(f"{ROOT}/copy-result.json", "w"), indent=1, default=str)

def pods():
    return A.gq("query { myself { pods { id name } } }")["myself"]["pods"]

def psh(S, cmd, timeout=600, check=False):
    r = subprocess.run(S + [cmd], capture_output=True, text=True, timeout=timeout)
    if check and r.returncode: raise RuntimeError(f"pod cmd rc={r.returncode}: {cmd[:120]} :: {r.stderr[-300:]}")
    return r

LIST_CMD = "find /vol/hx-t21 /vol/hx-t22 /vol/hx-t23 /vol/hx-t24 /vol/hx-t25 -printf '%y %s %TY-%Tm-%TdT%TH:%TM:%S %TZ %p\\n' | sort -k5"
def t22_lines(lines):
    return [l for l in lines if l.split(" ", 4)[-1] == "/vol/hx-t22" or l.split(" ", 4)[-1].startswith("/vol/hx-t22/")]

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
    a = psh(S, "date -u +%FT%TZ; df -h /vol; ls -la /vol; du -sh /vol/hx-t21 /vol/hx-t22 /vol/hx-t23 /vol/hx-t24 /vol/hx-t25; "
               "ls -la /vol/hx-t21 /vol/hx-t22 /vol/hx-t23 /vol/hx-t24 /vol/hx-t25; echo '--- recursive'; " + LIST_CMD, timeout=600)
    open(f"{ROOT}/a-listing.txt", "w").write(a.stdout + a.stderr)
    log("(a) listing saved, rc", a.returncode, len(a.stdout.splitlines()), "lines")
    a_rec = [l for l in open(f"{ROOT}/a-listing.txt").read().split("--- recursive\n")[-1].splitlines()]
    a_t22 = t22_lines(a_rec)
    r52 = [l for l in open(R52_A).read().split("--- recursive\n")[-1].splitlines()]
    RES["a_listing_entries"] = len(a_rec); RES["a_listing_hx_t22_entries"] = len(a_t22); RES["r52_a_listing_entries"] = len(r52)
    t22_same = (a_t22 == r52)
    RES["hx_t22_listing_identical_to_r52_a_listing"] = t22_same
    log("(a) recursive entries", len(a_rec), "; /vol/hx-t22 entries", len(a_t22), "; R-52 a-listing.txt entries", len(r52),
        "; /vol/hx-t22 identical to R-52 a-listing.txt:", t22_same)
    RES["steps"]["a"] = a.returncode
    if a.returncode: raise RuntimeError("STOP: (a) listing failed")
    stop_before_copy = not t22_same
    if stop_before_copy:
        RES["stop"] = "/vol/hx-t22 listing differs from R-52 a-listing.txt; stopped before any copy"
        log("STOP:", RES["stop"])
    save()

    # (b), (c), (d) per seed, in order
    d_failed = False
    for s in SEEDS:
        R = f"hx-s{s}"; VD = f"/vol/{VOLDIR[s]}/{R}"; box = str(SC.seed_root(s))
        sd = {"vol_dir": VD, "box_dir": box}
        RES["seeds"][str(s)] = sd
        if stop_before_copy:
            sd["status"] = "not checked: stopped before any copy (/vol/hx-t22 listing differs from R-52)"; continue
        if d_failed:
            sd["status"] = "not copied: an earlier seed failed (d)"; continue
        b = {}
        ex = psh(S, f"test -d {VD} && echo DIR_PRESENT || echo DIR_ABSENT").stdout.strip()
        b["dir"] = ex
        if ex != "DIR_PRESENT":
            sd["b"] = b; sd["b_all"] = False; sd["status"] = f"absent on the volume ({VD})"; log(f"(b) s{s}", ex, "-> skip"); save(); continue
        r = psh(S, f"test -f {VD}/MANIFEST.sha256 && echo PRESENT || echo ABSENT"); b["manifest_present"] = r.stdout.strip()
        r = psh(S, f"cd {VD} && wc -l < MANIFEST.sha256; sha256sum -c MANIFEST.sha256 2>&1 | grep -vc ': OK$'; sha256sum -c MANIFEST.sha256 2>&1 | grep -c ': OK$'; sha256sum -c --quiet MANIFEST.sha256 && echo MANIFEST_PASS || echo MANIFEST_FAIL; sha256sum MANIFEST.sha256")
        b["manifest_check"] = r.stdout.strip()
        ml = b["manifest_check"].splitlines()
        b["manifest_lines"] = int(ml[0]) if ml and ml[0].strip().isdigit() else None
        b["manifest_fail"] = int(ml[1]) if len(ml) > 1 and ml[1].strip().isdigit() else None
        b["manifest_ok"] = int(ml[2]) if len(ml) > 2 and ml[2].strip().isdigit() else None
        b["manifest_sha256"] = ml[-1].split()[0] if ml and len(ml[-1].split()) == 2 else None
        r = psh(S, f"cd {VD} && test -f out/{R}.sha256 && wc -l < out/{R}.sha256; sha256sum -c --quiet out/{R}.sha256 && echo OUT_SHA_PASS || echo OUT_SHA_FAIL")
        b["out_sha"] = r.stdout.strip()
        r = psh(S, f"cd {VD}/keep && test -f {R}-final.sha256 && wc -l < {R}-final.sha256; sha256sum -c --quiet {R}-final.sha256 && echo KEEP_SHA_PASS || echo KEEP_SHA_FAIL")
        b["keep_sha"] = r.stdout.strip()
        r = psh(S, f"test -f {VD}/out/raw-avg/{R}/.done && echo DONE_PRESENT || echo DONE_ABSENT"); b["done"] = r.stdout.strip()
        r = psh(S, f"cat {VD}/logs/training-meta-{R}.json"); b["training_meta_raw"] = r.stdout
        try:
            m = json.loads(r.stdout); b["global_steps"] = m.get("global_steps"); b["skipped_nonfinite"] = m.get("skipped_nonfinite")
        except Exception as e: b["global_steps"] = None; b["skipped_nonfinite"] = None; b["meta_err"] = repr(e)[:100]
        r = psh(S, f"cat {VD}/out/avg-meta/avg-{R}-ge2.0.average-meta.json"); b["avg_meta_raw"] = r.stdout
        try:
            am = json.loads(r.stdout); b["avg_members"] = len(am.get("sources") or []); b["avg_sources"] = [x.get("ckpt") for x in am.get("sources") or []]
        except Exception as e: b["avg_members"] = None; b["avg_err"] = repr(e)[:100]
        r = psh(S, f"cd {VD} && find . -type f ! -name MANIFEST.sha256 | sort"); names = [x for x in r.stdout.splitlines() if x]
        open(f"{ROOT}/s{s}-names.txt", "w").write("\n".join(names) + "\n")
        b["name_count"] = len(names)
        r = psh(S, f"cd {VD} && find . -type f | wc -l; du -sb {VD}"); b["files_total_and_bytes"] = r.stdout.strip()
        crit = {
            "manifest_present_41_lines_passing": b["manifest_present"] == "PRESENT" and b["manifest_lines"] == 41 and "MANIFEST_PASS" in b["manifest_check"] and b["manifest_ok"] == 41 and b["manifest_fail"] == 0,
            "out_sha_passing": "OUT_SHA_PASS" in b["out_sha"],
            "keep_sha_passing": "KEEP_SHA_PASS" in b["keep_sha"],
            "done_present": b["done"] == "DONE_PRESENT",
            "global_steps_1208": b["global_steps"] == 1208,
            "skipped_nonfinite_0": b["skipped_nonfinite"] == 0,
            "avg_five_members": b["avg_members"] == 5,
            "file_count_41_excluding_manifest": b["name_count"] == 41,
        }
        b["criteria"] = crit; allb = all(crit.values())
        sd["b"] = b; sd["b_all"] = allb
        for k, v in b.items():
            if k not in ("training_meta_raw", "avg_meta_raw"): log(f"(b) s{s}", k, "=", v)
        log(f"(b) s{s} ALL CRITERIA HOLD:", allb)
        if not allb:
            sd["status"] = "(b) failed: " + ", ".join(k for k, v in crit.items() if not v) + "; not copied"
            log(f"(c)-(d) s{s} skipped:", sd["status"]); save(); continue
        save()

        # (c) tar of the 41 files excluding MANIFEST.sha256 -> box seed_root; MANIFEST.sha256 -> evidence dir
        os.makedirs(os.path.dirname(box), exist_ok=True)
        if os.path.exists(box): raise RuntimeError(f"{box} already exists; not overwriting")
        os.makedirs(box)
        r = subprocess.run(" ".join(shlex.quote(x) for x in S) + f" 'cd {VD} && tar cf - --exclude=./MANIFEST.sha256 --exclude=MANIFEST.sha256 .' | tar xf - -C {box}", shell=True, capture_output=True, text=True, timeout=3600)
        log(f"(c) s{s} tar 41 files of {R} (excluding MANIFEST.sha256) -> box", box, "rc", r.returncode, r.stderr[-300:])
        if r.returncode: raise RuntimeError(f"tar to box failed for s{s}")
        m = subprocess.run(S + [f"cat {VD}/MANIFEST.sha256"], capture_output=True, timeout=120)
        if m.returncode: raise RuntimeError(f"MANIFEST.sha256 read failed for s{s}")
        open(f"{ROOT}/MANIFEST-{R}.sha256", "wb").write(m.stdout)
        nfiles = sum(len(fs) for _, _, fs in os.walk(box))
        log(f"(c) s{s} MANIFEST-{R}.sha256 saved to evidence dir:", len(m.stdout.decode().splitlines()), "lines, sha", A.sha(f"{ROOT}/MANIFEST-{R}.sha256"),
            "; box seed dir files:", nfiles, "; MANIFEST.sha256 in seed dir:", os.path.exists(f"{box}/MANIFEST.sha256"))
        sd["c"] = {"tar_rc": r.returncode, "box_files": nfiles, "manifest_in_seed_dir": os.path.exists(f"{box}/MANIFEST.sha256"),
                   "manifest_sha256": A.sha(f"{ROOT}/MANIFEST-{R}.sha256")}
        sd["copied"] = True

        # (d) box checks, before the next seed is copied
        v = {}
        rr = subprocess.run(f"cd {box} && sha256sum -c {ROOT}/MANIFEST-{R}.sha256", shell=True, capture_output=True, text=True)
        open(f"{ROOT}/d-box-manifest-check-s{s}.txt", "w").write(rr.stdout + rr.stderr)
        ok = sum(1 for l in rr.stdout.splitlines() if l.endswith(": OK")); bad = len([l for l in rr.stdout.splitlines() if l.strip()]) - ok
        v["MANIFEST"] = (rr.returncode == 0 and ok == 41 and bad == 0, ok, bad)
        log(f"(d) s{s} box manifest check: {ok} of 41 OK, {bad} not OK, rc {rr.returncode}")
        for label, cmd in (("out_sha", f"cd {box} && sha256sum -c --quiet out/{R}.sha256 && echo OK"),
                           ("keep_sha", f"cd {box}/keep && sha256sum -c --quiet {R}-final.sha256 && echo OK")):
            rr = subprocess.run(cmd, shell=True, capture_output=True, text=True); v[label] = ("OK" in rr.stdout and rr.returncode == 0, rr.returncode, rr.stderr[-300:])
            log(f"(d) s{s} box sha256sum -c --quiet {label}:", v[label])
        inst = {}
        for committed, target, expect in ((f"{EV}/{SUMSRC[s]}/SHA256SUMS.{R}", f"{box}/SHA256SUMS", 27),
                                          (f"{EV}/{SUMSRC[s]}/SHA256SUMS.weights.{R}", f"{box}/SHA256SUMS.weights", 14)):
            if os.path.exists(target): raise RuntimeError(f"{target} already exists; not overwriting")
            shutil.copyfile(committed, target)
            same = open(committed, "rb").read() == open(target, "rb").read()
            rr = subprocess.run(["sha256sum", "-c", target.split("/")[-1]], cwd=box, capture_output=True, text=True)
            okn = sum(1 for l in rr.stdout.splitlines() if l.endswith(": OK")); badn = len([l for l in rr.stdout.splitlines() if l.strip()]) - okn
            rq = subprocess.run(["sha256sum", "-c", "--quiet", target.split("/")[-1]], cwd=box, capture_output=True, text=True)
            inst[target.split("/")[-1]] = {"committed_source": os.path.relpath(committed, EV), "committed_sha256": A.sha(committed), "installed_sha256": A.sha(target),
                                           "byte_identical": same, "ok": okn, "not_ok": badn, "expect": expect, "quiet_rc": rq.returncode,
                                           "pass": same and rq.returncode == 0 and okn == expect and badn == 0}
            log(f"(d) s{s} installed {target.split('/')[-1]} from evidence/{os.path.relpath(committed, EV)}: sha {A.sha(target)} byte-identical {same}; "
                f"sha256sum -c {okn} OK, {badn} not OK (expect {expect}); --quiet rc {rq.returncode}")
        v["installed_sums"] = inst
        sd["d"] = v
        d_ok = all(x[0] for k, x in v.items() if k != "installed_sums") and all(x["pass"] for x in inst.values())
        sd["d_all"] = d_ok
        nfin = sum(len(fs) for _, _, fs in os.walk(box))
        sd["box_files_after_d"] = nfin
        if d_ok:
            sd["status"] = "restored to the box from the volume, verified against the committed sums"
        else:
            sd["status"] = "(d) failed; box copy kept where it is for diagnosis; no more seeds copied"
            d_failed = True
            RES["stop"] = f"(d) failure on s{s}"
        log(f"(d) s{s} ALL (d) CHECKS HOLD:", d_ok, "; box seed dir files:", nfin)
        save()
    save()

    # (e) recursive listing again, identical to (a)
    a2 = psh(S, LIST_CMD, timeout=600)
    open(f"{ROOT}/a2-listing-after.txt", "w").write(a2.stdout)
    before = [l for l in open(f"{ROOT}/a-listing.txt").read().split("--- recursive\n")[-1].splitlines()]
    RES["listing_unchanged_after_steps"] = (before == a2.stdout.splitlines())
    RES["hx_t22_after_identical_to_r52_a_listing"] = (t22_lines(a2.stdout.splitlines()) == r52)
    log("(e) listing under /vol/hx-t21../vol/hx-t25 unchanged after steps:", RES["listing_unchanged_after_steps"], f"({len(before)} vs {len(a2.stdout.splitlines())} entries)",
        "; /vol/hx-t22 after identical to R-52 a-listing.txt:", RES["hx_t22_after_identical_to_r52_a_listing"])
    save()
except SystemExit as e:
    log("EXIT:", e); RES["error"] = str(e)
except Exception as e:
    log("FAILURE:", repr(e)[:400]); log(traceback.format_exc()[-1500:]); RES["error"] = repr(e)[:400]
finally:
    # (f) terminate, pods [] by GraphQL, own ledger row (local only)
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
        complete = all(RES["seeds"].get(str(s), {}).get("d_all") for s in SEEDS)
        RES["all_eight_restored_clean"] = bool(complete)
        row = "\t".join(str(x) for x in [NAME, pid, RES.get("gpu"), rate, t_created_wall, time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(t1)),
                        f"{bal0:.3f}", f"{bal1:.3f}" if bal1 is not None else "", f"{cost:.3f}",
                        f"headext cycle-6 volume restore copy pod (R-55 instruction 2; read-only on vol {VOLID}); seeds_restored_box_verified:{sum(1 for s in SEEDS if RES['seeds'].get(str(s), {}).get('d_all'))}/8; error:{RES.get('error') is not None}"])
        open(f"{ROOT}/ledger-row.tsv", "w").write(row + "\n")
        RES["ledger_row"] = row
        log("LEDGER ROW (local only; nothing pushed to the VPS):", row)
    RES["finished"] = time.time()
    save()
    log("COPY POD DONE")
