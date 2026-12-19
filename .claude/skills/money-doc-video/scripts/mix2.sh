#!/bin/bash
# Mix one part: silent video + cleaned voice + score  ->  final part (stereo, ~-15 LUFS)
# usage: mix2.sh silent.mp4 vo_clean.wav score.wav out.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")
ffmpeg -v error -y -i "$1" -i "$2" -i "$3" -filter_complex \
"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit[v1][v2];[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.42[s];[s][v2]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=500[d];[v1][d]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89,apad,atrim=0:$D[a]" \
-map 0:v -map "[a]" -c:v libx264 -crf 22 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart "$4"
