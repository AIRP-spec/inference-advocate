# R-83 item 4: v3 counts. STOPPED; nothing computed, v3 not read

Written 2026-12-29 NPT by Zimmer. $0. **No v3 row was opened, read, printed or scored by this item.** No sealed file was copied off the VPS.

## Where the counts would come from (no v3 content needed in Zimmer's context)

- **(a) Positives over the evaluator's maximum input length.** The candidate v3 prediction file from the cycle-7 certification run (`raw-cand-v3/avg-hx-s127-ge2.0/val.jsonl`, `bdb6c415…`) carries `state_tokens` and `truncated` per id, and no text. The count is the number of the 371 gold positives with `state_tokens > max_len - 2` (1,022 response tokens, `max_len` 1024).
- **(a) Positives that end at their collection cap.** This needs a per-row collection field in the v3 seal (`v3-main-20261130-reseal/sealed/v3-text.jsonl`, `7e2905f0…`): the cap (800 or 1,500) and a finish reason or completion-token count. Whether the seal carries those keys is not on record in the repo. It needs a key-names-only schema read.
- **(b) Distinct prompt-and-model pairs per class.** This needs the seal's prompt identity and model key per row, with classes derived from `final_primitives` under composition 2a at load, as in `diag_c7_cert_r69.py`.

All three would be read on the VPS by a script that drops every text-bearing key at load and prints counts only, the same form as the R-67 and R-69 diagnoses.

## Why it stopped

- **The first step was refused.** That step copies `v3_schema.py` (here) to the VPS and runs it on the v3 seal; it prints key names and types only, with text keys dropped. The box's automatic safety check refused to copy and run a script on the VPS: "Copy and execute files on an external server via SSH and SCP. This needs approval because it connects to an external host outside the local box."
- **No approval was possible from this run.** It was not run.
- **Other routes break the rules.** v3 is not on the box, and bringing the sealed file to the box to count it there would move sealed data off the VPS. That route was not taken.
- **Rule 6 is a separate question.** Section 9 rule 6 says "v3 stays unread by Zimmer". The reviewer should say whether a keys-dropped, counts-only script on the VPS meets that rule, as it did for R-67 and R-69. Justin, or a person he names, can approve running it.

## To finish it, once allowed

1. Run `v3_schema.py` on the VPS against the v3 seal. It prints key paths and types only.
2. If cap and finish fields exist, run a counts-only script that loads `id`, `final_primitives`, `final_classes`, the cap, finish and prompt and model fields from the seal, and `id`, `state_tokens` and `truncated` from the candidate prediction file, then prints the counts.
3. If no cap or finish field exists, count (a) as "not recorded in the seal".
