#!/bin/sh
# Lights the Signal Fires that are due in one home, once, then stops. A scheduler for that home runs this every minute.
# The home is the first argument, or GANDALF_HOME, or gandalf-home. Keys and other settings go in ~/.config/gandalf/env,
# which is read here and never kept in the repo or in the scheduler's own file.
cd "$(dirname "$0")/../.." || exit 1
[ -f "$HOME/.config/gandalf/env" ] && . "$HOME/.config/gandalf/env"
[ -n "$1" ] && GANDALF_HOME="$1"
export GANDALF_HOME="${GANDALF_HOME:-gandalf-home}"
export PATH="/opt/homebrew/bin:/opt/homebrew/sbin:/usr/local/bin:${PATH:-/usr/bin:/bin:/usr/sbin:/sbin}"
exec .venv/bin/gandalf light
