#!/bin/bash
# Fortsetzung nach Container-Neustart: jede Spur ab dem ersten fehlenden Bild (letztes vorhandenes wird neu gerendert)
cd "$(dirname "$0")/.."
Q='&notitles=1&film=2&daily=homefilm&home=1&sign=gpe'
for r in "0 32.25" "32.25 64.5" "64.5 96.75" "96.75 129"; do set -- $r
  s=$(python3 -c "
import os;a=round($1*24);i=a
while os.path.exists('out/home2/f%05d.jpg'%i): i+=1
print('%.6f'%(max(a,i-1)/24))")
  ( VW=1920 VH=1080 QS=$Q node render.cjs out/home2 $s $2 24 1 1 > out/home_r_$1.log 2>&1 ) &
done; wait; echo RENDER DONE
