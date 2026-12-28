#!/bin/sh
# Turns on the repository guard hooks for this checkout and, when present, the website checkout next to it.
here="$(cd "$(dirname "$0")/.." && pwd)"
git -C "$here" config core.hooksPath "$here/.githooks"
git -C "$here" config merge.vrjson.driver "python3 tools/json_merge.py %O %A %B %P"
[ -d "$here/../vicereplay-site/.git" ] && git -C "$here/../vicereplay-site" config core.hooksPath "$here/.githooks"
# Context recovery for sessions rooted in the folder above the repos (owner Dec 5): same brief after every compaction
python3 "$here/tools/install_session_hooks.py" >/dev/null 2>&1 || true
exit 0
