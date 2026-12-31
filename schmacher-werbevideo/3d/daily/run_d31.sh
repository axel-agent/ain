#!/bin/bash
# Nach d31_build.py all: Startbild davor, Ablage, Tagespaket
cd "$(dirname "$0")"
until grep -q "D31 DONE" d31_run.log; do pgrep -f "d31_build.py" >/dev/null || { echo BUILD FEHLER; exit 1; }; sleep 20; done
D=/home/user/ain/schmacher-werbevideo/export/daily/2026-12-19; W=/home/user/ain/werbevideos
for b in Schmacher Russinov; do ./prepend_cover.sh ../out/coverV_d31_$b.jpg $D/${b}_Anzeigetafel_9x16_ohneStartbild.mp4 $D/${b}_Anzeigetafel_9x16.mp4 || exit 1
  ffprobe -v error -select_streams v -show_entries stream=pix_fmt -of csv=p=0 $D/${b}_Anzeigetafel_9x16.mp4 | grep -q yuv420p || { echo PIXFMT FEHLER; exit 1; }; done
mkdir -p $W/tagespakete/2026-12-19 && for f in $D/*; do case $f in *ohneStartbild*) ;; *) cp $f $W/tagespakete/2026-12-19/;; esac; done
cp $D/Schmacher_Anzeigetafel_9x16.mp4 $W/2026-12-19_Anzeigetafel_9x16.mp4; echo 2026-12-19 > $W/tagespakete/NEUESTES.txt
echo ALL D31 DONE
