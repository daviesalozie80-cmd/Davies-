#!/bin/bash
# prepare.sh WORKDIR : makes the pictures and film frames that opening.js uses. Then: node render.js WORKDIR v 0 972 silent.mp4 ; python3 opening-score.py ; mix.sh
W=$1; cd "$(dirname "$0")"; mkdir -p $W/{img,money,fans}; P=../photos; F="ffmpeg -v error -y"
$F -i ../footage/01-money-counter.mp4 -t 4 -vf "fps=30,format=gray,format=rgb24,curves=r='0/.14 .5/.70 1/.98':g='0/.02 .5/.17 1/.88':b='0/.04 .5/.2 1/.74'" -q:v 4 $W/money/%03d.jpg
$F -ss 5.25 -i ../footage/03-fans-walking.mp4 -vf "format=gray,format=rgb24,curves=r='0/.13 1/.97':g='0/.07 1/.9':b='0/.06 1/.77'" -fps_mode passthrough -q:v 4 $W/fans/%03d.jpg
$F -i $P/07-stamford-bridge-2026.jpg -vf "hue=h=-24:s=.8,eq=brightness=.03" -q:v 2 $W/img/sign.jpg
$F -i $P/01-todd-boehly.jpg -vf "crop=1100:1375:80:180,scale=560:-1" -q:v 2 $W/img/boehly.jpg
$F -i $P/02-roman-abramovich.jpg -vf "crop=300:375:150:320,scale=560:-1:flags=lanczos" -q:v 2 $W/img/abram.jpg
$F -i $P/03-mark-walter.jpg -vf "crop=540:675:0:0,scale=560:-1" -q:v 2 $W/img/walter.jpg
$F -i $P/10-player-seats.jpg -vf "scale=1200:-1" -q:v 3 $W/img/seats.jpg
cp ../sources/22-holdco-2025-p44-loans.png $W/img/p44.png
