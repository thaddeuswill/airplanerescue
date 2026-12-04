# Mist, fog, rain and bug sounds (W21)

**What.** Each call has a weather (clear, mist, fog or rain) and the field sounds like its hour and weather.
Looks and sounds only: no rule, price, fault or save change.
- **Weather** is rolled from the plane's N-number (different salt from the hour), so a call always has the same one. The apprenticeship and the first three rescues are always clear. Odds by region (percent mist, fog, rain; the rest clear): plains 20, 12, 14; forest 20, 20, 22; desert 8, 0, 3; snow 18, 16, 14. These are a game choice, not data.
- **Mist** thins the haze (visibility about half), **fog** closes it right in (the field's far edge disappears), **rain** darkens and dims the light and draws falling streaks round the player (snow, in the snow region). Fog also thickens the light shafts.
- **Sound** (synthesized in `sound.gd`, no new audio files): a rain bed that gusts; **crickets** (a 4.3 kHz trill) from dusk, never in the snow or rain; **cicadas** (a swelling 6.2 kHz buzz) on a warm clear day. Quieter in the hangar work scenes, silent in the air and on menus.
- Night works with all of it (night fog, night rain).

**Why.** Atmosphere that sells a place, at no cost to the rules. Weather and bugs follow the region and hour, so a snow field never has crickets.

**Not done.** Wet ground and puddles, splashes, thunder, distant frogs and birds changing with the weather, rain on the hangar roof (an indoor sound), wind that follows the weather, and fog horns or any radio talk about it.

**Acceptance.** `_weather_test`: a call keeps its weather, fresh careers are clear, the spread over 400 calls matches the odds, no fog in the desert, crickets only after dusk and never in snow or rain, cicadas only on a clear warm day, rain only in rain, and fog's haze closes in more than mist's, which closes in more than clear. Shots of mist, fog and rain from the arrival spot and along the strip (`--world-shots`). Full set 10 of 10.
