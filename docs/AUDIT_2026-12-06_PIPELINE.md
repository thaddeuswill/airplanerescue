# AI-assisted pipeline audit (100 points), 2026-12-06

Method: the 100-point list checked against the repo (code, tools, docs, data) and against what the self-test, monkey
bot and economy sim already do. Counts come from the files. "N/A" = the game has no such system.

## Strong already
- **Static typing (4):** 2,834 typed `var`s against 97 untyped; 747 of 750 functions declare a return type.
- **Context files (2, 15):** `CLAUDE.md` holds structure, conventions, engine version and the settled decisions.
- **Data apart from logic (6):** `data/*.json` (manual, parts, job text, toolbox drawers). Faults, tests and supplies
  still live in `main.gd` as data tables.
- **Tests (7, 81, 83, 89, 90):** headless self-test plays whole rescues through real code; `--all-faults`, lessons,
  difficulty, text-fit, hang watchdog and boot guard; `tools/regress.py`; `scripts/monkey.gd` fuzzes keys and clicks
  with a seed (stuck, low-FPS and memory logging); `--economy-sim` is the Monte Carlo money run (90).
- **Seeds (16):** every run prints `seed=`; `--seed=` replays the job and faults.
- **Verification loop (5):** `--shot`, `--scene-shots`, `--world-shots`, `--press-shots`, `--toolbox-shots` capture frames;
  script errors fail the run.
- **Build scripts (17):** `build_release.ps1`, `build_mac.sh`, `itch_push.ps1`; export excludes keep tools, docs, raw models out.
- **Process (10, 93, 98, 99):** `docs/PROCESS.md` (plan, risk gate, verify, review), feature freeze, backlog first,
  Godot pinned at 4.7.2, human sign-off on visual changes (Thad's one-change rule).
- **Style bible (22, 29):** `ART_DIRECTION.md`, `TEXTURES.md`, `MODELS.md`, `ART_PROMPTS.md`.
- **Narrative (59, 69, 70, 79):** the pilot's squawk describes symptoms, never the cause; story and job text authored
  (`data/job_text.json`, service-manual style); logbook entries and papers are in-world artifacts.
- **Audio (62, 64, 65):** CC0 sound packs cut by `tools/prep_audio.py`, tool loops and one-shots randomized in `sound.gd`;
  hangar room tone and radio filter exist.
- **Silent failures (11):** GDScript has no try/catch; the loader/boot guard fails loudly on a bad script.

## Not applicable (no runtime AI, no characters)
41-60 (no LLM, NPC or pathfinding: owners and radio are authored text, which is also why 44 and 60 hold: nothing
depends on a cloud service), 66-68, 71, 72, 74, 76, 77, 80 (no localization yet), 96 (no crash telemetry), 85.

## Gaps and risks (new backlog items P1-P8)
- **P1. Provenance and AI disclosure (86, 87, 92, 95):** `CREDITS.md` credits Godot, the Cub model, audio and fonts, but
  nothing says which models, textures or art were AI-generated, nor that code is AI-assisted. Steam and itch ask. A draft
  manifest is in `docs/PROVENANCE.md`; Thad must fill in what he generated and with which tool before release.
- **P2. `main.gd` is 7,714 lines (1, 3):** world, UI, save, settings, economy and rules in one file; `work.gd` 2,040.
  Splitting is real risk under the freeze; do it after 1.0, one subsystem at a time, with the self-test as the net.
- **P3. No `ARCHITECTURE.md` (2):** `CLAUDE.md` has a file table but not the signal flow or the state diagram
  (panel kinds, ferry, tutorial, job lifecycle). Worth one page after 1.0.
- **P4. Per-frame work (13):** `main.gd` has 7,714 lines and several `_process` hooks; `_aimed_marker` loops all zones and
  unprojects each frame. Profile on a real GPU before touching; no evidence of a problem yet. (Thad's frame-cost run.)
- **P5. No automated visual regression (84):** shots exist but are eyeballed. A simple image-diff step in
  `tools/regress.py` (mean-diff threshold per frame against a stored set) would catch lighting and texture breaks.
- **P6. No import validator (40, 94):** nothing rejects a texture over budget or a model over its triangle budget.
  A quiet `tools/verify_assets.py` (triangles per glb, texture sizes, orphans, export excludes) would automate this
  session's audits. Build-size check belongs in it.
- **P7. Loudness and loops (65, 73, 78):** sound packs are cut but not LUFS-normalized or listened for loop clicks;
  needs ears (Thad's listening pass).
- **P8. Texture consistency (23-26, 38):** tiling sizes mix 256 and 1024; no ORM packing; part normal maps are JPG;
  normal-map orientation unverified. Overlaps M5 and M8.
- Also open from the 3D audit: M5, M7, M8; hand-painted art is mixed with generated art, so (88) needs Thad's call on
  which landmarks stay hand-made.

## Not checked here
Collision layers and input map edits by hand (19: `project.godot` is touched only by Thad's rule, fine), shader
optimization (14: two small shaders, `color_vision` and `glass`), voice work (61-63, 71-78: the game has no voice).
