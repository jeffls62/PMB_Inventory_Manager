# Demo Data

Made-up data for trying or showing PMB Inventory Manager without a PourMyBev system: a year of a 30-tap self-pour wall with invented breweries and beers. Nothing in it comes from a real venue.

## Ready-Made

Each [release](../../../releases) has `PMBInventoryManager-<version>-Demo-Data.zip`: the same data, already built, with a README.txt. Unzip it, then restore its `master_beer.sqlite3` (**Backup / Offline Copy → Restore a copy**) on a computer that is not the PMB computer, or import its `PMB backup ….zip` into an empty copy.

## What It Makes

| Step | Command | Result |
| --- | --- | --- |
| 1 | `python3 demo/make_pmb_backups.py` | **Fake PourMyBev backups** in `demo-data/PMB Backups/` (the last 3 nights, each with every pour since the wall opened, as PourMyBev keeps them), the keg **delivery invoices** as CSV files in `demo-data/Keg Deliveries/`, and `events.json` (kegs that came off early). Takes a few seconds. |
| 2 | `python3 demo/build_demo_db.py` | **A demo database**, `demo-data/master_beer.sqlite3`, built by PMB Inventory Manager's own imports: each delivery is received as it arrives and a backup is imported every week, so every keg has its real cost and history. Takes about a minute (9 MB). |
| 3 | `python3 beer_manager.py --db demo-data/master_beer.sqlite3 --backup-dir "demo-data/PMB Backups"` | The page at **localhost:8586**, with a year of history. The newest backups are listed in the import bar's **Import from POS folder** list. |

Options: `--years` (default 1; each extra year makes step 2 much slower) and `--nights` (default 3) for step 1; `--every` (import every N nights, default 7) for step 2. Both steps give the same data every time for the same end date (yesterday by default; `--end YYYY-MM-DD` to fix it).

## Two Ways to Demo

| Demo | How |
| --- | --- |
| **A venue with a year of history** | Steps 1–3. Every tab has data: the tap wall, a full Keg Ledger and Kicked Keg Archive, Month-End for any month, Planning across all four seasons. |
| **Setting up from scratch** | Step 1 only. Start with an empty database (`python3 beer_manager.py --db demo.sqlite3 --backup-dir "demo-data/PMB Backups"`), import the newest backup from the import bar, and receive deliveries from `Keg Deliveries` with **Receive Keg Delivery → Import a delivery CSV…**. Older pours show on the Unassigned Pours tab, as at a real first import; **Purge Older Data** clears them. |

## Your Own Data Instead

To try it with your own PourMyBev data, zip the newest backup folder on the PMB computer (`C:\Program Files (x86)\Table Tap Go Server\backups`) and import the zip from the import bar: see the user guide, **Getting Started → Copying a PMB Backup to Another Computer**.

## What Is in the Data

| Part | Details |
| --- | --- |
| Taps | 20 core beers (one changes for good halfway through), 6 rotating taps with seasonal beers (Oktoberfest, pumpkin, winter warmers, summer ales…), 2 wines, frozen margaritas, root beer |
| Pours | About 140 a day, busiest Friday and Saturday evenings; more lager and cider in summer, more stout in winter; growing about 6% a year |
| Prices and costs | Prices rise 4¢ per ounce each January; keg costs about 30% of the selling price, rising 3.5% a year |
| Cards | Customer cards, staff cards (comps), a cleaning card (every Monday, 24 oz per line, $0) |
| Happy hours | A dated "Trivia Night" event on the first Thursday of each month, 20% off |
| Kegs that came off early | About 2% ran dry early, 1% bad kegs (with a distributor credit), a few dumped as stale |
| To-dos for the demo | One recent keg was never received, so it shows with no cost (Kegs Missing Cost tile) |
| Suppliers | Three made-up distributors: North Star Beverage, Valley Craft Distributing, Lakeside Wine & Spirits |

## Note

`demo-data/` is not committed (see `.gitignore`); make it again with the steps above. The user guide's screenshots use their own smaller demo set (`docs/user-guide/make_demo_data.py`).
