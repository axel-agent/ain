#!/bin/bash
# „Ein Flug. Kein Schnitt.“ – Rendern mit Fortsetzung nach Container-Neustart (jede Spur ab dem ersten fehlenden Bild)
cd "$(dirname "$0")/.."
Q='&notitles=1&film=2&daily=2026-12-04&home=1&sign=gpe'
for r in "0 9" "9 18" "18 27" "27 36"; do set -- $r
  s=$(python3 -c "
import os;a=round($1*24);i=a
while os.path.exists('out/d16/f%05d.jpg'%i): i+=1
print('%.6f'%(max(a,i-1)/24))")
  ( VW=1080 VH=1920 QS=$Q node render.cjs out/d16 $s $2 24 1 1 > out/d16r_$1.log 2>&1 ) &
done; wait; echo RENDER DONE
