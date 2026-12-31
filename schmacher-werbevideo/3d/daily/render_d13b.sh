#!/bin/bash
cd "$(dirname "$0")/.."
Q='&notitles=1&film=2&daily=2026-12-01&sign=gpe&branche=neutral&signfree=1'
for r in "7.625 10.6667" "17.875 21.3333" "26.3333 29.1667" "29.1667 32"; do set -- $r
  ( VW=1080 VH=1920 QS=$Q node render.cjs out/d13 $1 $2 24 1 1 > out/d13b_$1.log 2>&1 ) &
done; wait; echo RENDER DONE
