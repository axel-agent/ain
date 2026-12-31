#!/bin/bash
cd "$(dirname "$0")/.."
Q='&notitles=1&film=2&daily=2026-12-02&home=1&sign=gpe'
for r in "0 8" "8 16" "16 24" "24 32"; do set -- $r
  ( VW=1080 VH=1920 QS=$Q node render.cjs out/d14 $1 $2 24 1 1 > out/d14_$1.log 2>&1 ) &
done; wait; echo RENDER DONE
