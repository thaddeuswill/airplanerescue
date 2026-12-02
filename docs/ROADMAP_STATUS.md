# Roadmap status

Where the game stands against `docs/DEVELOPMENT_STAGES.md` (the five stages and 50 tips).
Checked against the code on 2026-12-02 (iteration 39), version 0.9.3. Each line names the code or the
self-test check that shows it; where nothing in the code shows it, the line says so. Status: **Done**, **Partial** (some of
it exists) or **Not started**. Tips that assume a 3D wrenching view are marked
**N/A (2D scenes)**, because repairs happen in flat 2D work scenes.

## Verdict: Alpha, with Vertical Slice gaps

The wrenching and troubleshooting core is past prototype: 59 work scenes (`Work.scenes()`), 59 faults
(`FAULTS`), real fault chains, and a solver test that proves every scene can be finished
(`selftest._scene_tests`). Since the last check the game gained an apprenticeship (`tutorial.gd`), a
service manual and parts book, a settings sheet with remappable keys, text size and a colour-vision
filter, badges and a career ladder, and the engine walk-round. The work is now in Beta: polish and
feel (sound, torque feel), balance, and a first-time player. What's still missing from the earlier
layers: tool and cargo packing, a normal landing, and weather.

## Stage 1: Prototype

| # | Tip | Status | Where / notes |
|---|---|---|---|
| 1 | Dependency graph | Done | `work.gd` `needs` / `with` / `requires` / `out`. A part can't come off until what blocks it is off |
| 2 | Primitive geometry first | Done | Scenes draw placeholders until art exists |
| 3 | Fastener state machines | Done | tight → loose → out and back; torque snug → tight. 2D, so no axial backing-out |
| 4 | Diagnostic tools read real state | Done | `main.reading()` reads the job's real cylinder, valve and lead |
| 5 | One end-to-end fault tree | Done | Many: `FAULTS[...].diags`, e.g. reading plugs → cold cylinder → compression |
| 6 | No tunneling on dropped parts | N/A (2D scenes) | Fasteners go to the magnetic tray |
| 7 | Container/slot inventory | Partial | `inventory` and `tools` are counts and flags (`main.gd`, `STARTER_TOOLS`); nothing has weight or takes a slot |
| 8 | Simple flight stub | Partial | `ferry.gd`: start, run-up, take-off, and an engine-out landing (`_forced_landing`, `SAFE_SINK`, ends "landed" or "crash"). No normal landing; trips between towns are a card |
| 9 | Simulation separate from visuals | Done | The job is a plain dictionary; the self-test plays whole rescues headless |
| 10 | Debug inspector overlay | Not started | No hotkey shows fault flags. Partly covered: `playlog()` writes what the player did, and `--monkey` and `--self-test` read the job state |

## Stage 2: Vertical Slice

| # | Tip | Status | Where / notes |
|---|---|---|---|
| 11 | Whole loop, menu to payout | Partial | Title → radio → fly → walk-around → repair → sign-off → ticket → payout all work and are played by the self-test. No tool-packing step and no return flight |
| 12 | Diegetic main menu | Partial | The title screen is the field framed through the hangar door with a text list (`_open_menu`); the toolbox, radio and parts table are things in the hangar (`_open_toolbox`, `_open_radio`, `_open_parts_table`) |
| 13 | Radio symptoms that don't name the part | Done | `_symptoms()`: the owner's words, never the fault |
| 14 | Cargo weight and space | Not started | No cargo, payload or load code anywhere in `scripts/` |
| 15 | Run-up check | Done | `_run_up()`: start, mag check, gauges as text. Since today, running it before it's ready breaks parts |
| 16 | Logbook sign-off that validates squawks | Done | Work order and logbook; Hard mode lets you sign off and logs comebacks |
| 17 | Golden-hour lighting pipeline | Partial | Sun by city, haze, bounce light, dust motes, and four quality presets (`QUALITY`: low to ultra, with shadow distance). Not profiled (see 47) |
| 18 | Foley hooks on every action | Partial | `sound.gd` `CLIPS` has 27 clips (ratchet, torque click, screw, wire, tray, latch, crank, rag, pump and more); `sfx()` plays a random take pitched +-5%, and the work scenes call it per action. Held tools loop (`loop`). Not every action has a clip yet |
| 19 | Reliable save/load | Done | Atomic write with a `.bak`, versioned with migration, and tested by corrupting it |
| 20 | Cold-start onboarding test | Not started | The apprenticeship (`tutorial.gd`, self-tested lessons 1-3) is the onboarding, but no new player has played it: BT6, needs Thad to find one |

## Stage 3: Alpha

| # | Tip | Status | Where / notes |
|---|---|---|---|
| 21 | Fault modules across all systems | Done | 59 faults (`FAULTS`). See `JOBS_ATA.md` |
| 22 | Layered squawks | Done | 1-5 per plane, ramping with rescues; a dead starter cuts the run-up short and hides what it would have shown |
| 23 | Multiple locations | Done | Towns with their own terrain (plains, hills, mountains, snow, desert) |
| 24 | Weather and time of day | Partial | Snow towns need a preheat (`_preheat`, main.gd). No wind, overcast or carb-ice code anywhere |
| 25 | Parts catalog and economy | Partial | Town sheds, mail order (arrives at once, a quarter dearer: `_buy`), tools and supplies to buy, `ECONOMY` pay scaling. No upgraded tools |
| 26 | Consumables | Done | Safety wire, cotter pins, penetrant, gaskets, brake fluid, dope, oil |
| 27 | Menu souvenirs | Not started | A framed photo and shop log on the hangar wall, but not tied to milestones |
| 28 | Several aircraft archetypes | Not started | Settled 2026-11-25: every plane is a Piper J-3 named by registration (`MAKE_MODEL`); the five types are gone |
| 29 | Owner personalities and wrong guesses | Partial | Owners have names (`OWNERS`) and the plane's past owners leave trails in the logbook (`PAST_OWNERS`); nobody guesses wrong yet. A wrong verdict costs you `WRONG_GUESS` |
| 30 | Field-expedient ferry fixes | Not started | |

## Stage 4: Beta

| # | Tip | Status | Where / notes |
|---|---|---|---|
| 31 | Highlights on tiny fasteners | Done | Hover ring and box in the work scenes |
| 32 | Layered, randomized foley | Partial | Randomized: `sfx()` picks a random take and varies the pitch. Not layered: one clip per sound |
| 33 | Cranking sounds tied to faults | Partial | `ferry.gd` models the start states (no_start battery or starter, flooded, hung start, `CATCH_AFTER`, `STARTER_LIMIT`) and there is a "crank" clip, but nothing in the code picks a different sound per fault: BT2 |
| 34 | Close-up camera ergonomics | N/A (2D scenes) | |
| 35 | Torque feedback | Partial | The wrench clicks when a torqued piece reaches its band (`work.gd`, sfx "click"); no needle snap, scene nudge or over-torque cue yet: BT1 |
| 36 | Radio tuning | Done | `radio.gd`: a tuning dial and push-button stations (`Sound.STATIONS`), tuned with A / D |
| 37 | Ground handling and landing | Partial | Take-off roll and an engine-out landing (`ferry.gd`); no taxi, crosswind or normal landing |
| 38 | Visible wear states | Done | Old and new art for each part; grime and lichen on long-sat planes |
| 39 | Quick tool switching | Done | Tool roll buttons and the mouse wheel |
| 40 | Accessibility pass | Partial | Done: remappable keys (`rebind`), text size Small to Extra large over every label and button (`Style.scale_text`, checked by `--text-fit`), message background, colour-vision filter, screen-shake off. Not done: a screen-reader pass; contrast is measured in `style.gd` but not by a check |

## Stage 5: Release

| # | Tip | Status | Where / notes |
|---|---|---|---|
| 41 | Lost & Found for fasteners | Done | Nothing can be dropped; fasteners go to the tray |
| 42 | No unwinnable missions | Partial | Every scene is proven finishable by `solve()`; `_can_finish_here` and the game-over card cover running out of money (`_open_game_over`). Not yet: a simulation of money over a long career (BT4) |
| 43 | Your own plane can't strand you | Partial | One call is always within reach; broke while grounded is game over by design |
| 44 | Save compatibility | Done | `SAVE_VERSION` and `_migrate`; a save from a newer build is never overwritten |
| 45 | Economy sim over 20+ jobs | Not started | `selftest` checks the pay curve (`ECONOMY`, early vs late) but nothing plays 20+ jobs: BT4 |
| 46 | Draw calls and colliders | Not started | |
| 47 | Grass, shadow and particle budget | Partial | Presets and per-feature switches exist (`QUALITY`, settings Video tab); no frame-time numbers |
| 48 | Clean state on scene changes | Partial | `selftest._leak_test` opens and closes every sheet 500 times and checks nodes come back; the run still ends with "7 ObjectDB instances leaked" and "3 resources still in use" at exit |
| 49 | First-launch settings | Not started | The settings sheet exists (`settings_ui.gd`, saved to `user://settings.cfg`) but nothing picks a quality preset on the first launch |
| 50 | Golden-master playthrough | Not started | |

## Next

The order lives in `docs/BACKLOG.md` (Thad sets it). Toward beta, what's still open there:
BT1 torque you can feel (35), BT2 cranking that sounds like the fault (32-33), BT4 the economy over
a long career (45, 42), BT6 a first-time player test (20). BT3 text size (40) and this status (BT5)
are done. After beta, the roadmap's open items: debug inspector (10), tool packing and cargo (14, 11),
a normal landing (37, 8), weather (24), owner guesses (29), field-expedient fixes (30).
