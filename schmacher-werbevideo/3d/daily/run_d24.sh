#!/bin/bash
# Nach d24_build.py all: Startbild davor, Ablage, Tagespaket
cd "$(dirname "$0")"
until grep -q "D24 DONE" d24_run.log; do pgrep -f "d24_build.py" >/dev/null || { echo BUILD FEHLER; exit 1; }; sleep 20; done
D=/home/user/ain/schmacher-werbevideo/export/daily/2026-12-12; W=/home/user/ain/werbevideos
for b in Schmacher Russinov; do ./prepend_cover.sh ../out/coverV_d24_$b.jpg $D/${b}_Wunschzettel_9x16_ohneStartbild.mp4 $D/${b}_Wunschzettel_9x16.mp4 || exit 1
  ffprobe -v error -select_streams v -show_entries stream=pix_fmt -of csv=p=0 $D/${b}_Wunschzettel_9x16.mp4 | grep -q yuv420p || { echo PIXFMT FEHLER; exit 1; }; done
mkdir -p $W/tagespakete/2026-12-12 && for f in $D/*; do case $f in *ohneStartbild*) ;; *) cp $f $W/tagespakete/2026-12-12/;; esac; done
cp $D/Schmacher_Wunschzettel_9x16.mp4 $W/2026-12-12_Wunschzettel_9x16.mp4; echo 2026-12-12 > $W/tagespakete/NEUESTES.txt
echo ALL D24 DONE
