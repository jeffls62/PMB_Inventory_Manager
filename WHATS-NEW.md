# What's New in PMB Inventory Manager

Keg-level cost, stock and profit for a PourMyBev self-pour tap wall. Every release includes a year of made-up demo data, so anyone can try it without a PourMyBev system.

**Download:** [latest release](../../releases/latest) · **User guide:** [PDF, 90 pages](docs/PMB_Inventory_Manager_Guide.pdf) · **Every change in detail:** [CHANGELOG.md](CHANGELOG.md)

## Which File to Download

Every file is on the [latest release](../../releases/latest).

| File | For |
| --- | --- |
| `PMBInventoryManager-<version>-PMB-Server-Setup.exe` | The PMB computer: install or update the live system |
| `PMBInventoryManager-<version>-Laptop-Setup.exe` | A Windows laptop or office computer, opening a copy of last night's data |
| `PMBInventoryManager-<version>-Linux.run` | A Linux computer, opening a copy of last night's data |
| `PMBInventoryManager-<version>-Demo-Data.zip` | A year of made-up data to try the program with, no PourMyBev system needed |
| `…-Windows.zip`, `…-Laptop-Linux.tar.gz` | The same installers as plain kits, for when the .exe or .run can't be used |

**Note:** Windows shows "Windows protected your PC" the first time, because the installers are not signed: click **More info**, then **Run anyway**.

## New in 1.0.4

This What's New page. No changes to the program.

- **What's New in the repository.** This page lists what changed in each release and which file to download. The README and each release's notes link to it.
- **In every install.** The installers and kits put `WHATS-NEW.md` in the program folder, next to `CHANGELOG.md`.

## New in 1.0.3

Simpler installers. Nothing changes in how kegs, pours or reports are counted.

- **Every install is a new one.** The installers set up the program, its folders and its start-up task from scratch, with fewer steps that could go wrong.
- The user guide is rebuilt for this version.

## New in 1.0.2

A demo data download on every release. Nothing changes in how kegs, pours or reports are counted.

- **Demo data on every release.** `…-Demo-Data.zip` holds a year of made-up pours for a 30-tap wall, ready to open. See [Demo Data](#demo-data).
- **File and folder names.** The installers and kits are `PMBInventoryManager-…`. On the PMB computer the program goes in `C:\pmb_inventory_manager` and starts with the computer through the task **PMB Inventory Manager Service**; on a Windows laptop it goes in `%LOCALAPPDATA%\PMBInventoryManager`; on Linux the command is `pmb-inventory-manager`.
- **The page** is on port **8586**, for example `PMB-PC:8586`, and asks for the page password set during install.

## Demo Data

A year of made-up data for a 30-tap wall: invented breweries and beers, about 140 pours a day, busier on weekends and in summer. No real venue's data is in it.

| Way to Use It | How |
| --- | --- |
| The whole year, ready to look at | Unzip it, then **Backup / Offline Copy → Restore a copy onto this machine** → choose `master_beer.sqlite3`. Every tab has data: the tap wall, a full keg history, Month-End for any month, and Planning across all four seasons. |
| A first import, as at a new venue | In an empty copy: import bar → **Choose File** → the zipped **PMB backup** in the folder → **Import Selected File**. Then receive the delivery CSV files with **Receive Keg Delivery → Import a delivery CSV…**. |
| Make it yourself | Run the scripts in [demo/](demo/README.md). |

- **Things to find:** kegs that ran dry early, a few bad kegs with a distributor credit, stale kegs, staff comps, weekly line cleaning, a monthly happy hour, and one keg that was never received (it shows on the **Kegs Missing Cost** tile).
- The README.txt in the zip explains each way. The guide's **Trying It with Demo Data** page has the same steps.

**Warning:** never restore the demo database on the PMB computer. Restoring replaces the database it is restored into; use a laptop or another computer.

## New in 1.0.1

Two new pages in the user guide. No changes to the program.

- **Copying a PMB Backup to Another Computer:** on the PMB computer, right-click the newest folder in PourMyBev's backups folder → **Compress to ZIP file**, copy the zip, and import it elsewhere with **Choose File → Import Selected File**. The zip holds sales and card data, so keep it private.
- **Trying It with Demo Data:** how to make and open the demo data.

## 1.0.0: First Public Release

The program built for one venue's 30-tap wall, shared under the MIT license.

- The venue's details were taken out: no built-in keg costs or distributors, a generic beer list for planning styles, and example folder and computer names.
- A new 88-page user guide in the Information Mapping style, with screenshots of made-up data.
- Automatic updates stay off until an update channel is set with `--update-channel`.
