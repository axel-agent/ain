#!/bin/bash
# Homepage-Film 16:9, 4 Läufe
cd "$(dirname "$0")/.."
Q='&notitles=1&film=2&daily=homefilm&home=1&sign=gpe'
for r in "0 32.25" "32.25 64.5" "64.5 96.75" "96.75 129"; do set -- $r
  ( VW=1920 VH=1080 QS=$Q node render.cjs out/home2 $1 $2 24 1 1 > out/home_$1.log 2>&1 ) &
done; wait; echo RENDER DONE
