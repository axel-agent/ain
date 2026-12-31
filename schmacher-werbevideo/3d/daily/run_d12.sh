#!/bin/bash
cd "$(dirname "$0")"
until grep -q "RENDER DONE" ../out/d12_render.log && ! pgrep -f "render.cjs out/d12 " >/dev/null && [ $(ls ../out/d12/f*.jpg | wc -l) -ge 744 ]; do sleep 30; done
NP=4 python3 d12_build.py all || exit 1
D=/home/user/ain/schmacher-werbevideo/export/daily/2026-11-30; W=/home/user/ain/werbevideos
for b in Schmacher Russinov; do ./prepend_cover.sh ../out/coverV_d12_$b.jpg $D/${b}_Montag_9x16_ohneStartbild.mp4 $D/${b}_Montag_9x16.mp4 || exit 1
  ffprobe -v error -select_streams v -show_entries stream=pix_fmt -of csv=p=0 $D/${b}_Montag_9x16.mp4 | grep -q yuv420p || { echo PIXFMT FEHLER; exit 1; }; done
mkdir -p $W/tagespakete/2026-11-30 && for f in $D/*; do case $f in *ohneStartbild*) ;; *) cp $f $W/tagespakete/2026-11-30/;; esac; done
cp $D/Schmacher_Montag_9x16.mp4 $W/2026-11-30_Montag_9x16.mp4; echo 2026-11-30 > $W/tagespakete/NEUESTES.txt
echo ALL D12 DONE
