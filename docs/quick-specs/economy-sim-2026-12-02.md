# The economy over a long career (BT4)

**Status**: simulation built and run, iteration 41; retuned in iteration 42 (BT4b, Thad chose the
retune on 2026-12-02: see "After the retune"). The figures and what-ifs below are the *before* picture.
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
| BASE_PAY $1,500, hangar fee $250, guess charge $75 | $53,183 | $1,680 | 10% |
| BASE_PAY $1,000, hangar fee $250, guess charge $75 | $39,692 | $1,203 | 44% |

(Base pay is shifted in the sim by the difference times the rank raise; the hangar fee and guess
charge are the sim's own. `--base-pay=`, `--fee=`, `--guess=`. They change the table, never the game.)

Taking the nearest call instead of the best-paying one changes little (Medium typical: $89,431
median, $2,852 a job), so the result isn't an artefact of how the player picks.

Lowering the pay alone shrinks the pile but keeps it growing without limit, and it starts to starve
the careless long before it makes the money matter to the careful: at $1,000 base pay, 14% of
sloppy Hard careers hit game over, while a clean player still ends with $60,000.

## Decisions for Thad

`CLAUDE.md`: a change to `ECONOMY`, `HANGAR_FEE` or `WRONG_GUESS` is agreed with Thad first, and
`BASE_PAY` is the same kind of number. Nothing was changed. The figures say:

1. **Is cash meant to pile up?** Today nothing in the game takes money out after the first tools,
   so any positive pay grows without limit. If the money should matter all career, the lever is a
   sink (tools that wear or upgrade, a hangar rent that rises with your rank, a yearly insurance
   bill), not the pay. That is a design item; none exists in the backlog.
2. **If it's only the pay:** the middle row (base pay $1,500, hangar fee $250, guess charge $75) is
   the one I'd try: a typical Medium player nets $1,680 a job and ends 30 jobs with about $53,000,
   a wrong guess is a real cost ($75 of a $1,680 job instead of $25 of $2,900), and sloppy Hard
   play can end in game over (10%) instead of never. Clean play still ends well ahead of sloppy play.
3. **The early game** is the tight part (lowest mid-job cash $0 for sloppy players). If base pay is
   cut, the starting $3000 (or the first calls' pay) needs a look first.
4. **IA pay** (+20%) and a promotion's effect aren't in the table; with them, late jobs pay a little more.

## After the retune (BT4b, iteration 42)

Thad chose option 2: `BASE_PAY` $2,500 to **$1,500**, `HANGAR_FEE` $60 to **$250**, `WRONG_GUESS` $25 to
**$75**. The same 100 careers of 30 jobs, run on the changed game (not a what-if):

| difficulty / player | starved | cash after 30 jobs (p10 / median / p90) | lowest mid-job (p10) | net per job |
|---|---|---|---|---|
| Easy, clean | 0% | $64,133 / $72,404 / $80,963 | $709 | $2,308 |
| Easy, typical | 0% | $61,978 / $71,759 / $79,555 | $719 | $2,270 |
| Easy, sloppy | 0% | $47,955 / $57,937 / $63,945 | $731 | $1,798 |
| Medium, clean | 0% | $64,133 / $72,404 / $80,963 | $709 | $2,308 |
| Medium, typical | 0% | $47,397 / $54,480 / $61,087 | $297 | $1,727 |
| Medium, sloppy | 0% | $34,701 / $43,290 / $51,543 | $0 | $1,325 |
| Hard, clean | 0% | $64,133 / $72,404 / $80,963 | $709 | $2,308 |
| Hard, typical | 0% | $37,233 / $49,678 / $56,795 | $6 | $1,527 |
| Hard, sloppy | 8% | $21,847 / $32,987 / $41,698 | $0 | $959 |

What changed for a typical Medium player: net per job $2,891 to $1,727; cash after 30 jobs
$90,454 to $54,480; a job's guess charges $24 to $72; the hangar fee is 14% of net, not 2%; a
sloppy Hard player now ends in game over 8% of the time (before: 1%) and a typical Hard one's
cheapest moment is $6. Clean play still earns about 33% more than sloppy play on Medium.

**Still true after the retune**: cash still grows without limit (about $54,000 for a typical
Medium player after 30 jobs), because nothing takes money out of a career after the first tools.
A money sink remains a design option; it isn't in the backlog.

## Acceptance

`--economy-sim` runs headless in about half a minute for 100 careers per row and exits 0 unless the
arithmetic breaks (cash negative); it's repeatable (same seeds, same table). The run's figures are
written up here; no game value changed (Thad's decisions above).
