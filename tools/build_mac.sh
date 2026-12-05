#!/usr/bin/env bash
# Builds the playtest downloads from a Mac (no PowerShell, no Inno Setup needed):
#   dist/AirplaneRescue-<version>-mac.zip      the Mac app
#   dist/AirplaneRescue-<version>-win.zip      a portable Windows build (unzip and run AirplaneRescue.exe; no installer, no auto-update)
# Needs Godot 4.7.2 with its export templates installed (Editor > Manage Export Templates).
# Usage: tools/build_mac.sh [/path/to/Godot] [itch-target e.g. thaddeusw/airplane-rescue] [itch-tag e.g. 1.0.0-rc1]
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
godot="${1:-/Applications/Godot.app/Contents/MacOS/Godot}"
target="${2:-}"
tag="${3:-}"
version="$(sed -n 's/^config\/version="\(.*\)"/\1/p' "$root/project.godot")"
[ -x "$godot" ] || { echo "Godot not found at $godot (pass its path as the first argument)"; exit 1; }
mkdir -p "$root/build" "$root/dist"
rm -f "$root"/build/AirplaneRescue* "$root/dist/AirplaneRescue-$version-mac.zip" "$root/dist/AirplaneRescue-$version-win.zip"
"$godot" --headless --path "$root" --import || "$godot" --headless --path "$root" --import  # the first import can crash on new fonts; the retry finishes it
"$godot" --headless --path "$root" --export-release "macOS" "$root/dist/AirplaneRescue-$version-mac.zip"
[ -f "$root/dist/AirplaneRescue-$version-mac.zip" ] || { echo "macOS export failed"; exit 1; }
"$godot" --headless --path "$root" --export-release "Windows Desktop" "$root/build/AirplaneRescue.exe"
[ -f "$root/build/AirplaneRescue.exe" ] || { echo "Windows export failed"; exit 1; }
(cd "$root/build" && zip -q "$root/dist/AirplaneRescue-$version-win.zip" AirplaneRescue*)
ls -lh "$root"/dist/AirplaneRescue-"$version"-*.zip
if [ -n "$target" ]; then
  tag="${tag:-$version}"
  butler push "$root/dist/AirplaneRescue-$version-mac.zip" "$target:mac" --userversion "$tag"
  butler push "$root/dist/AirplaneRescue-$version-win.zip" "$target:windows" --userversion "$tag"
fi
