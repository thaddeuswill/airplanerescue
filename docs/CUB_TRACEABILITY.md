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
| elevator | V | 18.625 in chord (J3-50). **Fixed 2026-12-06:** two halves with a wedge notch cut on the arc the rudder sweeps at the game limit (0.6 rad); before, it ran through the rudder. Horn balance not modeled | Verified (size), Approx (notch) |
| fin | V | J3-50 | Approx |
| rudder | G (hinge at x 4.789) | J3-50 outline; game hinge limit 0.6 rad | Approx |
| rudder_hinges | V | Four hinges, positions Approx | Approx |
| tail_brace_wires | V | Layout from photos | Approx |
| control_cables | V | Two cables to the tail only. Elevator horns, aileron cables and rudder cable routing from the service manual are **not modeled** | **Mismatch (incomplete)** |
| antenna_elt | G (hinged) | Game contract | n/a |

## Second audit pass (2026-12-06, from Thad's review of the renders)

| Finding | Cross-check | Action | Status |
|---|---|---|---|
| Cylinders enclosed by a closed cowl | A2A manual: the J-3 has no full cowling; the "real cowling" came with the PA-11 | Barrels lengthened so heads stand outside the cowl; raised rim around each cut-out (`cowl_seam`) | Fixed (Approx shape) |
| Exhaust looked like barrels | Table VIII lists a muffler/heater option (TCDS item 313); no stack drawing in hand | Stacks drop from each head into a collector under the firewall (`exhaust`) | Approx routing, **Unverified** against a drawing |
| No propeller | Game loads the prop as a separate model; the glb must not carry one | Not added, on purpose | By design |
| Cowl seam, camlocks, eyebrow scoop | A2A walk-around names cowling pins and a lower/port/starboard split; no drawing of positions | `cowl_seam`, `cowl_fasteners` added | Approx, **Unverified** positions |
| Fuel cap, floating gauge rod | A2A p.: tank behind the engine, in front of the windshield, cap on the cowl top, rod gauge | `fuel_cap`, `fuel_gauge_rod` | Verified (existence), Approx (position) |
| Pitot tube under left wing | A2A walk-around checks the pitot tube; position not in a drawing | `pitot_tube` | Approx |
| Tires too thin | TCDS A-691 item 102: **8.00-4 is optional equipment**, not standard. Standard tire size is not in my sources | Rebuilt as 8.00-4 section (about 0.20 m wide, same 0.50 m diameter, 4 in rim) | **Missing value:** standard tire size |
| Gear legs spindly | No fairing drawing in hand | Thicker legs and a `gear_fairing` over the bungee section | Approx |
| Windshield above the leading edge | J3-50 side view | Top edge lowered under the leading edge; `windshield_retainer` strip added | Approx |
| Cockpit empty | Owner's manual p.9 layout | `fuselage_truss` (X-bracing, seat frames) | Approx |
| Z-fighting / black patches | Not reproduced in the new renders at the shown angles | Not changed | Open: needs a close-up check |
| Yellow too hot, flat shading | Colour and roughness numbers (0.50 fabric, 0.28 paint, 0.80 rubber) are Thad's targets, not from a manual | Applied; render lights also toned down (the harness was overexposing) | Applied |
| Rib tapes too bold | No source | Narrower, closer to the fabric colour | Applied; sag between ribs not modeled |
| Lightning bolt livery, baked AO | Livery marking is cosmetic, no source | **Not done** (decal on curved fuselage needs UVs or a texture pass) | Open |

## Third pass (2026-12-06): sockets, snapping, zero-gap check

Every surface-mounted part is now placed from a named **socket** (an empty node, `socket_*`, in the glb). A surface socket is found by ray-cast (or closest point) onto its parent mesh and sits **2 mm inside** the skin; an anchor socket is a free coordinate that a sweep is driven from (exhaust joints, control cables). The 83 sockets and their parents are listed with distances in `logs/cub_fit_<date>.txt`; `python3 tools/check_cub_fit.py --verbose` prints them.

| Family | Sockets | Parent | Status |
|---|---|---|---|
| Cylinder roots | `socket_cyl_1..4` | crankcase | Verified numbering by side (1,3 right; 2,4 left). **Unverified:** which of 1/3 is forward (I use rear = 1 and 2) |
| Plug bosses | `socket_plug_<cyl>u/l` (8) | cylinder_heads | Count Verified (Table IX); radial positions Approx |
| Exhaust | `socket_exhaust_port_1..4`, `_joint_1..4`, `_collector_l/r`, `_tailpipe_l/r` | cylinder_heads / exhaust | Approx routing: stacks are Beziers from port to joint, no hand-placed mid-points. Tailpipe exit point is a guess |
| Cowl | `socket_cowl_eyebrow`, `_seam_l/r`, `_lock_*`, `_rim_*` | cowl | Positions Unverified (no drawing); seated on the skin |
| Fuel cap | `socket_fuel_cap` | fuselage_front | Existence Verified (A2A), position Approx |
| Pitot | `socket_pitot_mount` | wing_l | Existence Verified, position Approx |
| Struts | `socket_strut_root_l/r`, `socket_strut_wing_front/rear_l/r`, `socket_jury_wing_*` | fuselage_cabin / wing | Positions Approx (J3-50 drawing) |
| Cabane | `socket_cabane_root_*`, `socket_cabane_wing_*` | fuselage_cabin / wing_center | Approx |
| Tail brace | `socket_tail_brace_fin_top_*`, `_post_*`, `_stab_a/b/c_*` | fin / fuselage_rear / stabilizer | Approx |
| Control cables | `socket_cable_pedal_*`, `socket_cable_horn_*` | rudder_pedals / rudder_hinges | Approx: only the rudder run is modeled. Elevator and aileron cables are not |

`tools/check_cub_fit.py` now fails the build when: a required socket or game node (`tyre_l`, `rudder`, `antenna_elt`) is missing, a game node carries a transform, a surface socket is not between 0.5 mm and 3 mm inside its parent, an anchor lies outside its part, one of 38 attach pairs floats more than 0.5 mm away, or the rudder at +-0.6 rad enters the elevator. Mutation tests (a pitot socket moved 1 cm, a fuel-cap socket buried 1 cm, a socket deleted) each fail it.

Fixed in this pass: cylinders and their rims re-seated by ray-cast (centred on the cheek at x -0.98 / -0.80); eyebrow lip on the cowl contour, not a floating bar; door frame no longer coplanar with the door skin, interior parts pulled inside the skin (the black L at the sill); rudder 4 mm clear of the fin; fin and rudder outlines smoothed; wing built as one welded skin so the tip has no normal seam; rib tapes lower and calmer. Still open: baked ambient occlusion, rib sag, elevator horn balance, baffles between cylinders, exact positions from drawings.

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
