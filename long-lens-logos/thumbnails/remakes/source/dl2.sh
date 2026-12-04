#!/bin/bash
# usage: name|File title|origwidth
while IFS='|' read -r n t w; do
  [ -s photo-dl/$n.jpg ] && continue
  f="${t#File:}"; f="${f// /_}"
  h=$(printf '%s' "$f" | md5sum | cut -c1-32); a=${h:0:1}; ab=${h:0:2}
  enc=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$f")
  if [ "$w" -gt 1920 ]; then url="https://upload.wikimedia.org/wikipedia/commons/thumb/$a/$ab/$enc/1920px-$enc"; else url="https://upload.wikimedia.org/wikipedia/commons/$a/$ab/$enc"; fi
  for i in 1 2 3 4; do
    code=$(curl -sS -o photo-dl/$n.jpg -w "%{http_code}" -A "thumbnail-example/1.0 (generic client)" "$url")
    [ "$code" = "200" ] && break; rm -f photo-dl/$n.jpg; sleep $((i*10))
  done
  echo "$n $code $(stat -c%s photo-dl/$n.jpg 2>/dev/null)"; sleep 3
done <<LIST
bukele|File:Presidente Bukele.jpg|1422
LIST
