#!/bin/zsh
# Double-click to open Trading Compass.
# Starts the little local server if it is not already running, then opens the app in your browser.

APP="/Users/MikaellaBabili1/ai-workshop/projects/trading-compass"
URL="http://localhost:8000/index.html"

if ! lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then
  nohup python3 -I "$APP/tools/serve.py" >/tmp/trading-compass-server.log 2>&1 &
  for i in {1..20}; do
    lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1 && break
    sleep 0.25
  done
fi

open "$URL"
echo "Trading Compass is open. You can close this window."
