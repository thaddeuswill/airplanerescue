#!/bin/bash
# Double-click to pull the latest fixes and play. No builds, no downloads of the game.
# Needs once: git, and Godot 4.7.2 in /Applications (Godot.app) -- https://godotengine.org/download
cd "$(dirname "$0")/.." || exit 1
BRANCH=$(git rev-parse --abbrev-ref HEAD)
echo "Updating $BRANCH ..."
git pull --ff-only origin "$BRANCH" || echo "(couldn't update, playing what you have)"
GODOT=""
for g in /Applications/Godot.app/Contents/MacOS/Godot "$HOME/Applications/Godot.app/Contents/MacOS/Godot" "$(command -v godot)"; do
  [ -x "$g" ] && GODOT="$g" && break
done
if [ -z "$GODOT" ]; then echo "Godot not found. Put Godot.app in /Applications."; read -r -p "Press Return"; exit 1; fi
exec "$GODOT" --path .
