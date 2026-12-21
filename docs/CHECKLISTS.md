# The Forced Hand: every checklist, in the order you use them

Version 1.1, 21 Dec 2026. Research, not investment advice.

These checklists turn one question into a trade plan:
**"Who has no choice, and has the price finished making them pay?"**

Use them in this order. Each one is a gate: fail a gate and you stop there.

| Step | Checklist | Answers | Gate |
|---|---|---|---|
| 1 | Two-part test | Is there a forced actor and a visible reason the pressure lasts? | Both YES |
| 2 | Forced Hand score (0-5) | How strong is the forced hand? | 4-5 = trade candidate, 3 = log only |
| 3 | Giant Checklist | Only if an authority defends a line: will the giant hold? | Tells you which side to be on |
| 4 | Options read | What does the option market already price? | Your side is not the expensive, crowded one |
| 5 | Futures order book read | Where are real orders waiting? | Context for levels only |
| 6 | Entry checklist | Levels, timing, size | Reward:risk >= 1:2.5, risk <= 0.5-1% |
| 7 | Record and manage | Seal it before the outcome; exit on the kill switch | Logged before the click |

None of these checklists has been proven as a whole. The sealed forward log decides whether they work.

---

## 1. The two-part test

A trade needs BOTH parts, judged before the outcome.

- [ ] **Forced factor:** a named actor who MUST trade whatever the price (margin call, mandate, law, physical need, policy cycle).
- [ ] **Visible reason to last:** you can see why the pressure keeps going for weeks (barrels still lost, a cycle just started, a steady buyer).
- [ ] **Kill switch named:** the event that would end the pressure (supply returns, rule changed, policy U-turn). You exit when it flips, not on a feeling.

How the two parts fail:
- Forced but no reason to last = too fast to trade (crypto liquidations, one-day sanctions).
- Lasting story but nobody forced = just a story.

## 2. The Forced Hand score (0-5)

Score every idea BEFORE looking at the outcome. One point each.

| # | Question | 1 point if... |
|---|---|---|
| 1 | Who exactly is forced? | You can name them: a central bank, a fund type, a government, a crowd of positioned traders |
| 2 | Must they trade whatever the price? | Rules, law, margin calls or a mandate force them, not an opinion. Also ask: can the rule be changed? |
| 3 | Is it ongoing? | The forcing lasts weeks or months, not one day |
| 4 | Is it unpriced? | Not announced long ago, AND the price has not already made most of the move |
| 5 | Can you see it in time? | The data showing it is public before the move finishes |

- **4-5:** trade candidate, at normal small risk.
- **3:** log it only, no money.
- **0-2:** a story, not a forced hand. Skip.

Price tools (levels, order blocks, order books) choose WHERE to enter. They never supply the reason.

## 3. The Giant Checklist (defended lines only)

Use it when an authority defends a line: a central-bank ceiling or floor, a peg, a yield cap.
Answer each question GIANT (favours the defender), ATTACKER (favours the line breaking) or MIXED, with one line of evidence and a source.

| # | Question | GIANT if... | ATTACKER if... |
|---|---|---|---|
| 1 | Which way is it defending, with what ammunition? | Stopping its currency RISING: it prints its own money and never runs out (SNB 2011-15) | Stopping its currency FALLING: it spends finite reserves (UK 1992, Thailand 1997) |
| 2 | Can it use the real weapon, interest rates? | It can raise rates without hurting itself | It can't (recession, debt, weak banks): UK 1992 |
| 3 | Is the economy pushing the other way? | Rate gap and growth are moving its way | The gap is wide and widening against it |
| 4 | Is the giant alone? | Partners help or approve (G7 2011, US-Japan joint action) | Alone, or partners refuse (Bundesbank 1992) |
| 5 | Does the market believe it? | Few bets beyond the line (this also makes options beyond the line cheap) | Heavy bets beyond the line, shock days, reserves falling |

How to read the score:
- **4-5 ATTACKER:** a Soros-type setup. Watch for the break; small asymmetric bets beyond the line.
- **2-3 ATTACKER:** contested. Stay away from the line and watch for signs the giant is tiring.
- **0-1 ATTACKER:** the giant holds. Don't fight it. The risk is a fast move the OPPOSITE way.

Never sell options or insurance against a forced actor giving up (SNB 2015).
Re-score whenever an answer changes, and at least monthly.

## 4. The options read (what is already priced)

value of a bet = P(my forced-actor scenario) x payoff if right - price paid.
Being right about the actor is not enough: the bet must also be cheap.

- [ ] **Strike map:** where the big option strikes sit above and below the price (DTCC public FX data, CME open interest).
- [ ] **Lean:** which way the option money leans (put/call ratios, calls vs puts). Does it agree with the actor?
- [ ] **Crowding:** is my side already crowded? A crowded side is expensive, and the move may be partly priced.
- [ ] **Implied vs realised volatility:** options are cheap when implied <= realised.
- [ ] **Skew:** which wing is expensive? Prefer buying the cheap wing.
- [ ] **Expected range:** how many standard deviations away is my target by my horizon? Beyond about 2 sd needs weeks or months.
- [ ] **Expiries:** any big expiries near the price in the next 2 weeks? Expect noise around them.

If buying options:
- Buy only; max loss = the premium.
- Expiry at least 2x the time the forced flow needs, and after the catalyst.
- Payoff in the base scenario >= 4x the premium.
- Premium <= 0.5% of the account per bet, <= 2% across all open bets.

## 5. The futures order book read (new in v1.1)

Use REAL exchange data only: CME futures depth and trades (for example 6J yen, 6E euro, GC gold).
Spot FX "order flow" is a broker's own estimate; don't use it.
Yen futures are inverted: USD/JPY = 1 / 6J, so 6J bids are USD/JPY sellers sitting ABOVE the spot price.
Convert futures levels to spot with the day's basis (spot / (1 / futures price)).

- [ ] **Waiting sellers above price:** levels, size (contracts), how long they have stayed.
- [ ] **Waiting buyers below price:** levels, size, how long they have stayed.
- [ ] **Pulled walls:** big orders that disappeared (a pulled wall often comes before the move through it).
- [ ] **Absorption:** big aggressive trades that did NOT move the price (someone bigger was taking the other side).
- [ ] **Agreement:** does the book lean the same way as the forced actor? Y / N
- [ ] **Size check:** convert to money (one 6J contract = 12.5 million yen). Small walls are easy to pull.

Untested. Waiting orders can be cancelled in a second, and the option-strike "magnet" test failed.
Use the book to place stops and targets, never as the reason for a trade. Write the read down before the outcome, every time.

## 6. The entry checklist (spot trades)

Any box left empty in sections 6a, 6c or 6e = NO TRADE.

**6a. Gates passed**
- [ ] Two-part test: both YES, kill switch named.
- [ ] Forced Hand score 4 or 5.
- [ ] Defended line: Giant Checklist scored, and I am on the side it points to.
- [ ] The option lean and the order book don't fight the actor.

**6b. Timing**
- [ ] Not in the 24 hours before a scheduled catalyst, unless that catalyst IS the forced actor's move.
- [ ] After a big event, wait 1-2 hours for the reaction to settle ("sell the fact" is common).
- [ ] Holiday or thin market: use a wider buffer, or wait.
- [ ] Carry cost per month checked. Slow trades pay it.

**6c. Levels (written BEFORE the click)**
- [ ] **Stop** beyond all three: the actor's line, the biggest option or order cluster on that side, and the obvious high or low. Add a buffer of about 0.5x the average daily range, so it doesn't sit in the stop-hunt zone.
- [ ] Stop distance >= 2x the average daily range.
- [ ] **Target** at or just BEFORE the next big strike or order cluster in my direction.
- [ ] Reward:risk >= 1:2.5 (aim for 1:3). If not, wait for a better entry or skip.

**6d. Size**
- [ ] Risk <= 0.5% of the account (max 1%). Many small bets; the winners pay for the losers.
- [ ] The broker's minimum position fits inside that risk.

**6e. Record**
- [ ] Sealed in the log (Score a candidate page) BEFORE the click: actor, score, options read, order book read, stop, target, kill switch.
- [ ] Chart saved with the levels and clusters marked.

## 7. Manage and review

- [ ] Never move the stop further away.
- [ ] No partial profits before the target.
- [ ] Exit on the kill switch, even in profit.
- [ ] After the close: record the result, and write one lesson.
- [ ] Review after 20 closed trades or bets: total return in R (spot) or on premium (options). Only that counts.

---

Worked example (USD/JPY ceiling, Ministry of Finance, 18 Dec 2026): Giant Checklist 1 ATTACKER, 2 MIXED, 2 GIANT = the giant holds.
Options lean toward a stronger yen, but that side is crowded and probably not cheap.
CME 6J book on 20 Dec (Sunday evening, New York time): dollar sellers waiting at about 161.7, 162.5, 163.5 and 164.6 (spot); thin buyers below. The book agrees with the giant.
