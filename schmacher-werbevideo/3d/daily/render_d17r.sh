#!/bin/bash
# „Eilmeldung“ – Rendern mit Fortsetzung nach Container-Neustart (jede Spur ab dem ersten fehlenden Bild)
cd "$(dirname "$0")/.."
Q='&notitles=1&film=2&daily=2026-12-05&home=1&sign=gpe&branche=neutral'
for r in "0 4" "4 8" "8 12"; do set -- $r
  s=$(python3 -c "
import os;a=round($1*24);i=a
while os.path.exists('out/d17/f%05d.jpg'%i): i+=1
print('%.6f'%(max(a,i-1)/24))")
  ( VW=1080 VH=1920 QS=$Q node render.cjs out/d17 $s $2 24 1 1 > out/d17r_$1.log 2>&1 ) &
done; wait; echo RENDER DONE
