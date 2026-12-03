# Phase 5 — new features: rules (agreed Nov 29, 2026)

Four features you chose on Nov 29, 2026 (ARCHITECTURE.md §6: rule first, then the engine, then the screens). Your answers
to the questions (Q1-Q7) are recorded at the end and worked into the rules below. Once you agree, each feature's rules
move into DOMAIN_RULES.md, the engine gets the requests (docs/API.md), and the desktop app gets the windows. The browser
page can show them later if wanted.

**None of these changes how sales, cost, waste or Month-End are counted.** Two features add new tables (distributors,
orders); the other two only read what is already there.

## Suggested order

| # | Feature | Why this order | New data |
| --- | --- | --- | --- |
| 1 ✓ | **Sales trends and busy times** (built Nov 29: engine v54, desktop window) | Reads existing pours only; quick to deliver; the charts are a base the others reuse | none |
| 2 ✓ | **Supplier costs and waste watch** (built Nov 29: engine v54, desktop windows) | Reads existing kegs; adds a few adjustable alert levels | 3-5 settings |
| 3 | **Ordering assistant** | Needs your distributors' order days and lead times; builds on the run-out forecast and freshness | distributors, orders |
| 4 | **What-if planner** | Builds on Planning and the pricing planner; most design work | none (works on a scratch copy) |

---

## 1. Sales trends and busy times

**What it shows** (its own window, charts plus the numbers behind them, any date range):

1. **Sales and ounces over time**: per day, week or month; this period against the one before and the same period last
   year (when there is data that old).
2. **Busy times**: a grid of day of week × hour of day, coloured by ounces (or sales) per hour on average, for staffing.
   Plus the busiest and quietest hours in words.
3. **By beer, style and category**: ranking, share of ounces and sales, and how each moved against the previous period.
4. **Happy hours**: for each dated happy hour from PourMyBev, ounces and sales per hour during it against the same hours
   on comparable days without one (same weekday, the four weeks around it).

**Rules:**
- Uses **paid and comp pours** (the beer that left the kegs); **cleaning pours are left out** (DOMAIN_RULES §3).
  Sales = money actually charged. Times are the venue's (America/New_York), as everywhere.
- "Per hour on average" = total for that weekday and hour ÷ the number of those weekdays in the range **on which the bar
  had at least one pour**, so closed days don't drag the averages down.
- Pours older than the data start date (after a purge) are not in the pour list. Day totals for long ranges use the
  sales history that survives purges (Planning's), so year-on-year still works; the hour grid needs the pours themselves.

- **Opening hours** (Q1): the grid and "busiest / quietest hours" use **7 am to 10 pm** (the hours 07:00-21:59), a setting
  that can be changed. Pours outside them still count in every total and are shown in one "outside opening hours" line.

## 2. Supplier costs and waste watch

**Supplier costs** (its own window):
1. For each beer: every keg bought, with date, distributor, size and **cost per ounce**; the latest against the average
   of the year before, and the change in %.
2. **Price increases**: beers whose latest cost per ounce is more than **5%** above their previous one (adjustable).
3. **Cheapest source**: when a beer was bought from more than one distributor, the cost per ounce from each (last 12
   months).
- Cost per ounce = keg cost ÷ size, as everywhere. Kegs with no cost are left out (and listed as missing).
- Credits don't change a keg's cost (DOMAIN_RULES §8); they are shown beside it.

**Waste watch** (a box on the tap wall when something needs a look, and a list in the same window):
1. **Low-yield kegs**: a finished keg that poured less than **90%** of its size (adjustable), unless it came off as
   *Bad keg* (a credit is expected) or *Ran dry early* (its size was already corrected).
2. **Comps creeping up**: comp ounces in the last 7 days more than **50%** above the average of the 4 weeks before
   (adjustable), with the cards involved.
3. **Cleaning loss**: shown only when *beer lost per cleaning* is set or cleaning counts as waste: ounces lost per week
   against the 4 weeks before.
4. **Missing costs**: kegs on tap or finished in the current month with no cost (their margin and COGS are wrong).
- Each alert can be **dismissed** for that keg / that week; it comes back only if it gets worse.

- The levels (Q2) start at 90% yield, +50% comps and +5% cost, and are changed in **Settings**.

## 3. Ordering assistant

**New data** (entered once, changed in a Distributors window):
- **Distributors**: name, how you order (phone / email / website / rep visits), contact, **order days** (e.g. Tuesday),
  **delivery days**, **lead time** (days from order to delivery), minimum order (optional), notes.
- **Per beer, optional**: *keep on* (a core beer that should always be on a tap, with a minimum number of spares), or
  *rotating* (order only when chosen), and a preferred distributor (default: the last one it came from).

**What it suggests** (an Ordering window, per distributor, for its next order day):
1. For each beer on tap: will it run out **before the delivery after next** (next order day + lead time + a safety margin
   of **3 days**, adjustable)? If so, and there is no spare in the cooler (or on order), suggest a keg.
2. **Keg size**: the largest keg that empties while fresh at the expected pace (the same rule as Planning,
   DOMAIN_RULES §10a), never larger than what the cooler space allows (Q5).
3. **Core beers** below their minimum spares: suggest enough to get back to it.
4. Beers you mark for the next rotation (from the Planning window): added with Planning's keg size.
5. Each suggestion says why ("runs out around Dec 6; next delivery Dec 4; no spare").

**Orders:**
- You adjust the suggestion and **save it as an order** (distributor, date, lines: beer, size, kegs, expected cost).
- **Order sheet**: print, save as PDF/CSV, or copy as text for an email or text message. (The app doesn't send email
  itself.)
- When the delivery arrives, **Receive kegs** offers the open order's lines to tick off (cost filled in from the order,
  changeable), and the order is marked received (partly received if some lines were missing).
- Kegs on order count as spares for the run-out warnings ("1 on order" badge on the tap wall).

- **Distributors** (Q3) start as: for example, **Distributor A**: order by **noon Wednesday**, delivered **Thursday**; **Distributor B**: order
  by **end of day Tuesday**, delivered **Friday**. The others are listed without days until filled in. A **Distributors**
  window lists and edits them all (name, how and when to order including a cut-off time, delivery day, contact, notes).
- **Both** core and rotating beers (Q4): core beers keep their minimum; for a rotating tap whose keg is running out, the
  suggestion lists the beer itself **and other beers of the same or a similar style** (same planning group) that sold
  well, so you can choose.
- **Freshness over stock** (Q4, Q5): there is room in the cooler, but kegs shouldn't sit. Orders are **just in time**:
  a keg is suggested only when the one on tap (plus any spare already in the cooler or on order) runs out before the
  delivery after next. Normally **at most one spare per beer**. The keg size is the largest that empties while still
  fresh at that beer's typical pace (so slower beers get 1/6 or 1/4 barrels).

## 4. What-if planner

**What it is:** a window where you change **prices, keg costs or keg sizes** for some beers and see, next to today's
numbers, what a typical week and a month would look like: ounces, sales, beer cost, gross profit, pour cost %, keg life
and whether a keg still empties while fresh. Nothing real changes.

**Rules:**
- It is a **projection forward**, not a re-count of the past: the actual charges in past pours never change (they are
  what customers paid). Starting point = each beer's expected ounces per week (the same as Planning's, from recent
  weeks adjusted for the season) and today's price and cost.
- **Price and volume** (Q6): how much people buy less when a price rises is hard to know, and it interacts with
  freshness and profit. So instead of one guess, each beer shows:
  - its projected week at the new price **with the same ounces** (the starting assumption);
  - the **break-even**: how far its ounces could fall before its gross profit drops below today's;
  - a **freshness check**: whether a keg would still empty while fresh if ounces fell to that break-even (if not, the
    planner says which smaller keg would);
  - an optional per-scenario assumption, "ounces fall **X%** for each 1% price rise" (0 unless you set it), applied to
    every beer in that scenario.
- Happy hours: the projection uses the share of ounces sold at happy-hour prices in recent weeks, at the same discount.
- Results per beer and in total; scenarios can be **saved by name** and opened later (stored with the data, apart from
  the real numbers), and **printed** or saved to Excel (replacing the pricing planner download over time).
- Several what-if windows can be open side by side to compare scenarios.

- **Prices in a scenario are assumptions** (Q7): the planner uses them for its projections and you can change them any
  time (for example when the real price turns out different). A scenario never changes the kegs or PourMyBev.

---

## Your answers (Nov 29, 2026)

| | Question | Your answer |
| --- | --- | --- |
| Q1 | Busy-times grid hours | Open 7 am - 10 pm |
| Q2 | Alert levels | 90% yield, +50% comps, +5% cost to start; adjustable in a setting |
| Q3 | Distributors | Distributor A: order by noon Wed, delivered Thu. Distributor B: order by end of day Tue, delivered Fri. A screen to enter and update each later |
| Q4 | Core or rotating | Both; show other beers of the same or similar style; smaller kegs to keep beer fresh at its typical pace |
| Q5 | Cooler space | Room enough, but don't overstock because of freshness |
| Q6 | Price vs volume | Complex (pace, staleness and profit together): break-even and freshness check per beer, optional assumption |
| Q7 | Apply a scenario's prices | Show them as assumptions, changeable; never applied |
