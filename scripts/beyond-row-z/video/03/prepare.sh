#!/bin/bash
# prepare.sh WORKDIR REPORT.pdf : pictures and film frames for film.js (video 3)
# Then: node render.js WORKDIR v FROM TO part.mp4 (four at once, 16440 frames), join, ../mix.sh silent.mp4 ../../voiceover/03-rich-clubs-voice-ready.mp3 548 out.mp4
W=$(realpath -m "$1"); R=$(realpath "$2"); cd "$(dirname "$0")/../.."; P=photos/03; V=footage/03; F="ffmpeg -v error -y"; mkdir -p $W/img
cp $P/cut/*.png $W/img/
n() { mkdir -p $W/$1; $F "${@:2}" $W/$1/%03d.jpg; }   # one clip into numbered frames
$F -i $P/02-gretna-cup-final.jpg -vf "crop=800:400:0:20,scale=1600:-1:flags=lanczos" -q:v 2 $W/img/final.jpg
cp $P/03-raydale-park-2009.jpg $W/img/ray.jpg; cp $P/04-raydale-park-sign-2006.jpg $W/img/raysign.jpg; cp $P/06-kerimov-2010.jpg $W/img/ker.jpg
cp $P/07-anzhi-arena-2014.jpg $W/img/arena.jpg; cp $P/08-guangzhou-stadium-2024.jpg $W/img/gzsite.jpg; cp $P/09-evergrande-center-2014.jpg $W/img/tower.jpg
cp $P/10-guangzhou-v-seoul.jpg $W/img/seoul.jpg; cp $P/12-tianhe-stadium-2023.jpg $W/img/tianhe.jpg; cp photos/07-stamford-bridge-2026.jpg $W/img/bridge.jpg
$F -i $P/11-gretna-central-avenue-2015.jpg -vf "crop=1330:748:0:200" -q:v 2 $W/img/street.jpg
for q in 1 24 96; do pdftoppm -f $q -l $q -r 220 -png -singlefile "$R" $W/img/rep$q; done
python3 video/03/ads.py $W/img
G="format=gray,format=rgb24,curves=r='0/.13 1/.97':g='0/.07 1/.9':b='0/.06 1/.77'"
n guang -i $V/10-guangzhou-night.mp4 -vf fps=30 -q:v 4 &
n plane -i $V/11a-plane-window.mp4 -t 6 -vf fps=30 -q:v 4 &
n take -ss 23 -i $V/11b-plane-takeoff.mp4 -t 5 -vf fps=30 -q:v 4 &
n pitch -i $V/13a-plain-pitch.mp4 -t 10 -vf fps=30 -q:v 4 &
wait
n town -i $V/13b-pitch-and-town.mp4 -t 11 -vf fps=30 -q:v 4 &
n esign -i $V/16a-etoo-signing.mp4 -vf fps=30 -q:v 3 &
n esmile -i $V/16b-etoo-smiling.mp4 -vf fps=30 -q:v 3 &
n ecrowd -i $V/16c-etoo-crowd.mp4 -t 5 -vf fps=30 -q:v 3 &
wait
n fup -i $V/17a-anzhi-fans-arms-up.mp4 -vf fps=30 -q:v 3 &
n fsing -ss 1 -i $V/17b-anzhi-fans-singing.mp4 -vf fps=30 -q:v 3 &
n fclap -i $V/17c-anzhi-fans-clapping.mp4 -t 3.6 -vf "fps=30" -q:v 3 &
n moscow -i $V/15-moscow-night.mp4 -t 6 -vf "fps=30,eq=brightness=.05:contrast=1.15" -q:v 3 &
wait
n fansa -i footage/03-fans-walking.mp4 -t 6.5 -vf "fps=30,$G" -q:v 4 &
n money -i footage/01-money-counter.mp4 -t 5.3 -vf "fps=30,format=gray,format=rgb24,curves=r='0/.14 .5/.70 1/.98':g='0/.02 .5/.17 1/.88':b='0/.04 .5/.2 1/.74'" -q:v 4 &
n empty -i footage/04-empty-seats.mp4 -t 7 -vf "fps=30,eq=saturation=.35:brightness=-.05" -q:v 4 &
n blue -i footage/02-stadium-blue-seats.mp4 -vf fps=30 -q:v 4 &
wait
