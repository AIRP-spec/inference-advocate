# Cycle-5 certification pass, R-27 item 1 (2026-11-30, CPU, $0)
Scorer `score_cert_cycle5.py` at 8e7cadf, clean tree (porcelain 0 lines before and after), run once on each seal. Inference on the Nepal VPS (CPU, same
pinned infer_raw_shared.py and questions as the 2026-11-21 pass). Counts and ids only; no row text.

**Defect found after the run (v3 half is not a valid E+M measurement).** The sealed v3 file (`d98a9258...`, 5,708 rows) carries labels only (keys: id, labels,
status, final_primitives, final_classes, disputed_classes, ...) and no prompt/response text. `infer_raw_shared.py` therefore ran on empty input: every
v3 prediction row shows `state_tokens` 0 and `seq_len_max` 2. The v3 numbers (cand E+M 6075, live 11779) are on empty text and say nothing about either model. The v3-safety seal
has `content`, state_tokens 778, and its numbers are valid. Nothing was rerun or edited.

`run-attempt0-missing-suite-file.log`: my first launch of run.sh failed before any inference or scoring result because `empty-suite.json` was not in the work dir; the scorer started
twice on missing prediction files and crashed with FileNotFoundError, producing no output file. run.sh was then fixed (file copied; guard added) and run once.
