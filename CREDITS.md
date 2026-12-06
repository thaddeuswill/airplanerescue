# Credits

Game by thaddeuswill. Built with [Godot Engine](https://godotengine.org) (MIT license).

Plane model: Piper J-3 Cub for FlightGear by Don Lavelle (model), David Megginson and Jim Wilson, GPLv3 ([source](https://github.com/wlbragg/J3Cub)). Converted for this game; the original files and license are in `models_raw/j3cub_fg/`.

All audio below is CC0 (public domain) from OpenGameArt.org. `tools/prep_audio.py` cuts the packs into `sounds/`.

| Used for | Source |
|---|---|
| Music | [One Step at a Time](https://opengameart.org/content/one-step-at-a-time), [La Da Da Guitar](https://opengameart.org/content/ladada-guitar), [Apple Cider](https://opengameart.org/content/apple-cider) |
| Ratchet, tray clinks, scrapes, drops | [68 workshop sounds](https://opengameart.org/content/68-workshop-sounds) |
| Sheet-metal panels | [100 CC0 metal and wood SFX](https://opengameart.org/content/100-cc0-metal-and-wood-sfx) |
| Clicks, clunks, torque click | [Mechanical sounds](https://opengameart.org/content/mechanical-sounds), by Brian MacIntosh |
| Hangar room tone | [The Shop](https://opengameart.org/content/the-shop), by LEGIT Audio |
| Rag and sweeping | [202 more sound effects](https://opengameart.org/content/202-more-sound-effects) |
| Aerosol, air pump, liquid | [100 CC0 SFX #2](https://opengameart.org/content/100-cc0-sfx-2) |

Rendered by `tools/prep_audio.py`, no recording: straw. Wind, engine, birds and small cues are synthesized in `scripts/sound.gd`.

## Textures and sky (CC0)
- Poly Haven (polyhaven.com): sky (Kloppenheim 06, Pure Sky), Concrete Floor Worn 001, Weathered Brown Planks, Wood Planks Grey, Red Brick
- ambientCG (ambientcg.com): Gravel023, Gravel025, Ground109, PaintedMetal012, PaintedMetal004, CorrugatedSteel007A, CorrugatedSteel009, Leather038, PaintedWood003, PaintedWood009C

## AI-generated content (store disclosure wording)
Pre-generated, made during development and shipped as files:
- 2D art: the work-scene, walk-around spot, catalog and manual pictures, the icons and the remaining textures were generated with Claude Design, then reviewed and placed by hand.
- Game text (radio, owners, job and manual text): written with Claude Code and directed and edited by the developer.
- 3D models: the props, parts, buildings and vehicle (barrels, crates, trees, cacti, hangar, parts shed, fuel truck, repair parts) were generated with Meshy on a paid plan, then decimated and reviewed by hand.
- Code: written with Claude Code, reviewed and checked by deterministic headless tests.
- Procedural art drawn by the scripts in `tools/`.

No Kenney or Quaternius assets are in the game (checked 2026-12-06). Nothing is generated while the game runs: no runtime AI, no language models, no AI dialogue, voice or audio. The Piper J-3 Cub model is human-made (FlightGear J3Cub, GPLv3) and is being replaced before the paid release. Full table: `docs/PROVENANCE.md`; store answers: `docs/STORE_DISCLOSURE.md`.

## Fonts
- Yellowtail by Astigmatic, Apache License 2.0 (`fonts/LICENSE-Yellowtail.txt`)
- Big Shoulders Display, SIL Open Font License (`fonts/OFL-BigShouldersDisplay.txt`)
