# CLAUDE.md

Guidance for Claude Code (and anyone else) working in this repository.

## What this is

Airplane Rescue: a first-person Godot 4.7 game about a traveling A&P mechanic. You fly to stranded
planes, find what's wrong on a walk-around and run-up, fix it in flat 2D work scenes, and fly the plane
out. The player-facing overview is `README.md`. Mechanical values come from real FAA and Continental
documents, and `JOBS_ATA.md` is where they're kept. **Don't invent a number:** if a value isn't in
`JOBS_ATA.md`, `data/c85_manual.json` or `reference/`, list it as missing and ask.

## Run and verify

The engine is Godot **4.7.2**. There's no CI. The self-test is the regression gate: it plays real
rescues through the real code and exits non-zero on failure.

```bash
godot --headless --path . -- --self-test                       # one random job; prints SELF-TEST PASS/FAIL
godot --headless --path . -- --self-test --all-faults          # every fault one plane can have at once
godot --headless --path . -- --self-test --faults=tire,magneto # a chosen set
godot --headless --path . -- --self-test --difficulty=hard     # easy, medium (default) or hard
godot --headless --path . -- --self-test --tutorial=2         # play apprenticeship lesson 1, 2 or 3
godot --headless --path . -- --self-test --economy-sim         # whole careers' money by difficulty and player; --seeds= --jobs= --base-pay= --fee= --guess= --policy=nearest
godot --path . -- --self-test --world-shots=/tmp/w:Wichita,Denver # (needs a display, see below) four views per field, day and night
godot --path . -- --self-test --press-shots=/tmp/p:Billings   # (needs a display, run at 1920x1080) UI-free cinematic stills for store pages
godot --headless --path . -- --self-test --text-fit            # every sheet fits 1280x720 at each text size (=prefix writes screenshots)
```

- Run the plain self-test several times: faults are random, so one pass proves little.
- A run that stops never passes or waits forever: a watchdog thread fails it with `SELF-TEST FAIL hang`
  and the last place it reached (frames stopped for 60 s, or the run past 420 s).
  `--hang-test=wait|frozen` hangs on purpose to prove the watchdog works.
- A script that won't parse can't start the self-test (or its watchdog): the `BootGuard` autoload
  (`scripts/boot_guard.gd`) fails the run at once with `SELF-TEST FAIL load: <file>`, and fails it if
  the self-test hasn't started within 60 s for any other reason.
- Many runs at once: give each its own `user://` folder, or they fight over one save file:
  `XDG_DATA_HOME=/tmp/run1 godot --headless --path . -- --self-test` (Linux).
- The `ERROR: Condition "(uint32_t)buff.size() != len"` line is expected. The test deliberately
  corrupts the save file to check the fallback to `.bak`.
- Screenshot runs (`--shot`) play the whole rescue like headless ones but slowly (about 15 min; the
  watchdog allows 30 with a display). The test waits on game time, not the wall clock, so a slow
  display can't cut a step short.
- Screenshots need a display: `xvfb-run -a -s "-screen 0 1280x800x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 -- --self-test --shot=prefix`.
- `--scene-shots=prefix[:scene,scene]` shoots every work scene (or the listed ones) at its start and
  part-way through. Use it to check art placement. Check at **1280x720**, the smallest supported
  window: the tool roll has to fit under the 1000 px scene.
- `godot --headless --path . --script tools/art_list.gd > art_list.json` lists every work-scene piece
  and whether its art exists (it feeds `ART_PROMPTS.md`).

## Where things live

| Path | What |
|---|---|
| `scripts/main.gd` | Game state, world, panels. `FAULTS` (every fault: name, part, cost, zone, symptom, diagnosis chain, `ground`, quiz), `TESTS` (inspections), `RUNUP_FAULTS`, `SUPPLIES`, `MAKE_MODEL` and `BASE_PAY` (every plane a J-3, named by tail number), save/load/migrate |
| `scripts/work.gd` | The 2D work scenes. `scenes()` holds every job as data; the rules and drawing are generic |
| `scripts/bay.gd` | Every walk-around spot, opened up. The engine: cowled → open → left, top, rear, underneath, firewall (`VIEWS`/`PARTS`). Every other spot is built from its jobs' paintings (`_build_spot`): the parts as installed, the broken one drawn from its `_old` art. Parts offer what you can do with what you carry (tool-gating); a written-up part keeps a "!" until it's fixed |
| `scripts/tutorial.gd` | The apprenticeship: the first three jobs taught by doing them (tour, a side-panel quest with self-ticking steps, what-the-pilot-means quiz, rewards). State in `main.tut`. Spec: `docs/quick-specs/apprenticeship-2026-11-22.md` |
| `scripts/preflight.gd` | The cockpit checklist card (before start, run-up, take-off) drawn from `ferry.card()`; explains each step and the take-off for the first two deliveries |
| `scripts/selftest.gd` | The self-test, including `_scene_tests` (every scene solved through `solve()`) and edge tests |
| `scripts/manual.gd`, `scripts/parts_book.gd` | The N-key service manual and parts book, read from `data/c85_manual.json` and `data/c85_parts.json` |
| `scripts/updater.gd` | GitHub Releases auto-update (Windows installs the setup; Mac opens the download page) |
| `JOBS_ATA.md` | Every job by ATA chapter with real-world values and what's still missing |
| `ART_PROMPTS.md`, `docs/JOB_ART_GUIDE.md`, `WORK_SCENES.md` | Art requests and how scene art is cut and named |
| `reference/` | The FAA source documents (AC 43.13-1B) |
| `docs/DEVELOPMENT_STAGES.md`, `docs/ROADMAP_STATUS.md` | The five-stage roadmap and where the game stands on each of its 50 tips |
| `docs/quick-specs/` | Short design specs for each change (what, why, acceptance criteria) |

## World pipeline (standing rules; details in `docs/world/README.md`)

- Specs before geometry: no model work without `docs/world/specs/<id>.json`. Every figure there
  cites a source and a confidence level (high, medium, low). No source: list it as missing and ask.
- World sizes in metres, colours as hex. Part and fastener values keep the units of their manual.
- Agents write to files and return paths: path, count or status, blockers. Never restate findings in a reply.
- Scripts live in `tools/` and stay quiet: use `tools/quiet.py` (`Report`), full detail to `logs/`, print failures and one summary line.
- Run `python3 tools/verify_world.py <id>` after each modeling stage.
- Repeating a job (Thad, 2026-12-04, amended 2026-12-06): the second time you do the same job by hand, write a quiet script for it in `tools/` and use that from then on. Once you've done a skill or job more than twice, it must be a Python script, and a subagent runs it (the script writes to `logs/`; the subagent returns only the path and status). Existing: `tools/regress.py` (the definition-of-done self-test set; `--quick` for four runs), `tools/verify_world.py`, `tools/visual_regress.py` (shoots 13 fixed frames, fails when one differs from `tests/visual/` by more than the noise: a lighting or texture break; `--update` after a change you meant), `tools/verify_assets.py` (asset budgets: triangles per model, texture sizes, missing or stale `.import` files, orphans, duplicates, GPL files, size that ships; fails on a budget breach, `--strict` fails on warnings too, `--json` for CI), `tools/gate.py` (the whole commit gate in one run: Cub fit and proportions, asset budgets, terrain reproducibility (`generate_biome_map.py --all` must change nothing), the vignette map, the landscape check and `regress.py --jobs 2`; `--only a,b` runs just those steps; run it through a subagent), `tools/vignette_map.py` (where every vignette stands; fails on a hard rule break or an unplaced prop), `tools/push_hangars.py` (pushes hangar models Thad wants to try out to the private `airplanerescue-assets` repo as `hangars/<name>/` with a provenance manifest; refuses any other remote, so a model can never reach the public game repo; `--dry-run`, `--batch DIR`), `tools/gold_master.py` (the scriptable half of the gold-master smoke test: fresh launch, lessons, rescue, save, relaunch, old-version migration, .bak fallback, newer-save lock; about 5 minutes).

## Work scenes (`scripts/work.gd`)

Each scene is a list of elements: `fastener`, `cover`, `part`, `task` or `view`. The header comment of
`work.gd` is the reference for the keys (`needs`, `with`, `out`, `requires`, `free`, `rest`, `note`,
`turns_prop`, `trap`, `optional`, `hook`, `dyn`, `art`, `art_rect`, `start`...).

- Scene ids match `FAULTS`/`TESTS` keys (the exception is `hand_prop`, which is started from the run-up).
- Art is `textures/work/<art>_<piece>.png`, with `_old`/`_new` for parts. `<art>` is the scene id
  unless the scene sets `"art"` to borrow another scene's set. Missing art draws a placeholder, so
  a scene works before it's painted.
- Every new scene must be solvable by `solve()`. `_scene_tests` checks this automatically. A scene it
  can't solve is a soft-lock for the player.
- Readings and dynamic art come from `main.reading()` and `main.view_art()`. Task hooks call `main.task_done()`.

## How we work (settled 2026-11-23, fixed)

**Agile iterations with a Spiral risk gate: `docs/PROCESS.md`.** Read it before starting work.
Every request goes into `docs/BACKLOG.md` first; work happens in iterations (plan, risk gate,
build, verify against the definition of done, review, retro). A mid-iteration request that refines
the item being built joins it; anything else waits in the backlog. Only crashes, lost saves,
soft-locks or a broken build jump the queue. The process itself only changes between iterations,
by Thad, written into `docs/PROCESS.md`.

## Feature freeze (Thad, 2026-12-04)

No new content before 1.0, only what `docs/V1_PLAN.md` lists: player-test fixes, performance, polish, the gold-master run and shipping. New ideas still go to `docs/BACKLOG.md`, marked after 1.0.

## One change at a time, with Thad (2026-12-04, fixed)

W3 props, W4 nature, W5 toolbox drawers, W6 airport layouts, W7 3D supplies, W9 arrival framing and W10 place charm were built without his input and removed because they looked wrong. Each is redone one at a time. Before any visual or world change: ask Thad what he wants (what it should look like, where, how much), build only that, show it, and wait for his OK before the next. Don't batch, and don't hand a world change to an agent unprompted. Cost in tokens doesn't matter. Weather, the hidden clock and the environment sounds stay as built.

## Picture first (Thad, 2026-12-07)

Before you commit any change that can be seen in the game (a world prop or layout, a model, art, a sheet or the HUD), take a picture of it and show it to Thad. Use the project's own stills at 1280x720: `--vignette-shots`, `--cub-shots`, `--world-shots`, `--scene-shots`, `--shot` (they need a display, see above), and look at the picture yourself first. A change with no visible effect (data tables, tools, docs) needs no picture.

## Settled decisions (don't change without asking)

- The Cub is a J-3 with a **C85-12 with a starter** (not the C-65), drum brakes with expander tubes.
- Real values beat game feel. Where the manuals disagree, the Continental/Piper manual for that
  airplane wins over AC 43.13-1B. Contradictions found so far are resolved in `JOBS_ATA.md`.
- Faults with `"ground": true` have no field fix: the plane is grounded and the owner called.
- Money: the owner pays for the job, its parts (in the quoted pay) and the supplies it used
  (paid back at sign-off), and the fuel that goes into their plane (on their account at the truck,
  F5, Thad 2026-11-25); your own flight to the job is yours. Anything you mess up comes out of your pocket: damage from running it
  unready, supplies used on it or on a place with nothing wrong, and comeback deductions.
- No visible clock (D2, 2026-11-23; amended by Thad 2026-12-04, W22): the game counts no days, shows no time and times no job. A hidden 20-minute day (`clock`, `DAY_SECONDS`) moves the sun, sky, lamps and night sounds only, whenever the game isn't paused; the lessons and first three rescues stay at midday. It never touches pay, prices or deadlines. Rent is a
  flat hangar fee per job (`HANGAR_FEE`, $250); calls never expire; mail order arrives at once.
- Guessing costs a charge (`WRONG_GUESS`, $75): a wrong verdict, mag call, test or weight
  and balance; a wrong move in a work scene costs only the try. Running the engine
  with "don't run it yet" work undone breaks a part you pay for (`RUNUP_DAMAGE` in `main.gd`,
  `docs/quick-specs/run-it-unready-2026-11-12.md`).
- Pay and charges (Thad, 2026-12-02, from the economy run in `docs/quick-specs/economy-sim-2026-12-02.md`):
  `BASE_PAY` $1,500, `HANGAR_FEE` $250, `WRONG_GUESS` $75. Rerun `--economy-sim` before changing any of them.
- Saves: `SAVE_VERSION` in `main.gd`. Bump it when the layout changes and add the step to `_migrate`.
  A save from a newer build is never overwritten.
- The updater only runs files from this repo's own release downloads.
- Shipping: bump `config/version` in `project.godot`, run `tools/build_release.ps1`, and attach the
  setup .exe and the `-mac.zip` to a `v<version>` release.

## Open decisions (need a value from the user)

Missing manual values are listed under "Values still needed" at the bottom of `JOBS_ATA.md`. Still
open at the time of writing: audit step 6 art (starter ring gear, both magnetos, tail tie rods,
bungee boot, tire proportions, jack pad, fabric look inside the older 2D scenes).

Settled from the manuals: C-85 mag timing right 28°, left 30° (the timing jobs work on the left mag);
mag drop 75 rpm max; prop track 1/16 in; oil SAE 40 above 40 °F, SAE 20 below.
Settled by Thad (2026-11-13): wood prop hub bolts 175-225 in-lb (AN6, 3/8 in.), not the 200-220 in
the design-pass zip. Spark plugs 300-360 in-lb.

## Conventions

- Type: Big Shoulders Display for all UI (`Style.display(weight)`, `Style.caps()` for capitals),
  Courier Prime for numbers that change while you watch (`Style.figures()`), DejaVu Serif Condensed
  for long reading, Yellowtail for the logo only. Never a system font or `ThemeDB.fallback_font`.
  The project skill `.claude/skills/anti-ai-typography-mastery` has the rules.
- GDScript 4 with static types (`:=` or `: Type`) and `-> Type` returns. Leave a value untyped only
  when it really is a Variant (JSON, save data, a nullable job).
- `##` doc comments on functions and constants explain *why*, in plain words.
- The service manual has a page for every fault, each with a picture (`textures/manual/ref_<id>.png`,
  656 x 448, the job's scene art). Figures are numbered per ATA chapter in reading order by
  `manual.gd` (`Figure 74-5`); never write a figure number into the data. The self-test fails a
  fault with no page or picture.
- Job text (work scenes) is in service-manual style, settled by Thad 2026-11-13: imperative, the
  manuals' terms ("Remove... / Install... / Safety-wire with new wire"), paraphrased, never copied.
  It lives in `data/job_text.json`, keyed by scene and piece id; `work.gd` `_apply_text` lays it over
  the built-in text. Other player text (radio, owners, messages) stays short and plain.
