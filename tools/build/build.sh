#!/bin/bash
# Builds the Windows game from the project: tools/build/build.sh [WORKDIR]
# Needs Godot 4.8 with its export templates as "godot", python3, and a display (or xvfb-run) so that shaders can be compiled ahead of time.
set -e
cd "$(dirname "$0")/../.."; W=${1:-build}; mkdir -p "$W/raw" "$W/game"
python3 tools/godot/classes.py > /dev/null 2>&1 || true
RUN=""; [ -z "$DISPLAY" ] && RUN='xvfb-run -a -s "-screen 0 1280x720x24"'
echo "exporting"; eval $RUN godot --path . --export-release Windows "$(realpath "$W")/raw/TheLongAutumn.exe" > "$W/export.log" 2>&1 || { tail -n 30 "$W/export.log"; exit 1; }
rm -rf "$W/game"; mkdir -p "$W/game"; cp "$W/raw/TheLongAutumn.exe" "$W/game/"
echo "splitting"; python3 tools/build/split.py "$W/raw/TheLongAutumn.pck" "$W/game"
sed 's/$/\r/' docs/CREDITS.md > "$W/game/Credits and licences.txt"; godot --headless --path . --script tools/build/licences.gd -- "$(realpath "$W")/game/Engine licences.txt" > /dev/null 2>&1; du -sh "$W/game"
