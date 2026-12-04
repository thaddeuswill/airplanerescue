# Game dev research for learning games (generic)

A project-neutral reference for building a learning game, especially a sandbox or survival game used to teach science. It names no planet, story or project. Game and mod features are from memory unless marked, so verify before relying on them. Learning-science points are general design practice, also not yet checked against sources.

## 1. Principles
- **Design from learning objectives.** Every mechanic should exist because it makes a target idea visible, testable or necessary. If a mechanic teaches nothing, cut it or label it as pure play.
- **Make the model the game.** The player acts on a simulation that behaves like the real system (cause, effect, delay, limit). Learning comes from predicting, trying and seeing the result.
- **Never hard-block the player.** Offer a way forward at every step. Failure should be informative and recoverable.
- **Do not scale physical limits for pacing.** Scale rates, group size and holds. Keep real thresholds real.
- **Label what is invented.** Invented numbers, machines and chemistry are marked INVENTED. Real claims carry a source and a "verified / not verified" mark.
- **Subject expert review.** A science expert checks every fact-bearing text, machine and number before release.

## 2. Learning design, by aspect

| Aspect | What to do | Reference |
|---|---|---|
| Objectives and standards | Write objectives first; map each to a standard (for example NGSS) and to the mechanic that teaches it | NGSS; backward design |
| Prediction and feedback | Ask the player to predict, then show the result next to the prediction; give feedback tied to the cause, not just right or wrong | Formative assessment practice |
| Evidence and claims | Let players gather data (readings, samples, logs) and make a claim from it | Claim, evidence, reasoning |
| Pacing and difficulty | Short loops (minutes) inside longer goals (hours); the next goal is always visible | Flow, scaffolding |
| Scaffolding and fading | Heavy hints early, fewer later; hints are optional and in-world | Zone of proximal development |
| Collaboration | Roles that need each other, shared state, no single hero | Cooperative learning |
| Reflection | A journal or log that fills as the player acts; prompts to explain, not to recite | Reflection practice |
| Assessment | Evidence from play (actions, choices, explanations) rather than a quiz bolted on | Stealth assessment |
| Accessibility | Shape plus colour for gauges; readable text sizes; no reaction-speed gates for learning goals | WCAG ideas applied to games |
| Reading level | Short sentences; define a term at first use; same word for the same idea everywhere | Plain-language guidance |
| Learner data | Collect the least needed; no names in logs sent outside; teacher-facing summaries only | Privacy by design |

## 3. Game design inspiration, by aspect

| Aspect | Reference games and mods | Take-away |
|---|---|---|
| Progression and gates | Create progression packs, GregTech-style tiers, Factorio and Kerbal tech trees | One new unseen input per gate; gates latch once passed |
| World-state simulation | Per Aspera, Surviving Mars, Terraforming Mars, Planet Crafter | Show state with numbers and a trend; a report after each milestone |
| Life support and survival | Oxygen Not Included, Subnautica, Tough As Nails, Ad Astra, Galacticraft | Shape-coded gauges; warnings with time to act |
| Machines, power, UI | Mekanism, Create, Immersive Engineering, Thermal, Factorio | Energy bar, status lamp, a visible moving part, hold-to-explain card |
| Farming and ecology | Farmer's Delight, Botany Pots, Planet Crafter; Mystical Agriculture as an anti-pattern | Soil and crop rules in data; avoid free-resource farming |
| World generation | Terralith, Tectonic | Custom generator when the setting is not Earth |
| Atmosphere and weather | Complementary, BSL, Photon shaders; Weather2 | Visuals show the state of the model (sky, haze, dust) |
| Sound | Real field recordings; Sound Physics Remastered, AmbientSounds | Sound by surface and state |
| Journal and in-game docs | Outer Wilds ship log, Return of the Obra Dinn, Modonomicon, Patchouli | Pages unlock with discovery; short and sourced |
| Overlays and QoL | Jade, WTHIT, AppleSkin, Mouse Tweaks | Optional install; add our own lines |
| Recipe viewer | EMI | Hide recipes until their gate is passed |

## 4. Engineering practice
- Keep the simulation in plain code with no engine imports; enforce with architecture tests (for example ArchUnit).
- Put balance numbers in data files and keep a balance sheet; tests compare the two.
- Version the save format and migrate old saves.
- Write a test that breaks a key formula on purpose, to prove the tests catch it.
- Report only what was run; say "not run" otherwise.

## 5. Suggested build order (effort unverified)
1. Visible machine state and starved-machine alerts. Small.
2. A readable status screen: clock, unit and trend on every number, one rare alarm colour. Small.
3. One new unseen input per gate. Small.
4. Sounds by surface. Small.
5. A report page after each milestone, with prediction versus result. Medium.
6. Recipe viewer with hide-until-gate. Medium.
7. Suit or status HUD with shape-coded gauges. Small to medium.

## 6. Licence cautions
- Patchouli, Jade and WTHIT are CC-BY-NC-SA: do not bundle them in a published pack; users may install them privately.
- Create's assets are all-rights-reserved.
- Read any mod's licence before bundling. Do not assume.

## 7. Open checks
- Mod features above are from memory.
- Learning-science points are general practice, not yet tied to cited sources; add citations before using them in any claim.
