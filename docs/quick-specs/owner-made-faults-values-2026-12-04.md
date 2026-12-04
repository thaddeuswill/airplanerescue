# Owner-made faults (W19b): what is sourced and what is missing

Rule: no invented numbers. Each candidate is checked against `JOBS_ATA.md`. A new fault needs a work scene,
a manual page and picture, a squawk, a walk-around cue and a spot in the bay (about 15 places in
`main.gd`, `bay.gd`, `work.gd`, `data/c85_manual.json`, `data/job_text.json`), so I build them one at a time.

| Candidate | Owner story | Sourced in `JOBS_ATA.md` | Missing | Reuses |
|---|---|---|---|---|
| **Wrong oil grade** | "I topped it off with what I had in the garage" | Oil grade by temperature: SAE 40 above 40 F, SAE 20 below (overhaul manual Table XVIII, settled); Cub manual grades by band; 4 qt on the stick; the oil change steps and the screen check | None: the fix is drain, refill the right grade, check the screen | `oil_change` scene and art |
| **Wrong brake fluid** | "I topped up the brake fluid myself" | Fluid is Univis No. 40, about 1 pint (Cub p.20, 21); bleed steps exist | What a wrong fluid does to the seals and how to replace them (not in the file) | `brake_bleed` scene |
| **Over-torqued bolt** (stretched or sheared) | "I cranked it down so it wouldn't come loose" | Table 7-1 torque (tension and shear nuts, fine and coarse thread); rule: never over-torque, swap the bolt (7-43) | Which bolt on the Cub the story is about (prop bolts, 175-225 in-lb, is the settled one) | prop bolts scene |
| **Missing safety wire** | "I put the prop back on myself" | Safety wire rules, turnbuckle 4 turns, 0.040 brass on the Cub (p.29); prop bolts torque | Twists per inch (listed as missing at 20-20) | `prop_bolts` scene (exists already as the symptom "clunk, prop moves") |
| **Cross-threaded spark plug** | "I cranked them down good" | Plug torque 300-360 in-lb; screw in by hand to within 2 or 3 threads of the gasket; new gasket every time | How a damaged head thread is repaired and its values (insert size, tap) | `spark_plugs` scene |
| **Duct tape or zip-tie fix** | "It was good enough to get me home" | No values needed: replace with the right clamp or wire | Which real part (a hose clamp, a loose wire) and its spec | none yet |
| **Botched start (flooded, over-primed)** | "It wouldn't start so I kept pumping" | Starting procedure in the Cub manual (not in the file as steps) | The steps and what damage a wet start causes | run-up |

**Recommendation.** Build **wrong oil grade** first: every value it needs is already sourced and settled, and it
reuses the oil-change scene and art. Next the over-torqued prop bolt (also fully sourced). The rest wait for the
values in the "Missing" column.

**What I need from Thad for the others:** the repair for a cross-threaded plug (insert or replace the cylinder?),
what a wrong brake fluid does and the fix, the starting steps, and the safety-wire twists per inch.
