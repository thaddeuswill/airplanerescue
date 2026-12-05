---
name: shading
description: Set up materials and textures for a world model from the colors block of its spec. Use after detail modeling.
---

Read `CLAUDE.md` section "World pipeline" first. Real values only: if a figure is not in `JOBS_ATA.md`, `data/`, `reference/` or a source you can cite, list it as unsourced and do not guess. Units as the source gives them; world sizes in metres; colours as hex.

Use only the hex values in the spec's `colors` block. A part with no colour listed is a blocker, not a guess.

## Return contract
Write the result to models_raw/<id>.glb.
Return ONLY: the path, status (ok | partial | failed), and blockers (parts with no sourced colour).
