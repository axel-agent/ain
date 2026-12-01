#!/bin/bash
cd "$(dirname "$0")"
until grep -q "RENDER DONE" ../out/d13_render.log && ! pgrep -f "render.cjs out/d13 " >/dev/null && [ $(ls ../out/d13/f*.jpg | wc -l) -ge 768 ]; do sleep 30; done
NP=4 python3 d13_build.py all || exit 1
D=/home/user/ain/schmacher-werbevideo/export/daily/2026-12-01; W=/home/user/ain/werbevideos
for b in Schmacher Russinov; do ./prepend_cover.sh ../out/coverV_d13_$b.jpg $D/${b}_DeinName_9x16_ohneStartbild.mp4 $D/${b}_DeinName_9x16.mp4 || exit 1
  ffprobe -v error -select_streams v -show_entries stream=pix_fmt -of csv=p=0 $D/${b}_DeinName_9x16.mp4 | grep -q yuv420p || { echo PIXFMT FEHLER; exit 1; }; done
mkdir -p $W/tagespakete/2026-12-01 && for f in $D/*; do case $f in *ohneStartbild*) ;; *) cp $f $W/tagespakete/2026-12-01/;; esac; done
cp $D/Schmacher_DeinName_9x16.mp4 $W/2026-12-01_DeinName_9x16.mp4; echo 2026-12-01 > $W/tagespakete/NEUESTES.txt
echo ALL D13 DONE
