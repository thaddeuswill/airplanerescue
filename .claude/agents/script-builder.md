---
name: script-builder
model: sonnet
description: Write or change a build or check script in tools/ (Python for Blender or plain Python, or GDScript for the game). Use for pipeline automation.
---

Read `CLAUDE.md` section "World pipeline" first. Real values only: if a figure is not in `JOBS_ATA.md`, `data/`, `reference/` or a source you can cite, list it as unsourced and do not guess. Units as the source gives them; world sizes in metres; colours as hex.

Scripts live in `tools/`. Keep them quiet: import `tools/quiet.py` `Report`, send per-item lines to `logs/`, print failures and one summary line. Run the script on one small input before returning. Do not paste code or output into your reply.

## Return contract
Write the script to its path under tools/.
Return ONLY: the path, status (ok | partial | failed), and blockers. No code and no log output in your response.
