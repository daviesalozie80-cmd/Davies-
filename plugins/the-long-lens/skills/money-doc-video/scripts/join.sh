#!/bin/bash
# Join finished parts (same format) into the full video. usage: join.sh out.mp4 part1.mp4 part2.mp4 ...
OUT=$1; shift; L=$(mktemp); for f in "$@"; do echo "file '$(realpath "$f")'" >> $L; done
ffmpeg -v error -y -f concat -safe 0 -i $L -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart "$OUT"
ffmpeg -nostats -i "$OUT" -af ebur128 -f null - 2>&1 | grep -A1 Integrated | tail -1
