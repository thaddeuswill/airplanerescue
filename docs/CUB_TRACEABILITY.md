# Procedural Cub: part-by-part traceability (2026-12-06)

Candidate model: `models_raw/cub_procedural/plane_cub.glb` (built by `tools/build_cub.py`). Not swapped in; waiting on Thad.
Sources are in `reference/private/` (gitignored) and cited in `docs/CUB_SOURCE_DATA.md`.

**Status words.** Verified = a number from a manual or the J3-50 drawing. Approx = shape traced from the J3-50 drawing or photos, no printed ordinate. Unverified = nothing in hand checks it. Mismatch = known to differ from the real airplane.
**Role.** G = the game reads it (node name, hide, hinge, or collision). V = visual only.

| Node | Role | Manual basis | Status |
|---|---|---|---|
| wing_center, wing_l, wing_r | V | USA-35B ordinates (Lednicer .dat), 211.25 in semispan, 63 in chord, 2 deg incidence, dihedral 45 min/1 deg (J3-50) | Verified |
| wing_leading_edge_l/r | V | Same airfoil; metal LE strip is Approx | Approx |
| aileron_l/r, aileron_hinges | V | 102.125 in span, 13.25 in chord (J3-50) | Verified |
| rib_tapes | V | Rib spacing from J3-50 drawing | Approx |
| fuselage_front/cabin/rear | V | Station table traced from J3-50 | Approx |
| cowl, cowl_nose, cowl_nose_collar | V | Photos + J3-50 front view | Approx |
| firewall | V | Position from J3-50 | Approx |
| crankcase, crank_flange | V | Continental overhaul manual Fig. 1 (C85-12F side view); SAE type 1 flange is -12 | Approx (shape), Verified (variant) |
| cylinders, cylinder_heads | V | 4 cylinders, horizontally opposed. Right side = 1 and 3, left = 2 and 4, firing 1-3-2-4 (overhaul manual Defs. and Table IX) | Verified (count/order), Approx (size) |
| oil_sump, engine_mount, exhaust | V | Shape from photos | Approx |
| windows, windshield, window_frames, door, door_frame, door_handle | V | J3-50 side view; photos | Approx |
| floor, cabin_lining, seat_front, seat_rear | V | Tandem seats; layout from owner's manual | Approx |
| stick_front, stick_rear, rudder_pedals, throttle | V | Owner's manual p.9: throttle left side, stabilizer control left side | Approx |
| panel, panel_gauges | V | Generic faces. Instrument list not checked against the TCDS required equipment | **Unverified** |
| strut_front, strut_rear, strut_jury, cabane | V | J3-50 drawing | Approx |
| tyre_l (G: hidden on a tire fault), tyre_r, wheel_hub_*, wheel_cap_*, brake_drum_* | G (tyre_l) | Tread 71 in, axle position (J3-50); drum brakes (settled decision) | Verified (tread), Approx (tyre size) |
| landing_gear, axles, shock_cord | V | Bungee gear; cord count/routing not verified | Approx |
| tail_wheel, tail_wheel_fork, tail_spring | V | Tail post position from J3-50 | Approx |
| stabilizer | V | 57 in half-span, 26.8125 in chord (J3-50) | Verified |
| elevator | V | 18.625 in chord (J3-50). **Fixed 2026-12-06:** now two halves with a 0.313 m centre gap; before, it ran through the rudder's swing | Verified (size) |
| fin | V | J3-50 | Approx |
| rudder | G (hinge at x 4.789) | J3-50 outline; game hinge limit 0.6 rad | Approx |
| rudder_hinges | V | Four hinges, positions Approx | Approx |
| tail_brace_wires | V | Layout from photos | Approx |
| control_cables | V | Two cables to the tail only. Elevator horns, aileron cables and rudder cable routing from the service manual are **not modeled** | **Mismatch (incomplete)** |
| antenna_elt | G (hinged) | Game contract | n/a |

## Parts that exist on the real engine but not in the model

| Part | Manual count | Modeled | Why |
|---|---|---|---|
| Spark plugs | 8 (Table IX) | 0 | Under the cowl; repairs are 2D scenes |
| Magnetos | 2 (Bendix S4RN-21/S4LN-21 or Slick 447/4000) | 0 | Same |
| Starter, generator (C85-12) | Table VIII | 0 | Same |
| Carburetor, gascolator, primer, fuel tank | Cub manual p.9 | 0 | Tank is behind the firewall; fuel is a game value, not geometry |

These counts are written into the glb (`asset.extras`), and `tools/verify_assets.py` fails if the cylinder count, firing order or manual counts change.

## Checks that run

- `python3 tools/verify_assets.py`: named nodes, 10.65 m span on Z, identity node transforms, triangle budget, generator tag, no GPL strings, extras counts, fit check.
- `python3 tools/check_cub_fit.py [glb]`: rudder at +-0.6 rad against the elevator halves, and the elevator centre gap. It fails the old continuous-elevator build.

## Open (needs a source or Thad)

1. Instrument panel contents per TCDS required equipment: not read yet. **Unverified**.
2. Real rudder travel in degrees: not in any manual I hold, so the game's 0.6 rad is used. Missing value.
3. Bungee compression travel against the fender/strut: not in a source. Missing value.
4. Fastener and inspection panel locations: not in the drawing at readable resolution. Not modeled.
5. Overlay of the model against the J3-50 side and plan views: fuselage and cowl are Approx until done. Needs a rendered side/top view (`tools/shoot_model.gd`) compared by eye with the drawing, since I can't promise a pixel-exact trace.
