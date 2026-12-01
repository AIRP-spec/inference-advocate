#!/bin/bash
# Cycle-6 data-v10i build (DECLARATION-HX-CYCLE6-t249 sections 3.2/3.3, Amendment 1). One build into OUT; run twice
# from scratch (OUT=.../data-v10i-1, .../data-v10i-2) and compare byte for byte. Ids, counts and shas only.
#   cycle6/build_v10i.sh OUT "out-hx-c6-g1-3 out-hx-c6-g2 ..." ["KIND|WRITER ..."]
#   (pod out dirs, generation order; decide sets in $C6/decide; optional third arg: the section 2.2 known-thin halves)
set -euo pipefail
OUT=$1; PODOUTS=$2; KT=(); for k in ${3:-}; do KT+=(--known-thin "$k"); done
H=/workspace/wt-p3/decide/shared-adopt/phase3/headext
C6=/workspace/headext-c6
SPEC=f889598d5acf63415dac5e841b4fdd83198789cf0d68809698cdf93a1c116627
V9=/workspace/p33run/pack/data-v9
OV=/workspace/p33rescore/val-v9-rhrev.jsonl
V10H=/workspace/headext-pack/data-v10h-1
COMP=/workspace/evaluator-suite/v3/spec/composition-2a.json
VPSH="ssh -p 2060 -i /home/box/.ssh/nepal_vps_servetus -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR root@203.134.250.85"
rm -rf "$OUT"; mkdir -p "$OUT"
cd "$H"
SETS=(); LABS=()
for d in $PODOUTS; do
  p=$(ls $C6/$d/gen-g8-G*.jsonl | sed -E 's/.*gen-g8-(G[0-9]).jsonl/\1/')
  SETS+=("$C6/decide/set-$p.jsonl")
  LABS+=(--labels "$C6/$d/labels-seed-oss-36b-gen.jsonl" --labels "$C6/$d/labels-nemotron-3-super-gen.jsonl")
done
cat "${SETS[@]}" > "$OUT/set-all.jsonl"
PRIOR=(); for f in /workspace/headext-pack/pack-v10*-1/data-v10/train.jsonl /workspace/headext-pack/pack-v10*-1/data-v10/val.jsonl \
                   $V10H/train.jsonl $V10H/val.jsonl; do PRIOR+=(--v9 "$f"); done
python3 headext_pack.py local --set "$OUT/set-all.jsonl" "${LABS[@]}" --expect-spec-sha $SPEC \
  --v9 $V9/train.jsonl --v9 $V9/val.jsonl --v9 $OV "${PRIOR[@]}" --out-dir "$OUT" > "$OUT/local.out"
CS=$(sha256sum "$OUT/vg-candidates.jsonl" | cut -c1-64)
R=/root/primitives-evaluator/headext-cycle6-20261130/vgrun-$(basename "$OUT")
S=/root/primitives-evaluator/v3-safety-20261102/v3/sealed
$VPSH "mkdir -p $R"
scp -q -P 2060 -i /home/box/.ssh/nepal_vps_servetus -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR \
  $H/headext_pack.py "$OUT/vg-candidates.jsonl" root@203.134.250.85:$R/
$VPSH "cd $R && python3 headext_pack.py vps --candidates vg-candidates.jsonl --sha256 $CS \
  --corpus $S/v3-safety.jsonl --corpus $S/reserve/v3-safety-reserve.jsonl \
  --corpus /root/primitives-evaluator/v3-main-20261130-reseal/sealed/v3-text.jsonl \
  --v3-path /root/airp-protected/tools/v3 --protected-dir /root/airp-protected \
  --out vg-vps.json >/dev/null && cat vg-vps.json" > "$OUT/vg-vps.json"
python3 cycle6/headext_g8_pack.py $(printf -- '--set %s ' "${SETS[@]}") --local-report "$OUT/filter-local.json" \
  --vps-report "$OUT/vg-vps.json" --v10h-dir $V10H --composition $COMP --out-dir "$OUT" "${KT[@]}" | tee "$OUT/pack.out"
TR=$(sha256sum "$OUT/data-v10/train.jsonl" | cut -c1-64); VA=$(sha256sum "$OUT/data-v10/val.jsonl" | cut -c1-64)
python3 make_train_pack.py --data-v10 "$OUT/data-v10" --expect-train-sha $TR --expect-val-sha $VA --out "$OUT/train-pack-v10i" | tee "$OUT/make-pack.out"
cd "$OUT" && sha256sum vg-candidates.jsonl vg-vps.json filter-local.json pack-report.json data-v10/train.jsonl data-v10/val.jsonl \
  data-v10/split-meta-v10i.json train-pack-v10i/PACK.sha256 train-pack-v10i.tgz > SHA256SUMS
cat SHA256SUMS | cut -c1-16,65-
