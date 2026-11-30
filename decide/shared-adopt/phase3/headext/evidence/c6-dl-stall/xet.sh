#!/bin/bash
export HF_HOME=/tmp/hfdiag HF_HUB_ENABLE_HF_TRANSFER=1 HF_XET_HIGH_PERFORMANCE=1
rm -rf /tmp/hfdiag; t0=$(date +%s)
timeout 60 hf download mistralai/Mistral-Small-3.2-24B-Instruct-2506 --revision 95a6d26c4bfb886c58daf9d3f7332c857cb27b43 --include consolidated.safetensors > xet.dl.log 2>&1 &
for i in 1 2 3 4 5 6; do sleep 10; echo "t+$(( $(date +%s)-t0 ))s bytes $(du -sb /tmp/hfdiag 2>/dev/null | cut -f1) avail_G $(df -BG --output=avail /tmp | tail -1)"; done
wait; echo "end t+$(( $(date +%s)-t0 ))s bytes $(du -sb /tmp/hfdiag | cut -f1)"; du -sb /tmp/hfdiag/hub /tmp/hfdiag/xet 2>/dev/null
rm -rf /tmp/hfdiag; echo cleaned
