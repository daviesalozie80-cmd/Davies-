#!/bin/bash
# make.sh WORKDIR : draws the thumbnails. WORKDIR/img needs bcut.png (boehly-cutout), wcut.png (walter-cutout), signred.jpg (sign-background), aer.jpg (photo 04)
cd "$(dirname "$0")/../video"; mkdir -p $1/fans
sed -e "s#'/film.js'#'/../thumbnails/thumb.js'#" render.js > _t.js
node _t.js $1 s 1,2,3; rm _t.js
