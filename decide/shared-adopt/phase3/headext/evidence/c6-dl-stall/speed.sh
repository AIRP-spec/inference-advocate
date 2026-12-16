#!/bin/bash
# usage: speed.sh TAG URL RANGE_END PARALLEL   (writes to /dev/null; prints bytes, secs, MB/s)
TAG=$1; U=$2; END=$3; P=${4:-1}; AUTH=()
[ -n "$HF_TOKEN" ] && AUTH=(-H "Authorization: Bearer $HF_TOKEN")
t0=$(date +%s.%N); chunk=$(( (END+1)/P )); pids=()
for i in $(seq 0 $((P-1))); do a=$((i*chunk)); b=$((a+chunk-1))
  curl -sL --max-time 150 "${AUTH[@]}" -r $a-$b -o /dev/null -w "%{size_download} %{http_code} %{url_effective}\n" "$U" > part.$TAG.$i 2>&1 & pids+=($!); done
wait "${pids[@]}"; t1=$(date +%s.%N)
bytes=$(cat part.$TAG.* | awk '{s+=$1} END{print s}'); codes=$(cat part.$TAG.* | awk '{print $2}' | sort | uniq -c | tr '\n' ' ')
host=$(head -1 part.$TAG.0 | awk '{print $3}' | sed -E 's#https://([^/]+)/.*#\1#')
python3 -c "b=$bytes;s=$t1-$t0;print('$TAG bytes',b,'secs',round(s,1),'MB/s',round(b/s/1e6,1),'codes','$codes','host','$host')"
rm -f part.$TAG.*
