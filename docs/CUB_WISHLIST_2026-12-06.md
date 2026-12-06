# Cub detail wish-lists (Thad, 2026-12-06): what is done and what waits

Three messages: a 150-point list (airframe 1-30, C-85 engine 31-65, shaders 66-100, flex and animation 101-150), a
verification list (verify_assets, PBR audit, headless physics tests, visual regression, P4), and a parts and
triangle-budget list. The feature freeze (`CLAUDE.md`) and "one visual change at a time" apply, so only what R2 needs is
built. Everything else is R3 in `docs/BACKLOG.md`, after 1.0, until Thad lifts the freeze.

## Done now (part of R2)
- Master constants, exact USA-35B ordinates, rib-station lofts, elliptical tips, dihedral and washout from the sourced
  numbers (items 1-4, 25): `tools/build_cub.py`. Span baked to 10.65 m, asserted by `verify_assets.py`.
- Streamlined V and jury struts, wheels by lathe with hub and cap, tailwheel and spring, tandem seats, sticks, pedals,
  panel with gauge faces, windshield and side windows, cowl, four cylinders with fins, heads, rocker covers, crankcase,
  sump, exhaust, engine mount, rib tapes (parts of 6-19, 31-47, 66-67 at low-poly scale).
- Separate named nodes: 65 meshes, including `tyre_l`/`tyre_r`, `rudder`, `antenna_elt`, both wings, ailerons, tail, each
  strut group, cowl, windows, seats, sticks (item 13; also the first list in the third message).
- Identity transforms with baked vertices (so `_hinge()` works). Tri count 8.2k (budget 45k game, 65k spec).
- Generator provenance tag and a GPL-string scan; `check_cub()` in `tools/verify_assets.py`: nodes present, identity
  transforms, longest axis Z = 10.65 +-0.005, triangle budget, generator tag, no FlightGear strings (verification list 1,
  partly; bones, `eng_*` and LOD checks wait for those features).

## Cannot be done as written
- Anything that says Blender (bmesh, Solidify, Bevel, Geometry Nodes, baking, `blender --background`): Blender is not
  installed here and the generator is plain Python on purpose (reproducible, no GPL dependency). Equivalents are done in
  code where they matter (wall thickness by built-in thickness, edge softening by smoothed normals).
- Item 14, "origin at each hinge": the game's `_hinge()` takes the hinge point as an argument and needs identity local
  transforms, so origins stay at the model origin and the pivot constants are in `main.gd` (spec section 2).
- 2D repairs do not open the 3D engine: the walk-around and scenes are painted (`bay.gd`, `work.gd`). So interactive
  3D removable parts (8 spark plugs, magnetos, leads, rocker internals, safety wire, 52-55, 38-41, 49-51) would be
  decoration, not gameplay, unless a 3D inspection mode is a designed feature first.

## R3 candidates after 1.0, in the order I would take them
1. Visual: `fabric_doped` translucency and sun fade, edge wear, wing sag between ribs, exhaust heat tint, grime streaks (66-100),
   with BC7/BC5 and linear-space import checks (verification list 2) and a visual-regression camera preset set.
2. LOD and culling: distance `visibility_range` on small hardware, closed-cowl engine proxy, hide the cabin interior at
   distance (third message, part 2). Cheap and safe; worth doing early if the P4 GPU check shows a cost.
3. Cub motion: wheel roll, gear compression, rudder follow, antenna whip, engine shake (109-123). Needs a design for what
   the player sees; tests per the verification list 3.
4. Wing flex rig and stress states, damage states, audio cues (101-108, 124-125, 132-135, 139): a new system with physics
   tests; the largest item.
5. Engine in 3D with removable parts (31-65 beyond what is built): only if a 3D inspection mode becomes a feature.
