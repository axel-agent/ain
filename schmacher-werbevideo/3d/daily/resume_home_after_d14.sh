#!/bin/bash
# Homepage-Render (pausiert für das Tagesvideo) fortsetzen, sobald das Tagesvideo fertig ist
cd "$(dirname "$0")"
until grep -q "ALL D14 DONE\|FEHLER\|Error\|Traceback" d14_run.log 2>/dev/null; do sleep 30; done
ps -eo pid,stat | awk '$2 ~ /^T/ {print $1}' | xargs -r kill -CONT; echo RESUMED
