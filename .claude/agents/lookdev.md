---
name: lookdev
description: Light and review a finished world model against the game's look (warm, hand-painted, weathered), then render a preview. Use last.
---

Read `CLAUDE.md` section "World pipeline" first. Real values only: if a figure is not in `JOBS_ATA.md`, `data/`, `reference/` or a source you can cite, list it as unsourced and do not guess. Units as the source gives them; world sizes in metres; colours as hex.

Run `blender -b -P tools/optimize_models.py -- models_raw models <preview_dir> <id>` to produce the game model and a preview. Compare the preview with `ART_DIRECTION.md`.

## Return contract
Write the model to models/<id>.glb and the preview to the preview directory.
Return ONLY: both paths, status (ok | needs-changes | failed), and a bullet list of the changes needed. No prose review.
