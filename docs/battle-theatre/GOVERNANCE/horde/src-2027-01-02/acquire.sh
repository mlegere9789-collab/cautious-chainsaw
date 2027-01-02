#!/bin/bash
# usage: dl.sh idlist ; plain GET archive.org /cors/<id>/<id>_djvu.txt, UA library-research-client/1.0, >=2.2 s apart; stops on 403/429/challenge
D=/home/user/cautious-chainsaw/tmp/src-new2; LOG=/tmp/claude-0/s/201895248362/scratchpad/w/dl.log
while read -r id; do
  [ -z "$id" ] && continue
  f="$D/${id}_djvu.txt"
  code=$(curl -sS -m 300 -A 'library-research-client/1.0' -o "$f.part" -w '%{http_code} %{size_download} %{content_type} %{redirect_url}' "https://archive.org/cors/$id/${id}_djvu.txt" 2>&1)
  echo "$(date -u +%FT%TZ) $id $code" >> $LOG
  set -- $code
  if [ "$1" = "403" ] || [ "$1" = "429" ]; then echo "STOP $1" >> $LOG; rm -f "$f.part"; break; fi
  if [ "$1" = "200" ] && ! head -c 300 "$f.part" | grep -qi "<html\|captcha\|challenge"; then mv "$f.part" "$f"; else rm -f "$f.part"; fi
  sleep 2.3
done < "$1"
