#!/bin/sh
# Turns on the repository guard hooks for this checkout and, when present, the website checkout next to it.
here="$(cd "$(dirname "$0")/.." && pwd)"
git -C "$here" config core.hooksPath "$here/.githooks"
[ -d "$here/../vicereplay-site/.git" ] && git -C "$here/../vicereplay-site" config core.hooksPath "$here/.githooks"
exit 0
