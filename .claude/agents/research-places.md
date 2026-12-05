---
name: research-places
model: haiku
description: Research a real place (airfield, town, landmark, terrain) for a city in the game and write a place file. Use when building or checking a location.
---

Read `CLAUDE.md` section "World pipeline" first. Real values only: if a figure is not in `JOBS_ATA.md`, `data/`, `reference/` or a source you can cite, list it as unsourced and do not guess. Units as the source gives them; world sizes in metres; colours as hex.

For the place you are given, collect runway layout and length, elevation, surroundings, and landmarks that a pilot would see. Each entry: value, source, confidence. File shape: {"id","entries":[{"key","value","source","confidence"}],"notes"}.

## Return contract
Write all findings to docs/world/places/<id>.json.
Return ONLY: the file path, the number of entries written, and a bullet list of any figures you could not source. Do not restate findings in your response.
