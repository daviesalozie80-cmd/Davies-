#!/bin/bash
# prepare.sh WORKDIR : makes the pictures and film frames that film.js (video 2) uses.
# Then: node render.js WORKDIR v 0 15150 silent.mp4 ; ../mix.sh silent.mp4 ../../voiceover/02-man-united-voice-ready.mp3 505 out.mp4
# (faster: four renders at once, 0-3788, 3788-7575, 7575-11363, 11363-15150, then join them)
W=$(realpath -m "$1"); cd "$(dirname "$0")/../.."; P=photos/02; F="ffmpeg -v error -y"; mkdir -p $W/{img,fans,fansa,money,rseats,rain,manc,sign,ny,pv}
cp $P/01-old-trafford-air.jpg $W/img/air.jpg; cp $P/02-old-trafford-inside.jpg $W/img/inside.jpg; cp $P/05-old-trafford-1992.jpg $W/img/y1992.jpg
$F -i $P/03-old-trafford-outside.jpg -vf "crop=1840:1035:160:20" -q:v 2 $W/img/outside.jpg
$F -i $P/04-glazer-sticker.jpg -vf "crop=690:1100:450:50" -q:v 2 $W/img/sticker.jpg
$F -i $P/06-bruno-fernandes.jpg -vf "crop=900:1125:560:90" -q:v 2 $W/img/bruno.jpg
$F -i $P/07-garnacho.jpg -vf "crop=440:440:130:30,scale=880:-1:flags=lanczos" -q:v 2 $W/img/garnacho.jpg
for p in 24 36 51 62 138; do cp sources/02/united-2026-20f-p$p.png $W/img/p$p.png; done   # annual report pages, 220 dpi
$F -i footage/03-fans-walking.mp4 -t 4.6 -vf "format=gray,format=rgb24,curves=r='0/.13 1/.97':g='0/.07 1/.9':b='0/.06 1/.77'" -fps_mode passthrough -q:v 4 $W/fansa/%03d.jpg; cp $W/fansa/001.jpg $W/fans/001.jpg
$F -i footage/01-money-counter.mp4 -t 4 -vf "fps=30,format=gray,format=rgb24,curves=r='0/.14 .5/.70 1/.98':g='0/.02 .5/.17 1/.88':b='0/.04 .5/.2 1/.74'" -q:v 4 $W/money/%03d.jpg
$F -i footage/02/01-red-seats-close.mp4 -vf "fps=30,eq=brightness=.05:contrast=1.12:saturation=1.05" -q:v 3 $W/rseats/%03d.jpg
$F -i footage/02/02-rain-night-close.mp4 -vf "fps=30" -q:v 3 $W/rain/%03d.jpg
$F -ss 3 -i footage/02/03-manchester.mp4 -t 16 -vf "fps=30,eq=saturation=.75:brightness=-.03" -q:v 4 $W/manc/%03d.jpg
$F -i footage/02/04-signing.mp4 -vf "crop=3840:2160:128:0,scale=1920:1080,format=gray,format=rgb24,curves=r='0/.16 .5/.62 1/.99':g='0/.05 .5/.42 1/.92':b='0/.05 .5/.36 1/.80',setpts=1.6*PTS,fps=30" -q:v 3 $W/sign/%03d.jpg
$F -i footage/06-new-york.mp4 -t 6 -vf "fps=30,eq=saturation=.6:brightness=-.06" -q:v 4 $W/ny/%03d.jpg
