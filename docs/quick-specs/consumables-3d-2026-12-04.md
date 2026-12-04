# Consumables in 3D (W7, iteration 57)

**What.** The shop supplies are things you can see and walk up to. A steel rack on the hangar's back wall
(right of the workbench) holds one group per consumable in `SUPPLIES`: aviation oil quarts, brake fluid,
penetrant, dope, a safety-wire spool, cotter-pin boxes, gasket packs. A jerry can stands by the fuel truck
for the fresh avgas the truck sells. Aim at a group: the prompt shows its name and how many you have. E opens
that item's page in the catalog, and buying goes through `_buy_supply`.

**Choices (Thad's decisions plus mine).**
- No economy change. Price is what `_supply_price` already gives: shelf price when this town's shed stocks
  the item (`_on_shelf`), otherwise mail order at +25%. The paid-back-at-sign-off rule and the job's
  `parts` spending run through the same `_buy_supply`. The charm shelf discount applies to fault parts
  only, as before, so it is unchanged.
- One stock. The shown count is `inventory`, capped at 6 objects per group (`Supplies3D.CAP`), synced every
  frame, so buying, using, loading a save and sign-off all show without hooks. The count in the prompt is the real number.
- Tools (ratchet, torque wrench...) are not on the rack: they stay in the toolboxes (W5). Rags are a tool
  you start with, so no object. Grease is not in `SUPPLIES`, so it has no object (not invented).
- The parts table keeps showing parts and materials you own, as before; supplies got the rack because
  the table's labels carry no stock to scale.
- The fuel can opens the truck's menu (the can is sold there, `_buy_can`, $90 unchanged).
- Placement uses `_kx` with the field's hangar scale, like the toolbox and workbench; the rack is 1.5 m
  wide at a fixed size. Aim boxes sit on collision layer 2 only, so nothing new blocks the player.
- Draw cost: eight MultiMeshes (one per group plus the can), no shadows, plus a few boxes for the rack.

**Checks.** Self-test (`_supply_objects_ok`): every consumable and the can has an aimable object; opening
one gives a single-entry page; its Buy runs `_buy_supply` (stock +qty, money -price, shown count 1, page
reopens); stock 50 shows the cap; stock 2 shows 2. `--world-shots` has a `supplies` view (hangar interior).
