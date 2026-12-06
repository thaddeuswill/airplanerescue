# Asset provenance (DRAFT, Thad to complete before release)

Purpose: Steam's AI-content survey and clean IP records. Only what the repo itself shows is filled in. Everything
marked ? needs Thad.

| Asset group | Where | Origin | Tool or source | Notes |
|---|---|---|---|---|
| Piper J-3 Cub model | `models/plane_cub.glb` | Third party | FlightGear J3Cub, GPLv3, converted | in `CREDITS.md` |
| Part, prop, building, vehicle models | `models/*.glb` | AI-generated, then decimated | Meshy (per README / `tools/optimize_models.py`) | ? confirm each; Meshy terms allow commercial use on paid plans ? |
| Hangar toolbox chest | `scripts/main.gd` `_toolbox_chest` | Procedural (code) | none | built from primitives |
| Toolbox drawer art, toolbox texture and roughness | `textures/toolbox/` | Procedural (PIL scripts) | `tools/draw_toolbox_*.py` | code written with Claude |
| Carb heat scene art | `textures/work/carb_heat_*.png` | Procedural | `tools/draw_carb_heat.py` | code written with Claude |
| Other work-scene art, manual figures | `textures/work/`, `textures/manual/` | ? | ? | `ART_PROMPTS.md` suggests image generation |
| World and tiling textures | `textures/*.png` | ? | ? | |
| UI icons | `textures/icon_*.png` | ? (`tools/hud_icons.py` for HUD icons) | | |
| Music and sound effects | `sounds/` | CC0 | OpenGameArt packs | in `CREDITS.md` |
| Synthesized sounds | `scripts/sound.gd` | Procedural | code | |
| Fonts | `fonts/` | Licensed open fonts | Google Fonts | in `CREDITS.md` |
| Game code | `scripts/` | AI-assisted (Claude Code), human-directed and reviewed | | state this in the store disclosure |
| Mechanical values | `JOBS_ATA.md`, `data/c85_*.json` | FAA and Continental documents | | paraphrased, not copied |
