# Overnight report, 2026-12-06

Branch `claude/hopeful-davinci-t93srx` (dev). `main` is at 0b84fe4 and holds M6, P6 and P5 (merged earlier today).
Nothing was refactored in `main.gd` and no gameplay was added. No blocker needed a `wip/overnight-*` branch.

## 1. What was done, and why

| Task | Result | Commit | Files |
|---|---|---|---|
| A. Provenance and credits (P1) | Done. All `?` rows answered with Thad's confirmed facts; AI disclosure wording in `CREDITS.md` for Steam and itch: 2D art by Claude Design, 3D props by Meshy (paid), code by Claude Code, no runtime AI. R2 (replace the GPL Cub) rewritten as release-blocking with scale, pivots and the named removable parts. | b718030 | `docs/PROVENANCE.md`, `CREDITS.md`, `docs/BACKLOG.md` |
| B. Merge M6 | Already satisfied: the cactus fade (`_near_only` on saguaros 320 m, barrel cacti 160 m) merged into `main` earlier (7b1d763); `main` now 0b84fe4. Checked the line is present on `main`. | n/a | none |
| C. `tools/verify_assets.py` (P6) | Done and extended: `--json`, `--strict`, SHA-256 duplicates, GPL check on `plane_cub.glb`, oversized audio, power-of-two and 1024 px priority textures, orphans (incl. `.tscn/.tres/.cfg`), size by type. `tests/` gets a `.gdignore` so Godot never imports baseline frames. | 8a2c125 | `tools/verify_assets.py`, `tests/.gdignore`, `CLAUDE.md`, `docs/BACKLOG.md` |
| D. Image diff (P5) | Done: `tools/regress.py --baseline` and `--compare` run `tools/visual_regress.py` (13 fixed frames vs `tests/visual/`), red heat maps on a failed frame in `logs/visual_<date>/`, determinism flags documented. Identical render: pass. Darkened baselines: both caught (mean 61 and 35). Baselines restored. | 14334d6 (and 7b330a6 earlier) | `tools/regress.py`, `tools/visual_regress.py` |
| E. Sign-off checklists | Done: `docs/MORNING_SIGNOFF_P4_P7.md`, 10 GPU scenes with budgets, 17 audio checks (8 loops, 9 balance). Corrected two source names after checking `sound.gd` and `work.gd`. | 1d59990, then a correction | `docs/MORNING_SIGNOFF_P4_P7.md` |
| F. Hardening | One real bug found and fixed (below); 24 seeds, monkey and economy runs all green. | 57957b4 | `scripts/tutorial.gd`, `scripts/selftest.gd` |

Why these choices: Tasks A, C and D partly overlapped work already done today (P1, P6, P5), so I checked each against your spec and added what was missing rather than redo it. `visual_regress.py` stays its own script because it needs a display and must not run alongside other Godot jobs (shared container memory); `regress.py` calls it, so one entry point still works.

## 2. Test and audit results

- `tools/verify_assets.py`: 618 items, 0 failures. `--strict` fails on 2 warnings, both real and deliberate: `plane_cub.glb` is GPLv3 (R2) and `sounds/music/one_step_at_a_time.wav` is 26 MB uncompressed (new backlog M9). 140.6 MB of source assets ship (png 80.9, wav 32.5, glb 24.6, jpg 4.4, mp3 3.5, ogg 3.2). Identical scene pieces (same bytes by design) are logged as notes, not warnings.
- `tools/regress.py --quick`: 4 of 4 pass after every task.
- 24 new seeds of the self-test (101 to 2424, easy, medium and hard in rotation, four at a time): 24 of 24 `SELF-TEST PASS`, no script errors.
- Monkey bot, seeds 11, 22, 33 (2 minutes each): no stuck states. Seed 11 raised 2 script errors in `tutorial.gd` (`_draw_tour`: index 6 out of bounds, then `draw_rect` on null): a second NEXT press on the last tour page, then one redraw after the card was freed. Fixed with two guards. Added an edge test that presses NEXT past the last page and calls `_draw_tour`: it raises 4 script errors without the fix and none with it. Re-run of seed 11: no errors.
- Economy simulation, 30 careers per row: PASS. Starved careers 0% in every row except hard and sloppy (13%), which is the designed pressure. No negative-money or infinite-money loop.
- Provenance cross-check against `verify_assets.py`: every asset folder is named in `docs/PROVENANCE.md` or `CREDITS.md` except `textures/bay/` (13 images) and `shaders/`. Shaders added (code). `textures/bay/` origin is not recorded: added as an open question.
- Not run: the full 10-run `regress.py` set and `--text-fit` after the tour fix (the quick set and the self-test cover the touched code; text-fit passed earlier today after the credits change).

## 3. Issues and isolated branches
None. No task hit a failing test, conflict or 3 failed attempts, so there is no `wip/overnight-*` branch. Backlog items added: M9 (26 MB music wav, waits for the P7 listening pass).

## 4. Morning next steps
1. **P4, GPU frame cost.** Follow `docs/MORNING_SIGNOFF_P4_P7.md`. Then rebaseline on your GPU if you want the image diff to match it:
```bash
python3 tools/visual_regress.py --baseline --godot /path/to/godot
```
2. **P7, headphone pass.** Same file, second half. Afterwards decide M9 (convert the music track to Ogg).
3. **Cub replacement (R2, blocks release).** Pick the source: your own model, a commission, or Meshy on the paid plan. Requirements are in `docs/BACKLOG.md` under R2. `python3 tools/verify_assets.py --strict` stays red until it is done.
4. **Answer the open provenance items** in `docs/PROVENANCE.md`: `textures/bay/` origin, Kenney/Quaternius in `models/`, how much game text you rewrote, the Meshy receipt. Then fill in the Steamworks survey and the itch metadata from `docs/STORE_DISCLOSURE.md`.
5. **Merge dev to main** when you are happy: Task A, C, D, E and the tour fix are on dev only.
```bash
git checkout main && git merge --no-ff claude/hopeful-davinci-t93srx && git push origin main
```

## Continuation Addendum (2026-12-06)
Same rules: dev only, no `main.gd` refactor, feature freeze. No task stalled, so no `wip/overnight-*` branch.

| Item | Result |
|---|---|
| Full `tools/regress.py` (10 runs: plain x3, easy, hard, all-faults, lessons 1-3, text-fit) | 10 of 10 pass |
| `--text-fit` run alone (final tutorial page and buttons after the double-NEXT fix) | PASS; the tightest sheet is `settings_access` at the largest text size, 1060x660 of 1280x720 |
| 30 extra monkey seeds (101-130, 1 min each, headless) | 30 of 30 clean: 0 script errors, 0 stuck, 0 low-FPS (about 1,600-1,800 inputs and 10-14 screens each) |
| `tools/verify_assets.py` | 618 items, 0 failures, 2 deliberate warnings (GPL Cub R2; music wav, now noted as importing to a smaller sample) |
| M9 music audit | Corrected: Godot ships a ~5.5 MB sample, not 26 MB, so Ogg q5 saves about 2.3 MB of download (23 MB of repo). Candidates are local and gitignored; A/B steps are in `docs/MORNING_SIGNOFF_P4_P7.md` (P7 addendum). Source wav untouched |
| Provenance | `textures/bay/` recorded as Claude Design; no Kenney or Quaternius file was ever committed (CREDITS.txt marks them not used); game text recorded as AI-written, human-directed (git cannot split it further) |
| `docs/CUB_REPLACEMENT_SPEC.md` | Written: placement and scale contract, three code-referenced nodes (`tyre_l`, `rudder`, `antenna_elt`), hinge pivots, zones, sockets, no collision or animation in the glb |

Needs Thad: paste the Meshy receipt ID into `docs/PROVENANCE.md`; say whether the trimesh-tagged glbs (barrel, crate, toolbox, trees) were Meshy; the P7 listening pass; R2.
Unverified in the spec: the first-person cockpit camera position relative to the model.
