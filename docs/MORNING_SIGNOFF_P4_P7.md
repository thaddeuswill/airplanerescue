# Morning sign-off: P4 (real-GPU frame cost) and P7 (audio loops and balance)

These two need your eyes and ears; nothing here can be judged in the container (software renderer, no audio device).
Tick each line. Anything that fails goes to the backlog as a new item with the number it failed.

## Before you start (2 minutes)
1. `git checkout main && git pull`, then open the project once so Godot reimports the compressed textures (BC7, M3/M4).
2. In the game: Settings, Game, turn **FPS counter** on. Graphics preset **High**, 1920x1080, VSync off, no frame cap.
3. In the editor, run the game and open **Debugger, Monitors** (Frame time, Draw calls, Primitives, VRAM) or use the
   Profiler. Keep the monitors visible while you walk each spot.

## P4: frame cost on a real GPU
Budget: **16.6 ms (60 fps) on a mid GPU; flag anything over 20 ms**. Note the GPU model and driver at the top of your notes.

| # | Where and how | Why this one | Look for | Pass |
|---|---|---|---|---|
| 1 | Albuquerque (desert). Stand on the apron at the sign, look down the runway, then turn slowly 360 degrees | M6: saguaros fade past 320 m, barrel cactus past 160 m | Frame time while turning; saguaros fading out smoothly, not popping; no flicker (fade dithering) | <= 16.6 ms, no pops |
| 2 | Same field, walk 100 m out into the desert, turn 360, then run back | Cactus density at its worst, far ones culled | Stutter while crossing the 160 m and 320 m rings | no hitch over 25 ms |
| 3 | Any field: walk into the hangar, look at the floor, pegboard and toolbox, then roll the plane in and out (E on the plane) | New concrete slab, BC7 hangar texture, four-drawer chest | Floor has no banding or hard triangle; no z-fighting between slab and model floor; chest drawers readable | <= 16.6 ms, clean floor |
| 4 | Hangar, open the toolbox (E), open each drawer | Toolbox screen slide-out animation | Smooth slide, no frame spike when a drawer opens | no spike over 25 ms |
| 5 | Wichita at **midday** (start of a rescue; the lessons and first three rescues stay at midday) | Baseline daylight cost | Frame time, draw calls | <= 16.6 ms |
| 6 | Wichita at **golden hour or dusk** (play about 12 minutes of game time; the hidden day is 20 minutes; or fly a rescue) | Low sun, long shadows, volumetric fog shafts | Shadow cost; shimmer on cascade edges; fog banding | <= 20 ms |
| 7 | Night, standing in the hangar lamps and by the runway lights | Many lights | Frame time with lamps on | <= 20 ms |
| 8 | A snow field (Denver or Billings) and a fog or rain moment | Heaviest weather | Rain streaks, fog; frame time | <= 20 ms |
| 9 | Fly the take-off roll and climb (start the engine, full throttle) | Flight scene, prop disc, camera moves fast | Frame time in the cockpit at 60 to 100 mph | <= 16.6 ms |
| 10 | Spin the camera hard (mouse flick) in the busiest woods field (a pine or broadleaf field) | Trees: HERO_TREES 150 plus 80,000 woods trees | Worst frame; shader or texture streaming stutter | no hitch over 25 ms |

Also record: **VRAM** in the monitors after a fresh launch and after visiting four fields (expect a drop from the BC7
change; the old figure was about 179 MB for world textures, expected about 45 MB), and draw calls at the arrival view.
If frame cost is high anywhere, run `--rendering-method` Compatibility vs Forward+ for that spot and write both numbers down.

Then run the two scripted checks on this machine, so the baselines match your GPU:
```bash
python3 tools/visual_regress.py --baseline --godot /path/to/godot
python3 tools/regress.py --quick --godot /path/to/godot
```
(`--baseline` needs `xvfb-run`; on a Mac skip it and just look at the frames in a normal run.)

## P7: audio loop seams and balance
Use **closed headphones**. Set Master 100%, Music 100%, SFX 100%, Tools 100% in Settings, Audio, and listen at a
comfortable fixed level. Write each item as OK, click, gap, loud or quiet.

### Loops (listen for a pop, click, gap or a repeating thump at the seam)
| # | Sound | Where it comes from | How to hear it | Check |
|---|---|---|---|---|
| 1 | Hangar room tone | `sounds/amb/room.wav` (hum, CC0 "The Shop") | Stand in the hangar and work in a scene; room tone rises to -8 dB in work scenes | Listen through 3 loops (about a minute): no click at the join |
| 2 | Engine drone and wind (cruise) | `sound.gd` `_bake_cruise`, an 8 s baked loop with a 0.5 s crossfade | Take off, climb out, hold cruise for 30 s | No repeating beat every 8 s, no click, throttle changes smooth |
| 3 | Start-up crank | `sfx/crank.wav` looped by `sound.loop("crank")` (ferry.gd) and by the prop-turning scene | Hold the start key (Space) in the cockpit; hold the prop-turn task in the work scene | Loop is steady while held; clean stop on release |
| 4 | Ground wind, crickets, cicadas, rain (synthesized) | `sound.gd` `_weather_sample` | Stand outside at dusk, in rain, in a field | Rain gusts are not a short repeat; crickets do not click |
| 5 | Held tool and piece loops | `sfx/ratchet.wav`, `screw.wav`, `torque_turn.wav`, `wire.wav`, `rag.wav`, plus `scrape`, `rustle`, `sweep`, `pump`, `liquid`, `spray`, `crank` (`work.gd` TOOL_HOLD and PIECE_HOLD) | Hold each tool on a fastener, and hold the pump, sump, soak and nest-clearing pieces in the scenes that use them | Repeat is not obvious; no click between takes |
| 6 | Music: One Step at a Time | `sounds/music/one_step_at_a_time.wav` (26 MB, backlog M9) | Title menu and the world | End to start of the track is clean; level vs the other two |
| 7 | Music: La Da Da Guitar | `sounds/music/la_da_da_guitar.mp3` | Wait for it to come up | Clean track change |
| 8 | Music: Apple Cider | `sounds/music/apple_cider.ogg` | Same | Clean track change |

### Relative balance (one pass in each place; note anything that makes you reach for the volume)
| # | Check | Pass |
|---|---|---|
| 9 | Title menu music vs a UI click (new call chime, pen scratch) | click clear, not louder than music peaks |
| 10 | World music (-9 dB mood) vs wind and footsteps | music sits under the world |
| 11 | Work scene: music drops to -6 dB, room tone rises; tool one-shots (ratchet, click, drop, thud) vs music | tools clearly on top; heavy drops not startling |
| 12 | Cockpit: engine drone vs the crank and the radio notes | engine does not mask the start sequence |
| 13 | Loudest one-shots: `heavy_1/2`, `breakfree`, `jack`, panel thuds | none startling after a quiet scene |
| 14 | Quietest: `latch`, `click`, `screw`, `thread_*` | audible over the room tone |
| 15 | Pause: music drops to -18 dB with a low-pass | smooth fade, no pop |
| 16 | Settings, Audio: move Master, Music, SFX, Tools sliders one at a time | each slider changes only its own group |
| 17 | Pull the headphones out and put them back, with the game running | no crackle, audio recovers |

Target (rough): speech-free game, so aim for tools and cues around -18 LUFS short-term, music -23 to -20 LUFS, nothing
above -14 LUFS short-term. To measure rather than guess: `ffmpeg -i file -af ebur128 -f null -` on each file in
`sounds/` (install ffmpeg first; it is not in the container). Write the numbers into `docs/AUDIT_2026-12-05.md` under
a new "P7" heading.

## When you finish
- Results go in a short note in `docs/OVERNIGHT_REPORT_2026-12-06.md` or a new file; failures become backlog items.
- Two things this feeds: M9 (convert the 26 MB music track to Ogg once you have heard it) and P4's frame budget for 1.0.

### P7 addendum: M9 music file (audited 2026-12-06)
Source `sounds/music/one_step_at_a_time.wav`: 44,100 Hz, 16-bit, stereo, 154.5 s, 26,615 KB. It is **not**
overwritten. Referenced once, `scripts/sound.gd:17` (`MUSIC`, gain -0.6 dB).

What actually ships: Godot imports the wav with `compress/mode=2` (QOA) to a ~5.5 MB `.sample`
(`.godot/imported/`), not the 26 MB source. So M9 saves about 2.3 MB at most, not 24 MB. It still matters for repo
size and clone time.

Candidates (not committed; built locally in the gitignored `dist/audio_candidates/`):
```bash
ffmpeg -i sounds/music/one_step_at_a_time.wav -c:a libvorbis -q:a 5 dist/audio_candidates/one_step_at_a_time_q5.ogg   # 3.16 MB
ffmpeg -i sounds/music/one_step_at_a_time.wav -c:a libvorbis -q:a 7 dist/audio_candidates/one_step_at_a_time_q7.ogg   # 4.25 MB
```
Loudness (EBU R128, integrated): wav -13.7 LUFS; q5 ogg -13.6; `la_da_da_guitar.mp3` -12.2; `apple_cider.ogg` -14.8.
The other two tracks are already mp3/ogg, so ogg fits the project. To A/B: play the wav and q5 back to back on
closed headphones (cymbals, reverb tail, the loop seam at 2:34). If q5 is clean, copy it next to the wav, change the
path in `sound.gd` `MUSIC`, delete the wav in a separate commit, and set the `.ogg.import` to defaults (Vorbis, loop
off; `sound.gd` handles looping). If you hear artifacts, use q7. Loudness already matches, so no gain change.

### Before v1.0: Meshy receipt
Drop your Meshy receipt or invoice ID and plan start date into `docs/PROVENANCE.md` (the blank line at the bottom).
Steam and itch ask you to stand behind the AI-made models; the receipt is the record of the paid plan.
