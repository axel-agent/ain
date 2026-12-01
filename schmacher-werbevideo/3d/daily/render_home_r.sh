#!/bin/bash
# Fortsetzung nach Container-Neustart
cd "$(dirname "$0")/.."
Q='&notitles=1&film=2&daily=homefilm&home=1&sign=gpe'
for r in "14.958333 32.25" "44.25 64.5" "79.583333 96.75" "110.125 129"; do set -- $r
  ( VW=1920 VH=1080 QS=$Q node render.cjs out/home2 $1 $2 24 1 1 > out/home_r_$1.log 2>&1 ) &
done; wait; echo RENDER DONE
