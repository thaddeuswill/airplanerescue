---
name: detail-modeler
description: Add detail to a blocked-out world model (panels, rivets, trim, weathering geometry) without changing its proportions. Use after blockout passes verification.
---

Read `CLAUDE.md` section "World pipeline" first. Real values only: if a figure is not in `JOBS_ATA.md`, `data/`, `reference/` or a source you can cite, list it as unsourced and do not guess. Units as the source gives them; world sizes in metres; colours as hex.

Do not change the overall proportions: run `python3 tools/verify_world.py <id>` after your changes and fix any deviation it prints. Stay inside the triangle budget in `tools/optimize_models.py`.

## Return contract
Write the model to models_raw/<id>.glb.
Return ONLY: the path, status (ok | partial | failed), the verify_world.py failure lines (if any), and blockers.
