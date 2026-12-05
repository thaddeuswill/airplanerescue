# Shortest path to 1.0 (2026-12-04)

Basis: `docs/research/v1-milestone-roadmap.md` (M4 beta: feature freeze, bugs and feel only; M5: performance, packaging, gold build) and `docs/ROADMAP_STATUS.md`.
The game is past content-complete for a first release: 59 faults and scenes, the apprenticeship, weather and a night field. Thad's player testing is done (findings not yet filed).

## Feature freeze (Thad said yes, 2026-12-04)
Nothing new from here except what the list below needs. After 1.0, not before: W2 character look, W3 props, W4 nature, W5 toolboxes, W6 layouts, W7 3D consumables, W9 composition, W10 charm (removed 2026-12-04, to be redone one at a time), W8 servicing realism, W11 to W18, W20 plane spot (stopped unstarted), R1 debrief, cash sink, weather/wind rules.

## Critical path, in order
1. **File the player-test findings** (Thad: paste the notes). Each stall becomes a bug and is fixed first. Nothing else outranks this.
2. **Frame cost** (tips 46, 47). W3/W4 added about 35-40k triangles on some fields; measure draw calls and frame time at 1280x720 on a modest GPU, set the quality presets from the numbers. Needs a real GPU run (`--field-cost` exists).
3. **First-launch settings** (49): pick a quality preset on first run.
4. **Clean exit and focus errors** (48) — DONE 2026-12-05: the sound node lets go of its streams on exit; no leak warnings, no `grab_focus` errors in the tutorial self-test. the ObjectDB leak warnings and the `grab_focus` "not inside tree" errors in the tutorial self-test.
5. **Listening pass** (Thad's ears): BT2 cranking, rain, crickets, cicadas. Values are audio guesses.
6. **Open art decisions** (CLAUDE.md audit step 6): what ships with placeholder art vs painted art. Thad decides; anything unpainted draws a placeholder today.
7. **README controls fix** and the other Bugs-and-debts items in `docs/BACKLOG.md`.
8. **Gold-master playthrough** (50) on clean Windows and Mac installs: fresh install, full career start, save, update path. The Mac installer and updater are untested on a real Mac.
9. **Ship**: bump `config/version` to 1.0.0, `tools/build_release.ps1`, Thad attaches the setup .exe and `-mac.zip` to the `v1.0.0` release.

## What an agent can do now vs what needs Thad
Agents: 3, 4, 7, the code half of 2, a scripted playthrough for 8 (`tools/regress.py` plus a fresh-save run). Thad: 1, 5, 6, the Mac run, publishing.

## Status note (Thad, 2026-12-04)
Thad: "everything is good", after the list of what only he could do (player-test findings, listening pass, art decisions, frame cost, Mac check, publishing). Read as: no player-test findings to file and no changes to the sounds or art. The frame-cost run on a real GPU, the Mac install check and publishing the release are still his and are not confirmed.
