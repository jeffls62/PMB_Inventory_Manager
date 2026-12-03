# PMB Inventory Manager — domain rules

The business rules behind PMB Inventory Manager, independent of how it is built (web page, desktop app, SQLite,
PostgreSQL…). Any implementation that follows these rules and gets the same answers on the reference test data
is "the same system". Written from `beer_manager.py` **v48** (Nov 26, 2026) and what was learned running it
at a bar since September 2026.

**Keep it current in both directions.** When either implementation learns something about PourMyBev, kegs or the
accounting (a new quirk, a bug, a rule the bar decided), update this file in the same change, and say which version
introduced the rule. Numbers in **bold** are tunable constants in the current code.

---

## 1. Words

| Term | Meaning |
| --- | --- |
| **PMB / PourMyBev** | The self-pour system: 30 taps, 10 controllers × 3 lines. |
| **PMB Wall** | The tap screens (admin card: Configure Valves, Set Keg Levels). |
| **PMB Portal** | PourMyBev's management software on the PMB computer (products, cards, happy hours). |
| **PMB backup** | The nightly copy PourMyBev writes of its databases (a folder or a zip). |
| **PLU** | PourMyBev's product number. One PLU = one product (the bar gives new beers new PLUs; a PLU has never been reused). |
| **Keg** | One physical container with a size (oz), a cost and a life: received → on tap → finished. |
| **Cooler** | Kegs received and not yet on a tap. |
| **Ledger** | Every keg that is or was on a tap, with its tapped / finished times. |
| **Swap** | Finishing the keg on a tap and putting another on (one action, one time). |
| **Kicked / finished** | The keg is off the tap (empty, pulled, bad). |
| **Unassigned pour** | A pour no keg covers (see §5). |
| **Live system** | The one installation that imports PMB backups every night (on the PMB computer). Everything else is a copy. |

## 2. What a PourMyBev backup contains

A backup is a folder named like `2026-11-25_00-44` (sometimes zipped) holding SQLite files. Only two matter:

**`data_raw.sqlite3` → table `taptransactions`: one row per pour, the whole history since the system was installed**
(every backup has everything, so any single backup can rebuild the full history).

| Field | Meaning |
| --- | --- |
| `card_id` | The card that poured. |
| `tst_start` | Pour start, **UTC epoch seconds**. Convert to the venue's time zone (`--tz`; default **America/New_York**) for every date and day boundary. |
| `plu` | Product. |
| `device_id` | The controller (one controller feeds 3 taps). |
| `volume_amount` + `volume_amount_dp` | Ounces = `volume_amount / 10^volume_amount_dp`. |
| `money_amount` | **Cents actually charged** (happy-hour discounts are already applied; 0 for staff and cleaning cards). |
| `card_type` | See §3. |

A pour is identified by **(card_id, tst_start, plu)**; importing the same backup twice must not double anything.

**`config.sqlite3`**

| Table | What is used |
| --- | --- |
| `products` | `plu`, `name`, `brewery`, `product_type` (1 Beer, 2 Wine, 3 Liquor, 4 Non-Alcoholic), `price_per_unit` (cents per oz), `style` (untappd-style text such as "Hazy IPA", "Lager - Mexican"; blank for some big brands), `abv` (×100: 450 = 4.5 %; −1 = none), `ibu` (−1 or 0 = none). Older PMB versions may lack style/abv/ibu. |
| `config_client_device_lines` + `client_device_lines2plus` | Which controller/line feeds each tap (`line_name` = tap 1-30), the product on it **now**, PMB's keg size for the line (`fill_level_keg_size`), its level now (`fill_level_perc`, hundredths of a %), and the **tapping date of the current keg only** (`tapping_date`). |
| `staff_cards` | Named cards: `card_id`, `card_type`, `card_name`. Cards not listed are customer cards. |
| `happyhours` | Happy-hour events with a price level and the PLUs affected. Only dated events are used (weekly-repeating ones are skipped). |

**PourMyBev quirks every implementation must respect (verified):**

1. PMB keeps **no history of past tap assignments**: only each line's current product and current keg's tapping date. Where a beer was poured in the past must be inferred from the controller (`device_id`) + PLU + time.
2. PMB's keg **level counts cleaning pours** (mostly water) and its **keg sizes can be wrong** (e.g. a 1/6 bbl line set to 330 oz). Staff reset drained levels with *Set Keg Levels* on kegs that are far from empty. So PMB's level is a hint, never the truth (§6).
3. *Configure Valves* (new keg on a line) gives the line a new tapping date; *Set Keg Levels* alone does not.
4. A product moved to another tap keeps its PLU; the old line may still show it until re-tapped.
5. Backups are written just after midnight (~00:44). The live system imports at **01:30**.
6. **Cleaning is recorded in three places** (checked on the Nov 26, 2026 backup):
   - pours on **cleaning cards** (card type 10, $0) in `taptransactions`, one per line flushed (the metered ounces are mostly water/cleaner);
   - PMB's own daily summary `data_views.sqlite3 → mv_taptransactions_perday.volume_sum_clean` (and per PLU in `mv_taptransactions_byplu_perday`), the same ounces added up per day;
   - `config.sqlite3 → client_devices.tst_last_cleaned`: the time each **controller** was last cleaned (UTC epoch). Only the latest cleaning is kept, so a history needs the value from each nightly backup. The PMB Wall turns a line orange after **14** days without cleaning and red after **28** (`configuration`: `threshold_orange_cleaning`, `threshold_red_cleaning`; `cleaning_use_flowmeter` = 0).
   In this bar a cleaning session flushes all lines within about half an hour (e.g. Nov 24 09:02–09:27 on 7 controllers, 46 cleaning-card pours, 700 oz; Nov 19 11:54–11:55 on the other 3).

## 3. Pours: paid, comp, cleaning

Every pour is exactly one kind:

| Kind | Rule | Counts against the keg? | Revenue |
| --- | --- | --- | --- |
| **Paid** | `money_amount > 0` | Yes | The amount charged |
| **Cleaning** | $0 and the card type is classed *cleaning* | **No** by default (setting "cleaning counts as waste"; then yes) | 0 |
| **Comp** | $0 and any other card type | Yes (real beer: staff, admins, tastings) | 0 |

- **Card type class:** a card type is *cleaning* when at least half of its named cards have "clean" in the name ("James Cleaning", "Test Clean"); otherwise *comp*. A class set by hand always wins. In this bar: types 11 and 12 = customers, 3 = staff/admin (comps), 10 = cleaning.
- **Cleaning does use some beer** (the bar's practice, confirmed Nov 26): what the meters record during cleaning is mostly water and cleaner, so cleaning pours are not counted as beer; instead the beer really lost (what sat in the line before flushing plus re-priming afterwards) is a setting, **Beer lost per cleaning** (oz per line per cleaning; 0 = off). Each line cleaned on a day (one session per day per controller + PLU) takes that many ounces from the keg on the line, as cleaning waste on Month-End and as the cost of the cleaning cards. Not charged when no keg is on the line. (The alternative switch "cleaning counts as waste" counts every metered cleaning ounce as beer; when it is on, the per-cleaning setting is ignored.)
- **Happy hour:** a paid pour inside a dated happy-hour event (for its PLUs, or all PLUs if none listed) is also counted as happy-hour sales. Prices are never recalculated — the charged amount is the truth.

## 4. Kegs

- **Fields:** PLU (may be blank = "PLU pending"), beverage name, category, brewery, distributor (who we bought it from), size (oz), cost ($), cost per oz = cost / size, retail $/oz, received date, notes.
- **Life:** *in cooler* → *on tap* (tap number, tapped time) → *finished* (kicked time). A keg on a tap is in the ledger with `kicked_at` empty. The ledger keeps finished kegs forever (until purged, §9).
- **One keg per tap at a time:** kegs on one tap must not overlap in time, and only the newest may be open.
- **Swap at time T:** the old keg's kicked time = T, the new keg's tapped time = T. Pours at exactly T belong to the new keg.
- **Moves:** a keg moved to another tap stays the same keg (cost, size, pours so far); its history is a list of (tap, from, to) segments. Two kegs can trade places in one move.
- **Keg sizes:** 1/2 bbl **1984 oz**, 1/4 bbl **992**, 1/6 bbl **660**, 5 gal **640**, 50 L **1690.7**; margarita boxes 237 oz; wine kegs 640 oz.
- **Custom kegs from bottles** (margaritas): a keg filled from bottle stock has size = the bottles' ounces and cost = their cost, oldest bottles first; it is a *transfer* out of bottle stock, not a purchase. Topping up a keg adds the bottles' oz and cost to it from that moment.
- **Distributor credit** (v43): a keg can carry a credit (amount, date, note), e.g. a bad keg the distributor refunds. The keg's cost is **not** changed; the credit counts in the month of the credit date (§8) and in the keg's net profit.
- **Default distributor** for a new keg: the last keg of the same PLU, else of the same brewery.

## 5. Which keg a pour belongs to

> A pour belongs to keg K when K's tap is fed by the pour's **controller**, the **PLU** matches, and the pour time is in **[K's tapped time, K's kicked time)** on that tap (per move segment).

- The controller is used, not PMB's tap number, because PMB only knows *today's* line assignments; the controller is stable.
- Pours matching no keg are **unassigned**: they keep their sales but carry no cost and come off no keg. They are grouped into **runs** per (controller, PLU): consecutive unassigned pours, ended by an assigned pour. Cleaning pours never form runs, and pours before the data start date (§9) are not listed.
- Fixes for unassigned pours: create the missing (historical) keg on the right tap with its real times; move a keg's tapped time earlier when it really went on earlier; or purge history that predates tracking. A long run can be split into several kegs by keg size.
- Most unassigned pours in practice come from swaps entered late (tapped time after the first pours of the new keg).

## 6. What the nightly import decides about kegs

The import reads the tap wall from `config.sqlite3` and compares each line with the keg on that tap. **PMB's level is never trusted on its own**; the keg's own usage (paid + comp ounces poured, plus cleaning only when that setting is on) and a matching keg waiting in the cooler decide.

1. **Line empty in PMB:** forget the product shown there.
2. **No keg on the tap:** if a keg was moved off it and PMB still shows that product → nothing to do. If the last keg was marked finished and PMB hasn't been re-tapped since → nothing, *unless* the product poured again after the finish time or PMB's level went back up (more than **3** level points above what pours since explain) → a new keg went on (just before the first new pour). Otherwise → put a keg on (seed).
3. **Keg on the tap has no PLU yet:** take the PLU PMB shows, unless PMB still shows the previous keg's product (not updated yet).
4. **PMB shows a different PLU than the keg on the tap:** swap, at PMB's tapping date.
5. **Same PLU, PMB tapping date moved on (> 1 hour)** — *re-dated line*: new keg if the keg is ≥ **90 %** used; or if the level was set to ≥ **85 %** and (a keg of that beer waits in the cooler, or the keg is ≥ **50 %** used). Otherwise a *level correction*: keep the keg, log it, and tell the user (with PMB's size if it differs > 2 % from the keg's).
   A tapping date within **24 h** after a swap entered by hand is the same keg.
   **Capacity re-set (v48):** if PMB's capacity for the line changed by more than 2 % since the last import (same PLU), it is the **same keg**, re-set by staff: never a new keg under 5 or 6, whatever its usage. When the new capacity also differs from the keg's size by more than 2 %, a size suggestion is kept for the user (apply or dismiss).
6. **Same PLU, same date, PMB level higher than last import minus pours since by more than 3 points** — *level set back up*: new keg if ≥ 90 % used, or if a keg of that beer waits in the cooler and the old keg is ≥ **70 %** used; the new keg's time is estimated by assuming it was set to 100 % (the latest pours adding up to the level used belong to it). Otherwise a level correction.
7. **Which keg goes on:** a cooler keg with the same PLU (oldest received first), else a PLU-pending cooler keg whose name matches (one name contains the other, or they share two words of 3+ letters), else a new keg is created with PMB's size and a guessed cost (flagged "cost unknown").
8. **Moves:** a product that left tap A and appears on tap B is the same keg moved, when it still had more than **10 %** left; a keg replaced on A whose product was poured on another controller since, on a tap also re-tapped after those pours, moved there and ran out. Move time = PMB's tapping date on the new line if newer, else the first pour on the new controller, else just after the last pour of the keg it replaced, else just after its own last pour on the old tap.
9. An **older backup imported after a newer one** must not be read as levels going back up (compare against the latest pour in each backup).

Every automatic change is written to the edit log with before/after values and the reason.

### 6a. How the bar actually uses Set Keg Levels (confirmed Nov 26)

PMB's keg size for a line is often wrong when a keg is set up on the wall (the real keg holds more or less than PMB was told). Staff find out in one of two ways, and each needs different handling:

1. **The keg runs dry before PMB says it is empty** (PMB's size was too big). Staff swap kegs as normal. There was **no waste**: the keg simply held less than recorded. In PMB Inventory Manager the keg should be corrected to what it really held (Edit keg → Size = ounces actually poured); if it isn't, Month-End shows the difference as *unaccounted* (waste) in the month it finished, which is wrong for this case.
2. **PMB says empty but the keg still has a lot left** (PMB's size was too small). Staff re-set the line's capacity and % full on the PMB Wall (Set Keg Levels) so PMB keeps pouring and its level is right from now on. The bar's method:
   - used oz = old capacity × (1 − % left shown);
   - with the corrected capacity, % full to set = (new capacity − used oz) ÷ new capacity.

   This is the **same keg** (a level correction, not a new keg): the import must keep it (rule 6.5 / 6.6: the keg is far from 90 % used) and should point out that PMB's size now differs from the keg's, so the keg's size in PMB Inventory Manager is corrected too (Edit keg → Size = the new capacity).

In both cases **PMB Inventory Manager's own keg size and poured ounces are what count** for inventory and Month-End; PMB's level only drives the wall display. PMB Inventory Manager knows the ounces poured from each keg exactly (paid + comps, without the cleaning water PMB's level includes), so it can give a better "used oz" than the % on the PMB screen.

**Built in v48 (the bar chose "correct the size" and "apply the new size", Nov 26):**
- *Ran dry early:* on Swap (or later, on a finished keg) the keg's size becomes the ounces it poured. Only for a keg that has come off; only when it poured less than its size.
- *Capacity re-set in PMB:* the import keeps the keg (rule 6.5 / 6.6 exception) and offers to apply PMB's new capacity as the keg's size.
- *PMB level helper:* % full to set = (new capacity − used oz) ÷ new capacity, with used oz from PMB Inventory Manager (paid + comp + cleaning loss) or from the PMB screen (old capacity × (1 − % left)); optionally sets the keg's size to the new capacity.
- **Why a keg came off** (v48), recorded on every swap: *empty* (normal), *ran_dry* (it held less: size = poured), *bad* (distributor's fault: waste now, credit later), *stale* (spoiled: waste), *other*. Only *ran_dry* changes the size; it is refused for a keg with a credit, and the screen warns when more than half the keg is unpoured. Month-End shows the reason next to the keg's unaccounted beer in the month it came off.
- **A size change never changes the keg's cost:** cost per oz = cost ÷ new size, so the beer cost of every pour from that keg is recalculated, including pours in months already closed (their Month-End can differ slightly when downloaded again). Logged in the edit log (`ran_dry_early`, `pmb_capacity_applied`).

## 7. Daily sales and keg figures

- **Daily sales row** per (day, tap, PLU, keg): pours, ounces out of the keg (paid + comp [+ cleaning if counted] + cleaning loss), sales $, and separately paid / comp / cleaning pours and ounces, happy-hour pours, ounces and sales. Rebuilt from scratch from the pours and the ledger whenever kegs change, so it is always consistent.
- **Keg on tap:** poured = Σ ounces out; remaining = size − poured; % left = remaining / size; days on tap = now − tapped (minimum 0.1); revenue, COGS = poured × cost/oz, gross profit = revenue − COGS.
- **Finished keg (archive):** days on tap = kicked − tapped (min 0.1); poured; variance = poured − size; yield % = poured / size; oz per day; COGS poured; revenue; **net profit = revenue − keg cost + credit**; margin % = net profit / revenue.
- **Run-out forecast:** velocity = ounces over the last **14** days of data (or since tapping if newer), or the since-tapped average for kegs on tap under 3 days; days left = remaining / velocity, counted from the **latest imported pour** (so a late import doesn't make kegs look slower). Flags: low < **20 %**, runs out within **10 days**, spare kegs in the cooler for that PLU (or bottles for custom kegs).
- **OUT tap** (v39): a tap whose keg was marked finished while PMB still shows a beer on the line — shows as out, with what finished when and whether a spare is in the cooler.
- **Pour cost %** uses paid pours: paid oz × cost/oz ÷ sales. Comps and cleaning waste are separate cost lines.

## 8. Month-End (EOM) accounting

**Inventory at a moment** = full kegs received and not yet on a tap (at full size) + kegs on tap (size − poured so far). Finished kegs hold 0. Bottles count by bottles left × bottle cost.

Per keg, for month M (from the 1st 00:00 to the next 1st 00:00, venue time):

| Column | Rule |
| --- | --- |
| Received date | The received date, or the tapped date if earlier; kegs received after M are left out. |
| **BOM oz** | 0 if received in M or later; size − poured before M if on tap before M; else full size. |
| **Purchased oz** | Full size if received in M (not for kegs filled from bottles). |
| **Transfer oz** | Bottle fills/top-ups into the keg during M (and the bottles' side as a negative transfer). |
| **Used oz** | Ounces out of the keg in M (paid + comp + counted cleaning). |
| **Sold oz** | Paid ounces in M. COGS = sold oz × cost/oz. |
| **EOM oz** | 0 if finished in M; size − poured to the end of M if on tap; full size if still in the cooler. |
| **Unaccounted oz** | BOM + purchased + transfer − used − EOM. A finished keg's unpoured beer (waste, over-pour, wrong size) shows here **in the month it was finished**. |
| **Credit $** | The keg's distributor credit when its credit date is in M (a keg finished earlier appears as a credit-only row). |
| **Unaccounted $** | unaccounted oz × cost/oz − credit. |
| Gross profit | sales − used oz × cost/oz. |

Summary (per category and total): BOM $, purchases $, COGS, sales, EOM $, comps, cleaning, happy-hour sales, credits, and

- **Book usage = BOM $ + purchases $ − credits − EOM $**
- **Pour cost % = COGS ÷ sales**; **actual pour cost % = book usage ÷ sales**

Rules that must hold: **EOM of one month = BOM of the next**, exactly. The keg's cost is never changed by a credit, so earlier months never change. Pours not tied to a keg are listed separately (sales, no cost) and are not in the keg rows. Flags: no keg cost; poured more than the keg size.

**Completeness:** a month is complete once any pour from after its end has been imported (the last day can have no pours). Otherwise it is *running* (month not over) or *needs import* (month over, data stops short). Downloads of an incomplete month must warn first (cancel / import now / export anyway) and mark the workbook "INCOMPLETE MONTH - NOT FINAL" or "MONTH NOT OVER YET - PARTIAL FIGURES".

## 9. Keeping the data safe

- **Live vs copy** (v44): the live system is the one running the nightly import. Copies (daily backups opened on a laptop, downloaded offline copies) carry where and when they were taken and must say so on screen; changes made on a copy are not sent back.
- **Daily backup copy:** after each nightly import, a complete, integrity-checked copy (written under a temporary name, then renamed, so a cloud sync never sees half a file), one per day, newest **30** kept. The 2:00 am job also zips PMB's own backup (newest **45** kept). Both folders sync to Google Drive.
- **Restore:** replacing the live database with a copy saves the current one first and warns if anything entered by hand (kegs, ledger, edits, import state) changed since the copy was taken (compare a fingerprint of those tables).
- **Purge / data start date:** removes pours before the date (except pours of kegs still on tap at that date) and kegs finished before it, after saving a copy; later imports skip older pours.
- **Sales history** (v47): daily totals per product (pours, oz, sales, paid oz; cleaning excluded) rebuilt from **every** pour in each PMB backup, ignoring the data start date — purging never loses the planning history.
- **Never stored in code repositories:** databases, backups, passwords, keys.
- **Updates** (v50): new versions come from the update channel, a releases folder or repository set with `--update-channel` (`latest.json` + the program, CHANGELOG and guide PDF; nothing else). The live system installs a newer one at **3:30 am** only (after the 1:30 import, its copy and the 2:00 zip), waiting for any import or save in progress; laptops install at start. Before replacing anything: the download's sha256 must match, the new program must start and report the expected version, a copy of the database is taken (newest 3 kept) and the current program is kept as `beer_manager.prev.py`. If the new version stops before it is serving, the supervisor puts the previous program back, writes `update_failed.txt` and never retries that version automatically. A Git checkout is never updated this way. Settings → Updates can turn overnight updates off. With no update channel set, there are no updates.
- **Start-up task** (v53): PMB Inventory Manager is not a Windows service; the Task Scheduler task "PMB Inventory Manager Service" starts it at boot. Deleting that task does not stop the running program, so nothing looks wrong until the next restart. The live system on Windows therefore checks the task a minute after it starts and daily, and re-creates it (same settings as Setup.exe: at startup, the PourMyBev account without a stored password, highest privileges, no time limit) when it is missing; a missing 2:00 am backup task is only reported (it is optional in Setup.exe). Shown in Settings → Updates.

## 10. Planning (v47)

- Seasons: Winter = Dec–Feb (named by its December's year), Spring = Mar–May, Summer = Jun–Aug, Fall = Sep–Nov.
- **Expected oz/week** for a beer in a coming season = average of (its oz per *week poured* in the same season last year) and (its oz per week poured over the last **13 weeks** × season factor). Season factor = that season's oz per open day last year ÷ the last 13 weeks' oz per open day. Rates use only weeks the beer actually poured.
- Planned beers: poured in the last **150 days**; seasonal beers only in their season (Oktoberfest/Märzen = Fall, Celebration = Winter, or set by hand).
- **Keg size:** the largest of 1/2, 1/4, 1/6 bbl that the beer empties within its freshness life (§10a); margaritas and wine use the size last bought. Kegs for a 13-week season = expected oz × 13 ÷ size; buy = round up, with a keg ≥ 85 % used counting as one.
- **Margin $/oz** = sales ÷ paid oz − median keg cost per oz. **Style group** from PMB's style, else from the name, unless set by hand.
- New beers sell faster in their first 6 weeks (first-6-weeks rate ≥ 1.5 × later rate is reported).

## 10a. Freshness (v48)

- Each product has a **freshness life**: days a keg stays good once tapped. Default per planning group: Light lager **90**, IPA / pale ale **45**, Wheat / fruit **60**, Dark / malty **90**, Cider / seltzer **90**, Wine **60**, Margaritas **180**, Non-alcoholic **30**, Other **60**; products named root beer / soda **120**. The bar can change a group's value or set a product's own.
- A keg on tap is **past its freshness** when days on tap > its life, and **at risk** when its forecast run-out date is after tapped date + life (or, with no pours yet, after 75 % of its life).
- Planning's keg size = the largest of 1/2, 1/4, 1/6 bbl with size ÷ expected oz per week × 7 ≤ the product's life (margaritas and wine: the size last bought). This replaces the earlier fixed 60 / 90-day rule.
- Kegs swapped as *stale* are compared with their product's life; when one went stale sooner, Planning suggests lowering the life to that many days (never changed automatically). Kegs swapped as *bad* with no credit yet are listed until the credit is entered.

## 11. Keg deliveries from a CSV file (v45)

Columns (header names are matched loosely): beverage_name, quantity, size (oz, or 1/2 bbl, 1/4 bbl, 1/6 bbl, 5 gal, 50 L), keg_cost_each, plu, brewery, distributor, category, retail_per_oz, received_date, notes. A known PLU fills a blank name, brewery, category and retail $/oz. Rows named `EXAMPLE…` are skipped. A file is **all or nothing**, and the same file content (SHA-1) is never imported twice. The live system watches a drop folder every 2 minutes (files unchanged for 30 s) and moves each file to *Imported* or *Problems* with a note.

## 11a. Sales trends and busy times (v54, Phase 5)

Read-only reports (docs/PHASE5_FEATURES.md §1); they change no figure anywhere.
- **Which pours:** paid and comp pours (the beer that left the kegs); pours on card types classed *cleaning* are left out.
  Sales = money actually charged. Venue time (America/New_York).
- **Totals over time, per beer / planning group / category:** from the sales history (§10: every pour of every backup,
  cleaning left out, kept after a purge), so year-on-year works after a purge. Periods: day, week (starting Monday) or
  month. Compared with the same number of days just before, and the same dates a year earlier.
- **Busy times:** weekday × hour from each pour's time (pour list, so only from the data start date). "On average" =
  the total for that weekday and hour ÷ the number of those weekdays in the range **with at least one pour** (closed days
  don't lower it). Busiest and quietest hours are taken within the **opening hours** (setting, start: 7 am - 10 pm =
  hours 07:00-21:59); pours outside them still count and are shown on one line.
- **Happy hours:** each dated happy hour with a price change, its products only (all if none listed): ounces and sales
  per hour during it, against the same clock hours 1 and 2 weeks before and after, on days that had pours and no happy
  hour of their own. Lift = (during − usual) ÷ usual.

## 11b. Supplier costs and waste watch (v54, Phase 5)

Read-only reports (docs/PHASE5_FEATURES.md §2); they change no figure.
- **Cost per ounce** of a keg = its cost ÷ its size, as everywhere; credits are shown beside it, never subtracted (§8).
  Kegs with no cost are left out of the cost figures and listed instead. Every keg counts: on tap, finished, or in the
  cooler.
- **Price increase:** a beer's latest keg costs more per ounce than the keg before it by more than the **cost level**
  (setting, start 5%). Also shown: the average of its kegs in the year before the latest.
- **Cheapest source:** for a beer bought from more than one distributor in the last 12 months (to the latest delivery),
  each distributor's average cost per ounce.
- **Low yield:** a keg that came off in the last 90 days and poured less than the **yield level** (setting, start 90%) of
  its size - unless it came off as *Bad keg*, has a credit, or was marked *Ran dry early* (its size already corrected).
- **Comps up:** comp ounces ($0 pours on card types classed comp) in the 7 days to the last pour, against the weekly
  average of the 4 weeks before; an alert above the **comps level** (setting, start +50%), naming the cards.
- **Cleaning loss up:** only when cleaning loss is counted (beer lost per cleaning set, or cleaning counts as waste): the
  same comparison on the cleaning ounces charged to kegs, same level.
- **Missing cost:** a keg on tap, or finished this month, with no cost.
- **Dismissed** alerts are remembered with how bad they were (table `alert_dismissals`) and come back only if they get
  worse (lower yield, higher increase). A missing-cost alert stays dismissed.

## 12. Reference test data and checks

Keep **outside any code repository** (it is the venue's business data): one PMB backup, the matching `master_beer` database, and the outputs of this version for them. A new implementation is correct when, from the same inputs, it produces:

- the same pour count, total ounces and sales after import;
- the same keg list, tapped/kicked times and keg-on-tap figures;
- the same Month-End rows and summary for every month (EOM = next BOM);
- the same unassigned pours;
- the same planning numbers (oz per week and keg size per beer and season).

Cases worth a test each: a late swap; a keg moved between taps; a level correction vs. a real new keg (§6.5–6.6); a credit in a later month; a custom keg topped up from bottles; an older backup imported after a newer one; a purge followed by a re-import.

## 13. Open questions

- Exactly when PMB changes a line's date on a real keg move, and how it stores a cleared line (current code treats a missing row or PLU 0 as empty) — only tested with simulated backups.
- Cleaning sessions show cleaning-card pours, so cleanings are detected. The **Beer lost per cleaning** setting starts at 0, so no beer is charged for them until each venue decides the ounces per line (beer in the line before flushing + re-priming). If cleaning is ever done without cleaning-card pours, `tst_last_cleaned` per controller (compared between nightly backups) is the fallback signal.
- A keg moved while the same beer stays on its old tap too (two taps of one beer) is not detected as a move.
