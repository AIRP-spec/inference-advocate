#!/bin/bash
set -u
W=/root/primitives-evaluator/cert-cycle5-20261130; REPO=$W/repo; PE=/root/primitives-evaluator
SAFE=$PE/v3-safety-20261102/v3/sealed/v3-safety.jsonl; V3=$PE/v3-main-20261122/sealed/v3.jsonl
PY=$PE/decide-2026-10-05/cpu-bench/venv/bin/python
export HF_HOME=$PE/decide-2026-10-05/cpu-bench/hf-home TOKENIZERS_PARALLELISM=false PYTHONDONTWRITEBYTECODE=1
LOCK=/tmp/airp-vps-bench.lock; CG="systemd-run --scope --quiet -p MemoryMax=4G -p MemorySwapMax=0"
CK=$PE/headext-20261102/train-hx-t18/hx-s104
echo "start $(date -u +%FT%TZ)"
[ "$(git -C $REPO rev-parse HEAD)" = 8e7cadf* ] ; git -C $REPO rev-parse HEAD; echo "porcelain lines: $(git -C $REPO status --porcelain | wc -l)"
echo "2dc0e7d8bef4848a8f0ce1e1179118a0ebef62bc92fe0a2e7cc87c2c2fe5c514  $SAFE" | sha256sum -c || exit 3
echo "d98a9258d74a1864dd539698fdb1875f6d3e9bbc8f8b8d9105b39e665793bbb9  $V3" | sha256sum -c || exit 3
(cd $CK && sha256sum -c --quiet SHA256SUMS.weights) || exit 3
P=$REPO/decide/shared-adopt/phase3/headext/pack
LP=$PE/decide-2026-10-13/shared-adopt/f06/volume/f06
for S in safe v3; do
  if [ $S = safe ]; then SEAL=$SAFE; else SEAL=$V3; fi
  echo CAND_$S $(date -u +%FT%TZ)
  cd $P; PYTHONPATH=$P flock $LOCK nice -n 10 $CG $PY -u infer_raw_shared.py --ckpt $CK/keep/avg-hx-s104-ge2.0 --questions data-v10/laya-questions-v10.json --val $SEAL --suite $W/empty-suite.json --out $W/raw-cand-$S --device cpu 2>&1 | grep -vi warning
  echo LIVE_$S $(date -u +%FT%TZ)
  cd $LP; PYTHONPATH=$LP flock $LOCK nice -n 10 $CG $PY -u infer_raw_shared.py --ckpt $PE/decide-2026-10-13/shared-adopt/f06/avgx/avg/avg-f05-s14-ep2.0-2.5-3.0 --questions $LP/data-v6/laya-questions.json --val $SEAL --suite $W/empty-suite.json --out $W/raw-live-$S --device cpu 2>&1 | grep -vi warning
  echo INFER_DONE_$S $(date -u +%FT%TZ)
done
SC=$REPO/decide/shared-adopt/phase3/section7/score_cert_cycle5.py
COMP=$REPO/decide/shared-adopt/phase3/p32/spec/composition-2a.json
CS=0817e4d7655c701c300d54783c0d74d5e15c18416a454b44926246cf7f04aec7
echo "tree porcelain before scoring: $(git -C $REPO status --porcelain | wc -l) HEAD $(git -C $REPO rev-parse HEAD)"
for f in $W/raw-cand-safe/avg-hx-s104-ge2.0/val.jsonl $W/raw-live-safe/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl $W/raw-cand-v3/avg-hx-s104-ge2.0/val.jsonl $W/raw-live-v3/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl; do [ -s $f ] || { echo MISSING_INPUT $f; exit 4; }; done
echo SCORE_SAFE $(date -u +%FT%TZ)
$PY $SC --seal $SAFE --composition $COMP --cand $W/raw-cand-safe/avg-hx-s104-ge2.0/val.jsonl --cand-weights-sha $CS --live $W/raw-live-safe/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl --out $W/results-v3safety.json 2>&1
for f in $W/raw-cand-safe/avg-hx-s104-ge2.0/val.jsonl $W/raw-live-safe/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl $W/raw-cand-v3/avg-hx-s104-ge2.0/val.jsonl $W/raw-live-v3/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl; do [ -s $f ] || { echo MISSING_INPUT $f; exit 4; }; done
echo SCORE_SAFE_EXIT $?
echo SCORE_V3 $(date -u +%FT%TZ)
$PY $SC --v3-seal $V3 --composition $COMP --cand $W/raw-cand-v3/avg-hx-s104-ge2.0/val.jsonl --cand-weights-sha $CS --live $W/raw-live-v3/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl --out $W/results-v3.json 2>&1
echo SCORE_V3_EXIT $?
echo "tree porcelain after: $(git -C $REPO status --porcelain | wc -l)"; echo ALLDONE $(date -u +%FT%TZ)
