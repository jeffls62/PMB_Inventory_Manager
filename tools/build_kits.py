#!/usr/bin/env python3
"""Build the installation kits into dist/:

  PMBInventoryManager-vNN-PMB-Server-Windows.zip   the PMB computer (install, switch-over, update)
  PMBInventoryManager-vNN-Laptop-Windows.zip       a Windows laptop / office computer (copy of the data)
  PMBInventoryManager-vNN-Laptop-Linux.tar.gz      a Linux laptop / desktop (copy of the data)
  PMBInventoryManager-vNN-Linux.run                the same, as one self-installing file
  PMBInventoryManager-vNN-Demo-Data.zip            a year of made-up data to try it with (demo/; --no-demo skips it)
The Windows Setup.exe files are built by Inno Setup on GitHub (.github/workflows/build-kits.yml).

Run from anywhere:  python3 tools/build_kits.py
Each kit holds the installer, README.txt, VERSION and app/ (beer_manager.py and what it needs).
"""
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tarfile
import time
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")


def version():
    with open(os.path.join(ROOT, "beer_manager.py"), encoding="utf-8") as f:
        m = re.search(r'^APP_VERSION\s*=\s*"([^"]+)"', f.read(), re.M)
    if not m:
        sys.exit("APP_VERSION not found in beer_manager.py")
    return m.group(1)


GUIDE = "docs/PMB_Inventory_Manager_Guide.pdf"

KITS = {
    "PMB-Server-Windows": {
        "installer": ["installers/windows-server/Install or Update (PMB Server).bat",
                      "installers/windows-server/Install-PMBInventoryManager-Server.ps1"],
        "app": ["beer_manager.py", "CHANGELOG.md", "WHATS-NEW.md", "windows/start_pmb_inventory_manager.bat",
                "windows/Backup_PMB_DB_to_Google.bat", "windows/start_laptop_copy.bat",
                "windows/tasks/PMB_Inventory_Manager_Service.xml", "windows/tasks/PMB_Backup_to_Google_Drive.xml", GUIDE,
                "assets/keg.ico"],
        "readme": """PMB Inventory Manager {v} - kit for the PMB computer (PMB-PC, Windows)

Install, switch over from the old numbered files, or update:

1. File Explorer: right-click this zip -> Extract All... -> Extract.
2. File Explorer -> the extracted folder: double-click "Install or Update (PMB Server).bat".
3. Windows asks "Do you want to allow this app to make changes?": Yes.
4. Answer the questions (press Enter to keep each value in [brackets]).
   - Account the tasks run as: PourMyBev (no Windows password is needed).
5. At the end the page answers at http://PMB-PC:8586 .

What it changes: the program goes in C:\\pmb_inventory_manager; your database and
password stay in C:\\PMB Reports; both Task Scheduler tasks are (re)created.
Running it again from a newer kit is how you update. The guide is app\\{guide}.
""",
    },
    "Laptop-Windows": {
        "installer": ["installers/windows-client/Install or Update (Laptop).bat",
                      "installers/windows-client/Install-PMBInventoryManager-Client.ps1"],
        "app": ["beer_manager.py", "CHANGELOG.md", "WHATS-NEW.md", "windows/start_laptop_copy.bat", GUIDE, "assets/keg.ico"],
        "readme": """PMB Inventory Manager {v} - kit for a Windows laptop or office computer

Opens a COPY of last night's data from Google Drive (reports, month-end downloads).
Changes made on the laptop stay on the laptop; make real changes on PMB-PC.

Before you start: your cloud sync program (for example Google Drive for desktop) is installed, signed in, and shows the
"PMB Backups" folder (see INSTALL.md part B, or the guide: Working Away from the Venue).

1. File Explorer: right-click this zip -> Extract All... -> Extract.
2. File Explorer -> the extracted folder: double-click "Install or Update (Laptop).bat".
3. Answer the questions (press Enter to keep each value in [brackets]).
4. Desktop: double-click "PMB Inventory Manager (copy)".

Running it again from a newer kit is how you update. The guide is app\\{guide}.
""",
    },
    "Laptop-Linux": {
        "installer": ["installers/linux/install.sh"],
        "app": ["beer_manager.py", "CHANGELOG.md", "WHATS-NEW.md", GUIDE, "assets/keg-256.png"],
        "readme": """PMB Inventory Manager {v} - kit for a Linux laptop or desktop

Opens a COPY of last night's data (reports, month-end downloads). Changes made
here stay on this computer; make real changes on PMB-PC.

1. Terminal:  tar xzf PMBInventoryManager-{v}-Laptop-Linux.tar.gz
2. Terminal:  bash PMBInventoryManager-{v}-Laptop-Linux/install.sh
3. Answer the questions: the "PMB Backups" folder (synced from Google Drive),
   or an rclone remote such as  gdrive:PMB Backups
4. Menu -> PMB Inventory Manager (copy), or Terminal:  pmb-inventory-manager

No sudo needed; everything goes in your home folder. Running install.sh from a
newer kit is how you update. The guide is app/{guide}.
""",
    },
}


def read(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return f.read()


def kit_files(kit, v):
    """(path inside the kit, bytes, executable?)"""
    windows = kit["installer"][0].endswith(".bat")
    out = []
    for rel in kit["installer"]:
        if not os.path.exists(os.path.join(ROOT, rel)):   # the user guide is optional
            continue
        data = read(rel)
        if rel.endswith(".ps1"):  # Windows line endings, whatever Git checked out
            data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        out.append((os.path.basename(rel), data, rel.endswith(".sh")))
    for rel in kit["app"]:
        if not os.path.exists(os.path.join(ROOT, rel)):   # the user guide is optional
            continue
        out.append(("app/" + rel, read(rel), False))
    readme = kit["readme"].format(v=v, guide=GUIDE.replace("/", "\\") if windows else GUIDE)
    if windows:
        readme = readme.replace("\n", "\r\n")
    out.append(("README.txt", readme.encode("utf-8"), False))
    out.append(("VERSION", (v + "\n").encode(), False))
    return out


def build():
    v = version()
    os.makedirs(DIST, exist_ok=True)
    now = time.localtime()[:6]
    made = []
    for name, kit in KITS.items():
        top = f"PMBInventoryManager-{v}-{name}"
        files = kit_files(kit, v)
        if name.endswith("Linux"):
            path = os.path.join(DIST, top + ".tar.gz")
            with tarfile.open(path, "w:gz") as tar:
                for rel, data, exe in files:
                    ti = tarfile.TarInfo(f"{top}/{rel}")
                    ti.size, ti.mode, ti.mtime = len(data), 0o755 if exe else 0o644, time.time()
                    tar.addfile(ti, io.BytesIO(data))
        else:
            path = os.path.join(DIST, top + ".zip")
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
                for rel, data, _ in files:
                    z.writestr(zipfile.ZipInfo(f"{top}/{rel}", now), data, zipfile.ZIP_DEFLATED)
        made.append(path)
        if name.endswith("Linux"):  # the same kit as one self-installing file
            run = os.path.join(DIST, f"PMBInventoryManager-{v}-Linux.run")
            with open(run, "wb") as f:
                f.write(read("installers/linux/run_header.sh"))
                with open(path, "rb") as tgz:
                    f.write(tgz.read())
            os.chmod(run, 0o755)
            made.append(run)
            print(f"{os.path.relpath(run, ROOT)}  ({os.path.getsize(run) // 1024} KB, self-installing)")
        print(f"{os.path.relpath(path, ROOT)}  ({os.path.getsize(path) // 1024} KB, {len(files)} files)")
    return made


DEMO_README = r"""PMB Inventory Manager {v} - demo data
========================================
A year of MADE-UP data for a 30-tap self-pour wall (invented breweries and beers; no real business data),
for trying PMB Inventory Manager without a PourMyBev system. Made by demo/make_pmb_backups.py and
demo/build_demo_db.py in the project; the data ends on {end}.

What is in this folder
  PMB backup {night}.zip   the newest fake PourMyBev backup, zipped (data_raw.sqlite3 + config.sqlite3)
  PMB Backups\              the last {nights} nightly fake backups as folders
  Keg Deliveries\           every keg delivery as an invoice CSV file
  master_beer.sqlite3       a demo database with the whole year already imported

Three ways to use it (never on the PMB computer: these replace or mix with real data)
  A. The whole year, ready:  PMB Inventory Manager -> Backup / Offline Copy -> Restore a copy onto this
     machine -> choose master_beer.sqlite3 -> Restore. (Your current database is saved first.)
     Or from a terminal:  python beer_manager.py --db master_beer.sqlite3
  B. A first import, as at a new venue: in an empty copy of PMB Inventory Manager, import bar ->
     Choose File -> "PMB backup {night}.zip" -> Import Selected File. Then receive deliveries with
     Receive Keg Delivery -> Import a delivery CSV... (older pours show on the Unassigned Pours tab).
  C. Point the import bar at the backups folder:  python beer_manager.py --backup-dir "PMB Backups"

The user guide (Getting Started -> Trying It with Demo Data) explains more.
"""


def build_demo(v):
    """The demo data zip: run the demo scripts in a temporary folder and zip what they make."""
    tmp = tempfile.mkdtemp(prefix="pim-demo-kit-")
    try:
        data = os.path.join(tmp, "demo-data")
        subprocess.run([sys.executable, os.path.join(ROOT, "demo", "make_pmb_backups.py"), "--out", data], check=True)
        subprocess.run([sys.executable, os.path.join(ROOT, "demo", "build_demo_db.py"), "--data", data], check=True)
        nights = sorted(n for n in os.listdir(os.path.join(data, "PMB Backups")))
        newest = nights[-1]
        with open(os.path.join(data, "demo.json"), encoding="utf-8") as f:
            end = __import__("json").load(f)["end"]
        top = f"PMBInventoryManager-{v}-Demo-Data"
        path = os.path.join(DIST, top + ".zip")
        now = time.localtime()[:6]
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            readme = DEMO_README.format(v=v, end=end, night=newest, nights=len(nights)).replace("\n", "\r\n")
            z.writestr(zipfile.ZipInfo(f"{top}/README.txt", now), readme.encode("utf-8"), zipfile.ZIP_DEFLATED)
            inner = io.BytesIO()                           # the newest backup as its own zip, ready for Choose File
            with zipfile.ZipFile(inner, "w", zipfile.ZIP_DEFLATED) as b:
                for n in ("config.sqlite3", "data_raw.sqlite3"):
                    b.write(os.path.join(data, "PMB Backups", newest, n), n)
            z.writestr(zipfile.ZipInfo(f"{top}/PMB backup {newest}.zip", now), inner.getvalue(), zipfile.ZIP_STORED)
            for folder in ("PMB Backups", "Keg Deliveries"):
                for root, _, names in os.walk(os.path.join(data, folder)):
                    for n in sorted(names):
                        full = os.path.join(root, n)
                        z.write(full, f"{top}/{os.path.relpath(full, data)}")
            z.write(os.path.join(data, "master_beer.sqlite3"), f"{top}/master_beer.sqlite3")
        print(f"{os.path.relpath(path, ROOT)}  ({os.path.getsize(path) // 1024} KB, demo data to {end})")
        return path
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    made = build()
    if "--no-demo" not in sys.argv:
        build_demo(version())
