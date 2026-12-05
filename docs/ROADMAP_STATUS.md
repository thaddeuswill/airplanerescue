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
| 17 | Golden-hour lighting pipeline | Done | Sun by city and region, haze, bounce light, dust motes, four quality presets, and a hidden 20-minute day (W22) that moves sun, sky, lamps and runway lights through dawn, day, dusk and night. Not profiled (see 47) |
| 18 | Foley hooks on every action | Partial | `sound.gd` `CLIPS` has 27 clips (ratchet, torque click, screw, wire, tray, latch, crank, rag, pump and more); `sfx()` plays a random take pitched +-5%, and the work scenes call it per action. Held tools loop (`loop`). Not every action has a clip yet |
| 19 | Reliable save/load | Done | Atomic write with a `.bak`, versioned with migration, and tested by corrupting it |
| 20 | Cold-start onboarding test | Done (by Thad) | The apprenticeship is the onboarding; Thad ran player testing (2026-12-04). Findings not yet in the repo |

## Stage 3: Alpha

| # | Tip | Status | Where / notes |
|---|---|---|---|
| 21 | Fault modules across all systems | Done | 59 faults (`FAULTS`). See `JOBS_ATA.md` |
| 22 | Layered squawks | Done | 1-5 per plane, ramping with rescues; a dead starter cuts the run-up short and hides what it would have shown |
| 23 | Multiple locations | Done | Towns with their own terrain (plains, hills, mountains, snow, desert) |
| 24 | Weather and time of day | Partial | Done: mist, fog and rain by region with their own sounds, crickets and cicadas, the hidden day and night (W1, W21, W22), snow-town preheat. Missing: wind, carb ice, and weather that changes what a job needs (look and sound only by design) |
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
| 32 | Layered, randomized foley | Partial | Randomized: `sfx()` picks a random take and varies the pitch. Layered for cranking only (iteration 53: recorded loop plus synthesized thumps, whine and pops); other sounds are still one clip each |
| 33 | Cranking sounds tied to faults | Done | Six synthesized sounds in `sound.gd` (`start_sound_id`): healthy crank then catch, weak battery drags, dead starter clicks and whirs, flooded cranks then coughs, hung start sags, no spark or fuel sputters. `ferry.gd` picks one from the start state; `_crank_sound_test` checks the mapping. Playback is judged by ear |
| 34 | Close-up camera ergonomics | N/A (2D scenes) | |
| 35 | Torque feedback | Done | Click flash and nudge on reaching the band, red flash and bigger shake on over-torque (BT1, `_torque_cue`, self-tested) |
| 36 | Radio tuning | Done | `radio.gd`: a tuning dial and push-button stations (`Sound.STATIONS`), tuned with A / D |
| 37 | Ground handling and landing | Partial | Take-off roll and an engine-out landing (`ferry.gd`); no taxi, crosswind or normal landing |
| 38 | Visible wear states | Done | Old and new art for each part; grime and lichen on long-sat planes |
| 39 | Quick tool switching | Done | Tool roll buttons and the mouse wheel |
| 40 | Accessibility pass | Partial | Done: remappable keys, text size Small to Extra large checked by `--text-fit` (BT3), message background, colour-vision filter, screen-shake off. Not done: a screen-reader pass; contrast is measured but not checked |

## Stage 5: Release

| # | Tip | Status | Where / notes |
|---|---|---|---|
| 41 | Lost & Found for fasteners | Done | Nothing can be dropped; fasteners go to the tray |
| 42 | No unwinnable missions | Done | Every scene is proven finishable by `solve()`; `_can_finish_here` and the game-over card cover running out of money; `--economy-sim` plays whole careers |
| 43 | Your own plane can't strand you | Partial | One call is always within reach; broke while grounded is game over by design |
| 44 | Save compatibility | Done | `SAVE_VERSION` and `_migrate`; a save from a newer build is never overwritten |
| 45 | Economy sim over 20+ jobs | Done | `--economy-sim` (BT4): Medium nets about $1,727 a job and about $54,480 after 30 jobs. Cash still has no sink |
| 46 | Draw calls and colliders | Not started | |
| 47 | Grass, shadow and particle budget | Partial | Presets and per-feature switches exist (`QUALITY`, settings Video tab); no frame-time numbers |
| 48 | Clean state on scene changes | Partial | `selftest._leak_test` opens and closes every sheet 500 times and checks nodes come back. The three `grab_focus` "not inside tree" errors in the lessons are fixed (`Style.focus_later`), and a null callable on locked panel buttons is guarded. Still at exit: "5 ObjectDB instances leaked" (audio generator and WAV playbacks) and "2 resources still in use" (room.wav, one_step_at_a_time.wav): audio-server holds at quit; stopping the players in `_exit_tree` did not clear them, so left |
| 49 | First-launch settings | Done | With no `user://settings.cfg`, `main._load_settings` picks a preset from the adapter (`quality_for_adapter`: discrete GPU high; software or virtual low; integrated and unknown medium), fills it from `QUALITY` and saves it. A saved file is never overridden; the Video tab still changes it. Self-test 0c in `_edge_tests` |
| 50 | Golden-master playthrough | Partial | Scriptable half done: `python3 tools/gold_master.py` on a clean `XDG_DATA_HOME` runs a first launch (settings preset, career save), lessons 1-3, a rescue, a rescue signed off on the real save and carried over a relaunch (money, rescued, clock, visits), saves from versions 3 to 6 migrating and loading, a corrupt save falling back to .bak, and a newer save left byte-identical (`--self-test --gold-master=` steps in `selftest.gd`). Still needs a person: clean Windows and Mac installs, the installer, the updater, a Mac run |

## Next

Rechecked 2026-12-04 (iteration 52). Since the last check: torque feel (BT1), text size (BT3), the
economy run (BT4), and the world work: a night field, mist, fog and rain with bug sounds, and the hidden
clock (W1, W21, W22). The arrival view, five layouts, charm, props, nature, drawers and the 3D supplies
(W9, W6, W10, W3, W4, W5, W7) were built and then removed on 2026-12-04 at Thad's request. Stage 4 is nearly done; Stage 5 is mostly open.

Open toward beta: the player-test findings (BT6 is run; Thad's notes aren't filed yet). Open later: debug inspector (10), tool packing and cargo (14, 11), a normal
landing (37, 8), owner guesses (29), field-expedient fixes (30), draw-call and frame-time numbers
(46, 47), first-launch settings (49), a golden-master playthrough (50), souvenirs (27).
World backlog, Thad's order: W2 character look, W3 props, W4 nature, W5 openable toolboxes, W6 airport
layouts, W7 3D consumables, W9 composition, W10 charm (all removed, to be redone one at a time), W8 servicing realism, W11 to W18, W20 plane position, R1 debrief.
