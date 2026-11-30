#!/bin/bash
# usage: speed_off.sh TAG URL START LEN
AUTH=(); [ -n "$HF_TOKEN" ] && AUTH=(-H "Authorization: Bearer $HF_TOKEN")
t0=$(date +%s.%N); r=$(curl -sL --max-time 150 "${AUTH[@]}" -r $3-$(($3+$4-1)) -o /dev/null -w "%{size_download} %{http_code}" "$2"); t1=$(date +%s.%N)
python3 -c "b,c='$r'.split();s=$t1-$t0;print('$1 off_GB',$3/1e9,'bytes',b,'code',c,'secs',round(s,1),'MB/s',round(int(b)/s/1e6,1))"
