# Backlog

Ordered: the top is next. Thad sets the order (`docs/PROCESS.md`). Each item has its acceptance
criteria. Done items move to the iteration log in `docs/PROCESS.md`.

## Current iteration

**Iteration 38 (2026-11-26): walk round the engine by arrows; only the jobs you have the tools for
(E1).** Toward beta. Taken ahead of the BT items as Thad's newest request about the core loop.

- **Goal**: the open engine is explored by moving round it, and a part never offers work you can't do.
- **Items (E1)**, settled at planning:
  - Arrows on the picture's edges, each labelled with where it goes, move you round the open
    engine as if walking round it: from the left side, right to the rear accessory case, up to the
    top, down underneath; from the rear case, right on to the firewall, left back to the side; from
    the top or underneath, back down or up to the side, right to the rear case; and so on. Every
    view is reached by arrows alone. The view tabs under the picture go (the arrows replace them);
    "Close the cowl" stays where it is.
  - No front view this iteration: there's no art for one and its parts would need placing; it goes
    in the backlog as E2. The other spots (wheels, tail, cabin) keep their tabs; they have one row of
    views, not an engine to walk round.
  - Tools: a part offers only the jobs whose tool is in your roll (or, for an instrument, in your
    hand), on every difficulty. Easy no longer lists the rest greyed out; instead a quiet line on
    the card says what would open more work there and where it is ("More work here with the timing
    light (red toolbox)").
- **Risk gate**: what could break: a view no longer reachable (checked: the self-test walks the
  arrows from the side and reaches every view, and each arrow's way back exists); the self-test's
  own walk of the views (it calls the view change directly; kept); a job that can't be found or
  fixed on Easy without the greyed hint (the quiet line keeps the hint; the self-test checks no
  card offers a job without its tool and that Easy shows the line when one is missing); arrows over
  parts or the tool roll at 1280x720 (they sit in the margin round the picture; screenshots).
  No numbers, no save change.
- **Acceptance**: as E1.

## Next

### Toward beta (ordered by Claude at Thad's request, 2026-11-24: "our goal right now is to get to beta")

**Beta, for this game** (from `docs/DEVELOPMENT_STAGES.md` stage 4, polish and feel): every system in
the game is in and reads clearly; no known crash, soft-lock or lost save; the money balanced over a
long career; the actions you repeat feel and sound right; text can be read at the size a player
needs; and someone who has never played it gets through the apprenticeship without help.

- ~~**T1. A parse error must fail the self-test, not hang it** (found in iteration 14, proposed by
  Claude). The watchdog lives in `selftest.gd`, so a script that doesn't parse leaves Godot idle
  with no output until something outside kills it. Acceptance: a deliberate parse error ends the
  run non-zero within a minute, saying where.~~ In iteration 29.
- ~~**F5. Don't pay for the owner's fuel** (Thad, 2026-11-23: "i dont think we should pay for the fuel
  in the plane because its not our plane"). Today the fuel truck bill for the customer's plane
  comes out of your pocket and shows under Fuel on the ticket (with your own flight there). The
  owner's plane is fuelled at the owner's cost: billed to the owner like supplies, or not a cost to
  you at all; your own flight to the job stays yours. Acceptance: the fuel truck costs you nothing
  net; the ticket's Fuel line is your trip only; the map's estimate drops the plane's fuel;
  self-test checks.~~ In iteration 30.
- ~~**K1. The references within reach** (Thad, 2026-11-24: "we need to have the parts catalog and
  maintenance manual and the exploded diagram of the IPC easily accessible"). Today the service
  manual opens on N (at the job's page, with each chapter's exploded drawing after its procedures),
  but the parts catalog only opens at the parts shed or the hangar's mail-order box, and the IPC
  drawing for the part in hand takes paging. Wanted: all three a key or a click away wherever you
  work: the manual at the job's procedure, the IPC exploded drawing for the part you're on (with its
  part numbers), and the parts catalog to look up a part and its price (buying still where the parts
  are sold, or by mail). To settle at planning: keys or a references tab on one sheet; whether
  looking up opens the shop or a read-only catalog. Acceptance: from the walk-around, a work scene
  and the work order, each of the three opens in one action at the right page; self-test opens
  each from each place; screenshots.~~ In iteration 31.
- ~~**M1. Difficulty first on the calls; the plane's papers when you arrive** (Thad, 2026-11-23:
  "differential the text so you can easyly find out what you need thats important, where, how
  difficult and, how much i am getting paid the accept screen should have the logbook and the pilot
  discrepancy on there before you fix the plane"; corrected: "no it shows you the logs and
  everything after you accept not before the only thing that matters is difficulty of the job").
  - The call list: difficulty is the most prominent thing in each row; where and pay set apart
    next; parts, fuel, fee and distance smaller and quieter. The owner's story of what happened
    stays on each call, readable (Thad: "you can keep the story of what happened").
  - After you accept and arrive, before any work: a screen with the plane's logbook (its past
    entries) and the pilot's discrepancy (the squawk as written up). Then on to the walk-around.
  - Needs: the planes have no past logbook entries today; M1 makes a few per plane (from its
    years sat and type), plain and short.
  - Acceptance: on the call list difficulty is the largest text in each row; on arrival the
    logbook and discrepancy screen comes before the first spot can be worked; self-test checks
    both; screenshots at 1280x720.~~ In iteration 32.
- ~~**H1. The plane's history, deeper** (Thad, 2026-11-25: "i think the history of the airplane on the
  log books lets expand on that"). Today the papers show three generic entries from a short list.
  Wanted: a history worth reading that tells a mechanic something: entries tied to the plane's real
  faults where a sharp reader would catch a clue (the last oil change long ago on a plane with black
  oil; a magneto "repaired" by someone who isn't an A&P; a prop strike nobody logged), the
  inspections and their findings, past owners, how long it sat and why; more entries, paged like the
  squawk notes. Settle at planning: how many entries, which faults leave a trail in the logbook, and
  whether a misleading or missing entry can be the clue (logbook research is real A&P work).
  Acceptance: each fault type with a logbook clue shows it on some plane; the self-test checks that
  every clue entry matches a real fault on that plane and that no entry gives the answer outright;
  screenshots.~~ In iteration 35.
- ~~**U5. One money format.** Thousands separators wherever money shows (map, wallet, ending, game
  over, messages). Acceptance: self-test finds no "$" followed by four or more bare digits on any
  sheet.~~ In iteration 33.
- ~~**U6. Small text fixes.** The cockpit card's foot line wraps instead of cutting off; curly quotes
  in the squawk; no stop after a question; the calls walkthrough says how calls are ordered; the
  task list marks the next task and drops "To do:"; badge offers in the label style; the
  inspector's note in accent ink; a backing behind the badge row. Acceptance: each visible in a
  screenshot; the cut-off line checked by the self-test.~~ In iteration 33.
- ~~**A2. The apprenticeship as a side-panel quest, not a pop-up** (Thad, 2026-11-23: "i dont want
  that apprenticeship to be a pop up"; "it should be more of a sidepanel quest type behavior").
  The apprenticeship lives in a quest panel at the side of the screen, like a quest tracker: the
  quest ("Apprenticeship, 3 jobs"), each job as an objective with its state (done, in progress,
  locked), the current job's steps ticking as you do them (today's checklist card folds into it),
  and each job's reward shown on it (the gift). Finishing a job ticks it off there, the panel
  says what was learned and what comes next, and the next job's objective opens; nothing pops up
  or needs dismissing. The bonus money stays on the ticket. Collapsible, and hidden over sheets
  and the cockpit like the tracker. Acceptance: no overlay after a lesson; the panel shows the
  quest, the three jobs' states, the steps and the rewards; it survives a save and load;
  self-test checks; screenshots at 1280x720 (it must not cover the work scenes' tool roll).~~ In
  iteration 34.
- ~~**R1. Registration numbers instead of plane descriptions everywhere** (Thad, 2026-11-23: "the
  red plane or this other plane kinda looks sloppy, it doesn't really look like something that
  you would see in the real world"). The map, job sheets, work orders, logbook, radio and owner
  lines name the plane by its N-number (from D3) instead of "Rag-wing taildragger". Decided by
  Thad 2026-11-23: the work order and logbook give the make and model after it ("N4127K, Piper
  J-3"); the station is the airport identifier (the ticket already uses `STATIONS`, D3). Settled by
  Thad 2026-11-25: "only difference between planes is tail number": every plane is a Piper J-3
  (C85-12); the five type descriptions go, and only the N-number tells planes apart (how pay and
  difficulty vary by type today is settled at planning). Acceptance: no type description left in
  player text; self-test checks; screenshots.~~ In iteration 36.
- ~~**E1. Walk round the engine by arrows; only the jobs you have the tools for** (Thad, 2026-11-25:
  "moving around the engine in the scenes by click arrow to get to the front bottom and side of the
  engine to navigate the engine and only scenes with tools pop up if you have that tool in
  inventory").
  - Navigation: today the open engine's views (left side, top, rear accessory case, underneath,
    firewall) are a row of tabs under the picture. Wanted: arrows on the picture's edges that move
    you round the engine as if walking round it (left and right to go round the sides and front,
    down to go underneath, up for the top), each arrow saying where it goes. Settle at planning:
    whether a front view is added (there's none today: it needs its art and its parts placed) and
    whether the tabs stay as well.
  - Tools: today a part only offers a job whose tool is in your roll, except on Easy, which also
    lists the missing ones greyed out with where to get the tool. Wanted: only jobs you have the
    tool for show, on every difficulty. Settle at planning how Easy still tells a new player a
    tool exists (for example a quiet line on the part, not a greyed-out job).
  - Acceptance: every view is reached by arrows alone; the arrows match the engine's layout;
    no part shows a job without its tool in the roll on any difficulty; the self-test walks
    every view by arrow and checks no job shows without its tool; screenshots at 1280x720 (the
    arrows mustn't cover parts or the tool roll).~~ In iteration 38.
- **E2. A front view of the engine** (from E1). The arrows can't reach the front of the engine: there
  is no front view. Needs its art (the prop hub, the nose case and the front of the cylinders) and
  its parts placed. Acceptance: reached by arrow from the side; its parts offer their jobs.
- **P1. Paint schemes** (Thad, 2026-11-25: "we can work on color uv mapping for dif styles but for
  right now thats it"). Later, not toward beta: different colour schemes on the one Cub model through
  its UV mapping, so planes look different as well as carrying different tail numbers. Acceptance to
  be set when it's planned.
- ~~**AP1. Buy the full assembly or the piece parts** (Thad, 2026-11-25: "so when you repair stuff
  will you have to buy these separate or full assy for the players id love full assys and indiv").
  Today each repair takes one part, bought whole (the fault's `part`); the catalog's piece parts are
  look-up only. Wanted: for repairs where the IPC has the pieces, a choice: the full assembly (costs
  more, fewer steps: swap it and time it) or the individual parts (cheaper, more steps: e.g. a
  magneto's points and condenser, set the gap, time it). Bought at the counter or by mail like
  today; the repair scene follows the choice; the owner's quote covers the cheaper way, so the full
  assembly is your call to buy time with money. Needs at planning: which repairs get piece-part
  routes (start with the magneto and the carburetor), and prices: in `c85_parts.json` 56 of 93 parts are
  sourced (Continental or Piper, verified) and 37 are game values (unverified); Thad decides whether
  the game values stand as balance or need sources. Acceptance: both routes solvable by `solve()` for each chosen repair;
  the shop sells both; self-test buys each route and finishes the job; screenshots.~~ In iteration
  37 (the magneto; the carburetor and others to follow as their piece parts are sourced).
- ~~**BT1. Torque you can feel** (beta tip 35). The wrench clicks, the needle snaps and the scene
  nudges when a fastener reaches its band; an over-torque sounds and looks wrong. Acceptance: the
  cue fires at the band and only there; self-test checks; a short screen capture.~~ Built in iteration 43 (the sound was already there; added the gauge flash and nudge, and an over-torque that flashes red and shakes harder). Thad to judge the feel by hand.
- ~~**BT2. Cranking that sounds like the fault** (beta tips 32-33). Starter speed and sound follow the
  battery and starter state; a dead mag sputters; a flooded engine coughs; a good start catches.
  Varied, layered sounds rather than one tone. Acceptance: each start state has its sound; self-test
  checks the state-to-sound mapping.~~ Built in iteration 53 (six synthesized start sounds, a state-to-sound mapper and a test). Thad to judge the sound by ear.
- ~~**BT3. Text size** (beta tip 40). A text-size setting (Small, Medium, Large) applied to the sheets,
  cards and HUD; everything still fits at 1280x720 at Large. Acceptance: self-test measures fit at
  each size; screenshots.
- ~~**BT4. The economy over a long career** (beta tip 45). A simulation of 20+ jobs at each difficulty
  with typical mistakes: cash never runs away or starves; pay, fee, guess charge and parts tuned
  from the numbers. Acceptance: the run's figures written up; any change to `ECONOMY`, `HANGAR_FEE`
  or `WRONG_GUESS` agreed with Thad.~~ Simulation and write-up in iteration 41 (`docs/quick-specs/economy-sim-2026-12-02.md`); the tuning is **BT4b**.
- ~~**BT4b. Tune the money from the BT4 figures**. Cash piles up to about $90,000 after 30
  jobs and the hangar fee and guess charge are under 2% of a job's net. Decide: money sinks, or a
  retune (the write-up suggests base pay $1,500, hangar fee $250, guess charge $75). Acceptance: the
  chosen values in `main.gd`, the sim rerun, and its table in the spec.~~ In iteration 42 (Thad chose the
  retune). A money sink, if wanted, is a separate item.
- ~~**BT5. Roadmap status brought up to date.** `docs/ROADMAP_STATUS.md` still says mail order takes a
  day, keys aren't remappable and the like. Re-check every tip against the code. Acceptance: each
  status line cites the code or check that shows it.~~ In iteration 40.
- ~~**BT6. A first-time player test** (tip 20). Someone who hasn't played it plays the apprenticeship
  from a fresh install while Claude reads the play log; what they get stuck on becomes backlog items.
  Needs Thad to find the player. Acceptance: the session's notes and the items it produced.~~ Thad has run player testing (told 2026-12-04). The notes and the items they produced are not in the repo yet: send them and I'll file them.



- ~~**B1. Better achievements** (Thad, 2026-11-24: "we can relook at the achivements and we can make
  them better those ones we have now are cheap").~~ In iteration 25. The seven badges today are each earned once, for
  one clean moment (a clean start, a take-off without a ground loop), and most come in the first
  job or two. A redesign: what each should take (skill shown over time, harder conditions, rarer
  faults, streaks), how many, and how they tie to the rank ladder (IA needs 6 badges today, 6 of
  7 since L1). Start with a short proposal for Thad to choose from (each badge, its standard and why
  it's worth earning), then build the chosen set. Acceptance: Thad approves the set; each badge's
  standard measured by the self-test (earned when met, withheld when not); old careers keep what
  they earned where it maps, otherwise migrated; the rank rule updated to match.

- ~~**W1. No wallet: cash at the top right** (Thad, 2026-11-23: "remove the wallet menu just show your
  cash at the top right of the screen instead").~~ In iteration 23. The wallet pocket (Tab) and its sheet go; your cash
  shows at the top right of the main screen, in figures (Courier Prime, thousands separators),
  backed against the 3D world; the money pop and the cockpit's list share that corner today, so
  they're placed so as not to overlap (found in iteration 22). What the wallet also held moves where it already lives elsewhere:
  parts in the truck and materials on the parts table and in the catalog's "you have"; the tool
  roll in the work scenes and the catalog foot; the hangar fee on the map's estimate. The
  walkthrough page and the HUD pocket icon for it go; U4's wallet finding is moot. Acceptance: no
  wallet sheet or key; cash always visible top right in the world (hidden over sheets like the
  tracker, or kept, to settle at planning); self-test reads it and checks it matches; screenshots
  at 1280x720.

- ~~**LB1. The logbook, by importance** (Thad, 2026-11-23: asked what matters most in the log, agreed
  to Claude's order).~~ In iteration 19. From the top: (1) rank and what the next rank needs, the most prominent;
  (2) one compact entry per job, newest first: registration, what was fixed, what it cleared (the
  last job may keep its "Next time" line); (3) badges as a compact grid of eight on one page;
  (4) planes rescued as a figure in the header, not a row. Dropped: each entry's pay, fuel and
  parts breakdown and its "Cost extra" list (the ticket showed them once). Covers U4's badge board
  finding; the job stats moved here in D4 stay as part of the entry. Acceptance: the four in that
  order and size; no money breakdown in the entries; fits fewer pages than today for the same
  career (measured); self-test checks the order; screenshots at 1280x720.

- ~~**E6. The "all planes rescued" ending as a ticket** (Thad, 2026-11-23: "have the planes rescued
  look like the finished mission screen no added stuff on the panel that doesnt pertain to the
  game or help in any way").~~ In iteration 20. The ending sheet (all 10 planes rescued) becomes a centred glass card
  in the end-of-mission ticket's style and hierarchy: the career's figures large (planes rescued,
  earned, cash in hand) with small labels, the badges and rank as achievements, one primary
  button (Keep flying) and the others quiet. Anything that doesn't serve the game or help goes: to
  settle at planning, item by item (today: the closing lines of prose, "Longest neglected").
  Covers U4's ending finding. Acceptance: same card, tokens and type scale as the ticket; every
  row on it named as serving play; self-test opens it and checks the figures and the one primary;
  screenshots at 1280x720 and 1920x1080.

- ~~**C1. The cockpit checklist: smaller, in the corner, on glass** (Thad, 2026-11-23: "the run up
  callouts for how to start the engine should be smaller in the corner and a glassy panel
  instead").~~ In iteration 21. The before-start, run-up and take-off card (`preflight.gd`) moves from a cream paper
  card at the top left to a smaller frosted-glass panel in a corner, in the ticket's glass style
  (the `Style` glass tokens and `shaders/glass.gdshader`): earth glass, cream text, gain green for a
  ticked step, the current step marked. Smaller type within the HUD minimum (13 px). Keeps every
  step, its key and its live reading; U6's cut-off foot line fixed with it. Acceptance: the card
  takes less of the screen than today (area measured), sits in a corner clear of the gauges and
  the top message band, reads over bright sky and snow (contrast measured over white), every step
  and key still shown; screenshots at 1280x720 of all three phases.

- ~~**L1. Signing off is one button** (Thad, 2026-11-23: "the logbook should always be in accordance
  with the maintenance manual so theres no point for that screen or hud it should be a button to
  just sign off the plane").~~ In iteration 24. Badge: retired (Thad, 2026-11-24). The entry-writing steps go ("Done in accordance with...", "Signed
  by..."): the entry is always to the maintenance manual and signed with your certificate, written
  for you; one Sign off button where that screen was. What depends on it, each to settle at
  planning:
  - The By the Book badge (signed with no entry sent back) has nothing left to measure: retire it
    (seven badges) or give it a new standard.
  - The entry aid (E4's "what the inspector wants") and the "entry" debrief advice go.
  - The apprenticeship's sign-off step and its walkthrough page say "press Sign off".
  - Saves: badges already earned stay; nothing else stored.
  Acceptance: one button signs the plane off, the entry shown as written; no entry choices
  anywhere; self-test signs off with it; the badge decision applied; screenshots at 1280x720.

From the U1 audit (`docs/UX_AUDIT_2026-11-23.md`), proposed by Claude, for Thad to order:

- ~~**U7. The pilot squawk card, uncrowded** (Thad, 2026-11-23: "the pilot squawk doesnt look right
  its way to crowded i like long write ups just show like 3 sentences at a time"). The write-ups
  stay long; the card shows about three sentences at a time and pages through the rest (Next, or
  Enter), with the squawk itself on the first page and "Look first" on the last; more space
  around each part (the U1 proximity rule); curly quotes (from U6); the pinned squawk hidden while
  the card is open (from U3). Acceptance: no page over three sentences; every sentence of the
  write-up reachable; the GO LOOK button on the last page; self-test pages through it;
  screenshots at 1280x720.~~ In iteration 26.
- ~~**U2. The catalog still says "arrives in 1 day"** (a D2 defect, `catalog.gd:392`). Say "25% over
  shelf"; extend the no-days check to the catalog's cards. Acceptance: no day text on any catalog
  card; the check reads them.~~ In iteration 27.
- ~~**U3. One message at a time at the top.** Clear the message band and banners on opening a sheet,
  the cockpit or the pause; hide the pinned squawk under the notes card. Acceptance: at most one
  text band at the top in the cockpit, under the notes and behind the pause; screenshots.~~ In iteration 22.
- ~~**U4. Stats read value-first.** The ending, game over, wallet and badge board show the figure
  large and its label small; Keep flying is the ending's one primary button; game over fits one
  page. Acceptance: self-test measures value > label on those rows; screenshots.~~ In iteration 28.

- ~~**U1. UX and typography audit of every pop-up and menu changed or made since the process began**
  (Thad, 2026-11-23: "please look at every pop up and menu weve changed or created that has text
  and run an audit on that as well"; he asked for it in iteration 17, and under the process it waits
  for its own).~~ In iteration 18. The ux-laws audit (law, problem with its number, fix, effort; ten findings at most
  per screen) and the anti-AI typography checklist, on: the task list (T), the badge board and
  tracker, badge and promotion banners, the mag-call cockpit card, the error-activated aids (the
  manual-page offer, the entry hint, the rudder cue), the apprenticeship sign-off card, the squawk
  notes, the menu walkthroughs, the rescue calls, the wallet, the logbook, the catalogs, the
  ending and game-over sheets, the cockpit checklist. Screenshots at 1280x720 for each; the
  findings written to `docs/` with the top fixes; the fixes themselves as follow-up items,
  ordered by Thad. Acceptance: every listed screen audited from a screenshot; findings in the
  format; top fixes proposed.





- ~~**D3. The end-of-mission screen, redone** (Thad, 2026-11-23: "in the middle of the screen glassy
  background with colors of green and red for the positive and negative and the stats and
  achievements").~~ In iteration 15. The debrief moves from the paper sheet on the left to a card centred on screen,
  on a translucent glass panel with the rescue scene showing through. Money in green (pay, net when
  positive) and red (fuel, parts, rent, each extra cost, net when negative). Shows the job's stats
  and the achievements: badges earned on this job, and any promotion. Big Shoulders and Courier
  Prime figures per the design system. Acceptance: centred at 1280x720 and larger windows; every
  figure coloured by its sign; badges earned on the job listed, none when none; the "Next time"
  advice and form line kept; self-test checks the colours and the badge list; screenshots.

- ~~**D2. No days counted, no job timed** (Thad, 2026-11-23, in three steps: "i dont want any clock
  time unless it has anything to do with your score or achievements"; "rent days can stay but
  anything maintenance wise with days should go"; then "i dont want days to be counted or how long a
  job takes").~~ In iteration 16.
  - **What it means:** the game stops keeping a day count (`day`, `_advance`) and stops timing jobs.
    Every day figure and every "a day's wait", "half a day lost", "x days on site" goes.
  - **Replacements, chosen by Thad 2026-11-23 ("go with your suggestions for all six"):**
    1. Rent: a flat hangar fee per job, shown as money.
    2. Calls don't expire (no owner's wait).
    3. A wrong guess (verdict, mag call) costs a small amount of money instead of time. This
       changes the settled "guessing costs time only" in CLAUDE.md; update it there when built.
    4. Mail order arrives at once, still 25% over shelf price.
    5. Odd jobs just pay.
    6. The difficulty rating, and so the pay, drops the deadline term.
    The fee and the guess charge are game balance (like `ECONOMY`), set at planning from today's
    typical rent and marked for the playtest.
  - **Saves:** `day` and job deadlines are saved; a `SAVE_VERSION` bump and a `_migrate` step.
  - Acceptance: no day figure anywhere the player looks (self-test reads every sheet, the HUD and
    the cards); the replacements above work as chosen; old saves load.


- ~~**D1. Take days and hours off the debrief** (Thad, 2026-11-23: "it adds nothing to the game").~~ In iteration 14.
  The sheet drops "x days on site" and the time each extra cost took ("0.4 days", "3 h"); money
  stays (pay, fuel, parts, rent, net, and the dollars of each extra cost). A time-only mistake (a
  wrong verdict, a wrong mag call) still shows, by what happened, with no figure. Acceptance:
  self-test reads the sheet and finds no day or hour figure; the debrief advice still names the
  biggest extra; screenshot at 1280x720.

2. **A wall of saved planes in the hangar, and the rescue tally on the map** (audit item 5).
   Acceptance: a photo per rescue appears by the map; the map shows "N of 10 back in the air";
   screenshot at 1280x720; self-test checks the count matches the logbook.
3. **Merge the two shops; merge the wallet and the parts table** (audit item 6).
   Acceptance: one store with shelf and mail-order prices side by side; one pocket for what you
   carry; walkthroughs updated; self-tests pass.
4. **"Do it the way you know" for repeated jobs; "Same as always" for the logbook entry** (audit
   item 7). Acceptance: after three clean runs of a job, one hold does it at the same time cost;
   after three correct entries, one click signs; self-test covers both.
5. **A first-time card for each new system after the apprenticeship** (audit item 8): long-sat
   wreck, look-alike faults, annual, grounding. Acceptance: each shows once, when it first appears.
6. **Graphics settings: detail rows under Advanced** (audit item 9). Acceptance: the preset and
   window rows show; 12 detail rows fold; settings screenshot checked.

## Learning-design gaps (from `docs/LEARNING_DESIGN.md`)

- **G1. Squawk comprehension measure.** Log the first spot opened after the squawk notes and
  whether it matches the note's look-first spot. Acceptance: a play-log line per lesson; a
  self-test check that it's written.
- **G2. What players do after a walkthrough.** Log the first action taken in each menu after its
  walkthrough, and the time to it. Acceptance: a play-log line per menu; self-test check.
- ~~**G3. Judge the mag drop.**~~ Done in iteration 3. On the run-up the player calls each mag good or bad before the game
  says (75 rpm max, C-85); a wrong call is explained and costs time, not money. Acceptance: the
  call is on the cockpit checklist; self-test covers right and wrong calls.
- **G4. Learning events in the play log.** Count wrong verdicts per fault, purchases the job didn't
  need, spots skipped at sign-off, and run-ups with "don't run it yet" work open. Acceptance: each
  writes a play-log line; a self-test check reads them.
- **G5. Help fading in repairs.** Count H-hint uses and wrong-tool attempts per job. Acceptance:
  play-log lines; the numbers fall across a career in a scripted self-test.
- **G7. One overlay at a time.** Tick slips wait while a walkthrough, the tour or a notes card is
  open, then show. Acceptance: screenshot; self-test check that slips are held.

## Learning-game elements (2026-11-23)

- ~~**E1. Map the game against the five categories**~~ In iteration 4.

- **E2. Replay a lesson or a job.** From the title screen or the logbook: play any of the three
  lessons again, or a job you've done, without touching your career. Acceptance: a replay leaves
  the career save unchanged; self-test checks it.
- **E3. Open a walkthrough again.** A "?" on each menu (or F1) shows its walkthrough any time.
  Acceptance: every menu with a walkthrough has the way back in; self-test opens one a second time.
- ~~**E4. Error-activated guidance**~~ In iteration 8. (the pattern, 2026-11-23). A specific error, or a pattern of them,
  switches on help aimed at that error, for a limited time so nobody leans on it; better players
  never see it. Each error type gets its own aid: a wrong mag call puts the 75 rpm limit and the
  three cases on the cockpit card (even on Hard) for that run-up; a wrong verdict opens the
  manual's page for that test; a logbook entry sent back shows the approved-data wording beside
  the choices; running it unready lights the "don't run it yet" items on the work order; a ground
  loop shows the rudder cue on the next take-off. Each aid lasts one attempt or a minute, then
  goes; the next error brings it back. Acceptance: each trigger shows its aid, the aid expires,
  and a player who makes no errors never sees one; self-test covers each.
- **P1. Missions.** Each rescue call as a mission with a clear start and end state, the next set
  of learning objectives (and earlier ones mixed in), changing contexts so learning generalizes, a
  thread of story across calls, and a choice between several calls. The game has the shape (a call
  to delivery, three calls to choose from) but not the targeting or the story. Acceptance: after
  the apprenticeship each call names what it practises; calls tie into a running story (with F2);
  the ramp in `_spawn_job` picks faults for the next objectives.
- **P2. On-demand objectives list.** A key (and an icon) opens this job's objectives in the game's
  terms without giving away the answer ("Find out why it runs rough", not "Replace the plugs"),
  updated as the job changes. Acceptance: available any time at a field after the apprenticeship;
  never names a fault you haven't found; self-test checks it.
- ~~**P3. Task completion list with states.**~~ In iteration 7. For the job in hand: done (green check), failed and
  can't be retried (red cross), tried and can be retried (yellow flag), not tried yet (grey
  question mark). Extends the apprentice checklist to every job, on demand so it doesn't take the
  screen. Acceptance: each state shows in the right case; self-test covers all four.

- ~~**P4. Performance-proportional difficulty.**~~ In iteration 13. After each job, assess how it went (the debrief's
  record: wrong calls, verdicts, comebacks, days) and pick the next calls' difficulty from it:
  harder for strong play, easier for weak, so any player can win. Vary the factors that matter for
  the objectives (faults per plane, troubleshooting, look-alikes, scaffolding such as hints and
  limits on the card, deadlines). Pay rises with difficulty. Strongest at the start and the end of
  a career. Acceptance: a scripted strong career gets harder calls than a scripted weak one;
  success still means fixing the plane right; self-test covers both.

- **P5. A familiarization exercise after the apprenticeship.** Low-stress tasks in the real setting
  that walk the player through parts of the hangar and field they haven't needed yet (the parts
  table, the radio, the TOOLS box, the hangar doors, pushing the plane in and out, the fuel truck),
  with nothing at stake, to cut later overload and help transfer. (The pattern's name was cut off
  in the source page; its description fits a familiarization or orientation exercise.)
  Acceptance: offered once after job 3; every task touches a place not yet used; no money or
  deadline; self-test plays it.
- **P6. Every fault as a problem-solving exercise, applied directly** (with the apply-method-directly
  pattern, 2026-11-23). Check each fault against both patterns: a specific problem, the tools to
  solve it, and solving it means doing the real action in a realistic setting (hold the fastener,
  read the needle or the tach, trace the lead), with little abstraction and room to do it wrong in
  a natural way. Known gaps: troubleshooting verdicts and the logbook entry are picked from lists,
  so a menu stands in for the skill (e.g. the verdict could become pointing at the cylinder or
  the part the reading implicates; the entry could be assembled from the job's own record).
  Acceptance: a table in `docs/LEARNING_DESIGN.md` of every fault, its objective and the action
  that shows it; every place a menu stands in for the skill becomes a backlog item.
- ~~**P7. An economy that teaches.**~~ In iteration 12. Transactions should reflect the trade-offs the objectives teach.
  Today money and time are two currencies and tools buy capability. Missing: pay that rises with the
  difficulty of the objective a job exercises (not just its parts), easier, earlier kinds of job
  paying less as the career moves on, and spending that unlocks new kinds of work. Playtest to
  tune it. Acceptance: pay per call follows `call_difficulty`; a scripted career shows easy calls
  paying less later; self-test covers it. (The pattern's name was cut off in the source page.)
- **A1. Audit actions against the seven criteria.** (a) easy to understand and use; (b) not too many
  possibilities at once, especially for weaker players; (c) efficient, steady progress toward the
  objectives; (d) choices that fit the current context; (e) never giving the answer away by
  accident; (f) supporting the instructional methods and sequence; (g) actions introduced so they
  build agency and fit the story. Every action in the game against each, with fixes as backlog
  items. Acceptance: a table in `docs/LEARNING_DESIGN.md`; every "no" a backlog item.

- ~~**P8. Achievement badges.**~~ In iteration 9. A badge per skill, earned by meeting the standard for that learning
  objective (`docs/LEARNING_DESIGN.md`, "mastered by the end"): torque to spec first try, both mags
  called right, a troubleshooting chain with no wrong calls, a clean walk-around (nothing missed),
  a correct logbook entry first time, a clean start, a debrief with nothing extra. Grouped by
  system; a badge board (a pocket or the hangar wall, with P2's tally) shows earned and not yet
  earned; activities that can earn one show its small icon. Acceptance: each badge awarded only
  when its standard is met; the board shows both; self-test awards one and withholds one.
- **P9. Task order as evidence** (the assigned-task pattern). The game already always has a task
  (next-step icon, checklist, task list) and makes completion clear. Missing: recording the order
  a player does a procedure's steps in (walk-around before run-up, the don't-run-it-yet items
  first, test before verdict), since order shows understanding. Acceptance: a play-log line per
  task completed, in order; the debrief notes an order that cost something; self-test checks the
  lines.
- **P10. Iconic directions.** The game's icons (next-step icon, ? and ! markers, the task-state
  symbols) should draw the eye when they change (a brief pulse or a sound) and be playtested so
  players read them right. Acceptance: a pulse when the next-step icon or a marker changes;
  a playtest note in `docs/` with what players took each icon to mean.

- **P11. Real-world supplementary activities.** Before and after play, tied to the real world with as
  few trips out of the game as possible: (a) before a job type, a short reading list (its service
  manual chapter and the AC 43.13-1B section, from `reference/`); (b) after a session, an
  after-action review the player or an instructor can print: each job's debrief, the play-log
  learning events (mag calls, verdicts, aids shown), and what to review; (c) a follow-up quiz per
  ATA chapter for the jobs done. Acceptance: the review exports from the logbook to a file; the
  reading list shows on the call; quiz questions come from the manual data, never invented
  values; self-test checks the export.

- **P12. Exploration constraints in early jobs.** The map already locks other calls during the
  lessons, with a clear "Locked" and why. Decide whether early jobs should also fence off parts of
  the field (the hangar's catalog, the radio) with easy-to-read signs, to cut load. Acceptance: a
  decision recorded; if yes, each constraint has a visible reason and lifts on schedule.
- ~~**P13. Achievement tracker on the main screen.**~~ In iteration 10. The eight badges as a row of small greyed icons
  on the HUD that colour in, with a sound, when earned; ordered by the process (walk-around to
  flight). Acceptance: shown at a field, out of the way of the squawk and next-step icon; colours in
  on earning; screenshot.
- **P14. Unlock by demonstrated objectives.** New kinds of call open when the player has shown the
  skills they need (e.g. Detective opens troubleshooting-heavy calls, Reads the Drop opens
  ignition work), instead of only by rescue count; transitions make sense in the story.
  Acceptance: each kind of call names its prerequisites; self-test unlocks one by earning its badge.
- **P15. Natural information sources.** The game uses the squawk sheet, the service manual, the
  logbook and the owner on the radio. Add a hangar bulletin board with notices (an airworthiness
  alert, parts on special, a regular's thanks) that point at what to look at next. Acceptance:
  a notice can lead to a finding; nothing on it is invented data.
- **P16. Instructional affordances in the spot views.** The work scenes turn the cursor into the
  tool in your hand; the spot views and the walk-around don't. A magnifier over a part you can
  look closer at, the tool when the part offers a job with it. Acceptance: the cursor changes
  over parts; playtest note on how players read it.

- **P17. A challenge bonus.** The game has player-chosen difficulty both ways: Easy, Medium, Hard for
  the career (guidance falling), and each call's rating, 1 to 5, chosen on the map. Missing: pay
  that rises with the call's rating (a challenge multiplier) and a bonus for a job done with no aid
  switched on (E4) and no guidance needed. Pairs with P7. Acceptance: pay shown per call follows its
  rating; the bonus shows on the debrief when earned; self-test covers both.

- **P18. A planning exercise before each call.** Taking a call asks for a short plan, in the game's
  terms: which parts and tools to bring (they ride in the truck), which spots to check first, and
  a guess at what's wrong from the squawk. The plan shapes what's at hand on site; the debrief
  compares it with what happened. Natural, not a form: picking from the parts shed and a few
  checkboxes on the call sheet. Acceptance: the plan is optional on Easy; the debrief shows plan
  against outcome; self-test covers a plan that matched and one that didn't.

- ~~**P19. Job status: a career ladder.**~~ In iteration 11. Good reports (clean debriefs, badges, no comebacks, owners
  who call back) move you up: Apprentice (the lessons), A&P Mechanic, Lead Mechanic, then an
  Inspection Authorization (IA). Each rung is a tangible benefit: better pay, harder and better
  work. In real life annual inspections need an IA, so annual calls open only once you hold one.
  Pairs with P14 (unlock by demonstrated objectives) and P7 (the economy). Acceptance: each rung
  names what earns it and what it opens; the logbook shows your rung and the next; self-test
  promotes on the record and holds back without it.

## Fun (Lazzaro's four types, 2026-11-23)

Hard fun is the core (mastering real procedures) and serious fun comes from the repair ritual.
Easy fun is weak and social fun barely there; top games have at least three of the four.

- **F1. Odd things found in planes** (easy fun: surprise, curiosity). Now and then a spot holds
  something with a story: an old logbook page, a tool left in 1946, a mouse nest with a lost ring.
  No effect on the job; it goes on the hangar wall. Acceptance: shows once per find; self-test
  checks a find is recorded and shown.
- **F2. Owners with stories who call you back** (social fun: bonding). Owners you've saved call
  again years later with the same plane; their squawk mentions your last job. Acceptance: a
  returning owner's call names your earlier work; self-test covers one return.
- **F3. The same-plane challenge** (social fun: fiero, rivalry, offline). A short job code; enter
  it and you get the same plane and faults; the logbook shows days and cost to compare.
  Acceptance: the same code gives the same job; self-test checks it.
- **F4. Keep the repair ritual a choice** (serious fun). Note on item 4: "Do it the way you know"
  is offered, never forced; the hands-on way stays the default.

## World and look (Thad, 2026-12-04)

- ~~**W1. Night.** A time of day for the world: dusk and night with the sky, sun and fill light
  following it, airfield lights on (beacon, runway edge lights, hangar lamps), and a work lamp that
  matters in the hangar. The game keeps no clock (D2), so the time is a property of the job (a call
  that comes in after dark) or a setting, not a ticking day. Needs at planning: job-bound or a
  setting; whether night changes the rules (flashlight as a tool?). Acceptance: night and day look
  right at 1280x720 (screenshots); self-test plays a night job; no change to pay or faults.~~ Built in iteration 44 (the hour is rolled from the N-number; screenshots still to be judged by Thad).
- **W2. Character customization.** Today the player is a first-person mechanic with no look. Wanted:
  a short choice at New Career (name, coveralls and cap colour, a patch or badge) shown where the
  character is seen (logbook, license card, truck mirror or hangar poster, the debrief). Needs at
  planning: where the player is actually visible in a first-person game. Acceptance: the choice is
  saved (SAVE_VERSION bump with a migrate step), shown in at least two places, and the self-test
  starts a career with a non-default look.
- ~~**W3. More props.** Clutter that makes each place read as lived in: oil drums, tires, crates,
  **Status: removed 2026-12-04 at Thad's request (looked wrong; to be redone one at a time).**
  ladders, signs, benches, parked cars and trucks, tool carts, cut to each airfield's size. New
  models follow `docs/world/README.md` (spec first, `verify_world.py`). Acceptance: each listed
  prop has a spec, a model and a placement; no collision soft-locks; screenshots of three fields.~~ Built in iteration 58 (`docs/quick-specs/props-2026-12-04.md`; sizes and colours are unsourced placeholders, listed in `docs/world/specs/prop_*.json`).
- ~~**W4. More nature.** Trees, grass, bushes, fences, fields and water that vary with the region of
  **Status: removed 2026-12-04 at Thad's request (looked wrong; to be redone one at a time).**
  the city. Acceptance: three regions look different in screenshots; frame time at 1280x720 stays
  within today's (no drop under the watchdog's frame check).~~ In iteration 54.
- ~~**W5. Toolboxes you open and search** (Thad, 2026-12-04). Toolboxes in the world (hangar, truck,
  **Status: removed 2026-12-04 at Thad's request (looked wrong; to be redone one at a time).**
  roadside) open into a 2D scene, a drawer-by-drawer menu where you search the contents for the
  tool or part you need. Needs at planning: how this relates to today's toolbox and kit sheets
  (`kit`, the toolbox interactable in the hangar), what a box can hold (tools, supplies, junk),
  and whether searching can cost anything (no clock, so a wrong pick is a guess charge or not).
  Acceptance: at least two boxes open into the 2D scene, search or filter works, taking a tool
  from a box puts it in the kit; self-test opens a box and takes a tool; fits 1280x720 at every
  text size (`--text-fit`).~~ In iteration 56 (`docs/quick-specs/toolbox-drawers-2026-12-04.md`).
- **W6. Every airport looks different** (Phase 1 built in iteration 46: five layouts in `data/fields.json`, all 20 cities mapped; still to do: more building kinds with real models, a taxiway, fuel pumps, a terminal, hangar styles by climate) (Thad, 2026-12-04). Today every field is the same layout
  **Status: removed 2026-12-04 at Thad's request (looked wrong; to be redone one at a time).**
  (one strip, one hangar, a shed, a sign). Wanted: each city's airfield has its own size and
  layout: hangars bigger or smaller (a tin shed to a multi-bay hangar), and the buildings real
  airports have, placed where they belong (terminal or flight office by the apron, fuel farm away
  from buildings, tie-down rows, a beacon, wind sock by the runway, taxiway, parking, fence and
  gate). Needs at planning: which airports have what (a small table, sourced: FAA airport
  layout guidance in `reference/`, or ask for it), how many layouts, and whether the plane and
  truck spots stay fixed. Specs and models follow `docs/world/README.md`. Acceptance: at least
  four visibly different layouts, each city always the same one, nothing blocks the plane, the
  truck or the player; self-test visits every city; screenshots.
- ~~**W7. Consumables in 3D space** (Thad, 2026-12-04). Supplies (oil, fuel, wire, gaskets, rags,
  **Status: removed 2026-12-04 at Thad's request (looked wrong; to be redone one at a time).**
  grease...) exist as list items in the shop and kit. Wanted: they are physical objects in the
  world (quarts on a shelf, a fuel can, a spool of safety wire) that you see, walk up to and take.
  Needs at planning: which supplies, where they live (hangar shelf, truck, parts table), and how
  taking one relates to the quote and the paid-back-at-sign-off rule. Acceptance: each listed
  supply has a model and a place; taking one updates the same stock the shop uses; self-test
  takes and uses one.~~ In iteration 57 (`docs/quick-specs/consumables-3d-2026-12-04.md`).
- **W8. More realism in servicing the airplane** (Thad, 2026-12-04). The work should feel more
  like real servicing: the steps, tools, order and checks a mechanic really uses. Needs at
  planning: which jobs first (Thad to name them, or I propose the five least realistic from
  `JOBS_ATA.md` and the work scenes); every value from `JOBS_ATA.md`, `data/` or `reference/`
  (the "don't invent a number" rule), anything missing listed and asked. Acceptance: for each
  chosen job, a short list of what changes (steps, tools, checks, logbook entry), `solve()` still
  solves it, the self-test passes, and the job text keeps the service-manual style.
- **W9. Better composition in the scenes and the 3D space** (Thad, 2026-12-04). The framing,
  **Status: removed 2026-12-04 at Thad's request (looked wrong; to be redone one at a time).**
  layout and grouping of the 2D work scenes and the 3D world: what the eye sees first, balance,
  depth, clutter placed with intent. Needs at planning: a screenshot review first (`--scene-shots`
  and 3D shots at 1280x720), then a list of the worst offenders for Thad to confirm. Acceptance:
  before and after screenshots for each fixed scene or view; nothing moves that a quest or the
  self-test depends on without the tests passing.
- **R1. Your call against the result** (from `docs/research/APPLIED.md`). The debrief shows, for each
  verdict, test and weight and balance, what you said beside what it was, with the cause in one
  line. Acceptance: shown for every guess made on the job; no new numbers; self-test checks the
  lines exist for a job with a wrong guess; fits at every text size.
- ~~**W10. Every place has its own charm** (Thad, 2026-12-04). Each field gets one or two things
  **Status: removed 2026-12-04 at Thad's request (looked wrong; to be redone one at a time).**
  that are only its own, so players get attached to it: a landmark (an old water tower, a
  crooked windsock pole, a grain elevator, a lone cottonwood), a quirk of layout (the ramp sits
  closer to or farther from the hangar and the strip), a local character (a regular who waves,
  a dog, a diner sign), and sometimes a small bonus (a tip, a free coffee that is a hint, a
  discount at the local parts counter, a shortcut). Builds on W6 (layouts) and W3/W4 (models).
  Needs at planning: the list of cities and one charm each (I propose them, Thad edits); which
  bonuses are allowed, because pay and prices were tuned by `--economy-sim` (a bonus must stay
  small and be rerun through it); whether a place remembers you (first visit, your tenth visit).
  Real places must stay true (a real city's landmark must exist). Acceptance: every city has a
  data entry (landmark, layout offset, optional bonus, one line of local flavour); the field
  builds it; bonuses applied through the same pay and price code; self-test visits every city;
  `--economy-sim` rerun and the figures written up if any bonus touches money.~~ Built in iteration 47 (`docs/quick-specs/place-charm-2026-12-04.md`): a landmark and a line per field, a visit count, a 10% parts discount for regulars at six fields. A regular who waves, a shop dog and a tip are not built.
- **W11 to W15. From Thad's airfield tips 11-100** (2026-12-04): weather in the world, the shop as a
  place, wear that tells the story, a living field with no clock, surfaces. Each has its tips and
  its conflicts with settled decisions sorted in `docs/research/airfield-tips-triage.md`; the rest of
  the tips are attached to W1, W2, W3, W4, W6, W7, W8, W9 and W10 there. Rule: a tip is applied only
  if it breaks nothing we have. Acceptance for each is written when it is planned.
- **W16 to W18. Rescue feel** (Thad, 2026-12-04): the arrival tells a story (radio call, a crumpled
  note, mud and wear that match what happened), a choice between getting it home and fixing it
  right, and word of mouth with a sign-off call from the pilot. The no-clock ideas (deadlines,
  storms, curfews, Advance Time) clash with D2 and are not applied. Sorted in
  `docs/research/rescue-feel-triage.md`. Acceptance for each is written when it is planned.
- ~~**W19. Forgotten and owner-broken calls, owner-made faults.**~~ Withdrawn by Thad, 2026-12-04: "I like
  the fault system we had, don't change it." Built in iterations 48 and 49, then reverted; the fault
  system and call generation are as they were before. Don't add owner-made faults, an owner kind of call
  or owner excuses again without asking.
- **W20. Where the plane sits on the field** (from Thad's 2026-12-04 note on rescues on the airport
  grounds): tie-down row, behind a hangar or by the fuel farm, per layout, with towing in. "No travel off
  site" clashes with the settled fly-to-the-job loop and is not applied
  (`docs/research/two-kinds-of-rescue-triage.md`).
- ~~**W22. A hidden game clock** (Thad, 2026-12-04).~~ A 20-minute day nobody sees: sun, sky, lamps, crickets and cicadas follow the hour live. Look and sound only; runs whenever not paused; lessons and first three rescues held at day; saved (SAVE_VERSION 7). Replaces the per-call hour from W1. Done in iteration 52.
- ~~**W21. Fog, mist, rain and bug sounds** (Thad, 2026-12-04).~~ Looks and sounds only; the fault system and
  rules are untouched. Built in iteration 51 (`docs/quick-specs/weather-and-bugs-2026-12-04.md`). Wet
  ground, puddles, thunder and roof rain are not built.

## Bugs and debts

- ~~**README controls are out of date** (says M for the manual; it's N).~~ Fixed 2026-12-04 (README now says N; the `manual.gd` line too). Acceptance: README matches
  the bindings.

- ~~**T2. No red toolbox by the plane** (Thad, 2026-12-05).~~ Removed from the world. Test instruments are taken from the hangar toolbox; the mail-order catalog moved to the hangar parts table. Text in the lessons, manual, work scenes and README updated. Self-test tutorials 1-3 and regress --quick pass.

- **A1-A5. Fixes from the 2026-12-05 visual audit** (`docs/AUDIT_2026-12-05.md`; player-test fixes, allowed under the freeze). A1 `carb_heat_cable` scene has no art (flat placeholder). A2 supply labels over the hangar parts table overlap and are tiny. A3 runway split by a vertical light/dark edge in the strip view (check real GPU). A4 hangar floor banding and hard shadow patch (check real GPU, Low preset). A5 "?" markers pile into one blob from the strip view. Acceptance: each frame re-shot and clean; self-test passes. **Status 2026-12-05:** A2 labels wrap and narrow (done); A5 markers hide beyond 30 m (done, re-shot); A3 was the runway's own left edge under a large shadow, not a seam (closed); A4 done 2026-12-05: the banding was painted into hangar_0.png, so a concrete slab (concrete_oily) now covers the hangar floor; A1 open: `carb_heat` has no art at all (travel, cable_old/new, swivel and the rest), needs painting.

- **M1-M8. Fixes from the 2026-12-05 models and textures audit** (`docs/AUDIT_2026-12-05.md`; polish and performance, allowed under the freeze). M1 remove unused assets (plane_trainer, toolbox.glb, orphan textures). M2 propeller_ok vs propeller_broken mismatch (no UVs/textures on the good one). M3 hangar and parts shed 3 MB PNGs (done 2026-12-06: BC7, 2048 px kept). M4 lossless imports (78 MB): VRAM-compress world textures after Thad has seen the result. **Done 2026-12-06 for the 51 world textures (BC7 high quality); before/after frames match; Thad to confirm on a real GPU.** M5 JPG normal maps on part models. M6 no LOD on cacti, barrels, crates (done 2026-12-06: saguaros fade out past 320 m, barrel cacti past 160 m; barrels and crates are a handful each, left as they are; meshes already carry auto LODs). M7 generic exported names. M8 mixed 256/1024 tiling textures. A1 art for `carb_heat` drawn procedurally for review. **Status 2026-12-05:** A1 done (`tools/draw_carb_heat.py`; review the look); M1 was already excluded from builds, now `toolbox*` and `sticker_sheet` too (files stay in the repo); M2 closed, the good prop is deliberately dressed with `prop_wood`; M3-M8 open, need Thad's eyes (look changes) or Blender.

- **P1-P8. From the 2026-12-06 AI-pipeline audit** (`docs/AUDIT_2026-12-06_PIPELINE.md`). P1 provenance and AI disclosure before release (`docs/PROVENANCE.md`, `docs/STORE_DISCLOSURE.md`): **written 2026-12-06; Thad submits the Steam survey and itch metadata and settles the five checks listed at the end of STORE_DISCLOSURE.md.** P2 split `main.gd` (after 1.0). P3 `ARCHITECTURE.md` (after 1.0). P4 profile per-frame work on a real GPU. P5 image-diff regression (`tools/visual_regress.py`, apart from `regress.py` because it needs a display) **done 2026-12-06**. P6 `tools/verify_assets.py` (triangle, texture and build-size budgets, orphans) **done 2026-12-06**. P7 loudness and loop-click pass on audio (Thad's ears). P8 texture consistency (overlaps M5, M8).

- **R2. (CLOSED 2026-12-06, see R2 CLOSED below) BLOCKING RELEASE: replace the J-3 Cub model** (Thad, 2026-12-06). `models/plane_cub.glb` is the FlightGear J3Cub under GPLv3: do not ship it in the paid build. The replacement must be commercially cleared and match the existing scene scale, pivots (hinges for ailerons, rudder, elevator, flaps), the named removable parts the code swaps (`tire_ok/broken`, `brakes`, `propeller`, magneto, battery and the Continental C-85-12 sub-parts), and the J-3 / C85-12 settled decision. Candidates: own model, a commission, or Meshy on the paid plan. Thad picks the source; not started. `tools/verify_assets.py --strict` fails while the GPL files are present.

- **M9. Music track `sounds/music/one_step_at_a_time.wav` is 26 MB uncompressed** (found by `tools/verify_assets.py`, 2026-12-06). Corrected 2026-12-06: Godot ships a ~5.5 MB imported `.sample`, not the 26 MB wav, so an Ogg (q5, 3.2 MB) saves about 2.3 MB of download and 23 MB of repo size. Candidates and A/B steps: `docs/MORNING_SIGNOFF_P4_P7.md`. It changes audio files and `sound.gd`'s path list, so it waits for Thad's listening pass (P7). Not done.

- **LC1. `--landscape-check` fails every city on the right wheel with the procedural Cub and passes with the purchased Cub. DEFERRED to the Blender Cub remake** (found and diagnosed 2026-12-07; Thad, 2026-12-07: leave the fix for the remake, no change to aircraft or gameplay placement code during the feature freeze).
  The check runs with the tire fault on and measures each wheel's lowest vertex against the ground (allowed: 5 mm above to 20 mm below). Same 20 cities, same flat ground (y = 0.0000 under both wheels):

  | Cub files in `models/` | left wheel | right wheel | tailwheel | `check_landscape.py` |
  |---|---|---|---|---|
  | procedural `plane_cub.glb` only (what a fresh clone has) | -15.8 mm | **+107.7 mm** | +2.0 mm | FAIL, all 20 cities |
  | plus the purchased `plane_cub_commercial.glb` | +0.5 mm | -0.5 mm | -7.4 mm | PASS, all 20 cities |

  Cause, reproduced from the glb vertices and the game's own placement maths (`main.model`, then the `SIT_PITCH` pitch about `MAIN_Z = 0`): without `plane_cub_commercial.glb` (gitignored) `_part_visual("tire")` hides `tyre_l` and adds a separate `tire_broken` model that is not under `cub`, so the check measures what is left on that side, `wheel_hub_l`, 107.7 mm up. It is not terrain and not the tyres: with every mesh visible both wheels sit at -15.8 mm (the axles are 0.049 m aft of the pitch pivot, which the check allows). The purchased Cub takes the `_sag_tyre` path instead: tyre and hub shrink together about the ground contact, so nothing floats.
  Verified by copying `game-ready/plane_cub_commercial.glb` from the private repo `airplanerescue-assets` into `models/` (gitignored, never committed). A gate run on a machine with that file exercises the commercial path; to test the fallback a fresh clone gets, remove it.
  For the remake: Cub spec checklist item 8 (`docs/CUB_REPLACEMENT_SPEC.md`): `tyre_l` is one mesh holding tyre and hub, axle centres at plane z = 0 (+-1 cm), mirrored wheels, tyre bottoms the lowest points of the model. If it is wanted sooner (Thad's call): measure the replacement tire in the check, run the wheel lines with no fault, or put the hub inside `tyre_l`. Also look at the in-game flat-tire view on the procedural Cub, where the hub node stays while the tyre is hidden.

## Process items

(None. Requests to change how we work go here and are decided between iterations.)

- **R2 CLOSED (2026-12-06): procedural Cub swapped in** (Thad's instruction). `models/plane_cub.glb` is generated by `tools/build_cub.py`; rudder pivot 4.789 in `main.gd`; `models_raw/j3cub_fg/` and the old textures removed; credits, provenance, store disclosure and README updated. Checks: `check_cub_fit.py`, `verify_assets.py --strict`, `regress.py` (full) and `--text-fit`. Old text follows. See `docs/CUB_REPLACEMENT_SPEC.md` (Status). Remaining to close R2: Thad approves; swap + rudder pivot; regress, `visual_regress.py --update`, `verify_assets.py --strict` (GPL warning gone); remove `models_raw/j3cub_fg/` and the GPL lines; update `CREDITS.md`, `PROVENANCE.md`, `STORE_DISCLOSURE.md`, `README.md`.
- **R3. Cub detail pass wish-lists (Thad, 2026-12-06), after 1.0** (feature freeze; repairs use `bay.gd` paintings and `work.gd` 2D scenes, so a 3D engine is never worked on). Full list and what is already done: `docs/CUB_WISHLIST_2026-12-06.md`.

## R5. Purchased exterior Cub (2026-12-06)
The $35 CGTrader "piper cub" (private repo `airplanerescue-assets`) is the Cub you see in the field. It is **never committed here**:
`tools/convert_commercial_cub.gd` makes `models/plane_cub_commercial.glb` from it (gitignored); `main.gd` uses it when present and falls back to the procedural `plane_cub.glb`.
Converter: levels the model, puts the main-wheel contact at the plane origin, spans exactly 10.65 m, cuts the baked propeller (the game mounts its own), splits `tyre_l`/`tyre_r`/`rudder`, adds an empty `antenna_elt`.
Open: the purchased model is 74k triangles (budget raised to 80k for it only; no LODs yet); the rudder hinge line (model z 3.05) is a visual choice; the engine/cabin are painted into the atlas, so walk-around close-ups still use the game's own art. Licence: check the CGTrader purchase terms before shipping.
Markers now sit on their parts (were 0.25 m above the zone); parts-table legs are seated in the real ground.

## R6. Landscape pass (2026-12-06, branch claude/festive-knuth-cgbha7)
Done: MegaKit trees in woodland groups of 3-10 (deciduous 7-12 m in front, pines 10-15 m behind, five autumn leaf colours by shader), bushes, boulder clusters, three wildflower colours, grass and wheat tufts (GPU-instanced), a 1.15 m post-and-rail fence, worn dirt and gravel patches, edge lights. Everything is seated with `Terrain.surface_height` (the exact mesh) and listed in `main.landscape_log`.
Gate: `python3 tools/check_landscape.py` (`--landscape-check`): nothing floats over 5 mm, no tree on the strip, its ends or the Cub's circle, no overlapping trees. Stills: `--landscape-shots=logs/landscape/l:Billings`.
Open: only the tree/pine regions got groves, bushes and rocks (Denver-type regions have none yet); no gravel road, utility poles, weathered barn or ridge outcrops; frame-time cost not measured on a real GPU (about 3,000 logged items, tufts are 3 MultiMeshes).

## R7. Biome map pipeline (2026-12-06)
`tools/generate_biome_map.py` (numpy + Pillow, seeded) writes `data/biome_map.png` (class colours), `data/biome_data.png` (height cm in R,G; metres to the meadow/woodland edge x10 in B), `data/biome_road.json` and `logs/landscape/biome_preview.png`.
`terrain.gd` reads them (plains and forest fields): the map is the ground inside +/-200 m (hills 1-4.5 m meadow, 3-14 m woodland, 12-35 m ridge, 0 on the pad), and the shader splats road gravel, straw meadow, dark woodland floor and ridge litter from the class colours. `scripts/biome_scatter.gd` places every tree, sapling, bush, rock, flower, tuft, fence post, rail and utility pole from it, seated on `Terrain.surface_height`, GPU-instanced in 100 m chunks.
Rules in: Poisson spacing 4.2 m, 2-4 children 2-4.5 m out, 8 m edge feathering (0.65-0.9 scale, pines give way to deciduous, more scrub/flowers/grass), slope gating (0-15 all, 15-28 pines and scrub, over 28 half-buried rocks ringed with grass).
Gate: `tools/check_landscape.py` now ray-casts every item onto the real ground mesh (layer 10) and reports primitives per frame.
Adapted, not as briefed: the game's layout is the truth (strip along X at z = 20, Cub at (0, 8), hangar (-16, -14)), so the funnels run along X, not Z. Every field of this type shares one valley shape (the map is static); desert and snow fields keep the old scatter.
Open: no weathered barn (no model yet: needs the barn pack or a Poly Haven shed); no Birch, Rock_Moss or tall-grass names (not in the free MegaKit); frame time not measured on a real GPU (0.6-1.2 M primitives per frame in the xvfb stills, including shadows); about 1,290 trees at 14k triangles each is the budget limit.

## R8. Biome map revision (2026-12-06)
Cub parked at `PARK_Z = -4` (was z 8) so its 14 m circle sits in the black apron pad, clear of the runway outline with a taxi gap; patches, paths, oil stains, reflection probe, player start, arrival facing and press-shot cameras follow it (positions only, no gameplay change).
Gravel road now ends at the hangar pad's west edge with a turnaround disc. Ridge noise is broader (170 m) with meadow coves and forest peninsulas; the lateral approach funnels are feathered with a smooth ramp (`biome_clear`, alpha channel) while the central glidepath (|z-20| < 14) stays clear.
Purchased Cub: the game's own flat-tyre overlay is gone for it (squashed tyre instead).
Gate: self-test + tutorials 1-3, `check_landscape.py` (ray-cast grounding, <= 5 mm), `--landscape-shots`, regress. `verify_assets --strict` fails only on the pre-existing 26 MB music WAV.

## R9. Visual polish from the Billings stills (2026-12-06)
- Road: no grass or flower tuft within 3.7 m of the road's centre line or on the turnaround (`_on_gravel`); the old field-wide grass cards skip road ground (`Terrain.near_road`); ditch grass now grows 4.1-6.4 m out, along the fences. Gate: `--landscape-check` counts tufts on the gravel (0).
- Flat tyre: the purchased Cub's left wheel shrinks as one piece (tyre + hub) about its ground contact point instead of squashing in y, so no hub cap pokes through and the bottom stays on the ground. The plane sits 2.4 mm lower. Gate: `--landscape-check` prints each wheel's gap (left 0.5 mm, right -0.5 mm, tailwheel -7 mm into the ground; limit 5 mm up, 20 mm down).
- Markers: rings are hidden while a wall or tree is between your eye and the spot (they draw over everything, so one behind the hangar looked pinned to it). Stills now move the player's eye to the shot camera so the 30 m fade applies as in play.
- Meadow grass: 36 oval drifts (half hugging the meadow edge) plus 60 lone tufts replace the evenly scattered 700 edge tufts.
- `_info` no longer reads global transforms of a model outside the tree (removed thousands of engine error lines).

## R10. Every location gets its own valley (2026-12-06)
Billings was signed off; the same standard now covers all 20 cities. `python3 tools/generate_biome_map.py --all` (or `--scene "Las Vegas"`) writes `data/biome/<city>_map.png`, `_data.png`, `<city>.json` (region, rock and tree density, the road centre line) and `logs/landscape/<city>_biome_preview.png`. Billings regenerates byte-identical to the signed-off map except one fix: the road's low grade had been lifting the flat pad near the road's end by up to 0.2 m (props there sat 9-19 cm in the ground); the pad is now flat again.
- Each valley: its own bowl shape and tilt, ridge top 12-40 m, wiggle, road entry point and bend, rock and tree density. The 14 m Cub circle, strip, hangar pad and the clear glidepath are identical everywhere (the game's layout is fixed). Desert ridges are stepped mesas.
- Flora by region: plains and forest as Billings (forest greener and more conifers); desert = saguaro and barrel cactus, sage scrub, heavy rock, a few dry tufts and marigold patches; snow = snow pines and rocks, no grass or flowers. All instanced in 100 m chunks, seated on `Terrain.surface_height`; grass and flowers never within 3.7 m of any road centre line, turnaround or the grass cards (`Terrain.near_road`).
- `Terrain.new(region, seed, city)` takes the city; the shader gets per-region tints (`BIOME_TINTS`). The old hero-tree, windbreak and crag scatter in `main.gd` is skipped on every field that has a map (all 20).
- Gates: `tools/check_landscape.py` (one process per city now; ray-cast gap <= 5 mm for every item, wheels, tufts on gravel, buildings and vehicles), `tools/shoot_scenes.py` (stills in `logs/landscape/<city>/`).
- Not done / honest limits: frame time still only estimated by primitives per frame in xvfb software GL (no GPU here); Quaternius `Birch_*`, `Rock_Moss_*`, `Grass_Tall_*` are not in the free Standard kit (the used names are `tree_broadleaf_*`, `nat_rock_*`, `nat_grass_tall`); no weathered barn; the stacked crate by the shed is deliberately 0.87 m up.
- R10 follow-up: the distant low-poly woods (`_woods`, the thick-woods cities: Atlanta, Nashville, Miami, Wichita, Omaha, Chicago, Fargo, Minneapolis) ignored the map and covered the valley and the road; they now stand only over woodland and ridge, off the road and the approach flanks.
- R10 gates run 2026-12-06: `check_landscape.py` 20 cities 0 problems; `verify_assets.py --strict` fails only on the music WAV (M9); `check_cub_fit.py` OK; `regress.py` 10 of 10; `--self-test --text-fit` PASS (the flag needs `--self-test`; without it nothing runs). Stills: `logs/landscape/<city>/` (80, gitignored); worst frame 1.6 M primitives in xvfb (Chicago ground view), 0.75-0.8 M in the deserts and snow. P4 (real-GPU frame time) is still open.

## R11. Multi-scene polish (2026-12-06)
- Trees, cacti and snow pines stay 12 m off every road's centre line (`ROAD_CLEAR`, a 5 m distance grid); the distant crown woods 12 m (`near_road`). The road, fence, poles and hangar stay in view from the road.
- Forest valleys (Seattle, Portland, Atlanta, Nashville, Bangor): +0.07 on both zone thresholds (more clearing, less ridge), glades (`glades` in `generate_biome_map.py`: irregular meadow breaks 20-50 m wide, also 0.6 in three snow valleys), ridge pines thinned to 0.4, outcrops from 22 degrees. Every valley but Billings varies tree height 0.6-1.2x. Billings regenerates byte-identical.
- Snow: exposure 0.86 to 0.74, warmer sun and fog, ground and peaks dimmed (`dim` 0.84/0.87/0.93) so white no longer clashes with the golden sky. Grounding unchanged (gap check passes on all 20).
- Open: Fargo and Minneapolis overviews are still a dark blanket of distant crown woods in the foreground (`_woods` is 80,000 crowns by design); the sky panorama is one golden image for every region (a snow-specific sky needs art).
- Gates 2026-12-06: `check_landscape` 20 cities 0 problems, `verify_assets --strict` only the music WAV, `check_cub_fit` OK, `regress` 10 of 10, `--self-test --text-fit` PASS. Worst frame 1.58 M primitives (xvfb, Chicago ground view); P4 on a real GPU still open.

## R12. Environmental storytelling vignettes (2026-12-06)
- Six data-driven templates in `data/vignettes.json` (valley, ridge, farm, scrub, pine, alpine) plus a shared line-service kit, mapped to all 20 cities (`cities`). Engine: `_vignettes()` at the end of `BiomeScatter.run()` in `scripts/biome_scatter.gd`. Own RNG seeded from the city, so every existing tree, rock and tuft keeps its place (the biome maps and `data/biome/*` are untouched; Billings terrain is unchanged).
- Rules, checked per prop: outside the Cub's 14 m circle, 10 m off the strip, off the hangar, shed, truck, sign and windsock, clear of trees and over 12 degrees of slope. Props 1.2 m and taller keep the 12 m road corridor; lower ones (the kit, cones, tufts) only keep 5 m off the gravel, because the corridor exists for the sightline. A prop with no clear spot moves outward in rings (28 tries) and is skipped with a `VIGNETTES` line in the check output. Each part stands on its own `surface_height` and sinks 2 cm; grounded parts are in the landscape log (kind `vignette`), so the 5 mm check covers them.
- Built from primitives and existing models (`barrel_a`, `crate_a`, `nat_rock_*`, `nat_bush_a`, `nat_grass_short`, `nat_flower_yellow`): no new outside art. Cattle guard and culvert are `flat` (allowed on the track).
- Gates 2026-12-06: `check_landscape.py` now runs all 20 cities by default; worst gap 0.0000 m everywhere. Every city also reports the right wheel gap 0.1077 m, which the baseline (without vignettes) shows too; the missing gitignored commercial Cub (`plane_cub_commercial.glb`) on that machine: verified 2026-12-07, see LC1.
- Not done: bay number "15" is a free-standing sign, not on the hangar's corrugation (needs the hangar mesh); dry-leaf tufts are the plain grass model; no asphalt tar cracks, boot tracks, golden-hour dust motes or segmented-circle markers; the oil-stain decal uses the existing `oil_puddle`. The radio crate stands inside the hangar on the slab (not in the grounding log).
- P4 (real-GPU frame time, draw calls on Chicago) is still open. Tried 2026-12-06 on a Lium RTX 3080 Ti: Godot's Vulkan works on the card with a hand-written ICD file but never presents frames under Xvfb (the self-test watchdog fails with "frames stopped"), and OpenGL under Xvfb is llvmpipe (software). A real answer needs a windowed or EGL-headless path. See `docs/LIUM_NOTES.md`.
- Baseline sweep (before the vignettes): `logs/landscape/` has 152 stills, 8 cities x 19, rendered in software GL on the pod.
- Hangar pack (`~/Downloads/HangarPack`, 15 Quonset/hangar meshes): on HOLD. No license or readme in the pack, so it is not logged as CC0. Triangles: Hangar_1 3,036; 3: 508; 4: 13,096; 5: 1,328; 6: 3,384; 7: 2,688; 12: 53,600; 14: 20,288; 15: 83,352. Not placed.
- HUD (2026-12-06): the top-centre helper banner wrapped at a fixed 560 px, so at 1280x720 its right edge ran under the top-right PILOT SQUAWK card ("Esc" cut off). `_say` in `main.gd` now wraps at 37.5% of the viewport width, capped at 560 (480 at 1280: right edge x 880, card starts about 900). Checked by geometry and the pod still, not re-rendered at 1280 (a Mac window here renders 1920x1080).
- Test fixes 2026-12-06: the updater edge test used `-setup.exe` asset names, which `Updater.asset_suffix()` ignores on macOS (`-mac.zip`), so `edges=false` on every Mac run; it now uses `Updater.asset_suffix()`. `tools/regress.py` isolated each run's save folder with `XDG_DATA_HOME` only (Linux); it now also sets `HOME`, which macOS uses for `user://`, so parallel runs no longer share one save and config folder. Result: `regress.py` 10 of 10 on this Mac.
- Verification stills: `logs/landscape/verify/` (6 template cities, 1920x1080, local GPU; gitignored). Vignettes are small and mostly outside the standard four views; true close-ups are not captured yet.
- Pinned vignette spots (2026-12-06, set by Thad from `tools/vignette_map.py`): a prop with `"pin": true` in `data/vignettes.json` goes at exactly its `at` [x, z] in every city of its template; only the hard rules refuse it (map edge, Cub 14 m circle, strip, water), the rest are flagged by the map tool (red ring, `BREAKS` list, `logs/vignette_map/placements.md`). `cattle_guard` and `culvert` turn their bars across the nearest road (`align_road`).
- Known, by request: `tool_chest_tarp` at (-11.5, -6.0) is 11.7 m from the Cub, inside the 14 m circle, so Fargo and Minneapolis skip it (printed as a `VIGNETTES` line). Valley `bay_15_sign` stands on the hangar's door line and `slab_leaves` overlaps its wall; Chicago `prop_gatepost` and `wired_mailbox` are 7 m and 8 m off the road (inside the 12 m corridor); pine `extinguisher_post` and alpine `snow_rail_fence` touch the shed.
- Gates 2026-12-06 (macOS): `check_landscape` 20 cities worst gap 0.0000 m, no floating items (each city also reports the known right-wheel gap 0.1077 m); `check_cub_fit` OK; `verify_assets --strict` only the music WAV; `regress` 10 of 10; `--text-fit` PASS.

