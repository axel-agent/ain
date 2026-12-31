#!/bin/bash
# Nach d25_build.py all: Startbild davor, Ablage, Tagespaket
cd "$(dirname "$0")"
until grep -q "D25 DONE" d25_run.log; do pgrep -f "d25_build.py" >/dev/null || { echo BUILD FEHLER; exit 1; }; sleep 20; done
D=/home/user/ain/schmacher-werbevideo/export/daily/2026-12-13; W=/home/user/ain/werbevideos
for b in Schmacher Russinov; do ./prepend_cover.sh ../out/coverV_d25_$b.jpg $D/${b}_Puzzle_9x16_ohneStartbild.mp4 $D/${b}_Puzzle_9x16.mp4 || exit 1
  ffprobe -v error -select_streams v -show_entries stream=pix_fmt -of csv=p=0 $D/${b}_Puzzle_9x16.mp4 | grep -q yuv420p || { echo PIXFMT FEHLER; exit 1; }; done
mkdir -p $W/tagespakete/2026-12-13 && for f in $D/*; do case $f in *ohneStartbild*) ;; *) cp $f $W/tagespakete/2026-12-13/;; esac; done
cp $D/Schmacher_Puzzle_9x16.mp4 $W/2026-12-13_Puzzle_9x16.mp4; echo 2026-12-13 > $W/tagespakete/NEUESTES.txt
echo ALL D25 DONE
