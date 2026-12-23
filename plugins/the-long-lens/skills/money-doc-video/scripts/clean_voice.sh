#!/bin/bash
# Clean + level a narration track (the standard voice chain). usage: clean_voice.sh in.wav out.wav
ffmpeg -v error -y -i "$1" -af "highpass=f=80,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3:attack=10:release=200:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=7" -ar 48000 "$2"
