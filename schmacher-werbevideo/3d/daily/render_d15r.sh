#!/bin/bash
# „Ton an!“ – Rendern mit Fortsetzung nach Container-Neustart (jede Spur ab dem ersten fehlenden Bild)
cd "$(dirname "$0")/.."
Q='&notitles=1&film=2&daily=2026-12-03&home=1&sign=gpe'
for r in "0 9.5" "9.5 19" "19 28" "28 36.5"; do set -- $r
  s=$(python3 -c "
import os;a=round($1*24);i=a
while os.path.exists('out/d15/f%05d.jpg'%i): i+=1
print('%.6f'%(max(a,i-1)/24))")
  ( VW=1080 VH=1920 QS=$Q node render.cjs out/d15 $s $2 24 1 1 > out/d15r_$1.log 2>&1 ) &
done; wait; echo RENDER DONE
