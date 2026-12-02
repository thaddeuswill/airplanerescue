# The economy over a long career (BT4)

**Status**: simulation built and run, iteration 41. **No game value was changed.** The findings
need a decision from Thad (see "Decisions for Thad").
**Date**: 2026-12-02
**Code**: `selftest._economy_sim`, `_sim_career`, `_sim_needs`; run with
`godot --headless --path . -- --self-test --economy-sim [--seeds=100] [--jobs=30]`

## What the simulation is

It plays whole careers through the game's own code, with no 3D world: the real `_spawn_job` makes
the calls, `call_difficulty` and `_pay_for` price them (rank raise and outgrown-work discount
included), `_price` gives the town shed's price (+25% by mail), `Work.needs_for` lists the tools
and consumables each fault needs, `earned_rank` promotes from the logbook it writes, and
`FUEL_PER_MILE`, `HANGAR_FEE`, `WRONG_GUESS`, `RUNUP_DAMAGE` and the comeback loss in `_sign_off`
are the real rules. Starting cash $3000, the starter tools and supplies, up to 3 calls on the map.

The player takes the call that clears the most among those they can afford up front (fare, parts,
missing tools and supplies), buys parts where they land, and delivers. Careers are seeded and
repeat exactly. Rows are per difficulty and kind of player; each row is 100 careers of up to 30 jobs.

**The mistake rates are assumptions about people, not game values.** Per job: wrong guesses
(clean 0; typical 0.5 / 1 / 1.5 on Easy / Medium / Hard; sloppy 1.5 / 3 / 4), the chance a run-up
breaks a part (Medium 8% / 25%, Hard 15% / 35%, none on Easy, which won't let you run it unready),
and the chance of a comeback (Hard only: 10% / 30%; Easy and Medium won't let you sign off open
work). They live in `selftest.SIM_MISTAKES`; change them there.

Not modelled: the apprenticeship's three lessons (the sim starts after them), the IA rank (needs 4
badges; pay stays at the Lead raise, which understates late pay a little), upgrading tools (there
are none), the cost of time (there is no clock), and owner callbacks.

## Findings (100 careers per row, 30 jobs)

| difficulty / player | starved | cash after 30 jobs (p10 / median / p90) | lowest mid-job (p10) | net per job |
|---|---|---|---|---|
| Easy, clean | 0% | $99,910 / $108,074 / $116,884 | $981 | $3,491 |
| Easy, typical | 0% | $98,330 / $108,021 / $116,234 | $968 | $3,482 |
| Easy, sloppy | 0% | $82,905 / $93,795 / $99,294 | $931 | $2,987 |
| Medium, clean | 0% | $99,910 / $108,074 / $116,884 | $981 | $3,491 |
| Medium, typical | 0% | $81,200 / $90,454 / $96,569 | $683 | $2,891 |
| Medium, sloppy | 0% | $71,114 / $81,137 / $89,079 | $0 | $2,574 |
| Hard, clean | 0% | $99,910 / $108,074 / $116,884 | $981 | $3,491 |
| Hard, typical | 0% | $73,508 / $85,111 / $93,981 | $328 | $2,724 |
| Hard, sloppy | 1% | $57,695 / $71,510 / $80,456 | $0 | $2,259 |

("Starved" = a career where no call on the map was affordable: the game-over card. "Lowest
mid-job" is the least cash a player holds after paying fare, parts, supplies and mistakes and
before the owner pays; $0 means some sloppy careers touched empty on a job.)

Where one typical Medium job's money goes (average): pay $4,896; fare $504, parts $1,274 (the
quoted pay already covers these), tools and supplies $53, hangar fee $60, guess charges $24,
run-up damage $89. What's left is about $2,900.

1. **Starving does not happen.** Even a sloppy Hard player is out of work in 1 career in 100. The
   early game is the tightest: the first jobs' outlay can take most of the $3000 (the lowest mid-job
   cash was $0 for sloppy players), and the game-over card is the net.
2. **Cash runs away.** A typical Medium player nets about $2,900 a job and holds about $90,000
   after 30 jobs; nothing to spend it on after the first few (every tool is bought by about job 5;
   there are no upgrades, no rent that grows). The net per job rises with the rating of the calls.
3. **The extras barely register.** The hangar fee ($60) is 2% of a job's net. A wrong guess ($25) is
   under 1%: a sloppy Medium player guessing three times a job pays $73, against $2,574 net.
   Mistakes do cost: run-up damage ($343 a job for the sloppy) and Hard's comebacks ($186) are the
   only ones that hurt, and a clean player still out-earns a sloppy one by 35%.
4. **The profit is the base pay.** Pay = BASE_PAY ($2,500) + the parts at cost + $150 a year the
   plane sat + $300 a rating step, times the rank raise. Parts and fare are passed through, so
   nearly all of BASE_PAY and the rating premium is profit.
5. **Difficulty doesn't change pay.** Easy, Medium and Hard clean players have identical careers;
   they differ only by the mistakes the difficulty lets you make.

## What-ifs (the same 100 careers, only the pay changed in the sim; the game is unchanged)

| change | Medium typical: cash after 30 jobs (median) | net per job | Hard sloppy: starved |
|---|---|---|---|
| as it is (BASE_PAY $2,500) | $90,454 | $2,891 | 1% |
| BASE_PAY $1,500 | $60,333 | $1,918 | 4% |
| BASE_PAY $1,000 | $46,850 | $1,442 | 14% |
