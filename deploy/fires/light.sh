#!/bin/sh
# Lights the Signal Fires that are due, once, then stops. A scheduler runs this every minute on any machine:
# launchd on a Mac (see install.sh), cron on a Linux VM. Keys and other settings go in ~/.config/gandalf/env,
# which is read here and never kept in the repo or in the scheduler's own file.
cd "$(dirname "$0")/../.." || exit 1
[ -f "$HOME/.config/gandalf/env" ] && . "$HOME/.config/gandalf/env"
exec .venv/bin/gandalf light
