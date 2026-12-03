# Installing PMB Inventory Manager

There are three ways to use PMB Inventory Manager. Installing is one double-click with the installers (see below).

| Where | What it is | Install? |
| --- | --- | --- |
| **A. The PMB computer** (called PMB-PC in these examples) | The live system. Runs all the time, imports the PourMyBev backup every night, saves a daily database copy to a cloud-synced folder (Google Drive in these examples). All changes (receiving kegs, swaps, credits, month-end) are made here. | Yes, once — part A |
| **B. A laptop or other computer** | Opens a **copy** of last night's database from the cloud-synced folder, for daily reports, month-end and planning when away from the venue. Changes made there stay on that laptop. | Yes — part B |
| **C. Any browser on the work network** | Opens the live system on PMB-PC: `http://PMB-PC:8586` and the password. | No |

The program is one file, **`beer_manager.py`**. Its name never changes; the version shows on the page heading (for example "PMB Inventory Manager (v1.0.0)"), and is listed in CHANGELOG.md. Installed computers can update themselves from a releases address you publish (see A3); with no address set, updates are off. Install kits are built separately, only when one is needed.

## The installers (easiest)

Each installer is one download that installs or updates PMB Inventory Manager; your data, password and settings are kept. A computer needs one only once: from v50 on it installs new versions by itself (A3). Use the newest installer for a new computer, or to bring one on v49 or earlier up to date.

| Installer | For | How to run it |
| --- | --- | --- |
| `PMBInventoryManager-vNN-PMB-Server-Setup.exe` | The PMB computer | Double-click; a normal Windows setup wizard (A1) |
| `PMBInventoryManager-vNN-Laptop-Setup.exe` | A Windows laptop / office computer | Double-click; no administrator rights needed (B2) |
| `PMBInventoryManager-vNN-Linux.run` | A Linux laptop / desktop | Double-click, or `bash PMBInventoryManager-vNN-Linux.run` (B4) |

Windows shows **"Windows protected your PC"** the first time (the installers aren't digitally signed): **More info → Run anyway**. The Windows installers appear in **Settings → Apps** and can be uninstalled there; uninstalling the PMB Server one removes the program and its two tasks but never the data folder.

The same installers also come as zip / tar.gz **kits**, for when an .exe or .run can't be used (for example a computer that blocks downloaded programs):

| Kit | For | What it sets up |
| --- | --- | --- |
| `PMBInventoryManager-vNN-PMB-Server-Windows.zip` | The PMB computer | Python and its packages, the program in `C:\pmb_inventory_manager`, the password file, both Task Scheduler tasks; starts it and checks the page |
| `PMBInventoryManager-vNN-Laptop-Windows.zip` | A Windows laptop / office computer | Python and its packages, the program, finds the cloud-synced **PMB Backups** folder (for example in Google Drive), a Desktop icon |
| `PMBInventoryManager-vNN-Laptop-Linux.tar.gz` | A Linux laptop / desktop | A private Python environment, the program, the backups folder (or an rclone remote), a menu entry and the command `pmb-inventory-manager` |

Where to get them:

- **GitHub → the repository → Releases → the newest version → Assets:** the installers and the kits, when they have been built there (**Actions → Build installation kits → Run workflow**; `.github/workflows/build-kits.yml`). A new Release stays a draft until the Windows install tests pass.
- Or build the kits and the Linux .run on any computer with Python: `python3 tools/build_kits.py` (they appear in `dist/`). The Setup.exe files are built by Inno Setup on GitHub's Windows machines, which also install, update and uninstall both of them as a test.

The Windows kits install Python themselves (with `winget`) if it is missing. A kit includes the user guide (`app/docs`) when `docs/PMB_Inventory_Manager_Guide.pdf` exists.

## Prerequisites

| What | PMB computer | Laptop | Where to get it |
| --- | --- | --- | --- |
| **Python 3.9 or newer** | Required (the kit installs it) | Required (the Windows kit installs it) | python.org → Downloads. During setup tick **Add python.exe to PATH**. Linux: your package manager. |
| **openpyxl** (Excel Month-End and Pricing planner) | The kit installs it | The kit installs it | `pip install openpyxl` |
| **tzdata** (time zones on Windows) | The kit installs it | The kit installs it | `pip install tzdata` |
| **gspread** + `service_account.json` (Google Sheet export) | Optional | No | A Google Cloud service account with access to the Sheet; its key saved as `service_account.json` |
| **A cloud sync program** (these examples use **Google Drive for desktop**) | Required (uploads the backups) | Required (reads the backups) | Google Drive: google.com/drive/download. Any service that keeps a folder in step on both computers works: OneDrive, Dropbox, iCloud Drive, Nextcloud; on Linux a sync tool (for example Insync) or `rclone` |
| **An administrator login** on the PMB computer | Required (Windows asks to allow changes) | No | — |
| **Git for Windows** | Optional (only for the Git method) | Optional | git-scm.com |

---

## A. The PMB computer (PMB-PC)

Folders used:

| Folder | Holds | In GitHub? |
| --- | --- | --- |
| `C:\pmb_inventory_manager` | The program, the scripts, the guide, `site_settings.cmd` (this computer's settings) | The program yes; `site_settings.cmd` **no** |
| `C:\PMB Reports` | The database `master_beer.sqlite3`, `keg_password.txt`, the logs, exports | **No** |
| `C:\PMB Backups` | Daily database copies and zipped PourMyBev backups (synced to Google Drive) | **No** |
| `C:\Program Files (x86)\Table Tap Go Server\backups` | PourMyBev's own nightly backups | **No** |

### A1. Install, switch over or update with Setup.exe

The same steps do a first install, the one-time switch-over from the old numbered files (`beer_manager-v43.py` in `C:\PMB Reports`), and every later update.

1. **PMB-PC → browser:** download `PMBInventoryManager-vNN-PMB-Server-Setup.exe` (Releases).
2. **File Explorer → Downloads:** double-click it. If **Windows protected your PC** appears: **More info → Run anyway**.
3. **Windows → "Do you want to allow this app to make changes?":** **Yes**.
4. **Setup → Welcome → Next. Select Destination Location:** keep `C:\pmb_inventory_manager` → **Next**.
5. **Setup → Folders:** keep the data folder `C:\PMB Reports`, PourMyBev's backup folder and `C:\PMB Backups` (an update shows the saved ones) → **Next**.
6. **Setup → Schedule and account:** import time `01:30`, port `8586`, keep `45` zips, account **PourMyBev** → **Next**. No Windows password is needed: the tasks are set to **Do not store password** (they only use folders on this computer), so this works whether or not the account has a password.
7. **Setup → Page password** (first install only): type the password twice → **Next**. It is skipped when there already is one: on the switch-over it is taken from the old start script; on an update `keg_password.txt` is kept.
8. **Setup → Select Additional Tasks:** keep both ticked ("PMB Backup to Google Drive" task; move the old numbered files out and delete the old start script, which holds the password) → **Next → Install**.
9. **Setup → Installing:** it copies the program, then sets up Python, the password and both tasks and starts PMB Inventory Manager (a few minutes the first time). If something goes wrong, a box names the log `C:\pmb_inventory_manager\install_log.txt`: the line starting **STOPPED:** says why.
10. **Setup → Finish:** leave **Open PMB Inventory Manager** ticked → **Finish**. Enter the password (any user name). The heading shows **PMB Inventory Manager (v1.0.0)**; the import bar shows "Automatic import daily at 01:30". From other computers: `http://PMB-PC:8586`.
11. First install only, in your cloud sync program: sync `C:\PMB Backups` and `C:\PMB Reports`. With Google Drive: **Google Drive for desktop → ⚙ Settings → Preferences → My Computer:** add both folders, each set to **Sync with Google Drive**. With another service, add the same two folders in its settings.
12. First install with an empty database only: import a PourMyBev backup from the import bar (Incremental Backup File Importer).

**With the zip kit instead:** **File Explorer → right-click `PMBInventoryManager-vNN-PMB-Server-Windows.zip` → Extract All… → Extract**, then double-click **Install or Update (PMB Server).bat** and answer the same questions in its window (press **Enter** to keep the value in [brackets]; **Y** to use the old start script's password, to create the backup task and to tidy the old files).

To change a setting later (folders, import time, port): **Notepad → `C:\pmb_inventory_manager\site_settings.cmd`**, save, then **PMB Inventory Manager → header → ⏻ Stop / Restart → Restart**. Or run the kit again.

What runs when:

| Time | What |
| --- | --- |
| At startup | Task **PMB Inventory Manager Service** starts PMB Inventory Manager (log: `C:\PMB Reports\start_pmb_inventory_manager.log`) |
| Just after midnight | PourMyBev writes its nightly backup |
| 1:30 am | PMB Inventory Manager imports it and saves `C:\PMB Backups\master_beer-backup-YYYY-MM-DD.sqlite3` (newest 30 kept) |
| 2:00 am | Task **PMB Backup to Google Drive** zips that night's PourMyBev backup into `C:\PMB Backups` (newest 45 kept; log: `C:\PMB Reports\backup_to_google.log`) |
| All the time | The cloud sync program (for example Google Drive for desktop) uploads both folders |

### A2. Install with Git instead (alternative)

For someone comfortable with Git; updates are then a `git pull`.

1. **Command Prompt:** `cd C:\` then `git clone <this repository's address> pmb_inventory_manager` (creates `C:\pmb_inventory_manager`).
2. **File Explorer → `C:\pmb_inventory_manager\installers\windows-server`:** double-click **Install or Update (PMB Server).bat** and answer its questions as in A1 (the zip-kit paragraph). It sees that it is already in `C:\pmb_inventory_manager` and copies nothing.

Fully by hand (no installer): put the password in `C:\PMB Reports\keg_password.txt`; **Task Scheduler → Action → Import Task…** `windows\tasks\PMB_Inventory_Manager_Service.xml` and `PMB_Backup_to_Google_Drive.xml` (user **PourMyBev**, **Run whether user is logged on or not**, tick **Do not store password** when the account has no password); change folders in `site_settings.cmd` (copy the `set` lines from the top of `windows\start_pmb_inventory_manager.bat`).

### A3. Upgrading to a new version

**From Keg Inventory Manager (v1.0.1 and earlier):** the program was renamed PMB Inventory Manager in v1.0.2. Run the
v1.0.2 (or newer) Setup.exe as for any update. It keeps your settings, data folder and password, installs into
`C:\pmb_inventory_manager`, replaces the task "Keg Management Service" with "PMB Inventory Manager Service", and
removes the old program folder `C:\keg_inventory_manager`. The laptop and Linux installers likewise keep the backups
folder setting and remove the old copy and its icons.

**Automatic (v50 and later, once an update channel is set):** new versions are published with
`python3 tools/publish_release.py <folder>` to a releases repository of your own (only the program, its change list and the
guide PDF; never data), and each computer is started with `--update-channel <its HTTPS address>` (see README.md).
PMB Inventory Manager then checks it:

- **PMB computer:** every night at 3:30 am (after the 1:30 import, its database copy and the 2:00 zip). If there is a newer version it
  saves a database copy (`master_beer.before-update-vNN.sqlite3`, newest 3 kept), keeps the current program as `beer_manager.prev.py`,
  checks the download (fingerprint, and that it starts and reports the right version), installs it and restarts.
  If the new version does not start, the previous one is put back automatically, `update_failed.txt` says so, and that version is not tried again.
- **Laptops:** each time **PMB Inventory Manager (copy)** is started (skipped quietly when offline).
- **Any browser → PMB Inventory Manager → ⚙ Settings → Updates:** shows the version, the last check, **Check now**, **Install now**, and
  the switch to turn overnight updates off.

The steps below are for installing a version by hand, or for computers on v49 or earlier (they have no updater: run the newest Setup.exe / .run once).

**With Setup.exe:** do A1 steps 1–10 with the newer Setup.exe, pressing **Next** on each page: the pages show your saved settings, the password page is skipped, and the tasks are re-created the same way.

**With Git (A2):**

1. **Command Prompt:**
   ```
   cd C:\pmb_inventory_manager
   git pull
   ```
2. **Any browser → PMB Inventory Manager → header → ⏻ Stop / Restart → Restart PMB Inventory Manager.** (Or **Task Scheduler → PMB Inventory Manager Service → End**, then **Run**.)
3. **Browser:** the heading shows the new version.

Either way: same file name, same tasks, same database. A new version adds any new database columns itself on its first start (`[MIGRATE]` lines in the log). Make a database copy first if you like: **header → Backup / Offline Copy → Download database copy**.

To go back to an earlier version: run the older kit, or with Git `git checkout v1.0.0`, then restart (`git checkout main` returns to the newest).

---

## B. A laptop or other computer

The laptop opens a **copy** of the newest daily database backup from the cloud-synced **PMB Backups** folder. Its data runs to last night's 1:30 am import. Anything changed on the laptop stays on the laptop and is replaced the next time it starts — make real changes on PMB-PC (part C).

### B1. Make the backups visible on the laptop

Any cloud storage service works if it keeps `C:\PMB Backups` on the PMB computer in step with a folder on the laptop: OneDrive, Dropbox, iCloud Drive, Nextcloud, or `rclone` on Linux. Sync the folder on the PMB computer, install the same service on the laptop, and point the laptop installer at the folder. The steps below use Google Drive as the example.

Install **Google Drive for desktop** on the laptop, then **one** of:

- **Same Google account** (the one signed in on the PMB computer): the folder appears in File Explorer as `G:\Other computers\PMB-PC\PMB Backups` (the middle part is the PMB computer's name as Google Drive shows it).
- **A different Google account:**
  1. **drive.google.com, signed in as the PMB computer's Google account → Computers → PMB-PC → right-click PMB Backups → Share:** add the person's Google account as **Viewer**.
  2. **drive.google.com, signed in as that person → Shared with me → right-click PMB Backups → Organize → Add shortcut → My Drive.**
  3. On their laptop the folder then appears as `G:\My Drive\PMB Backups`.

To get the exact path: **File Explorer → G: → open the PMB Backups folder → click the address bar → copy it.**

### B2. Windows: install with Setup.exe

1. **Laptop → browser:** download `PMBInventoryManager-vNN-Laptop-Setup.exe`.
2. **File Explorer → Downloads:** double-click it (no administrator rights needed). If **Windows protected your PC** appears: **More info → Run anyway**.
3. **Setup → Google Drive "PMB Backups" folder:** leave it empty and Setup finds it, or **Browse…** to the folder from B1 → **Next → Install**. Setup installs Python 3.12 if the computer has none (a few minutes).
4. **Setup → Finish:** leave **Open PMB Inventory Manager (copy) now** ticked → **Finish**. A black window says which backup it copied, and the browser opens `http://localhost:8586` (no password on the laptop).
   If **Windows Firewall** asks whether to allow Python, click **Cancel** (or allow only Private networks): the laptop copy is for this computer only and has no password.
5. To stop: close the black window.

With the zip kit instead: extract `PMBInventoryManager-vNN-Laptop-Windows.zip`, double-click **Install or Update (Laptop).bat**, and answer the questions in its window.

Every time after that: double-click the Desktop icon. It always takes the newest backup. To update: run the newer Setup.exe. To point at a different folder: run Setup again, or edit `%LOCALAPPDATA%\PMBInventoryManager\client_settings.cmd`. To remove it: **Settings → Apps → PMB Inventory Manager (laptop copy) → Uninstall**.

### B3. Mac

1. Install Python 3 from python.org, then in **Terminal**: `pip3 install openpyxl`
2. Get the program (Git or **github.com → Code → Download ZIP**), for example into your home folder as `pmb_inventory_manager`.
3. **TextEdit:** open `pmb_inventory_manager/mac/start_laptop_copy.sh` and set `DRIVE_BACKUPS=` to the PMB Backups folder (Finder → Google Drive → … → PMB Backups; drag the folder into Terminal to see its path).
4. **Terminal:** `bash ~/pmb_inventory_manager/mac/start_laptop_copy.sh`

### B4. Linux: install with the .run file

Google Drive has no official Linux app, so the backups come from either a folder that a sync tool keeps up to date (for example Insync, or GNOME Online Accounts), or straight from Google Drive with **rclone** (`sudo pacman -S rclone` / `sudo apt install rclone`, then `rclone config` → new remote, type **drive**, name it `gdrive`).

1. **Browser:** download `PMBInventoryManager-vNN-Linux.run`.
2. Start it, either:
   - **File manager → right-click it → Properties → Permissions → Allow executing file as program**, then double-click it (a terminal window opens for the questions), or
   - **Terminal:** `bash ~/Downloads/PMBInventoryManager-vNN-Linux.run` (no sudo).
3. **Installer → backups:** the folder it found, or type one: a folder such as `~/GoogleDrive/PMB Backups`, or an rclone remote such as `gdrive:PMB Backups` (same account) or `gdrive:Other computers/PMB-PC/PMB Backups`.
4. **Applications menu → PMB Inventory Manager (copy)**, or **Terminal:** `pmb-inventory-manager`. The browser opens `http://localhost:8586`. Ctrl+C stops it.

Files: program and Python environment in `~/.local/share/pmb-inventory-manager`, settings in `~/.config/pmb-inventory-manager/config`. To update: run the newer .run file. (The tar.gz kit holds the same `install.sh`: `tar xzf` it and run `bash …/install.sh`.)

---

## What is never put in GitHub

`.gitignore` keeps these out, and they must stay out:

| File | Why |
| --- | --- |
| `site_settings.cmd`, `client_settings.cmd` | One computer's folders and settings |
| `dist/` | The built kits |
| `master_beer.sqlite3`, `*.sqlite3`, backup copies, zips | Your sales, card and cost data; large and changes daily (the cloud sync backs them up) |
| `keg_password.txt` | The page password |
| `service_account.json` | Google key for the Sheet export |
| `*.log`, `csv_exports/`, downloaded `.xlsx` / `.csv` | Generated files |

If one of them is ever committed by mistake, deleting it later does not remove it from the history: tell whoever maintains the repository so it can be purged, and change the password or key.

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| `python` is not recognized | Run the kit again: it finds Python and saves its full path in the settings file |
| Installer: "running scripts is disabled on this system" | Start it with the **.bat** file, not the .ps1 (the .bat allows the script for that one run) |
| Installer: "Windows refused to create the task" | Send the red line to whoever maintains the program. Meanwhile import the tasks by hand (A2, last paragraph) |
| Windows SmartScreen: "Windows protected your PC" | **More info → Run anyway** (the installers aren't signed) |
| Setup.exe: "could not finish setting it up" | Open `C:\pmb_inventory_manager\install_log.txt` (laptop: `%LOCALAPPDATA%\PMBInventoryManager\install_log.txt`) in Notepad; the line starting **STOPPED:** says why. Run Setup again after fixing it |
| Linux: double-clicking the .run does nothing | Allow it to run as a program (B4 step 2), or run it from a Terminal with `bash` |
| The page doesn't open on PMB-PC | Read the last lines of `C:\PMB Reports\start_pmb_inventory_manager.log` |
| `git pull` says local changes would be overwritten | Someone edited a file in `C:\pmb_inventory_manager`. Copy your edits somewhere, then `git checkout -- .` and `git pull` again |
| Laptop: "Can't find the backup folder" | Is the cloud sync program (for example Google Drive) running and signed in? If the folder moved, run the laptop kit again (B2 step 4) |
| Laptop: "No master_beer-backup-*.sqlite3 files" | The cloud sync program hasn't downloaded the folder yet, or the path points one level too high/low |
| Linux: the menu still shows a calculator icon after installing | The menu keeps old icons cached: log out and back in (seen on Fedora) |
| Settings → Updates: "update check failed" | No internet, or GitHub was briefly unreachable: it tries again at the next start (laptop) or the next night (PMB computer). If it says it could not write a file, the program folder is not writable by the user that runs it |
| `update_failed.txt` next to the program | A new version would not start, so the previous one was put back automatically and that version is skipped. Send the file's lines and the start log to whoever maintains the program |
| `BrokenPipeError` lines in the terminal (v49-v51) | Harmless: a browser closed a connection before its answer was sent. v52 no longer prints them |

The user guide, when there is one, is `docs/PMB_Inventory_Manager_Guide.pdf` (the Help button on the page opens it).
