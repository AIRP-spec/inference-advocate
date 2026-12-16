#!/bin/bash
# R-52 instruction 2: box -> VPS archive of s113 at $0 (after the copy pod terminated). No deletion anywhere.
set -u
D=/workspace/headext-train/hx-t22/out/hx-s113
VD=/root/primitives-evaluator/headext-20261102/train-hx-t22/hx-s113
VPS="ssh -p 2060 -i /home/box/.ssh/nepal_vps_servetus -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -o ConnectTimeout=20 root@203.134.250.85"
SC="scp -P 2060 -i /home/box/.ssh/nepal_vps_servetus -o StrictHostKeyChecking=no -o ConnectTimeout=20"
echo "START $(date -u +%FT%TZ)"
if $VPS "test -e $VD"; then echo "VPS target exists; not overwriting"; exit 2; fi
$VPS "mkdir -p $VD" && echo "mkdir -p $VD rc=$?"
cd $D && tar cf - --exclude=./keep . | $VPS "cd $VD && tar xf -"; echo "tar (everything except keep/, with SHA256SUMS) rc=${PIPESTATUS[*]}"
cd $D && tar cf - keep SHA256SUMS.weights | $VPS "cd $VD && tar xf -"; echo "tar (keep/ with SHA256SUMS.weights) rc=${PIPESTATUS[*]}"
$SC /workspace/hx-t22-s113-copy/MANIFEST-hx-s113.sha256 root@203.134.250.85:/tmp/r52-MANIFEST-hx-s113.sha256 && echo "manifest copied to VPS /tmp rc=$?"
$VPS "cd $VD && echo SHA256SUMS_lines=\$(wc -l < SHA256SUMS) SHA256SUMS.weights_lines=\$(wc -l < SHA256SUMS.weights); \
  o1=\$(sha256sum -c SHA256SUMS); echo \"SUMS: ok=\$(echo \"\$o1\" | grep -c ': OK\$') bad=\$(echo \"\$o1\" | grep -vc ': OK\$')\"; sha256sum -c --quiet SHA256SUMS && echo SUMS_QUIET_PASS || echo SUMS_QUIET_FAIL; \
  o2=\$(sha256sum -c SHA256SUMS.weights); echo \"WEIGHTS: ok=\$(echo \"\$o2\" | grep -c ': OK\$') bad=\$(echo \"\$o2\" | grep -vc ': OK\$')\"; sha256sum -c --quiet SHA256SUMS.weights && echo WEIGHTS_QUIET_PASS || echo WEIGHTS_QUIET_FAIL; \
  echo MANIFEST_lines=\$(wc -l < /tmp/r52-MANIFEST-hx-s113.sha256) manifest_sha=\$(sha256sum /tmp/r52-MANIFEST-hx-s113.sha256 | cut -c1-64); \
  o3=\$(sha256sum -c /tmp/r52-MANIFEST-hx-s113.sha256); echo \"MANIFEST: ok=\$(echo \"\$o3\" | grep -c ': OK\$') bad=\$(echo \"\$o3\" | grep -vc ': OK\$')\"; sha256sum -c --quiet /tmp/r52-MANIFEST-hx-s113.sha256 && echo MANIFEST_QUIET_PASS || echo MANIFEST_QUIET_FAIL; \
  echo files_on_vps=\$(find $VD -type f | wc -l); du -sb $VD; ls -la $VD"
echo "END $(date -u +%FT%TZ)"
