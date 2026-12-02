#!/bin/bash
# Builds the macOS release zip (run on Linux/Mac with Godot 4.7.2 + export templates installed).
#   tools/build_mac.sh [path-to-godot]
# Output: dist/AirplaneRescue-<version>-mac.zip -- attach it to the GitHub release (tag v<version>)
# next to the Windows setup. Installed Mac copies then update themselves from it.
set -e
cd "$(dirname "$0")/.."
GODOT=${1:-godot}
V=$(grep '^config/version=' project.godot | sed 's/.*="\(.*\)"/\1/')
mkdir -p build dist
"$GODOT" --headless --path . --import >/dev/null 2>&1 || true
"$GODOT" --headless --path . --export-release macOS build/AirplaneRescue-mac.zip
cp build/AirplaneRescue-mac.zip "dist/AirplaneRescue-$V-mac.zip"
ls -la "dist/AirplaneRescue-$V-mac.zip"
