#!/bin/bash
# (this also makes everything film.js uses)
# prepare.sh WORKDIR : makes the pictures and film frames that opening.js uses. Then: node render.js WORKDIR v 0 18210 silent.mp4 ; mix.sh
W=$1; cd "$(dirname "$0")"; mkdir -p $W/{img,money,fans}; P=../photos; F="ffmpeg -v error -y"
$F -i ../footage/01-money-counter.mp4 -t 4 -vf "fps=30,format=gray,format=rgb24,curves=r='0/.14 .5/.70 1/.98':g='0/.02 .5/.17 1/.88':b='0/.04 .5/.2 1/.74'" -q:v 4 $W/money/%03d.jpg
$F -ss 5.25 -i ../footage/03-fans-walking.mp4 -vf "format=gray,format=rgb24,curves=r='0/.13 1/.97':g='0/.07 1/.9':b='0/.06 1/.77'" -fps_mode passthrough -q:v 4 $W/fans/%03d.jpg
$F -i $P/07-stamford-bridge-2026.jpg -vf "hue=h=-24:s=.8,eq=brightness=.03" -q:v 2 $W/img/sign.jpg
$F -i $P/01-todd-boehly.jpg -vf "crop=1100:1375:80:180,scale=560:-1" -q:v 2 $W/img/boehly.jpg
$F -i $P/02-roman-abramovich.jpg -vf "crop=300:375:150:320,scale=560:-1:flags=lanczos" -q:v 2 $W/img/abram.jpg
$F -i $P/03-mark-walter.jpg -vf "crop=540:675:0:0,scale=560:-1" -q:v 2 $W/img/walter.jpg
$F -i $P/10-player-seats.jpg -vf "crop=2000:1125:0:130" -q:v 2 $W/img/seats.jpg
# ---- the rest of the film (film.js)
mkdir -p $W/{fansa,blue,seats,london,ny}; S=../sources; SLOW="minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
$F -i ../footage/03-fans-walking.mp4 -t 4.6 -vf "format=gray,format=rgb24,curves=r='0/.13 1/.97':g='0/.07 1/.9':b='0/.06 1/.77'" -fps_mode passthrough -q:v 4 $W/fansa/%03d.jpg
$F -t 4 -i ../footage/02-stadium-blue-seats.mp4 -vf "setpts=1.47*PTS,$SLOW" -q:v 4 $W/blue/%03d.jpg
# seats: made from the original 4K upload cropped 1920:1080:0:1000; the saved close crop is the fallback
$F -t 2.6 -i ${SEATS4K:-../footage/04-empty-seats-close.mp4} -an -vf "${SEATS4K:+crop=1920:1080:0:1000,}setpts=2*PTS,$SLOW" -q:v 3 $W/seats/%03d.jpg
$F -i ../footage/05-london-night.mp4 -vf "fps=30,eq=brightness=.02:contrast=1.08" -q:v 4 $W/london/%03d.jpg
$F -i ../footage/06-new-york.mp4 -t 11 -vf "fps=30,eq=saturation=.6:brightness=-.06" -q:v 4 $W/ny/%03d.jpg
$F -i $P/04-stamford-bridge-1909.jpg -vf "crop=900:506:60:120,scale=1920:-1:flags=lanczos" -q:v 2 $W/img/old1909.jpg
$F -i $P/06-east-stand-1986.jpg -vf "crop=625:400:3:5,scale=1250:-1:flags=lanczos" -q:v 2 $W/img/y1986.jpg
$F -i $P/09-shed-wall-2011.jpg -vf "crop=900:506:0:560,scale=1920:-1:flags=lanczos" -q:v 2 $W/img/wall.jpg
cp $P/08-outside-stamford-bridge.jpg $W/img/outside.jpg
cp $S/22-holdco-2025-p44-loans.png $W/img/p44.png; cp $S/22-holdco-2025-p24-support.png $W/img/p24.png; cp $S/22-holdco-2025-p35-interest.png $W/img/p35.png
cp $S/pitch-owners-2026-land.png $W/img/land.png; cp $S/pitch-owners-2026-loan.png $W/img/loan.png; cp $S/pitch-owners-2026-rulebook-400-votes.png $W/img/rule.png
