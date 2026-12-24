#!/bin/bash
# mix.sh silent.mp4 voice SECONDS out.mp4 : the owner's voice only, no music and no effects, about -14 LUFS
T=$3; M=$(mktemp --suffix=.wav)
ffmpeg -v error -y -t $T -i "$2" -af "aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:$T" $M || exit 1
I=$(ffmpeg -nostats -i $M -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}'); G=$(python3 -c "print(round(-14-($I),2))"); echo "voice $I LUFS, gain $G dB"
ffmpeg -v error -y -i "$1" -i $M -filter_complex "[1:a]volume=${G}dB,aresample=192000,alimiter=limit=0.82:level=false,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$4"; rm $M
