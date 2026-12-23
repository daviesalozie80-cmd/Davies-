#!/bin/bash
# One-time setup for the video toolkit. Run from anywhere.
set -e
export VIDWORK=${VIDWORK:-/tmp/vidwork/}
mkdir -p "$VIDWORK"/{collected,asr,op,chk,final}
pip install -q numpy pillow scipy sherpa-onnx
command -v ffmpeg >/dev/null || (apt-get update -q && apt-get install -y -q ffmpeg)
[ -d /usr/share/fonts/opentype/inter ] || apt-get install -y -q fonts-inter
[ -d /usr/share/fonts/truetype/jetbrains-mono ] || apt-get install -y -q fonts-jetbrains-mono
if [ ! -d "$VIDWORK/asr/sherpa-onnx-zipformer-en-2023-06-26" ]; then
  curl -sSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-en-2023-06-26.tar.bz2 | tar xj -C "$VIDWORK/asr"
fi
# Natural Earth map data (public domain) for the Long Lens map arcs
mkdir -p "$VIDWORK/ne"
[ -f "$VIDWORK/ne/ne_50m_admin_0_countries.geojson" ] || curl -sSL -o "$VIDWORK/ne/ne_50m_admin_0_countries.geojson" https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson

# Thumbnail fonts (SIL Open Font Licence) and Great Lakes outlines
mkdir -p "$VIDWORK/fonts"
[ -f "$VIDWORK/fonts/Anton.ttf" ] || curl -sSL -o "$VIDWORK/fonts/Anton.ttf" https://fonts.gstatic.com/s/anton/v27/1Ptgg87LROyAm0K0.ttf
[ -f "$VIDWORK/fonts/Oswald-Bold.ttf" ] || curl -sSL -o "$VIDWORK/fonts/Oswald-Bold.ttf" https://fonts.gstatic.com/s/oswald/v57/TK3_WkUHHAIjg75cFRf3bXL8LICs1xZogUE.ttf
[ -f "$VIDWORK/ne/ne_50m_lakes.geojson" ] || curl -sSL -o "$VIDWORK/ne/ne_50m_lakes.geojson" https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_lakes.geojson
echo "Ready. Work folder: $VIDWORK"
