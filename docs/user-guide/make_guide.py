#!/usr/bin/env python3
"""Rebuilds the user guide in one go: made-up demo data, fresh screenshots, then the Word file and the PDF.

    python3 docs/user-guide/make_guide.py              everything
    python3 docs/user-guide/make_guide.py --text-only  keep the screenshots, rebuild the Word file and PDF

Steps:
  1. make_demo_data.py builds a database from invented breweries and beers (never real data) in a temporary
     folder named "PMB Reports".
  2. PMB Inventory Manager is started on it (on Linux, under the computer name PMB-PC, the example name the
     guide uses everywhere).
  3. screenshots.cjs (Node.js + Playwright) opens the page in Chromium and takes every screenshot.
  4. build.py writes docs/PMB_Inventory_Manager_Guide.docx and .pdf.

Needs: Python 3 with Pillow, Node.js with Playwright and its Chromium, LibreOffice and Poppler (pdftotext).
"""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENGINE = os.path.join(ROOT, "beer_manager.py")


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_engine(db, backups, port, log):
    cmd = [sys.executable, ENGINE, "--db", db, "--port", str(port), "--backup-dir", backups,
           "--no-auto-update", "--no-supervisor"]
    if sys.platform.startswith("linux") and shutil.which("unshare") and shutil.which("hostname"):
        # Show the example computer name PMB-PC instead of this computer's own name (needs permission
        # for a private host name; otherwise the real name is shown).
        probe = subprocess.run(["unshare", "-u", "sh", "-c", "hostname PMB-PC"], capture_output=True)
        if probe.returncode == 0:
            quoted = " ".join("'" + c.replace("'", "'\\''") + "'" for c in cmd)
            cmd = ["unshare", "-u", "sh", "-c", f"hostname PMB-PC && exec {quoted}"]
    proc = subprocess.Popen(cmd, cwd=os.path.dirname(db), stdout=log, stderr=subprocess.STDOUT)
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://localhost:{port}/api/version", timeout=2)
            return proc
        except Exception:
            time.sleep(0.5)
    proc.terminate()
    sys.exit("PMB Inventory Manager did not start; see the log in the temporary folder.")


def main():
    if "--text-only" not in sys.argv:
        work = os.path.join(tempfile.gettempdir(), "pim-guide")
        shutil.rmtree(work, ignore_errors=True)
        data = os.path.join(work, "PMB Reports")
        subprocess.run([sys.executable, os.path.join(HERE, "make_demo_data.py"), data], check=True)
        db = os.path.join(data, "master_beer.sqlite3")
        os.replace(os.path.join(data, "demo.sqlite3"), db)
        port = free_port()
        with open(os.path.join(work, "engine.log"), "w") as log:
            proc = start_engine(db, os.path.join(data, "backups"), port, log)
            try:
                os.makedirs(os.path.join(HERE, "screenshots"), exist_ok=True)
                subprocess.run(["node", os.path.join(HERE, "screenshots.cjs"), f"http://localhost:{port}/",
                                os.path.join(HERE, "screenshots")], check=True)
            finally:
                proc.terminate()
                proc.wait(10)
    subprocess.run([sys.executable, os.path.join(HERE, "build.py")], check=True)


if __name__ == "__main__":
    main()
