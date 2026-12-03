# PMB Inventory Manager

Keg-level cost, inventory and profit tracking for a self-pour tap wall run by the **PourMyBev (PMB)** system.

**[What's new in PMB Inventory Manager](https://claude.ai/artifact/LtW6enRxcr8WmjzC5uCQYn)**: each release's changes, which file to download, and the demo data.

PMB Inventory Manager reads PourMyBev's nightly backups (every pour, the product list, what is on each tap). It combines them with what you enter: keg deliveries and their costs, bottles, swaps, credits and corrections. Everything shows in a web page:

- **The live tap wall:** % left, pour rate, run-out date, spare kegs, cost per ounce, profit.
- **Inventory and history:** cooler inventory, keg history, unassigned pours, daily sales, finished-keg performance.
- **The Month-End (EOM) report:** downloadable as an Excel workbook or CSV.
- **Other reports:** Cards by Day (staff comps, cleaning), a pricing planner, CSV exports.
- **Planning:** which beers sell best each season and what to buy for the next three seasons (keg sizes and counts, margins, Excel). It uses all PourMyBev history, even after a purge.
- **Freshness:** how long each drink stays good once tapped, warnings on the tap wall, keg sizes that empty while fresh, and why each keg came off (empty, ran dry early, bad keg, stale).
- **Keg-size tools:** "ran dry early" on Swap, applying a capacity re-set from the PMB Wall, and a PMB level helper.
- **Keg deliveries from a CSV file:** upload one, or drop it in a watched folder.
- **A LIVE / LOCAL COPY label**, so a laptop opening a copy is never mistaken for the live system.
- **Optional automatic updates** from a releases address you publish yourself.

It is one Python file, `beer_manager.py` (Python 3.9+; standard library, plus `openpyxl` for Excel and `tzdata` on Windows). It keeps everything in one SQLite database, `master_beer.sqlite3`. The database is never stored in the repository.

> **Status:** built for one venue's 30-tap wall and shared as-is, without support. The business-specific settings were removed. See [Adapting it](#adapting-it) for the defaults you will probably want to change.

## Quick start

1. **Terminal:** install Python 3.9 or newer, then `pip install openpyxl tzdata`.
2. **Terminal:** `python3 beer_manager.py --sync <PourMyBev backup .zip or folder>` (`--help` lists every option). It creates `master_beer.sqlite3`, imports the backup and serves the page on port 8586.
3. **Browser:** open `http://localhost:8586`. Later backups can be imported from the page (Incremental Backup File Importer).

To run it as the live system on the PMB computer, with a nightly import, daily database copies and a password, see [INSTALL.md](INSTALL.md) and the Windows installer in `installers/windows-server/`.

## Start here

| I want to… | Read |
| --- | --- |
| Learn to use it: receiving kegs, swaps, reports, Month-End, working away from the venue | [The User Guide (PDF)](docs/PMB_Inventory_Manager_Guide.pdf) |
| See what's new and which file to download | [What's New page](https://claude.ai/artifact/LtW6enRxcr8WmjzC5uCQYn) |
| Try it without a PourMyBev system: a year of made-up data | `…-Demo-Data.zip` on each [release](../../releases), or make it yourself: [demo/README.md](demo/README.md) |
| Install it on the PMB computer or a Windows, macOS or Linux laptop | [INSTALL.md](INSTALL.md) |
| See what changed in each version | [CHANGELOG.md](CHANGELOG.md) |
| Understand the rules behind the numbers (PourMyBev data, keg matching, Month-End accounting) | [docs/DOMAIN_RULES.md](docs/DOMAIN_RULES.md) |
| See how the engine can serve other apps and stay compatible | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Every request the engine answers | [docs/API.md](docs/API.md) |
| The planned features behind the newest engine requests | [docs/PHASE5_FEATURES.md](docs/PHASE5_FEATURES.md) |

## What's in this repository

| Path | What |
| --- | --- |
| `beer_manager.py` | The program. The version is on the page heading, in `APP_VERSION` and in CHANGELOG.md. |
| `windows/start_pmb_inventory_manager.bat` | Starts it on the PMB computer (nightly import at 1:30, daily database copy). Reads the folders from `site_settings.cmd` and the password from `keg_password.txt` in the data folder. |
| `windows/Backup_PMB_DB_to_Google.bat` | 2:00 am: zips PourMyBev's nightly backup into `C:\PMB Backups` and keeps the newest 45. |
| `windows/tasks/*.xml` | The two Task Scheduler tasks, for installing by hand (the server installer creates them itself). |
| `windows/start_laptop_copy.bat`, `mac/start_laptop_copy.sh` | Laptop: open a copy of the newest daily database backup from a synced cloud folder. |
| `installers/` | `windows-server` (PMB computer) and `windows-client` (Windows laptop): an Inno Setup script (`.iss`) and the PowerShell installer it runs. `linux`: `install.sh` and the `.run` header. |
| `docs/PMB_Inventory_Manager_Guide.pdf`, `.docx` | The user guide, opened by the page's **Help / Guide** button. |
| `docs/user-guide/` | Rebuilds the guide from made-up demo data (`python3 docs/user-guide/make_guide.py`; see its README). |
| `demo/` | Made-up demo data: fake PourMyBev backups and delivery invoices, and a demo database built from them (see its README). |
| `assets/` | The keg icon: `keg.svg` (drawing), `keg.ico` (Windows), `keg-256.png` (Linux). |
| `tools/build_kits.py` | Builds the install kits into `dist/` (`python3 tools/build_kits.py`). |
| `tools/publish_release.py` | Copies the program, CHANGELOG and user guide PDF into a folder for a releases repository, and writes the `latest.json` the updater reads. |
| `.github/workflows/build-kits.yml` | GitHub Actions, run by hand: builds the Setup.exe files, the Linux .run and the kits, test-installs both Setup.exe files on Windows, and attaches them to a GitHub Release. |

## Adapting it

| Setting | Default | Where to change it |
| --- | --- | --- |
| Time zone of the venue (PourMyBev stores UTC) | `America/New_York` | `--tz`, or `LOCAL_TZ_NAME` in `beer_manager.py` |
| Number of tap lines created in a new database | 30 | `init_database` in `beer_manager.py`; the first import loads the real wall from the backup |
| Opening hours (for busy-time trends) | 7 am to 10 pm | Settings |
| Default keg costs and distributors by beer name | none | `INITIAL_30_TAPS` in `beer_manager.py` (format shown there) |
| Beer names → planning style | a few national brands | `DEFAULT_STYLES` in `beer_manager.py`; also settable per beer in Planning |
| Data folder on the PMB computer | `C:\PMB Reports` | The server installer's Folders page |
| Update channel (where new versions come from) | none (updates off) | `--update-channel URL`, or `UPDATE_CHANNEL` in `beer_manager.py` |
| Example computer name in docs and laptop scripts | `PMB-PC` | Replace it with your PMB computer's name |

## Automatic updates (optional)

Installed copies can update themselves from any HTTPS folder that holds a `latest.json`, for example the raw address of a public GitHub repository.

1. **Terminal:** `python3 tools/publish_release.py <clone of your releases repository>`.
2. **Terminal:** commit and push that repository.
3. **Each computer:** start the program with `--update-channel https://raw.githubusercontent.com/<owner>/<releases-repo>/main`, or set `UPDATE_CHANNEL` before installing.

**Result:** the live system checks at 3:30 am, and laptops check when they start. Each new version is checked against its sha256 and given a trial start. The database is copied first, and the previous version is put back if the new one does not start.

## Data and secrets

Data, passwords and keys never go in this repository (see `.gitignore`). That means no databases, no PourMyBev backups, no `keg_password.txt` and no `service_account.json`.

## License

MIT — see [LICENSE](LICENSE). Use, change and share it freely; it comes with no warranty.
