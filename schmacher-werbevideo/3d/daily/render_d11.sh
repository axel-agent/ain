#!/bin/bash
cd "$(dirname "$0")/.."
Q='&notitles=1&film=2&daily=2026-11-29&sign=gpe&branche=neutral&winter=1'
for r in "0 10.3333" "10.3333 20.6667" "20.6667 31"; do set -- $r
  ( VW=1080 VH=1920 QS=$Q node render.cjs out/d11 $1 $2 24 1 1 > out/d11_$1.log 2>&1 ) &
done; wait; echo RENDER DONE
