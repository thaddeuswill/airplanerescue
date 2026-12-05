# Two kinds of rescue, on the airport grounds (Thad, 2026-12-04)

Thad: all rescues happen right on the airport grounds, in two kinds: **forgotten** airframes (months or
years sitting) and **owner-broken** planes (a well-meaning or careless owner made it worse).

## Where this clashes with what is settled
- **Travel.** Today a job is a call at another city: you fly to the plane and fly it out (`CLAUDE.md`: "You fly to stranded planes"; fuel is your own cost; the map, ferry flight and `miles()` are built on it). "No off-site travel" would remove that loop. **Not applied.** The two kinds and the on-the-ground discoveries below work inside the current design: the plane is *at* the field you arrive at, on a tie-down row, behind a hangar or by the fuel farm. If Thad does want to drop travel, that is its own decision and its own iteration (the map, fuel costs, ferry and `--economy-sim` all change).

## What exists
- **Forgotten:** a call's `years` (0 to 15) is the time the plane sat. It adds `stale_fuel`, `oil_change`, `tie_down`, then `pre_oil` or `storage`, `door_pin` and `bungee` (`NEGLECT_FAULTS`), and the plane is grimy until washed. Most of the "awaken a sleeping machine" loop is in.
- **Owner-broken:** no. Faults are wear and failure; none is made by an owner. Closest: `jet_fuel` (wrong fluid) and `prop_strike` (ground faults), and the debrief's "comeback" is about *your* work.
- **Owner excuses:** the owner has a name and a pilot squawk; no excuse line.

## Ideas sorted
| Idea | Verdict |
|---|---|
| Two archetypes with different cues and loops | Fits. **W19**: tag a job `forgotten` or `owner` (from `years` and a new fault family); each gets its own look on the plane, its own owner line, its own debrief line |
| Owner-botched faults (cross-threaded plug, missing or over-torqued safety wire, wrong fluid topped off, duct-tape fix, botched start) | Fits as new faults in the same `FAULTS` data and work-scene format. Needs real values (torque, wire, correct fluids) from `JOBS_ATA.md`; anything missing is listed and asked, not invented. Several already have the right parts: plug torque, safety wire, oil grade |
| Detective moment: spotting tampering (mismatched hardware, a strange smell, odd wiring) | Fits the walk-around and the "?" markers; an unmistakable cue for each botch, caught by looking, never by a glowing outline (tip 100) |
| Owner excuses as hints ("I just topped off the oil", "my cousin swapped that part") | Fits. **W19**: one line per owner-broken fault, in the owner's voice, hinting not telling |
| Planes found on tie-down rows, behind hangars, near the fuel farm; walk or tow them in | Fits **W6/W20**: the plane's spot varies by layout (today it is fixed at the apron; towing exists). Needs the keep-clear spots reworked, so it is its own item |
| Quick turnaround (owner-broken) vs deep revival (forgotten) | Fits as pacing: owner-broken jobs are few-fault and diagnostic; forgotten ones are many small chores. Tune with `--economy-sim` |
| Shop reputation brings tougher jobs | Same as W18 |
| Rust-bucket to airworthy payoff | Exists in the run-up and ferry flight; staging is W18 |

## Backlog added
- **W19. Forgotten and owner-broken jobs:** the tag, a new family of owner-made faults with cues and excuses, a debrief line. Acceptance written at planning; blockers: the real values for each botch.
- **W20. Where the plane sits on the field:** tie-down row, behind a hangar, by the fuel farm, per layout, with towing in. Needs W6 layouts (done, phase 1).
