#!/bin/sh
# Installs the every-minute scheduler for Signal Fires on this machine: launchd on a Mac, cron on Linux (a VM).
# Run it once from the repo, and again after moving the repo. Anywhere else, run deploy/fires/light.sh yourself.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
LIGHT="$HERE/light.sh"
chmod +x "$LIGHT"
case "$(uname -s)" in
  Darwin)
    PLIST="$HOME/Library/LaunchAgents/com.gandalf.fires.plist"
    LOG="$HOME/Library/Logs/gandalf-fires.log"
    mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"
    sed -e "s#__LIGHT__#$LIGHT#g" -e "s#__LOG__#$LOG#g" "$HERE/com.gandalf.fires.plist" > "$PLIST"
    launchctl bootout "gui/$(id -u)" "$PLIST" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST"
    echo "launchd lights the Signal Fires every minute: $PLIST (log: $LOG)"
    ;;
  Linux)
    LINE="* * * * * $LIGHT >> \$HOME/gandalf-fires.log 2>&1"
    (crontab -l 2>/dev/null | grep -v -F "$LIGHT" || true; echo "$LINE") | crontab -
    echo "cron lights the Signal Fires every minute (log: \$HOME/gandalf-fires.log)"
    ;;
  *)
    echo "No scheduler is set up for $(uname -s). Run $LIGHT every minute with the scheduler you have." >&2
    exit 1
    ;;
esac
