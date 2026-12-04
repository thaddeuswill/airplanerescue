# v1.0 milestone roadmap, generic version (Thad, 2026-12-04)

A project-neutral version of the milestone plan, written to share with a team: no project, place or
aircraft names. How Airplane Rescue stands against it is in `v1-milestone-roadmap.md` (same folder).

| Milestone | Core goal | Exit criteria |
|---|---|---|
| M1 Vertical slice lock | Prove the core single-hangar loop at target quality | One complete repair job playable end to end on one aircraft with final art, sound and tool interactions |
| M2 Core systems and data pipeline | Replace hardcoded slice logic with tools and data | Jobs, faults, save/load and tool states run from data files with no per-job code |
| M3 Alpha (content complete) | Build all v1.0 aircraft, environments, tools and repair jobs | Every planned aircraft, location, tool and squawk is playable start to finish |
| M4 Beta (feature and art freeze) | Lock new content; feel, UX and bugs only | Zero blocker bugs; blind playtesters finish the opening loop without developer help |
| M5 Release candidate and v1.0 | Optimize performance, polish audio and lighting, ship | Stable frame rates on target hardware, verified save stability, a gold build |

## M1
- Engineering: tool pickup, equip and return; component states (Intact, Worn, Loose, Failed, Removed); a symptom-based work-order clipboard and a post-repair check (run-up or system test); the single-hangar flow from arrival to sign-off.
- 3D art: hero mesh and PBR textures (clean and worn) for the slice aircraft and engine bay; base hangar interior, benches, tool storage, core hand tools; lighting, reflections and grime decals.
- Animation: viewmodel hands and tools (unlatching, turning fasteners, diagnostic tools); dynamic aircraft states (prop spin, rough sputter, smooth run-up, control surfaces).
- QA: every fastener and component reachable without camera clipping; no soft-lock from dropping, misplacing or out-of-order removal.

## M2
- Engineering: data-driven jobs mapping symptoms to fault trees; mid-repair save/load (removed panels, loosened hardware, part conditions, tool locations); progression hooks for tools, diagnostics and higher-tier jobs; a standard fastener-socket system new aircraft inherit.
- 3D art: a modular hangar kit; documented export settings, scale, pivots and naming; decal and wear-mask libraries.
- Animation: socket-driven tool clips that align to any fastener angle; feedback animations (stripped-fastener slip, torque click, wire snip).
- QA: save/load stress test at every disassembly stage; dozens of randomized fault combinations with zero impossible repairs.

## M3
- Engineering: all fault categories (powerplant, fuel, oil, ignition, electrical and avionics, gear and rigging); location transitions or shop upgrades; spatial audio (footsteps by surface, door occlusion, tool clicks, RPM-linked engine).
- 3D art: all aircraft, cockpits and swappable damaged and repaired parts; exterior backdrops, ramp activity and location props; all secondary tools and shop equipment.
- Animation: all new tools and multi-part assemblies; ambient animation (windsocks, distant traffic, shop machinery).
- QA: a full playthrough of every job type and tier from a clean save; audit for clipping, missing damage textures and audio desyncs.

## M4
- Engineering: hard feature freeze; tune tolerances (meter readings, torque windows, wear) from playtests; fix all P1 and P2 bugs, blockers and clipboard readability.
- 3D art: hard art freeze, fixes only (UV seams, z-fighting decals, missing LODs); optimize textures, draw calls and shadow casters in dense engine bays.
- Animation: polish blends between idle, pickup and repair; fix viewmodel clipping in tight cowlings and under panels.
- QA: blind playtests with players who have no maintenance background, logging every stall; the first 10 minutes teach tools and inspection without text walls.

## M5
- Engineering: profile frame times on minimum-spec hardware; crash logging, backup-save recovery, release packaging.
- 3D art: key art, environment beauty shots, high-contrast tool and part icons; lighting and grade consistent across locations.
- Animation: clean in-engine footage of the core interactions for trailers and clips.
- QA: a gold-master smoke test on clean machines (fresh install, full playthrough, input and settings); zero known progression blockers.
