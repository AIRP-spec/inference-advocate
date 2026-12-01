# Box restart of 2026-11-30 (fourth unexplained boot): readings, R-32 instruction 2 / R-33 instruction 3

Read read-only on the box at 2026-11-30 06:23:43Z (11:08 NPT), while pod hl6x5kqnxupdaa was still being archived. Read late: the R-32 instruction
asked for it before attempt 3; it was not done then (Zimmer's miss, recorded in the weekly).

- `/proc/uptime`: `4486.14 32993.93` (up 4486.14 s = 74.8 min).
- Computed boot time: 06:23:43Z minus 4486 s = **05:08:52Z** (10:53:52 NPT). The driver and orphan records put the loss of the attempt-2 driver at about 05:06Z (last write to `hx-c6-g1-2.log` 05:06; R-32 said about 05:06Z); the uptime figure is about 2.9 min later, so the readings agree within the granularity the box gives.
- cgroup (cgroup v2, `/proc/self/cgroup` = `0::/agent`; the root `memory.max` and `memory.current` files do not exist at `/sys/fs/cgroup/`; the v1 paths do not exist):
  `/sys/fs/cgroup/agent/memory.max` = `max` (no limit set at this level); `memory.current` = 13,209,931,776 B (includes page cache);
  `memory.peak` = 15,460,028,416 B since this boot; `memory.events`: low 0, high 0, max 0, oom 0, oom_kill 0, oom_group_kill 0.
- `free -b`: total 16,779,689,984 B, used 2,304,950,272, buff/cache 12,297,420,800, available 14,474,739,712.
- Reading: no cgroup limit and no OOM kill is recorded in this cgroup since this boot. Peak 15.46 GB against 16.78 GB machine total, mostly page cache, is
  close to the ceiling but is not a cause. These are readings of the boot that **followed** the restart, so they cannot show what ended the previous one.
  The box is a container (`systemd-detect-virt` container-other) with no journal or `last`. Cause stays unexplained.

Unexplained box boots (with the three earlier ones): 2026-11-23 03:27:19Z; 2026-11-23 04:13:20Z; 2026-11-29 18:53Z; **2026-11-30 05:08:52Z** (about 05:06Z by the driver).
