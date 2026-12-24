#!/bin/bash
# make.sh WORKDIR : draws the thumbnails. WORKDIR/img needs sign.jpg and bcut.png (Todd Boehly cut out of photo 01)
cd "$(dirname "$0")/../video"; mkdir -p $1/fans
sed -e "s#'/film.js'#'/../thumbnails/thumb.js'#" render.js > _t.js
node _t.js $1 s 1,2,3; rm _t.js
