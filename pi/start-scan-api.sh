#!/bin/sh
# Start the scan helper if it isn't running (used by @reboot and the */5 watchdog).
if ! pgrep -f "wled-pi/scan-api.py" >/dev/null 2>&1; then
  cd "$HOME/wled-pi" && nohup /usr/bin/python3 "$HOME/wled-pi/scan-api.py" >>"$HOME/wled-pi/scan-api.log" 2>&1 &
fi
