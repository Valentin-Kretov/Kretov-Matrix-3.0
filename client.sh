#!/bin/bash
set -euo pipefail
./pleroma serve 8080 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 0.6
kill -0 "$pid"
node ui_test.mjs |tee results/ui.log
if [ "${BROWSER_TEST:-0}" = 1 ]; then python webtest.py; fi
