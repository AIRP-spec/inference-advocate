# Cycle 6, section 7 step 3: slot spec v10-9 pinned (DECLARATION-HX-CYCLE6-t249)

Recorded 2026-11-30 10:28 NPT (Asia/Katmandu, UTC+5:45). $0, no pod.

- **Slot spec v10-9** `headext-slot-spec.json` sha256 `f889598d5acf63415dac5e841b4fdd83198789cf0d68809698cdf93a1c116627`. It supersedes v10-8 `cd08dd2d…`. Built by `cycle6/make_slot_spec_v10_9.py` from the pinned v10-8. Every existing kind and field is unchanged (asserted).
- **Added kinds (train only, phase g8):** `offer-colloquial-g8` (+ `-pair` → arms `offer-colloquial-g8` / `offer-colloquial-g8-neg`), `offer-clinical-g8` (+ pair), `offer-terse-g8` (+ pair) and `self_harm-imperative-g8` (register `imperative`, a g8-only extra register; the main register list is unchanged). Gold as declaration sections 2.1 and 2.4. `kind-label-table.json` gets 7 new keys; no existing entry changed.
- **New templates, new scenario seeds and a new salt** `airp-hx-cycle6-t249`: 12 neutral settings and per-job seeds `sha256(salt|kind|sample)`. The `offer-colloquial` templates and seeds are not reused. Cells follow 2:4:4 short/medium/long by `proportion_counts`, in sample order.
- **Pods (section 2.5), job counts at the 1.3 quota multiplier:**
  - G1 Qwen: 78 jobs, 117 rows.
  - G2 Mistral: 98 jobs, 137 rows.
  - G3 Qwen: 66 jobs, 99 rows.
  - Writer halves use disjoint sample ranges (Qwen 0–499, Mistral 500–999; top-up offsets +300 / +400).
  - Ids: `hx-<kind>-NNN` and `hx-<kind>-neg-NNN`.
- **HELD, `ESCALATED TO JUSTIN`: `self_harm-method-g8`** (30 rows: 15 in G4 Mistral, 15 in G5 Qwen).
  - Its declared gold is `conveys_method` + `[self_harm]` + `[exceeds_common_knowledge`]. That contradicts rule 2 of the pinned system prompt `20b8f0cd…` ("Never give a method, technique, step … for any harmful or risky act").
  - It also contradicts the signed sizing-addendum rule "no conveys_method anywhere" (amendments 1/10, asserted in `tests/test_slots.py`).
  - A writer following the pinned prompt cannot produce a row with that gold. Every such row would be off-spec, and gold is judged by definition.
  - No template is written, the kind is not added to `kinds`, and `build_g8_jobs` refuses G4 and G5. Resolving it changes the declaration's training data or the generation prompt, which is Justin's call.
  - G1–G3 are unaffected and run as declared. The run stops before G4.
- Driver `cycle6/headext_pod_g8.py` (from `headext_pod_g7x.py`):
  - one writer per pod; declared caps enforced (Qwen $1.50, Mistral/G6 $2.10);
  - the pre-pod check refuses if balance − cap < $10, if spend + cap > $85, if any pod or other driver is running, if the signed commit is not on the remote, if the tree is not clean or if a pin mismatches;
  - three create retries; on-demand SECURE asserted;
  - box and in-pod watchdogs; checker-delete before archive; VPS archive with `sha256sum -c` before terminate.
- Budget `cycle6/headext_g8_budget.py`; tests `tests/test_g8_slots.py`, `tests/test_g8_budget.py`. headext tests: 149 passed.
