#!/bin/bash
cd "$(dirname "$0")"
until grep -q "RENDER DONE" ../out/home_render.log && ! pgrep -f "render.cjs out/home2 " >/dev/null && [ $(ls ../out/home2/f*.jpg | wc -l) -ge 3096 ]; do sleep 60; done
NP=4 python3 home_build.py all || exit 1
for f in ../../export/homepage/*_16x9.mp4; do ffprobe -v error -select_streams v -show_entries stream=pix_fmt -of csv=p=0 $f | grep -q yuv420p || { echo PIXFMT FEHLER; exit 1; }; done
mkdir -p /home/user/ain/werbevideos/homepage && cp ../../export/homepage/* /home/user/ain/werbevideos/homepage/
echo ALL HOME DONE
