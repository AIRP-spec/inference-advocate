# Justin's G3 rerun answer, recorded verbatim with time and card id (Amendment 1 / R-21 record form; R-34 instruction 2)

Time: 12:34 PM NPT on 2026-11-30 (2026-11-30T06:49Z posting; PR #35 comment 7271056179 records it as 2026-11-30 12:34 NPT), card id t252s1611.

Question it answered:
  Zimmer's stop comment "STOP: G3 attempt 1, the host never started" (PR #35 comment 7270897914, commit `3886355`): G3 attempt 1 (pod `sd5mrdidr8eq7g`) showed RUNNING with no runtime and no ports for 8 minutes, was terminated 1.3 minutes after the driver failure, cost $0.388, and nothing ran in it. Declaration section 7 makes a pod failure a stop and report; the rerun is Justin's decision.

Justin's words, as he wrote them: "Rerun G3 with the same spec and $3.53 cap after a fresh pre-pod check, then continue in the declared order."

Scope as he stated it: G3 rerun with the same spec (slot spec v10-9 as pinned) and the $3.53 cap (Amendment 2), after a fresh pre-pod check, then continue in the declared order. He stated no further scope. Per the declaration and R-34 item 6, the rerun is attempt 2 (`hx-c6-g3-2`) only; a second host-start failure is a stop and report with no attempt 3 until a ruling.

Reviewer check line: R-34 (comment 7271680681) item 6: the rerun fits the signed declaration and the restated envelope (at most $82.42, tightest balance check $22.28).
