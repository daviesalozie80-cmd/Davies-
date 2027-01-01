#!/bin/bash
# make03.sh WORKDIR bw|colour : draws video 3's thumbnail (WORKDIR/pv/001.00.jpg) from etoo-cutout.png
cd "$(dirname "$0")"; mkdir -p $1/img $1/fans; python3 clear.py etoo-cutout.png $1/img/etoo.png 1900 ${2:-bw}; cat thumb.js thumb03.js > _t3.js; cd ../video
sed "s#'/film.js'#'/../thumbnails/_t3.js'#" render.js > _t.js; node _t.js $1 s 1; rm _t.js ../thumbnails/_t3.js
