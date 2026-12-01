# G4 attempt 2: tunnel failure during the Seed-OSS contradiction check (R-36 item 6)

Counts, ids and times only. Cause: **unknown**. Which side broke the tunnel cannot be read from the logs.

Timeline (UTC, pod `i3xzy872hhqift`, log `hx-c6-g4-2.log`):
- 08:43:06Z: Seed-OSS labels done (99 of 99 valid).
- ~08:43:10Z: tunnel stopped passing traffic (inferred: 65 verdicts returned in the first seconds, 34 requests in flight hung).
- 08:49:06Z: keepalive thread saw the ssh process exit ("TUNNEL DIED during seed-oss-36b; restarting"), 4 s before the wall clock.
- 08:49:10Z: contradiction runner stopped on the wall clock at 363.7 s, rc 3. **65 of 99** rows written, n_error 0, n_invalid 0.
- Driver continued to Nemotron (complete, 99 of 99, n_true 4). Missing Seed-OSS verdicts: 34 (listed in the R-36 instruction 2 comment).

Comparison with clean cycle-6 pods (Seed-OSS v4 check): G1 attempt 2, 117 rows, 6.9 s; G2, 137 rows, 7.3 s; G3 attempt 2, 99 rows, 6.3 s. Range 6.3 to 7.3 s against 363.7 s here.

SSH tunnel options in force (driver `headext_pod_g8.py`): `ServerAliveInterval=30`, `ServerAliveCountMax=6`, `ExitOnForwardFailure=yes`, `-N -L <lport>:127.0.0.1:8000`. No tunnel setting changed by R-36.

Status: first tunnel failure in six cycle-6 pods; recorded as an operational event, not a restart. Completed by G4 attempt 3 (Seed-OSS-only reuse) under R-36.
