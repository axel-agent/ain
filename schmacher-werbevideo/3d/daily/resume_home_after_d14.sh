#!/bin/bash
# Homepage-Render fortsetzen, sobald das Tagesvideo fertig ist (nach Neustart: neu starten statt fortsetzen)
cd "$(dirname "$0")"
until grep -q "ALL D14 DONE\|FEHLER\|Error\|Traceback" d14_run.log 2>/dev/null; do sleep 30; done
if ! pgrep -f "render.cjs out/home2" >/dev/null; then
  setsid nohup ./render_home_r.sh > ../out/home_render.log 2>&1 < /dev/null & disown
  pgrep -f run_home.sh >/dev/null || { setsid nohup ./run_home.sh > home_build.log 2>&1 < /dev/null & disown; }
else ps -eo pid,stat | awk '$2 ~ /^T/ {print $1}' | xargs -r kill -CONT; fi
echo RESUMED
