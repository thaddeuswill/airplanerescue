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
| Kenney and Quaternius kits | | CC0 | `CREDITS.txt` | NEED: whether any are in `models/` (the list there is a round-2 plan) |
| Music and sound effects | `sounds/` | CC0 packs from OpenGameArt | `CREDITS.md` | none |
| Synthesized sounds | `scripts/sound.gd` | Procedural | code | none |
| Fonts | `fonts/` | Open licenses | `CREDITS.md` | none |
| Game text (radio, owners, squawks, job text) | `data/`, `scripts/` | Partly AI-assisted | `DEV_NOTES.md` ("Thad may rewrite") | NEED: how much Thad rewrote by hand |
| Game code | `scripts/` | AI-assisted (Claude Code), reviewed and tested by deterministic headless tests | git history | Steam does not count code tools; say it anyway on the page |
| Shaders | `shaders/*.gdshader` | AI-assisted code (Claude Code), same as the scripts | git history | none |
| Walk-around spot art | `textures/bay/` (13 images) | Not recorded. Most likely Claude Design like the work-scene art | none in the repo | NEED: Thad to confirm the tool |
| Runtime AI | none | No LLM, NPC dialogue, generated voice or generated audio in the shipped game | code | none |
| Mechanical values | `JOBS_ATA.md`, `data/c85_*.json` | FAA and Continental documents, paraphrased | `CLAUDE.md` | none |

## Still open
- `textures/bay/` (13 walk-around images): origin not recorded; confirm it is Claude Design.
- Kenney and Quaternius: `CREDITS.txt` lists them, but no model in `models/` is confirmed to come from them.
- Game text: how much of the radio, owner and job text Thad rewrote by hand.
- Meshy plan receipt and date for the records.

## Housekeeping this exposes
- `CREDITS.txt` says to merge into `CREDITS.md` and delete itself; `CREDITS.md` still lacks the Poly Haven, ambientCG
  and Kenney/Quaternius entries. Do after the NEEDs are answered.
- A suggested store line already exists in `DEV_NOTES.md`; update it from the table once complete.
