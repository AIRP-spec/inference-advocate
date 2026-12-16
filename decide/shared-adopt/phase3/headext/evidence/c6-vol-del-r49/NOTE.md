# c6-vol-del-r49: section 6.1 rules 1-2, R-49 instruction 2 ($0, no pod, nothing deleted by this step)
Authorization: Justin, 2026-11-30 09:14 NPT, as DECLARATION-HX-CYCLE6-t249.md section 6.1 records it (cycles 4 and 5 volume copies s90-s109 after a fresh VPS check).
Fresh `sha256sum -c` on the Nepal VPS (UTC 2026-12-01T11:23:34Z to 11:24:46Z) of SHA256SUMS and SHA256SUMS.weights in each of the 20 seed archives: every seed SHA256SUMS ok=29 bad=0 and SHA256SUMS.weights ok=14 bad=0. No archive or sum file missing. Counts only, no text.
`delete-list.txt`: the 20 verified entries, `/vol/<pod>/hx-s<seed>` as the table gives them. Not on the list: `/vol/hx-t19/hx-s109`, `/vol/hx-t17`. Passed to hx-t21 only via `--delete-list`; nothing deleted by hand; VPS archive and box copies untouched.
