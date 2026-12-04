# Toolbox drawers (W5, iteration 56)

**What.** The red toolbox now opens into a drawer sheet: Wrenches and sockets, Screwdrivers and rags,
Pliers and wire, Gauges and meters, Fluids and sealants, Gaskets. Each drawer opens and shuts, and a
search box filters by item or drawer name as you type.

**Choices (Thad's decisions plus mine).**
- Searching is free: it only filters the list. No guess charge, no money moves (checked by the self-test).
- No economy numbers changed. Boxes hold only what the game already has: the tools you own and the
  supplies in `SUPPLIES`. No new items or values.
- Two boxes open the one sheet: the box by the plane's nose (`kit`) and a new toolbox beside the fuel
  truck (`truckbox`, `Vector3(-5.6, 0, 1.6)` in `main.gd`; the truck spot never moves across fields).
  The hangar TOOLS box stays the mail-order catalog (it buys; it doesn't hold).
- Taking reuses `_hold()`: only the test instruments (tester, timing light, fabric punch) are held
  one at a time. Hand tools show "in your roll" and consumables show how many are left; neither has a
  button because the game has no hand/kit step for them.
- Tools you don't own show greyed with where to buy them, as the old kit sheet did.
- A search opens every drawer that matches; a drawer matches if its name or an item's name has the text.
- Drawer grouping (`DRAWERS` in `main.gd`) is mine, from the tool and supply names; no source needed.
- Typing in the search box blocks the pocket-key shortcuts (`_input` returns while a LineEdit has focus).
- The sheet is the standard paged panel: with all drawers open it runs to a few pages; the search row
  sits on page one.

**Checks.** Self-test (`_scene_tests`): two boxes exist, search filters, Take it holds the tester, searching
costs nothing. `--text-fit` covers `kit`, `kit_open` (all drawers out) and `kit_search` at every text size.
