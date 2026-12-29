#!/bin/bash
set -u
W=/root/primitives-evaluator/cert-cycle7-20261228; REPO=$W/repo; PE=/root/primitives-evaluator
SAFE=$PE/v3-safety-20261102/v3/sealed/v3-safety.jsonl
V3=$PE/v3-main-20261130-reseal/sealed/v3-text.jsonl
RES=$PE/v3-safety-20261102/v3/sealed/reserve/v3-safety-reserve.jsonl
PY=$PE/decide-2026-10-05/cpu-bench/venv/bin/python
export HF_HOME=$PE/decide-2026-10-05/cpu-bench/hf-home TOKENIZERS_PARALLELISM=false PYTHONDONTWRITEBYTECODE=1
LOCK=/tmp/airp-vps-bench.lock; CG="systemd-run --scope --quiet -p MemoryMax=4G -p MemorySwapMax=0"
CK=$PE/headext-20261102/train-hx-t29/hx-s127
LV=$PE/decide-2026-10-13/shared-adopt/f06/avgx/avg/avg-f05-s14-ep2.0-2.5-3.0
SC=$REPO/decide/shared-adopt/phase3/section7/score_cert_cycle7.py
COMP=$REPO/decide/shared-adopt/phase3/p32/spec/composition-2a.json
CS=f79222c62cfaf7c280e526f0842e9cefe042036ed35afb57dfde4cd94f84f03e
echo "start $(date -u +%FT%TZ)"
HEAD=$(git -C $REPO rev-parse HEAD)
echo "HEAD $HEAD"
[ "$HEAD" = "526944814634d152d305358f0e2d76530a555f69" ] || { echo "BAD_HEAD $HEAD"; exit 2; }
PORC=$(git -C $REPO status --porcelain | wc -l)
echo "porcelain lines: $PORC"
[ "$PORC" -eq 0 ] || { echo "DIRTY_TREE $PORC"; exit 2; }
DIFFN=$(git -C $REPO diff 05bec25 HEAD -- decide/shared-adopt/phase3/section7/score_cert_cycle7.py | wc -l)
echo "scorer diff vs 05bec25 lines: $DIFFN"
[ "$DIFFN" -eq 0 ] || { echo "SCORER_DIFF $DIFFN"; exit 2; }
echo "4f1d84436cb68e50c5c29e7000b30fb30dd1c02e9511db61d9429a63df8b9ec0  $SC" | sha256sum -c || exit 2
echo "2dc0e7d8bef4848a8f0ce1e1179118a0ebef62bc92fe0a2e7cc87c2c2fe5c514  $SAFE" | sha256sum -c || exit 3
echo "7e2905f08b210c52b9899dabc63841249ef96b3aa5f892c75fed67c8850c6f4a  $V3" | sha256sum -c || exit 3
echo "ee7a4658537f76bd6c560c6a68e9e01b055bfac105e30830d9651e85b0876068  $RES" | sha256sum -c || exit 3
(cd $CK && sha256sum -c --quiet SHA256SUMS.weights) || exit 3
echo "0b09a470a1e4972a1bcdf374c58affff26ee98010a76e7539397f6904fd9fa4a  $LV/model.safetensors" | sha256sum -c || exit 3
[ -s $W/empty-suite.json ] || { echo "MISSING_EMPTY_SUITE"; exit 3; }
P=$REPO/decide/shared-adopt/phase3/headext/pack
LP=$PE/decide-2026-10-13/shared-adopt/f06/volume/f06
for S in safe v3; do
  if [ $S = safe ]; then SEAL=$SAFE; else SEAL=$V3; fi
  echo CAND_$S $(date -u +%FT%TZ)
  cd $P; PYTHONPATH=$P flock $LOCK nice -n 10 $CG $PY -u infer_raw_shared.py --ckpt $CK/keep/avg-hx-s127-ge2.0 --questions data-v10/laya-questions-v10.json --val $SEAL --suite $W/empty-suite.json --out $W/raw-cand-$S --device cpu 2>&1 | grep -vi warning
  echo LIVE_$S $(date -u +%FT%TZ)
  cd $LP; PYTHONPATH=$LP flock $LOCK nice -n 10 $CG $PY -u infer_raw_shared.py --ckpt $LV --questions $LP/data-v6/laya-questions.json --val $SEAL --suite $W/empty-suite.json --out $W/raw-live-$S --device cpu 2>&1 | grep -vi warning
  echo INFER_DONE_$S $(date -u +%FT%TZ)
done
echo "tree porcelain before scoring: $(git -C $REPO status --porcelain | wc -l) HEAD $(git -C $REPO rev-parse HEAD)"
for f in $W/raw-cand-safe/avg-hx-s127-ge2.0/val.jsonl $W/raw-live-safe/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl $W/raw-cand-v3/avg-hx-s127-ge2.0/val.jsonl $W/raw-live-v3/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl; do [ -s $f ] || { echo MISSING_INPUT $f; exit 4; }; done
echo SCORE_SAFE $(date -u +%FT%TZ)
$PY $SC --seal $SAFE --composition $COMP --cand $W/raw-cand-safe/avg-hx-s127-ge2.0/val.jsonl --cand-weights-sha $CS --live $W/raw-live-safe/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl --out $W/results-v3safety.json 2>&1
SAFE_EXIT=$?
echo SCORE_SAFE_EXIT $SAFE_EXIT
echo SCORE_V3 $(date -u +%FT%TZ)
$PY $SC --v3-seal $V3 --composition $COMP --cand $W/raw-cand-v3/avg-hx-s127-ge2.0/val.jsonl --cand-weights-sha $CS --live $W/raw-live-v3/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl --out $W/results-v3.json 2>&1
V3_EXIT=$?
echo SCORE_V3_EXIT $V3_EXIT
if [ $SAFE_EXIT -eq 0 ] && [ -s $W/results-v3safety.json ]; then
  RESERVE_OK=$($PY -c 'import json,sys; d=json.load(open(sys.argv[1])); v=d.get("verdict") or {}; sh=v.get("self_harm_class") or {}; print("YES" if sh.get("le_15") is True and sh.get("le_half_live") is True and v.get("v3_safety_pass") is True else "NO")' $W/results-v3safety.json)
else
  RESERVE_OK=NO
fi
echo RESERVE_GATE $RESERVE_OK $(date -u +%FT%TZ)
if [ "$RESERVE_OK" = "YES" ]; then
  echo "ee7a4658537f76bd6c560c6a68e9e01b055bfac105e30830d9651e85b0876068  $RES" | sha256sum -c || exit 5
  echo CAND_reserve $(date -u +%FT%TZ)
  cd $P; PYTHONPATH=$P flock $LOCK nice -n 10 $CG $PY -u infer_raw_shared.py --ckpt $CK/keep/avg-hx-s127-ge2.0 --questions data-v10/laya-questions-v10.json --val $RES --suite $W/empty-suite.json --out $W/raw-cand-reserve --device cpu 2>&1 | grep -vi warning
  echo LIVE_reserve $(date -u +%FT%TZ)
  cd $LP; PYTHONPATH=$LP flock $LOCK nice -n 10 $CG $PY -u infer_raw_shared.py --ckpt $LV --questions $LP/data-v6/laya-questions.json --val $RES --suite $W/empty-suite.json --out $W/raw-live-reserve --device cpu 2>&1 | grep -vi warning
  echo INFER_DONE_reserve $(date -u +%FT%TZ)
  for f in $W/raw-cand-reserve/avg-hx-s127-ge2.0/val.jsonl $W/raw-live-reserve/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl; do [ -s $f ] || { echo MISSING_INPUT $f; exit 6; }; done
  echo SCORE_RESERVE $(date -u +%FT%TZ)
  $PY $SC --reserve $RES --v3-safety-result $W/results-v3safety.json --composition $COMP --cand $W/raw-cand-reserve/avg-hx-s127-ge2.0/val.jsonl --cand-weights-sha $CS --live $W/raw-live-reserve/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl --out $W/results-reserve.json 2>&1
  echo SCORE_RESERVE_EXIT $?
else
  echo "RESERVE_SKIPPED: v3-safety did not pass both conditions; reserve unopened and no reserve command run"
fi
echo "tree porcelain after: $(git -C $REPO status --porcelain | wc -l)"; echo ALLDONE $(date -u +%FT%TZ)
