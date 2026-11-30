"""Box-restart recovery for cycle-6 pod drivers (run first thing after any box restart / lost driver).
For every logs/<NAME>.state.json without a <NAME>.result.json: if the pod is still listed, terminate it (the box copy of
finished outputs is what is kept); record cost = rate x (stop - t0), append one ledger row, write <NAME>.result.json
(recovered: true) and archive the out dir to the VPS with sha256sum -c. Re-run the pod with --reuse-from <out dir>.
Counts and ids only; never reads generated text.  python3 cycle6/hx_recover.py [--dry-run]"""
import glob, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import headext_pod_g8 as D


def main():
    dry = "--dry-run" in sys.argv
    live = {p["id"] for p in D.gq("query { myself { pods { id } } }")["myself"]["pods"]}
    for st in sorted(glob.glob(f"{D.ROOT}/logs/*.state.json")):
        name = os.path.basename(st)[:-len(".state.json")]
        if os.path.exists(f"{D.ROOT}/logs/{name}.result.json"): continue
        s = json.load(open(st)); pid = s["pod"]
        print(f"{name}: pod {pid} live={pid in live} deadline_left_min={(s['deadline'] - time.time()) / 60:.1f}")
        if dry: continue
        D.NAME, D.OUT = name, f"{D.ROOT}/out-{name}"
        D.LOG = open(f"{D.ROOT}/logs/{name}.log", "a")
        t1 = time.time()
        if pid in live: D.rp.terminate(pid); D.log(f"RECOVER: terminated orphaned {pid}")
        else: t1 = s.get("t1_hint", t1); D.log(f"RECOVER: {pid} already gone; stop time = recovery time unless t1_hint set (upper bound)")
        time.sleep(10)
        pods = D.gq("query { myself { pods { id } } }")["myself"]["pods"]
        bal1 = D.balance()["clientBalance"]; cost = s["rate"] * (t1 - s["t0"]) / 3600
        row = "\t".join(str(x) for x in [name, pid, D.GPU, s["rate"], time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(s["t0"])),
              time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(t1)), f"{s['bal0']:.3f}", f"{bal1:.3f}", f"{cost:.3f}",
              "headext cycle-6 RECOVERED after lost driver (hx_recover.py); outputs = box copy at loss; failure:True"])
        D.vps(f"echo {D.shlex.quote(row)} >> {D.LEDGER}")
        res = {"pod": pid, "recovered": True, "cost": cost, "bal0": s["bal0"], "bal1": bal1, "pod_list_after": pods, "t0": s["t0"], "t1": t1,
               "cumulative": D.SPENT_BEFORE_LEDGER + D.ledger_spent()}
        json.dump(res, open(f"{D.ROOT}/logs/{name}.result.json", "w"), indent=1)
        D.log(f"RECOVER DONE {name} cost=${cost:.3f} pods_after={pods} cumulative=${res['cumulative']:.3f}")
        D.arch()


if __name__ == "__main__":
    main()
