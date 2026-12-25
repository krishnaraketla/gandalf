#!/bin/sh
# Installs the every-minute scheduler for one home's Signal Fires: launchd on a Mac, cron on Linux.
# Pass the home, or leave it out for gandalf-home. A new user gets this when their home is made.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
HOME_ROOT="${1:-$ROOT/gandalf-home}"
cd "$ROOT" || exit 1
exec .venv/bin/python -c "from gandalf.scheduler import ensure; from pathlib import Path; import sys; ensure(Path(sys.argv[1]))" "$HOME_ROOT"
