#!/bin/bash
# make02.sh WORKDIR : draws video 2's thumbnail (WORKDIR/pv/001.00.jpg) from bruno-cutout.png
cd "$(dirname "$0")"; mkdir -p $1/img $1/fans; python3 engrave.py bruno-cutout.png $1/img/brun.png 1480 17; cat thumb.js thumb02.js > _t2.js; cd ../video
sed "s#'/film.js'#'/../thumbnails/_t2.js'#" render.js > _t.js; node _t.js $1 s 1; rm _t.js ../thumbnails/_t2.js
