# Airfield world tips 1-100: what applies, what waits, what clashes (Thad, 2026-12-04)

Rule from Thad: apply a tip only if it doesn't break what we already have. Each tip is sorted against
the settled decisions in `CLAUDE.md` (a J-3 with a C85, no clock, real values only, no invented numbers)
and against the screens and tests that exist. Numbers are the tips' own numbers. Nothing here is built
yet except where it says so; each group is attached to a backlog item.

## Clashes: not applied as written
| Tip | Why it clashes | Version that fits |
|---|---|---|
| 81, 45, 77 (rhythms by hour, curfews, 6 AM) | No clock (D2): the game counts no days and times no job | Hours as a property of the call (done for night, W1); curfews and daily routines wait for Thad to reopen D2 |
| 21 (Jet-A bowsers), 24 (turbine bays), 23 (digital torque, computerized logs) | The fleet is J-3s on 100LL and the era is mid-century; a turbine bay would need faults and values we do not have | Underground fuel farm and 100LL only; a corporate school field can be a bigger hangar with a modern look, still piston |
| 100 and 97 (no glowing outlines, no UI text) | The "?" markers are how the walk-around teaches; the apprenticeship depends on them | Offer a "no hints" setting later (extends F4: keep the ritual a choice); BT6 plays it with fewer prompts |
| 70 (rollout and chocks before the yellow line), 65, 62 | Already the inspection, run-up and walk-around design | none |
| 66, 67, 68 | Already built: tool-gating, several diagnostic routes, run-up loops | none |
| 59, 60, 55 (sound states, run-up volume, silence for diagnosis) | Already partly done (foley, torque click); more belongs to BT2 | BT2 |
| 91, 93, 95, 98, 99 | Process: scale blockouts, mannequin check, hitboxes, one-page field bible | W6 and W10 acceptance: a one-page bible per field in `docs/world/places/`; `verify_world.py` for scale |

## Attach to existing backlog items
- **W6 (every airport different):** 13, 16, 18, 20, 23, 71, 72, 73, 75, 76, 78, 79, 21 (fuel farm), 27 (parts crib), 29 (DOM office), 31, 96
- **W10 (place charm):** 15, 34, 40, 41, 72, 74, 77 (quirks without a clock: wildlife on the strip, hand-propping), 80 (neighbouring fields on fuel receipts and logbook), 57
- **W3 (props) and W7 (consumables in 3D):** 22, 27, 28, 34, 37, 38, 63, 94
- **W4 (nature):** 15, 57, plus drainage and weather: 14
- **W8 (servicing realism):** 61, 62, 64, 65, 69, 90
- **W9 (composition):** 43, 46, 47, 48, 63, 98; arrival intro 79
- **W1 follow-ups (night):** 17 (floodlights at the plane), 42 and 45 (colour by zone), 44 (low exhaust haze), 46 (motivated lights), 49 (rain), 51 to 54, 56, 58 (sound beds)
- **W2 (customization):** 26 (attire by place)

## New items worth their own backlog line
- **W11. Weather in the world:** wind from one direction driving the windsock, grass, dust and smoke (12, 44, 49, 17). The windsock and grass already share one wind; add rain and a shimmer. No effect on rules.
- **W12. The shop as a place:** a lounge, parts crib with yellow and red tags, a signed-off logbook on a lectern, DOM office, hazardous-waste cans, shop dog, radio, compressor (19, 22, 25, 27, 28, 29, 30, 37, 38, 83). Needs W6 layouts first.
- **W13. Wear that tells the story:** aircraft carry their field's mark (mud on bush strips, salt on coast, dust sheets and flat tires for a long-sat plane, hangar-rash patches, bug splatter, cowling heat) (11, 33, 35, 36, 62, 86, 90). The plane already has a "years in the weather" value to drive it.
- **W14. Living field (no clock):** background aircraft that taxi and take off, crew who fuel or wheel tires, people near their focal points (82, 83, 85, 87, 88, 89). Needs no hour: it runs on the current scene.
- **W15. Surfaces:** dirt, gravel, PSP, grass and cracked asphalt with their own look, footstep sound and tow feel (18, 52). Grass and asphalt exist; the others are new.

Not applicable or deferred without a home: 19 (shop micro-climates), 32 (cabin clutter, small, could join W8), 39 (avionics bench vs powerplant bay: no avionics jobs of weight yet), 84 and 88 (NPC reactions, after W14).

## Tips 1-10: hangar architecture (Thad, 2026-12-04)
None clash with a settled decision. They are layout and look, so they belong to W6, W9, W12 and W5.
| Tip | Fits | Note |
|---|---|---|
| 1 centrepiece airframe, 360 degree sightlines | W9, W6 | Today a job's plane sits on the apron (`parked`: apron) with a hangar spot for some; keep it clear on all sides in every layout |
| 2 tool walls on the sightline | W5, W12 | A pegboard or shadow board that opens the same toolbox menu (W5); the kit and toolbox sheets stay |
| 3 doors framing the strip, windsock, taxiway | W9, W6 | The hangar door view already shows the strip; make it a designed frame in each layout |
| 4 stands, hoists, mezzanine | W3, W6 | Props first (B-stand, tail stand, chain hoist); elevation changes only if the player controller allows it without clipping (69) |
| 5 real clearances | W6, 91 | Dimensions sourced into specs; `verify_world.py` for proportions |
| 6 dirty and clean zones | W12 | Floor paint and light colour (42) |
| 7 floor markings as leading lines | W9, W6 | Decals: yellow centreline, red fire lane, hatching; cheap and safe |
| 8 clerestory windows and sunbeams | W9, W1 | Volumetric haze already exists; place windows to use it; at night, lamps carry it |
| 9 staging mat beside the plane | W9, W7 | A placed prop and a tool-tray position; the parts table already does part of this |
| 10 multi-bay progression | W6, rank | Bigger shops with your rank is a design choice for Thad: it changes where you work, not pay |
