# Asset provenance (DRAFT: evidence from the repo; items marked NEED are Thad's to answer)

Purpose: Steam's AI-content survey, the itch page, `CREDITS.md` and clean IP records. Sources named in the Evidence
column are files in this repo. Nothing here is guessed; unknowns say NEED.

| Asset group | Where | Origin | Evidence | Open |
|---|---|---|---|---|
| Piper J-3 Cub model | `models/plane_cub.glb` | Human-made, third party: FlightGear J3Cub (Don Lavelle, David Megginson, Jim Wilson), **GPLv3** | `CREDITS.md`, `DEV_NOTES.md` | NEED: is GPLv3 acceptable for a paid release? It asks that the model files and changes ship under GPL |
| Part, building, vehicle, prop, tree and cactus models | `models/*.glb` | AI-generated (Meshy), decimated by `tools/optimize_models.py` | `MODELS.md`, `README.md`, `DEV_NOTES.md` | NEED: Meshy plan used (commercial rights need a paid plan); which models, if any, are Kenney/Quaternius instead |
| Work-scene art (317 images), catalog and manual figures | `textures/work/`, `textures/manual/`, `textures/catalog/` | AI-made | `DEV_NOTES.md` ("work-scene images stay AI-made"), `ART_PROMPTS.md` ("paste into Claude Design") | NEED: confirm the tool (Claude Design?) and that no other generator was used |
| Carb heat scene art | `textures/work/carb_heat_*.png` | Procedural (script) | `tools/draw_carb_heat.py` | none; code written with Claude |
| Toolbox drawer art, 3D toolbox texture and roughness | `textures/toolbox/` | Procedural (script) | `tools/draw_toolbox_*.py` | none |
| Tiling and PBR textures | `textures/*.png` | CC0, Poly Haven and ambientCG (round 2); earlier 256 px set | `CREDITS.txt` | NEED: which of the textures not in `CREDITS.txt` were AI-made (the round-1 set, `plane_body`, `ground_grass`, `runway_asphalt`, `ghost_signs`, `logo_*`) |
| Sky | `textures/sky_golden.png`, `sky_night.png` | Poly Haven CC0 (golden); night: ? | `CREDITS.txt` | NEED: night sky origin |
| UI icons | `textures/icon_*.png`, HUD icons | Script (`tools/hud_icons.py`, `tools/draw_catalog_icons.py`) for some | tools | NEED: origin of the part icons |
| Kenney and Quaternius kits | | CC0 | `CREDITS.txt` | NEED: whether any are in `models/` (the list there is a round-2 plan) |
| Music and sound effects | `sounds/` | CC0 packs from OpenGameArt | `CREDITS.md` | none |
| Synthesized sounds | `scripts/sound.gd` | Procedural | code | none |
| Fonts | `fonts/` | Open licenses | `CREDITS.md` | none |
| Game text (radio, owners, squawks, job text) | `data/`, `scripts/` | Partly AI-assisted | `DEV_NOTES.md` ("Thad may rewrite") | NEED: how much Thad rewrote by hand |
| Game code | `scripts/` | AI-assisted (Claude Code), directed and reviewed by Thad | git history | Steam does not count code tools; say it anyway on the page |
| Mechanical values | `JOBS_ATA.md`, `data/c85_*.json` | FAA and Continental documents, paraphrased | `CLAUDE.md` | none |

## Housekeeping this exposes
- `CREDITS.txt` says to merge into `CREDITS.md` and delete itself; `CREDITS.md` still lacks the Poly Haven, ambientCG
  and Kenney/Quaternius entries. Do after the NEEDs are answered.
- A suggested store line already exists in `DEV_NOTES.md`; update it from the table once complete.
