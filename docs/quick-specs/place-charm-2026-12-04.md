# Place charm (W10)

**What.** Every one of the 20 fields has something that is only its own, and fields remember you.
- **A landmark** (`data/charms.json`, built by `Fields.build_charm`): a lone tree, a grain elevator, a diner with a pole sign (lit from dusk), or a retired fuselage on blocks. Greybox shapes until models exist (W3).
- **One line of local flavour**, shown on arrival. From the second landing it opens with "Back at <city> again."; from the third, "Good to see you again."
- **A regulars' discount** at six fields (Wichita, Billings, Nashville, Bangor, Albuquerque, Fargo): 10% off a part's price at the local shed from your third landing there. It is applied inside `_price` through `shelf_cut`, so the shop, the map's estimates and the sim all see one number.
- **A visit count** per field, saved (`visits`, `SAVE_VERSION` 6, `_migrate` gives old saves an empty one).

**Why.** Attachment comes from a place being specific and from it knowing you. Small money only: the pay and charges were tuned in BT4b.

**What is invented.** Every landmark and line is fictional and chosen for the game. None claims to be a real landmark of the real city. Positions are game layout values. The 10% and the 3 landings are design values (data, easy to change).

**Money.** The discount is at most about $45 a job at those six fields (10% of roughly $450 of parts) and nothing at the other 14: under 1% of the $1,727 a typical Medium job nets, about $13 a job averaged over all fields. `--economy-sim` does not model landings (it never builds a field), so its figures are unchanged: typical Medium still $1,727 a job and about $54,480 after 30 jobs. Rerun it if the numbers are raised.

**Acceptance.** Every city has a charm, clear of the strip, the work spots and its layout's extras (`_charm_test`). The discount appears only for a regular at a field that has one, and an old save migrates (`_charm_test`). Screenshots of the landmark from 26 m (`--world-shots`, view `charm`).

**Not done.** Landmark models, a regular who waves, a shop dog, a tip: left for later; each can be a line in `charms.json`.
