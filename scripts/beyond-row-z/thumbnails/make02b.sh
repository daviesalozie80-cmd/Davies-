#!/bin/bash
# make02b.sh WORKDIR : draws video 2's Old Trafford thumbnails (WORKDIR/pv/001.00.jpg, 002.00.jpg) from old-trafford-cutout.png
cd "$(dirname "$0")"; mkdir -p $1/img $1/fans; python3 engrave.py old-trafford-cutout.png $1/img/ot.png 900 13; cat thumb.js thumb02b.js > _t2.js; cd ../video
sed "s#'/film.js'#'/../thumbnails/_t2.js'#" render.js > _t.js; node _t.js $1 s 1,2; rm _t.js ../thumbnails/_t2.js
