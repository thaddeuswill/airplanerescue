# v1.0 milestone roadmap (pasted by Thad, 2026-12-04) and where this game stands

The paste is titled **My A&P** and names Moton Field, the Tuskegee flight-school bay and a Diamond
DA40-NG. This repo is **Airplane Rescue**: a traveling mechanic, 20 US fields, a J-3 Cub with a C85-12.
It has no Moton Field, no DA40 and no Tuskegee bay, and the fleet is settled (`CLAUDE.md`). Treat those
names as another project's, or tell me if they are meant to be added; until then they are not built.

The project-neutral version Thad sent after is in `v1-milestone-roadmap-generic.md`; the status table below applies to either.

Milestones in the paste: M1 vertical slice lock, M2 core systems and data pipeline, M3 alpha (content
complete), M4 beta (feature and art freeze), M5 release candidate and v1.0.

| Item in the paste | Here | Source of the status |
|---|---|---|
| M1 tool pickup, equip, return | Done: tool-gated work scenes, toolbox and kit sheets | `scripts/work.gd`, `_open_toolbox`; the 3D tray is W5 |
| M1 component state machine | Partly: every piece has its own states (`loose`, `snug`, `tight`, `off`, `out`) in `Work`, not the five named; faults are separate | `work.gd` `st`; not verified against the five names |
| M1 squawk clipboard and run-up check | Done: pilot squawk card, run-up and take-off checklist | `scripts/preflight.gd`, `RUNUP_FAULTS` |
| M1 single-hangar flow, no job menus | Not the design: jobs are chosen on the hangar-bench map; settled | `docs/PROCESS.md` |
| M1 hero art, facades, grime decals | Partly: scene art for 59 faults and scenes; field buildings are models and greybox | `ART_PROMPTS.md`, `docs/world/` |
| M1 hand rigs and animations | Not built: the work scenes are 2D, no viewmodel hands | none |
| M2 data-driven squawks | Partly: `FAULTS` is data in `main.gd`, jobs text in `data/job_text.json`; not a separate file | `main.gd` |
| M2 mid-teardown save and load | Done: work state is saved and migrated | `SAVE_VERSION`, `_migrate` |
| M2 progression hooks (tools unlock) | Done: tools, rank, rank-gated calls | `earned_rank`, `Work.TOOLS` |
| M2 fastener-socket system | Done in effect: generic elements (`fastener`, `part`, `cover`, `task`) | `work.gd` header |
| M2 modular hangar kit, export pipeline | Started: `docs/world/README.md`, `tools/verify_world.py`, `tools/optimize_models.py`, field layouts (W6) | this branch |
| M2 stress-test save and load | Partly: the self-test saves and corrupts it on purpose; no per-step stress test | `selftest.gd` |
| M3 all squawk types | Done for the J-3: 59 faults and scenes | `ROADMAP_STATUS.md` |
| M3 airfield progression and locations | In progress: W6 layouts, W10 charm | `docs/BACKLOG.md` |
| M3 diegetic audio | Partly: foley and surfaces; occlusion and RPM curves are BT2 and the tips list | `ROADMAP_STATUS.md` |
| M3 ambient airfield life | Partly: windsock and birds; traffic is W14 | `main.gd` |
| M4 freeze, 5+ blind non-mechanic playtesters | Not done: BT6, needs Thad to find players | `docs/BACKLOG.md` |
| M4 tune tolerances from playtest data | Pay is tuned (BT4); tolerances come from real manuals, so they are not tuned to feel | `JOBS_ATA.md` |
| M5 profile on minimum-spec hardware | Not done; no target spec is written down | none |
| M5 crash reporting, save backup, packaging | Partly: `.bak` save fallback, release build scripts, an updater; no crash reporting | `build_release.ps1`, `updater.gd` |
| M5 key art and gameplay clips | Not done | none |

What this adds to the plan: the freeze idea (M3 to M4) is a good fit for the beta tips we already track.
Suggested use: name a date for content complete, and write it into `docs/PROCESS.md` (Thad changes the
process between iterations). Nothing in the backlog changed because of this paste.
