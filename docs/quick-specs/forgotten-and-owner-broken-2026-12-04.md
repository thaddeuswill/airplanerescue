# Forgotten and owner-broken calls (W19, phase 1)

**What.** Every call has a kind, saved on the job as `kind`:
- `forgotten`: the plane sat for years (`years` of 2 or more). This was already the neglect family (stale fuel, old oil, tie-downs, a rusted door, a grimy airframe); it now has a name, a tag on the map card ("forgotten for years") and a debrief line ("It sat N years and you woke it up.").
- `owner`: a recently flown plane the owner has been at (about 4 calls in 10 of the calls that are neither forgotten nor a lesson). Its faults come only from `OWNER_FAULTS`: oil leak, prop bolts, spark plugs, brake bleed, wire chafe, fuel strainer, mag timing, weight and balance. The squawk card shows the owner's own words about what they did ("I changed the oil myself last weekend. It was my first time, but it went fine."), the map card says "owner's own work", and the debrief says "The owner had been at it first. You undid it by the book."
- plain: everything else, as before. Lessons never have a kind.

**Why.** Two different feelings: waking a sleeping plane, and playing detective on well-meant work. The excuse hints at the cause and never names it.

**Nothing invented.** The eight faults, their scenes, symptoms, costs and values all exist already. The owner's lines are story, not rules. No new number.

**Money.** Pay still comes from the faults' parts, years and difficulty. Rerun `--economy-sim` with the change: typical Medium nets $1,785 a job (was $1,727) and holds about $55,800 after 30 jobs (was $54,500); sloppy Hard play starves 12% of careers (was 8%). Part of that is the random sequence shifting (the sim's jobs are drawn differently now), not the kinds; the owner pool has cheap faults, so a small rise is expected. Still inside BT4's goals (nobody starves on Easy or Medium).

**Not done (W19b).**
- New owner-made faults (a cross-threaded plug, a missing or over-torqued safety wire, the wrong fluid topped off, a duct-tape fix, a botched start): each needs a work scene, a manual page and picture, and sourced values in `JOBS_ATA.md`. I will list what is missing and ask before building any.
- A visible tell on the plane for owner work (mismatched hardware, a smell, odd wiring) beyond what each fault's own cue already shows.
- Where the plane sits on the field (W20).

**Acceptance.** `_kinds_test`: every owner fault exists with a squawk and an excuse; over 120 calls the three kinds all appear; an owner call has only owner faults (or a grounding fault, which can be added to any call); the squawk shows the excuse; forgotten calls have years of 2 or more; a lesson has no kind. Full set 10 of 10.
