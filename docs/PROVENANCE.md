# Asset provenance (confirmed by Thad 2026-12-06; commercial rights confirmed for every AI-made group; open items at the end)

Purpose: Steam's AI-content survey, the itch page, `CREDITS.md` and clean IP records. Sources named in the Evidence
column are files in this repo. Nothing here is guessed; unknowns say NEED.

| Asset group | Where | Origin | Evidence | Open |
|---|---|---|---|---|
| Piper J-3 Cub model | `models/plane_cub.glb` | Human-made, third party: FlightGear J3Cub (Don Lavelle, David Megginson, Jim Wilson), **GPLv3** | `CREDITS.md`, `DEV_NOTES.md` | **Decision: replace the Cub before a paid release** (GPLv3). Until it is replaced the download must carry the GPL text and the model source in `models_raw/j3cub_fg/`. Backlog R2 |
| Part, building, vehicle, prop, tree and cactus models | `models/*.glb` | AI-generated (Meshy), decimated by `tools/optimize_models.py` | `MODELS.md`, `README.md`, `DEV_NOTES.md` | Paid Meshy plan (Thad): private, customer-owned, commercial rights confirmed. Keep the plan receipt/date with the records. Open: any Kenney/Quaternius models in `models/` |
| Work-scene art (317 images), catalog and manual figures | `textures/work/`, `textures/manual/`, `textures/catalog/` | AI-made with Claude Design only, reviewed and integrated by hand (Thad); commercial rights confirmed | `DEV_NOTES.md`, `ART_PROMPTS.md` | none |
| Carb heat scene art | `textures/work/carb_heat_*.png` | Procedural (script) | `tools/draw_carb_heat.py` | none; code written with Claude |
| Toolbox drawer art, 3D toolbox texture and roughness | `textures/toolbox/` | Procedural (script) | `tools/draw_toolbox_*.py` | none |
| Tiling and PBR textures | `textures/*.png` | CC0, Poly Haven and ambientCG (round 2); earlier 256 px set | `CREDITS.txt` | Textures not in `CREDITS.txt` (round-1 set, `plane_body`, `ground_grass`, `runway_asphalt`, `ghost_signs`, logo art, night sky, part icons): AI-made with the same tool (Thad) |
| Sky | `textures/sky_golden.png`, `sky_night.png` | Poly Haven CC0 (golden); night sky AI-made (Thad) | `CREDITS.txt` | none |
| UI icons | `textures/icon_*.png`, HUD icons | Part icons AI-made (Thad); HUD and catalog icons drawn by script for some | tools | none |
| Kenney and Quaternius kits | none shipped | CC0 kits named in `CREDITS.txt` and `DEV_NOTES.md` as a plan. **Scan result 2026-12-06: no Kenney or Quaternius file has ever been committed** (`git log --all` finds no `kenney`/`quaternius`/`_downloads` path; no `colormap.png` in any model). `tools/pack_glb.py` (added 2026-11-13) exists to import them but nothing was imported. The `barrel_a`, `crate_a`, `toolbox` and `tree_broadleaf_a/b/c` glbs carry the `trimesh` exporter tag and no materials, and predate `pack_glb.py` (commit 8b9eda6, 2026-11-03); they are not Kenney geometry | `git log --all`, glb headers, `DEV_NOTES.md` lines 129-173 | The exact generator of those trimesh-tagged glbs (Meshy export re-saved by `optimize_models.py`, or hand-built) is not recorded; treat as Meshy-origin AI/procedural. `CREDITS.txt` credits to Kenney/Quaternius should be removed or marked "not used" unless Thad imports a kit |
| Music and sound effects | `sounds/` | CC0 packs from OpenGameArt | `CREDITS.md` | none |
| Synthesized sounds | `scripts/sound.gd` | Procedural | code | none |
| Fonts | `fonts/` | Open licenses | `CREDITS.md` | none |
| Game text (radio, owners, squawks, job text) | `data/`, `scripts/` | AI-written by Claude Code, direction and edits by Thad. Git cannot split human from AI: both commit under the repo, and the "thaddeuswill" commits include sessions where Claude wrote the code. Raw counts (2026-12-06, lines added): `scripts/` 10,759 thaddeuswill vs 15,526 Claude; `data/` 1,360 vs 5,463; `data/job_text.json` first 1,360-line commit is under thaddeuswill (10e8c92, a Claude-run design pass) | `git log --numstat` | Disclose as "AI-written, human-directed". Thad may add a rewrite percentage if he knows it |
| Game code | `scripts/` | AI-assisted (Claude Code), reviewed and tested by deterministic headless tests | git history | Steam does not count code tools; say it anyway on the page |
| Shaders | `shaders/*.gdshader` | AI-assisted code (Claude Code), same as the scripts | git history | none |
| Walk-around spot art | `textures/bay/` (13 images) | AI-made with Claude Design, recorded as such (2026-12-06, from repo evidence; Thad's own answer was "Claude Design only" for art) | `ART_PROMPTS.md` section 7 requests them; added in commit 5c0c8d6 (2026-11-14) with no generator tool anywhere in `tools/` that draws them | none; Thad can overrule |
| Runtime AI | none | No LLM, NPC dialogue, generated voice or generated audio in the shipped game | code | none |
| Mechanical values | `JOBS_ATA.md`, `data/c85_*.json` | FAA and Continental documents, paraphrased | `CLAUDE.md` | none |

## Still open
- Resolved 2026-12-06 from repo evidence: bay art (Claude Design), Kenney/Quaternius (none shipped), game text (AI-written, human-directed; git cannot do better).
- The generator of the trimesh-tagged glbs (barrel, crate, toolbox, trees): Thad to say if they were Meshy.
- Meshy plan receipt/invoice ID and date: Thad to paste below before v1.0.

Meshy receipt / invoice ID: ______   plan start date: ______

## Housekeeping this exposes
- `CREDITS.txt` says to merge into `CREDITS.md` and delete itself; `CREDITS.md` still lacks the Poly Haven, ambientCG
  and Kenney/Quaternius entries. Do after the NEEDs are answered.
- A suggested store line already exists in `DEV_NOTES.md`; update it from the table once complete.
