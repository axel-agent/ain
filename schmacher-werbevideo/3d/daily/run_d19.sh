#!/bin/bash
# Nach d19_build.py all: Startbild davor, Ablage, Tagespaket
cd "$(dirname "$0")"
until grep -q "D19 DONE" d19_run.log; do pgrep -f "d19_build.py" >/dev/null || { echo BUILD FEHLER; exit 1; }; sleep 20; done
D=/home/user/ain/schmacher-werbevideo/export/daily/2026-12-07; W=/home/user/ain/werbevideos
for b in Schmacher Russinov; do ./prepend_cover.sh ../out/coverV_d19_$b.jpg $D/${b}_AkteEbenthal_9x16_ohneStartbild.mp4 $D/${b}_AkteEbenthal_9x16.mp4 || exit 1
  ffprobe -v error -select_streams v -show_entries stream=pix_fmt -of csv=p=0 $D/${b}_AkteEbenthal_9x16.mp4 | grep -q yuv420p || { echo PIXFMT FEHLER; exit 1; }; done
mkdir -p $W/tagespakete/2026-12-07 && for f in $D/*; do case $f in *ohneStartbild*) ;; *) cp $f $W/tagespakete/2026-12-07/;; esac; done
cp $D/Schmacher_AkteEbenthal_9x16.mp4 $W/2026-12-07_AkteEbenthal_9x16.mp4; echo 2026-12-07 > $W/tagespakete/NEUESTES.txt
echo ALL D19 DONE
