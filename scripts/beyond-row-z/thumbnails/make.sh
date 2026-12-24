#!/bin/bash
# make.sh WORKDIR : draws the thumbnails. WORKDIR/img needs beng.png and weng.png: engrave.py boehly-cutout.png (cropped 0,10,1080,1190) beng.png 1360 17 ; engrave.py walter-cutout.png weng.png 1080 17
cd "$(dirname "$0")/../video"; mkdir -p $1/fans
sed -e "s#'/film.js'#'/../thumbnails/thumb.js'#" render.js > _t.js
node _t.js $1 s 1,2,3; rm _t.js
