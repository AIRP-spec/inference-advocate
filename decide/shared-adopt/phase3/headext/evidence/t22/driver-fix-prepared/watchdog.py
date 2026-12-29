"""Box-side hard watchdog: terminate the pod at the deadline (epoch) no matter what.
hx-t22 (2026-12-01): the box appears to have been paused from ~13:09Z to ~22:33Z; this watchdog logged no deadline line.
Pause-robust form: every poll is timestamped; a gap between polls much longer than the sleep is logged as BOX PAUSED/RESUMED;
on wake past the deadline the pod is terminated at once (the loop condition already does this; it is now logged explicitly);
poll errors carry a timestamp."""
import sys, time
sys.path.insert(0, "/workspace/airp/decide/step4/scripts")
import rp
pid, deadline = sys.argv[1], float(sys.argv[2])
POLL_S, PAUSE_GAP_S = 30, 120


def ts(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


print(ts(), "watchdog for", pid, "until", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(deadline)), flush=True)
last = time.time()
while time.time() < deadline:
    time.sleep(POLL_S)
    now = time.time()
    if now - last > PAUSE_GAP_S:
        print(ts(), f"BOX PAUSED/RESUMED: {now - last:.0f} s between polls (expected ~{POLL_S} s)", flush=True)
        if now >= deadline:
            print(ts(), f"WOKE PAST DEADLINE by {now - deadline:.0f} s; terminating now", flush=True)
    last = now
    if now >= deadline: break
    try:
        gone = not any(p["id"] == pid for p in rp.pods())
    except Exception as e:
        print(ts(), "poll error", repr(e)[:200], flush=True); gone = False
    now = time.time()   # a pause during the poll itself shows up here
    if now - last > PAUSE_GAP_S:
        print(ts(), f"BOX PAUSED/RESUMED: {now - last:.0f} s during a poll (expected seconds)", flush=True)
        if now >= deadline:
            print(ts(), f"WOKE PAST DEADLINE by {now - deadline:.0f} s; terminating now", flush=True)
    last = now
    if gone:
        print(ts(), "pod gone; watchdog exits", flush=True); sys.exit(0)
for i in range(10):
    try:
        print(ts(), "DEADLINE: terminating", pid, rp.terminate(pid), flush=True); break
    except Exception as e:
        print(ts(), "terminate error", repr(e)[:200], flush=True); time.sleep(15)
