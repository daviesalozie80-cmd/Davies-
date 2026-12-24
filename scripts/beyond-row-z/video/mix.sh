#!/bin/bash
# mix.sh silent.mp4 voice score.wav SECONDS out.mp4 : voice over ducked music, about -14 LUFS
T=$4; M=$(mktemp --suffix=.wav); O=$(python3 -c "print($T-0.7)")
ffmpeg -v error -y -t $T -i "$2" -i "$3" -filter_complex "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:$T,asplit[v1][v2];[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=${M_GAIN:-0.3}[s];[s][v2]sidechaincompress=threshold=0.05:ratio=2.2:attack=25:release=300[d];[v1][d]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89,afade=t=out:st=$O:d=0.7[a]" -map "[a]" $M || exit 1
I=$(ffmpeg -nostats -i $M -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}'); G=$(python3 -c "print(round(-14-($I),2))"); echo "mix $I LUFS, gain $G dB"
ffmpeg -v error -y -i "$1" -i $M -filter_complex "[1:a]volume=${G}dB,aresample=192000,alimiter=limit=0.82:level=false,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$5"; rm $M
