#!/bin/bash
# One-time setup for the video toolkit. Run from anywhere.
set -e
export VIDWORK=${VIDWORK:-/tmp/vidwork/}
mkdir -p "$VIDWORK"/{collected,asr,op,chk,final}
pip install -q numpy pillow scipy sherpa-onnx
command -v ffmpeg >/dev/null || (apt-get update -q && apt-get install -y -q ffmpeg)
[ -d /usr/share/fonts/opentype/inter ] || apt-get install -y -q fonts-inter
if [ ! -d "$VIDWORK/asr/sherpa-onnx-zipformer-en-2023-06-26" ]; then
  curl -sSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-en-2023-06-26.tar.bz2 | tar xj -C "$VIDWORK/asr"
fi
echo "Ready. Work folder: $VIDWORK"
