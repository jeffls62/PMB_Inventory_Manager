#!/usr/bin/env python3
"""
beer_manager.py  -  PMB Inventory Manager
=========================================
The version is in APP_VERSION and on the page heading; the history is in CHANGELOG.md. Versions before v1.0.0 were
numbered v12 ... v54 (private); the notes below and in the code that say "v54:", "v50:" etc. refer to those.

PMB Inventory Manager: standalone web page & SQLite pipeline for a PourMyBev self-pour tap wall (v1.0.0).

v1.0.0: First public release (MIT license), based on v54: business-specific details removed, updates off until
     an update channel is set (--update-channel), no built-in keg costs or distributors.
v54: New engine requests for the desktop app (Phase 5, docs/PHASE5_FEATURES.md): sales trends and busy times
     (/api/trends, opening hours setting), supplier costs and waste watch (/api/supplier_costs, /api/waste_watch,
     /api/dismiss_alert; alert levels; table alert_dismissals). The browser page and every figure are unchanged.
v53: The PMB computer checks its Task Scheduler tasks after starting and daily: a missing start-up task
     "PMB Inventory Manager Service" is re-created as Setup.exe makes it; a missing 2:00 am backup task is reported
     (Settings -> Updates). --no-task-repair turns it off.
v52: No error print-out when a browser closes a connection before its answer is sent (a tab closed or reloaded, or
     a laptop asleep while the page waited for changes).
v51: The log no longer prints a line for each routine /api/changes and /api/version request (every open page
     asks every 25 seconds); errors are still shown.
v50: Automatic updates from the public releases repository (UPDATE_CHANNEL / --update-channel, latest.json):
     the live system checks at 03:30 and installs a newer version (fingerprint check, trial start, database copy,
     previous program kept as beer_manager.prev.py; the supervisor puts it back if the new one does not start);
     laptop launchers run --update-now before starting; Settings -> Updates (check, install now, on/off).
v49: Ready for a second app (docs/ARCHITECTURE.md, phase 1); the page counts exactly as in v48. New requests:
     /api/version (engine, API and database schema versions; LIVE or LOCAL COPY) and /api/changes (every saved change -
     a swap, keg edit, delivery, import - gets a number, so other windows can update themselves). The database
     records its schema version (app_settings 'schema_version'). All requests are listed in docs/API.md.
     The page updates itself (tap wall and every tab) when something is saved on another computer or in another
     window, or after an import; it waits while someone is typing or has a window open.
     Fix: a brand-new database now gets every column on its first start (before, the tap wall and Month-End failed
     until the program was restarted once).
v48: Keg sizes that were wrong: (a) 'ran dry early' on Swap / in the keg editor sets a finished keg's size to what it
     poured (no false waste); (b) when an import sees PourMyBev's capacity for a line re-set, it keeps the keg (never a
     new keg) and offers 'Apply' to give the keg the new size; (c) a PMB level helper on the tap wall works out the %
     full to set on the PMB Wall from the ounces poured and a new capacity. Swap asks why the keg came off (empty / ran
     dry early / bad keg / old-stale / other; shown on Month-End). Freshness: days a keg stays good once tapped, per
     planning group (adjustable, and per product); tap-wall warnings (past freshness / may go stale first), Planning
     sizes kegs so they empty while fresh and learns from kegs swapped as stale.
v47: Planning tab: what sells best each season and what to buy for the next three seasons (expected oz per week,
     keg size, kegs, margins), with a written summary and an Excel download. Uses a new sales_history table (daily
     totals per product from every pour in each PourMyBev backup), which a purge never removes; styles and
     seasonals can be set per beer.
v46: The browser tab shows a half-barrel keg icon (the same keg the installers use for their shortcuts).
v45: Keg deliveries from a CSV file: Receive Keg Delivery -> CSV template / Import a delivery CSV, or drop the file in
     the 'Keg Deliveries' folder (inside --backup-to, or --deliveries-dir), checked every 2 minutes on the live system;
     the file moves to Imported (or Problems, with a note). All or nothing per file; the same file is never imported
     twice (delivery_imports table). Suggestion lists (Size, PLU, Vendor) always show every choice and highlight the
     first match as you type.
v44: A label next to the version on the page heading says whether this is the LIVE system (the PMB computer running
     the nightly import) or a LOCAL COPY (a laptop opening a backup copy: from which computer and when it was taken;
     changes stay on that computer). Daily backup copies (--backup-to) now record where and when they were taken.
     Help / Guide button: opens the user guide PDF (docs/ next to the program) in a new browser tab.
v43: Distributor credits on a keg (Edit keg -> Credit from the distributor: amount, date, note). Month-End shows the credit
     in the credit's month (Credits/$ column; book usage and Unaccounted go down by it); the keg's cost and earlier
     months are unchanged; the Kicked Keg Archive's net profit includes it.
v42: After "Import data now" in the Month-End download box, the box opens again whenever the month is still
     incomplete, including the current (still running) month, showing how far the data now runs, so a wrong backup
     is caught before anything downloads.
v41: Month-End downloads (Excel workbook / CSV) of a month whose data is incomplete open a box with the warning and three
     choices: Cancel, Import data now (POS folder list, a file or a backup folder; imports, recalculates, then downloads),
     or Export anyway.
v40: The app is named "PMB Inventory Manager" (page title, heading, startup message, Stop/Restart texts, --help).
v39: A tap whose keg is finished but still has a beer assigned in PourMyBev shows as OUT on the tap wall (red,
     counted in Low Taps and 'show only highlighted'), with when it ran out and whether a spare is in the cooler.
v38: Daily backup copy: --backup-to FOLDER saves a complete, checked copy of the database (dated file, written under a
     temporary name then renamed, last 30 kept) after each scheduled import, or daily at --backup-at without one.
v37: Settings 'beer lost per line each cleaning' (oz): each cleaning session on a line takes that much beer from the
     keg on it (cleaning waste on Month-End, keg levels, Cards by Day). Scheduled imports: --auto-import HH:MM imports
     the newest backup in --backup-dir every day while the portal runs; --sync latest and --import-only for scripts.
v36: Each tab's report scrolls in its own area with the parameter bar and column headings pinned at the top;
     Cards by Day shows staff/cleaning cards missing from PourMyBev's card list as 'Unnamed card ...1234'.
v35: 'Cards by Day' tab: pours per day for each named PourMyBev card (staff/admin, cleaning) with ounces, $ charged
     and beer cost, all customer cards on one line; totals per card for the range; CSV. New table staff_cards.
v34: Safer new-keg rule from PourMyBev levels: PourMyBev counts cleaning pours (mostly water) against its level,
     so staff reset drained levels. A level change is a new keg only if the portal's keg is >=80% sold+comped
     (>=60% when set to ~100%), or the line got a new date while a keg of that beer waits in the cooler.
v33: New keg of the SAME beer found from PourMyBev's keg level (Set Keg Levels 100% doesn't change the
     line's date): a level that went back up since the last import = new keg if the old one was mostly used
     (or the level was set to ~100%), otherwise a level correction (same keg). Re-dated lines are judged the same way.
v32: Import a PourMyBev backup FOLDER (the unzipped files PourMyBev writes) as well as a .zip: 'Import Folder'
     on the page picks a folder, the POS-folder list shows backup folders, and --sync accepts a folder.
v31: 'Pricing planner' download on the tap wall: an Excel what-if workbook built from current data that
     predicts weekly ounces, profit and keg life at prices you try, suggests prices, and models a happy hour.
v30: Typing in the tap wall's highlight boxes (% left / days) works normally - digits no longer appear
     in reverse order (the cursor stays where you type while the wall updates).
v29: A moved keg that ran out and was replaced on its new tap before the next import is still found: from
     its pours on the new tap's controller when PourMyBev never showed it there, and a Change Keg on the
     new tap after the move puts the next keg on (the moved keg is finished at that time).
v28: A keg moved to another tap while a new keg goes on its old line (Change Keg) in the same import is
     still found: also when the new keg is the same beer, and the move time is capped at the old line's
     Change Keg time so the new keg goes on tap.
v27: A tap whose line is cleared in PourMyBev (or whose keg was moved away in the portal) shows as empty
     on the tap wall instead of still showing the last beer's name.
v26: Kegs moved the PourMyBev way (Configure Valves, no Change Keg, so the line's tapping date doesn't
     change) are recognised too: the move time comes from the pours (first pour on the new tap, or
     right after the last pour of the keg it replaced).
v25: Move a keg to another tap (to group like beers together): the same keg keeps its cost, size and
     pours on both taps. Move button on the tap wall (swap two kegs, or finish the keg already there),
     Undo move, and imports recognise a keg moved in PourMyBev (more than 10% left = moved).
v24: Bottle handling: receive bottles by count (lots), fill a keg from bottles (size and cost from the
     bottles, oldest first), top up a keg from bottles, adjust/edit lots; bottle stock counts as Month-End
     inventory and pouring into a keg is a transfer, not a purchase. Deleting a bottle-filled keg returns them.
v23: A keg swapped in the portal and re-tapped in PourMyBev up to 24 hours later is treated as the
     same keg (no duplicate $0 keg); a PourMyBev re-tap more than a day later is still a new keg.
v22: Month-End no longer warns that a finished month is incomplete just because its last day had no
     pours; a month counts as complete once data from after it is imported. Months in progress get a
     note instead of a warning.
v21: Separate Brewery (who makes it, from PourMyBev) and Vendor (distributor we buy from) fields.
     New kegs created by an import get the distributor last used for that product (or the built-in list).
v20: The tap wall always opens with all 30 taps; "show only highlighted" is no longer remembered
     between visits, and a bar with "Show all 30 taps" appears whenever it is on.
v19: Create Keg / Add Historical Keg has a "Use a keg from the cooler" drop-down: it fills in that
     received keg's cost, size and details, and on save moves it out of the cooler (same keg number).
v18: Pours are split into paid, comp ($0 on staff/admin cards) and line cleaning ($0 on cleaning
     cards). Pour cost uses paid pours; comps and cleaning waste are their own cost lines. Cleaning
     pours count against kegs only if Settings says so (off by default). Happy-hour events are read
     from PourMyBev and their sales reported separately (revenue is always the price actually charged).
v17: PLU is optional when receiving ("PLU pending"). Imports fill it in from the POS once the keg is
     on tap, and put the matching cooler keg (same PLU, or a pending keg with a matching name) on tap
     instead of creating a $0 keg. Manual "use this cooler keg" merge. Default port 8586.
v16: Stop / Restart buttons on the page. Restart works from any browser (a built-in supervisor starts
     a fresh copy); Stop only from the computer running the portal unless --allow-remote-stop.
v15: Clean shutdown on Ctrl+C (waits for a running import), clear message if the port is busy,
     Windows hardening (read-only backup paths, console characters). Runs on Windows, macOS, Linux
     with Python 3.9+ and no required packages (optional: tzdata on Windows, openpyxl for Excel).
v14: Low-keg alerts on the tap wall: highlight kegs below a % left and/or running out within N days
     (14-day pour rate), with run-out date, spare-in-cooler check, and a run-out forecast CSV.
v13: Running on the PourMyBev machine: "Backup / Offline Copy" downloads a consistent database
     snapshot (and the program) to your laptop to run offline; Restore pushes a copy back with a
     safety check; --backup-dir lists the POS's backup zips for one-click import; --password;
     time-zone fallback for Windows.
v12: Month-End (EOM) report: BOM / purchases / sold / EOM inventory per keg, by category, with
     COGS, pour cost and unaccounted product; Excel (needs openpyxl) and CSV download, or --eom.
v11 added the "Data starts on" cutoff (purge older pours/kegs; imports skip them).
v10 added full keg correction tools:
- Edit ANY keg (in cooler, on tap, or kicked/historical): PLU, name, vendor, size, cost, tap,
  tapped/kicked times, notes. Neighbouring kegs on the same tap can shift with the edit.
- Add historical kegs (incl. one-click from the "Unassigned Pours" tab) so pours of products that
  have rotated off the wall get attributed to a tap + keg cost.
- Undo a mistaken swap ("Return to cooler") and delete bogus kegs.
- Daily sales and the kicked-keg archive are recomputed after every change, so reports always
  reflect the corrected keg data. Every correction is recorded in keg_edit_log.
- Pours are matched to kegs by POS controller (device) + PLU + time window, not just today's wall.

Earlier improvements:
1. Verbose Terminal Logging: Every step of backup ingestion, table auto-discovery, high-water mark,
   and daily summary upsert now prints clear log messages to your terminal so you always know
   what is happening.
2. Robust Zip Validation: Automatically checks if an uploaded backup is a valid zip archive or SQLite file
   and prints helpful error messages if an invalid placeholder file is selected.
3. Universal SQLite Compatibility & Full CRUD / Edit / Delete support for cooler inventory.
"""

from html import escape as _html_escape
import argparse
import base64
import collections
import urllib.request
import csv
import hashlib
import hmac
import io
import json
import math
import os
import re
import shutil
import socket
import statistics
import subprocess
import sqlite3
import sys
import tempfile
import threading
import time
from pathlib import Path
import traceback
import zipfile
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from http.server import ThreadingHTTPServer
try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None

try:
    import gspread
except ImportError:
    gspread = None

DB_PATH = "master_beer.sqlite3"
LOCAL_TZ_NAME = "America/New_York"   # POS stores UTC epochs; change with --tz


def _safe_tz(name):
    """ZoneInfo needs the tzdata package on Windows; fall back to this computer's local time."""
    try:
        return ZoneInfo(name) if ZoneInfo else None
    except Exception as e:
        print(f"[TZ WARNING] Time zone '{name}' is not available here ({e}). Using this computer's own clock "
              f"time zone instead. On Windows, fix with:  pip install tzdata")
        return None


LOCAL_TZ = _safe_tz(LOCAL_TZ_NAME)
PORT = 8586
APP_VERSION = "v1.0.2"
API_VERSION = 3          # v54 (Phase 5): /api/trends; v50: update requests added; v49: raised only when a request is added or an answer gains fields (never breaking; see docs/API.md)
SCHEMA_VERSION = 2       # v54 (Phase 5): alert_dismissals table; v49: database tables/columns this engine knows; stored in app_settings 'schema_version' (only goes up)
ENGINE_ID = f"{os.getpid()}-{int(time.time())}"   # changes at every start: clients then reload everything
BACKUP_DIR = None        # --backup-dir: folder where PourMyBev writes its backup zips
PORTAL_PASSWORD = None   # --password: require a password to open the portal
DEFAULT_SHEET_NAME = "Tap & PLU Transaction Tracker"
DEFAULT_CREDS_FILE = "service_account.json"

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sync_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    last_transaction_id INTEGER NOT NULL DEFAULT 0,
    last_sync_timestamp TEXT,
    last_backup_source TEXT,
    data_start_date TEXT
);

INSERT OR IGNORE INTO sync_state (id, last_transaction_id, last_sync_timestamp, last_backup_source)
VALUES (1, 0, NULL, NULL);

CREATE TABLE IF NOT EXISTS plu_catalog (
    plu TEXT PRIMARY KEY,
    name TEXT,
    vendor TEXT,
    category TEXT,
    retail_per_oz REAL
);

CREATE TABLE IF NOT EXISTS pour_log (
    card_id INTEGER NOT NULL,
    tst_start INTEGER NOT NULL,
    plu TEXT NOT NULL,
    device_id INTEGER,
    tap_number INTEGER NOT NULL DEFAULT 0,
    local_ts TEXT NOT NULL,
    volume_oz REAL NOT NULL,
    money REAL NOT NULL,
    card_type INTEGER,
    PRIMARY KEY (card_id, tst_start, plu)
);
CREATE INDEX IF NOT EXISTS idx_pour_log_ts ON pour_log (tst_start);

CREATE TABLE IF NOT EXISTS tap_line_config (
    tap_number INTEGER PRIMARY KEY CHECK (tap_number BETWEEN 1 AND 30),
    line_name TEXT NOT NULL UNIQUE,
    current_plu TEXT,
    beverage_name TEXT,
    category TEXT,
    vendor TEXT,
    default_keg_size_oz REAL,
    default_keg_cost REAL,
    retail_per_oz REAL,
    updated_at TEXT DEFAULT (DATETIME('now')),
    device_id INTEGER,
    line_num INTEGER,
    pmb_level REAL,             -- PourMyBev keg level (%) on this line at the last import
    pmb_level_size REAL,        -- PourMyBev keg size (oz) for this line at the last import
    pmb_level_asof TEXT         -- latest imported pour at that import
);

CREATE TABLE IF NOT EXISTS keg_inventory_active (
    keg_id INTEGER PRIMARY KEY AUTOINCREMENT,
    plu TEXT NOT NULL,
    beverage_name TEXT NOT NULL,
    category TEXT DEFAULT 'Beer',
    vendor TEXT,                -- brewery (who makes it; from PourMyBev)
    distributor TEXT,           -- vendor we bought it from (the distributor)
    source TEXT,                -- 'bottles' when the keg was filled from bottle stock
    size_oz REAL NOT NULL,
    keg_cost REAL NOT NULL,
    cost_per_oz REAL GENERATED ALWAYS AS (ROUND(keg_cost / NULLIF(size_oz, 0), 4)) STORED,
    retail_per_oz REAL DEFAULT 0.0,
    received_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'IN_COOLER' CHECK (status IN ('IN_COOLER', 'TAPPED')),
    tap_number INTEGER,
    tapped_at TEXT,
    notes TEXT
);

CREATE INDEX IF NOT EXISTS idx_active_keg_status ON keg_inventory_active (status, tap_number, plu);

CREATE TABLE IF NOT EXISTS tap_keg_ledger (
    ledger_id INTEGER PRIMARY KEY AUTOINCREMENT,
    keg_id INTEGER NOT NULL UNIQUE,
    tap_number INTEGER NOT NULL,
    line_name TEXT NOT NULL,
    plu TEXT NOT NULL,
    beverage_name TEXT NOT NULL,
    category TEXT,
    vendor TEXT,
    distributor TEXT,
    source TEXT,
    size_oz REAL NOT NULL,
    keg_cost REAL NOT NULL,
    cost_per_oz REAL NOT NULL,
    retail_per_oz REAL DEFAULT 0.0,
    received_date TEXT NOT NULL,
    tapped_at TEXT NOT NULL,
    kicked_at TEXT DEFAULT NULL,
    notes TEXT,
    pos_tapped_epoch INTEGER,
    credit_amount REAL DEFAULT 0,
    credit_date TEXT,
    credit_note TEXT
);

CREATE INDEX IF NOT EXISTS idx_ledger_window ON tap_keg_ledger (tap_number, plu, tapped_at, kicked_at);

CREATE TABLE IF NOT EXISTS daily_tap_sales (
    sale_date TEXT NOT NULL,
    tap_number INTEGER NOT NULL,
    line_name TEXT NOT NULL,
    plu TEXT NOT NULL,
    keg_id INTEGER NOT NULL DEFAULT 0,
    pour_count INTEGER NOT NULL DEFAULT 0,
    total_volume_oz REAL NOT NULL DEFAULT 0.0,
    gross_sales REAL NOT NULL DEFAULT 0.0,
    paid_pours INTEGER NOT NULL DEFAULT 0,
    paid_oz REAL NOT NULL DEFAULT 0.0,
    comp_pours INTEGER NOT NULL DEFAULT 0,
    comp_oz REAL NOT NULL DEFAULT 0.0,
    clean_pours INTEGER NOT NULL DEFAULT 0,
    clean_oz REAL NOT NULL DEFAULT 0.0,
    hh_pours INTEGER NOT NULL DEFAULT 0,
    hh_oz REAL NOT NULL DEFAULT 0.0,
    hh_sales REAL NOT NULL DEFAULT 0.0,
    PRIMARY KEY (sale_date, tap_number, plu, keg_id)
);

-- total_volume_oz = ounces that left the keg: paid + comp (+ cleaning when counted as waste).
-- clean_oz is always recorded, even when cleaning is not counted against kegs.

CREATE TABLE IF NOT EXISTS bottle_lots (
    lot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    plu TEXT,
    beverage_name TEXT NOT NULL,
    category TEXT DEFAULT 'Liquor',
    vendor TEXT,                -- brand / maker
    distributor TEXT,           -- who we bought it from
    bottle_oz REAL NOT NULL,
    bottle_cost REAL NOT NULL,
    qty_received REAL NOT NULL,
    qty_left REAL NOT NULL,
    received_date TEXT NOT NULL,
    notes TEXT
);

-- Bottles leaving a lot: kind 'fill' / 'top_up' (into keg_id) or 'adjust' (broken, count correction).
-- qty > 0 removes bottles from the lot; a negative 'adjust' adds bottles back.
CREATE TABLE IF NOT EXISTS bottle_moves (
    move_id INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_id INTEGER NOT NULL,
    keg_id INTEGER,
    qty REAL NOT NULL,
    kind TEXT NOT NULL,
    moved_at TEXT NOT NULL,
    notes TEXT
);

-- A keg moved from one tap to another while still in use: the same keg (cost, size, pours) on both
-- taps. tap_keg_ledger.tap_number is the tap it is on now (or ended on); its earlier taps come from here.
CREATE TABLE IF NOT EXISTS keg_moves (
    move_id INTEGER PRIMARY KEY AUTOINCREMENT,
    keg_id INTEGER NOT NULL,
    from_tap INTEGER NOT NULL,
    to_tap INTEGER NOT NULL,
    moved_at TEXT NOT NULL,
    batch TEXT,                 -- moves made together (a swap of two kegs) share a batch
    source TEXT,                -- 'portal' or 'import'
    notes TEXT
);
CREATE INDEX IF NOT EXISTS idx_keg_moves_keg ON keg_moves (keg_id, moved_at);

CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT
);

-- Named PourMyBev cards (staff/admin, cleaning, ...), refreshed from each backup's staff_cards list.
-- Pours keep their card_id in pour_log; cards not listed here are customer cards.
CREATE TABLE IF NOT EXISTS staff_cards (
    card_id INTEGER PRIMARY KEY,
    card_type INTEGER,
    card_name TEXT,
    card_creator TEXT,
    created TEXT,
    last_used TEXT
);

CREATE TABLE IF NOT EXISTS card_types (
    card_type INTEGER PRIMARY KEY,
    class TEXT NOT NULL DEFAULT 'comp',          -- what a $0 pour on this card type is: comp / cleaning
    auto_class TEXT,
    user_set INTEGER NOT NULL DEFAULT 0,
    staff_names TEXT,
    pours INTEGER, zero_pours INTEGER, oz REAL, zero_oz REAL
);

CREATE TABLE IF NOT EXISTS happy_hours (
    happy_id INTEGER PRIMARY KEY,
    name TEXT,
    start_ts TEXT,
    end_ts TEXT,
    price_level INTEGER,
    affected_plus TEXT
);

CREATE INDEX IF NOT EXISTS idx_daily_sales_date ON daily_tap_sales (sale_date, tap_number);
CREATE INDEX IF NOT EXISTS idx_daily_sales_keg ON daily_tap_sales (keg_id);

CREATE TABLE IF NOT EXISTS keg_performance_archive (
    keg_id INTEGER PRIMARY KEY,
    tap_number INTEGER NOT NULL,
    line_name TEXT NOT NULL,
    plu TEXT NOT NULL,
    beverage_name TEXT NOT NULL,
    category TEXT,
    vendor TEXT,
    received_date TEXT,
    tapped_at TEXT NOT NULL,
    kicked_at TEXT NOT NULL,
    days_on_tap REAL NOT NULL,
    size_oz REAL NOT NULL,
    poured_oz REAL NOT NULL,
    variance_oz REAL NOT NULL,
    yield_pct REAL NOT NULL,
    oz_per_day_velocity REAL NOT NULL,
    distributor TEXT,
    paid_oz REAL,
    comp_oz REAL,
    clean_oz REAL,
    keg_cost REAL NOT NULL,
    cost_per_oz REAL NOT NULL,
    cogs_poured REAL NOT NULL,
    gross_revenue REAL NOT NULL,
    net_profit_actual REAL NOT NULL,
    gross_margin_pct REAL
);

CREATE TABLE IF NOT EXISTS keg_edit_log (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    logged_at TEXT NOT NULL DEFAULT (DATETIME('now', 'localtime')),
    keg_id INTEGER,
    action TEXT NOT NULL,
    before_json TEXT,
    after_json TEXT
);

CREATE TABLE IF NOT EXISTS size_suggestions (
    sugg_id INTEGER PRIMARY KEY AUTOINCREMENT,
    keg_id INTEGER NOT NULL,
    tap_number INTEGER NOT NULL,
    keg_size REAL NOT NULL,         -- the keg's size in PMB Inventory Manager when the change was seen
    pmb_size REAL NOT NULL,         -- PourMyBev's new capacity for the line
    pmb_old_size REAL,
    found_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open'    -- open / applied / dismissed
);

CREATE TABLE IF NOT EXISTS sales_history (
    sale_date TEXT NOT NULL,
    plu TEXT NOT NULL,
    pours INTEGER NOT NULL,
    oz REAL NOT NULL,
    sales REAL NOT NULL,
    paid_oz REAL NOT NULL,
    PRIMARY KEY (sale_date, plu)
);

CREATE TABLE IF NOT EXISTS product_styles (
    plu TEXT PRIMARY KEY,
    style TEXT,
    seasonal TEXT,
    shelf_life_days REAL        -- v48: days a keg stays fresh once tapped (blank = its group's)
);

CREATE TABLE IF NOT EXISTS delivery_imports (
    import_id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name TEXT NOT NULL,
    file_sha1 TEXT NOT NULL,
    imported_at TEXT NOT NULL DEFAULT (DATETIME('now', 'localtime')),
    kegs INTEGER NOT NULL,
    keg_ids TEXT,
    source TEXT
);

-- v54 (Phase 5, waste watch): an alert someone dismissed, and how bad it was then; it comes back only if worse.
CREATE TABLE IF NOT EXISTS alert_dismissals (
    alert_key TEXT PRIMARY KEY,
    level REAL,
    dismissed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS unassigned_pour_runs (
    run_id INTEGER PRIMARY KEY,
    device_id INTEGER,
    plu TEXT NOT NULL,
    current_tap INTEGER NOT NULL DEFAULT 0,
    first_ts TEXT NOT NULL,
    last_ts TEXT NOT NULL,
    pour_count INTEGER NOT NULL,
    volume_oz REAL NOT NULL,
    money REAL NOT NULL
);

DROP VIEW IF EXISTS v_live_tap_status;
DROP VIEW IF EXISTS v_daily_profitability;
DROP VIEW IF EXISTS v_monthly_eom_summary;

CREATE VIEW IF NOT EXISTS v_live_tap_status AS
SELECT 
    c.tap_number,
    c.line_name,
    l.keg_id,
    COALESCE(l.plu, c.current_plu) AS plu,
    COALESCE(l.beverage_name, c.beverage_name) AS beverage_name,
    COALESCE(l.category, c.category) AS category,
    COALESCE(l.vendor, c.vendor) AS vendor,
    l.distributor AS distributor,
    l.received_date,
    l.tapped_at,
    ROUND(CASE WHEN (julianday('now') - julianday(l.tapped_at)) > 0.1 THEN (julianday('now') - julianday(l.tapped_at)) ELSE 0.1 END, 1) AS days_on_tap,
    l.size_oz AS initial_keg_oz,
    ROUND(COALESCE(SUM(d.total_volume_oz), 0), 1) AS poured_to_date_oz,
    ROUND(l.size_oz - COALESCE(SUM(d.total_volume_oz), 0), 1) AS est_remaining_oz,
    ROUND(((l.size_oz - COALESCE(SUM(d.total_volume_oz), 0)) / NULLIF(l.size_oz, 0)) * 100, 1) AS pct_remaining,
    ROUND(COALESCE(SUM(d.total_volume_oz), 0) / CASE WHEN (julianday('now') - julianday(l.tapped_at)) > 0.5 THEN (julianday('now') - julianday(l.tapped_at)) ELSE 0.5 END, 1) AS velocity_oz_per_day,
    ROUND(
        (l.size_oz - COALESCE(SUM(d.total_volume_oz), 0)) / 
        NULLIF(COALESCE(SUM(d.total_volume_oz), 0) / CASE WHEN (julianday('now') - julianday(l.tapped_at)) > 0.5 THEN (julianday('now') - julianday(l.tapped_at)) ELSE 0.5 END, 0),
        1
    ) AS est_days_until_kick,
    l.keg_cost,
    l.cost_per_oz,
    ROUND(COALESCE(SUM(d.gross_sales), 0), 2) AS revenue_to_date,
    ROUND(COALESCE(SUM(d.total_volume_oz), 0) * l.cost_per_oz, 2) AS cogs_to_date,
    ROUND(COALESCE(SUM(d.gross_sales), 0) - (COALESCE(SUM(d.total_volume_oz), 0) * l.cost_per_oz), 2) AS gross_profit_on_pours
FROM tap_line_config c
LEFT JOIN tap_keg_ledger l 
    ON c.tap_number = l.tap_number AND l.kicked_at IS NULL
LEFT JOIN daily_tap_sales d 
    ON l.keg_id = d.keg_id
GROUP BY c.tap_number, l.keg_id
ORDER BY c.tap_number ASC;

CREATE VIEW IF NOT EXISTS v_daily_profitability AS
SELECT
    x.*,
    ROUND(x.total_volume_oz * x.cost_per_oz, 2) AS daily_cogs,
    ROUND(x.paid_oz * x.cost_per_oz, 2) AS paid_cogs,
    ROUND(x.comp_oz * x.cost_per_oz, 2) AS comp_cost,
    ROUND(MAX(x.total_volume_oz - x.paid_oz - x.comp_oz, 0) * x.cost_per_oz, 2) AS cleaning_cost,
    ROUND(x.gross_sales - x.total_volume_oz * x.cost_per_oz, 2) AS daily_gross_profit,
    ROUND((x.gross_sales - x.total_volume_oz * x.cost_per_oz) / NULLIF(x.gross_sales, 0) * 100, 1) AS gross_margin_pct,
    ROUND(x.paid_oz * x.cost_per_oz / NULLIF(x.gross_sales, 0) * 100, 1) AS pour_cost_pct
FROM (
    SELECT
        d.sale_date,
        STRFTIME('%Y-%m', d.sale_date) AS sale_month,
        STRFTIME('%Y-W%W', d.sale_date) AS sale_week,
        d.tap_number,
        d.line_name,
        d.plu,
        d.keg_id,
        COALESCE(l.beverage_name, pc.name, 'PLU ' || d.plu) AS beverage_name,
        COALESCE(l.category, pc.category, 'Beer') AS category,
        COALESCE(l.vendor, pc.vendor, '') AS vendor,
        COALESCE(l.distributor, '') AS distributor,
        d.pour_count,
        d.total_volume_oz,
        d.paid_pours, d.paid_oz, d.comp_pours, d.comp_oz, d.clean_pours, d.clean_oz,
        d.hh_pours, d.hh_oz, d.hh_sales,
        COALESCE(l.cost_per_oz, CASE WHEN c.current_plu = d.plu THEN ROUND(c.default_keg_cost / NULLIF(c.default_keg_size_oz, 0), 4) END, 0) AS cost_per_oz,
        d.gross_sales
    FROM daily_tap_sales d
    LEFT JOIN tap_keg_ledger l ON d.keg_id = l.keg_id
    LEFT JOIN tap_line_config c ON d.tap_number = c.tap_number
    LEFT JOIN plu_catalog pc ON pc.plu = d.plu
    WHERE d.sale_date >= COALESCE((SELECT SUBSTR(data_start_date, 1, 10) FROM sync_state WHERE id = 1), '0000-00-00')
) x
ORDER BY x.sale_date DESC, x.tap_number ASC;

CREATE VIEW IF NOT EXISTS v_monthly_eom_summary AS
SELECT 
    sale_month,
    tap_number,
    line_name,
    plu,
    beverage_name,
    category,
    vendor AS brewery,
    distributor AS vendor_distributor,
    COUNT(DISTINCT keg_id) AS kegs_used_in_month,
    SUM(pour_count) AS monthly_pours,
    ROUND(SUM(total_volume_oz), 2) AS current_sold_oz,
    ROUND(SUM(daily_cogs) / NULLIF(SUM(total_volume_oz), 0), 4) AS avg_cost_per_oz,
    ROUND(SUM(daily_cogs), 2) AS monthly_cogs_dollars,
    ROUND(SUM(paid_oz), 2) AS paid_oz,
    ROUND(SUM(comp_oz), 2) AS comp_oz,
    ROUND(SUM(clean_oz), 2) AS cleaning_oz,
    ROUND(SUM(paid_cogs), 2) AS paid_cogs_dollars,
    ROUND(SUM(comp_cost), 2) AS comp_cost_dollars,
    ROUND(SUM(cleaning_cost), 2) AS cleaning_waste_dollars,
    ROUND(SUM(hh_sales), 2) AS happy_hour_sales_dollars,
    ROUND(SUM(paid_cogs) / NULLIF(SUM(gross_sales), 0) * 100, 1) AS pour_cost_pct,
    ROUND(SUM(gross_sales), 2) AS gross_retail_sold_dollars,
    ROUND(SUM(daily_gross_profit), 2) AS monthly_gross_profit_dollars,
    ROUND((SUM(daily_gross_profit) / NULLIF(SUM(gross_sales), 0)) * 100, 1) AS monthly_margin_pct
FROM v_daily_profitability
GROUP BY sale_month, tap_number, line_name, plu, beverage_name, category, vendor, distributor
ORDER BY sale_month DESC, tap_number ASC;
"""

INITIAL_30_TAPS = [
    # Optional hand-curated defaults, used only as a lookup (matched by beverage name): a keg of a beer
    # with no cost yet gets this cost (scaled to its size), and its distributor when none is known.
    # (tap, line name, PLU, beverage name, category, distributor, keg size oz, keg cost $, price per oz $)
    # Example: (1, "Line 1", "1001", "Example Lager", "Beer", "Example Distributor", 1984, 150.00, 0.5000),
]


MIGRATION_COLUMNS = [
    ("tap_keg_ledger", "credit_amount", "REAL DEFAULT 0"),   # v43: distributor credit on a keg
    ("tap_keg_ledger", "credit_date", "TEXT"),
    ("tap_keg_ledger", "credit_note", "TEXT"),
    ("tap_line_config", "pmb_level", "REAL"),
    ("tap_line_config", "pmb_level_size", "REAL"),
    ("tap_line_config", "pmb_level_asof", "TEXT"),
    ("tap_line_config", "device_id", "INTEGER"),
    ("tap_line_config", "line_num", "INTEGER"),
    ("tap_keg_ledger", "notes", "TEXT"),
    ("tap_keg_ledger", "pos_tapped_epoch", "INTEGER"),
    ("sync_state", "data_start_date", "TEXT"),
    ("plu_catalog", "pmb_style", "TEXT"),
    ("product_styles", "shelf_life_days", "REAL"),
    ("tap_keg_ledger", "kick_reason", "TEXT"),     # v48: why the keg came off: empty / ran_dry / bad / stale / other
    ("tap_keg_ledger", "kick_note", "TEXT"),      # v47: PourMyBev's style (from untappd), ABV % and IBU
    ("plu_catalog", "abv", "REAL"),
    ("plu_catalog", "ibu", "REAL"),
    ("daily_tap_sales", "paid_pours", "INTEGER NOT NULL DEFAULT 0"),
    ("daily_tap_sales", "paid_oz", "REAL NOT NULL DEFAULT 0.0"),
    ("daily_tap_sales", "comp_pours", "INTEGER NOT NULL DEFAULT 0"),
    ("daily_tap_sales", "comp_oz", "REAL NOT NULL DEFAULT 0.0"),
    ("daily_tap_sales", "clean_pours", "INTEGER NOT NULL DEFAULT 0"),
    ("daily_tap_sales", "clean_oz", "REAL NOT NULL DEFAULT 0.0"),
    ("daily_tap_sales", "hh_pours", "INTEGER NOT NULL DEFAULT 0"),
    ("daily_tap_sales", "hh_oz", "REAL NOT NULL DEFAULT 0.0"),
    ("daily_tap_sales", "hh_sales", "REAL NOT NULL DEFAULT 0.0"),
    ("keg_performance_archive", "paid_oz", "REAL"),
    ("keg_performance_archive", "comp_oz", "REAL"),
    ("keg_performance_archive", "clean_oz", "REAL"),
    ("keg_inventory_active", "distributor", "TEXT"),
    ("tap_keg_ledger", "distributor", "TEXT"),
    ("keg_performance_archive", "distributor", "TEXT"),
    ("keg_inventory_active", "source", "TEXT"),
    ("tap_keg_ledger", "source", "TEXT"),
]


def migrate_schema(conn):
    """Bring a database created by an older version up to date (safe to run every start)."""
    cur = conn.cursor()

    def add_missing_columns():
        for table, col, typ in MIGRATION_COLUMNS:
            cols = [r[1] for r in cur.execute(f"PRAGMA table_info({table})")]
            if cols and col not in cols:
                print(f"[MIGRATE] Adding column {table}.{col}")
                cur.execute(f"ALTER TABLE {table} ADD COLUMN {col} {typ}")
    add_missing_columns()
    cur.executescript(SCHEMA_SQL)   # creates any new tables / views
    add_missing_columns()           # v49: tables just created (a brand-new database) get the added columns too
    cur.execute("CREATE INDEX IF NOT EXISTS idx_pour_log_dev_plu ON pour_log (device_id, plu, local_ts)")
    # v49: the schema version only ever goes up, so a database opened by a newer engine keeps its higher number.
    row = cur.execute("SELECT value FROM app_settings WHERE key='schema_version'").fetchone()
    try:
        stored = int(row[0]) if row and row[0] is not None else 0
    except ValueError:
        stored = 0
    if stored < SCHEMA_VERSION:
        cur.execute("INSERT INTO app_settings (key, value) VALUES ('schema_version', ?) "
                    "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (str(SCHEMA_VERSION),))
    conn.commit()


def database_schema_version(conn) -> int:
    try:
        return int(get_setting(conn, "schema_version", 0))
    except (TypeError, ValueError):
        return 0


def default_distributor(conn, plu, brewery, name):
    """Best guess for who we buy a product from: last keg of the same PLU, else same brewery,
    else the built-in list. Empty when unknown."""
    for sql, arg in (
            ("SELECT distributor FROM (SELECT distributor, received_date, plu FROM tap_keg_ledger UNION ALL "
             "SELECT distributor, received_date, plu FROM keg_inventory_active) WHERE plu=? AND COALESCE(distributor,'')<>'' "
             "ORDER BY received_date DESC LIMIT 1", str(plu)),
            ("SELECT distributor FROM (SELECT distributor, received_date, vendor FROM tap_keg_ledger UNION ALL "
             "SELECT distributor, received_date, vendor FROM keg_inventory_active) WHERE vendor=? AND vendor<>'' "
             "AND COALESCE(distributor,'')<>'' ORDER BY received_date DESC LIMIT 1", brewery or "")):
        r = conn.execute(sql, (arg,)).fetchone()
        if r and r[0]:
            return r[0]
    n = _norm(name)
    for _, _, _, bev, _, vendor, _, _, _ in INITIAL_30_TAPS:
        b = _norm(bev)
        if n and b and (b in n or n in b):
            return vendor
    return ""


def init_database(db_path: str = DB_PATH, seed_initial_taps: bool = True):
    print(f"[INIT] Initializing database at {db_path}...")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    migrate_schema(conn)

    if seed_initial_taps:
        # Empty placeholder lines only. The real wall (PLUs, keg sizes, tap dates) is loaded from the
        # POS backup's config.sqlite3 on the first import; INITIAL_30_TAPS is only used as a cost lookup.
        cur.executemany(
            "INSERT OR IGNORE INTO tap_line_config (tap_number, line_name) VALUES (?, ?);",
            [(n, f"Line {n}") for n in range(1, 31)],
        )

    conn.commit()
    conn.close()
    print("[INIT] Database initialization complete.")


def ensure_database_ready(db_path: str = DB_PATH):
    need_init = True
    if os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tap_line_config';")
            if cur.fetchone():
                cur.execute("SELECT COUNT(*) FROM tap_line_config;")
                if cur.fetchone()[0] > 0:
                    need_init = False
            conn.close()
        except Exception:
            need_init = True

    if need_init:
        init_database(db_path, seed_initial_taps=True)
    else:
        conn = sqlite3.connect(db_path)
        migrate_schema(conn)
        conn.close()


def receive_keg(
    db_path: str,
    plu: str,
    beverage_name: str,
    size_oz: float,
    keg_cost: float,
    vendor: str = "",
    category: str = "Beer",
    retail_per_oz: float = 0.0,
    received_date: str = None,
    quantity: int = 1,
    notes: str = "",
    distributor: str = "",
):
    received_date = received_date or datetime.now().strftime("%Y-%m-%d")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    created_ids = []
    for _ in range(quantity):
        cur.execute(
            """
            INSERT INTO keg_inventory_active (
                plu, beverage_name, category, vendor, distributor, size_oz, keg_cost,
                retail_per_oz, received_date, status, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'IN_COOLER', ?);
            """,
            (plu, beverage_name, category, vendor, distributor, size_oz, keg_cost, retail_per_oz, received_date, notes),
        )
        created_ids.append(cur.lastrowid)
    conn.commit()
    conn.close()
    print(f"[RECEIVE] Added {quantity}x '{beverage_name}' (PLU {plu}, {size_oz} oz @ ${keg_cost:.2f}) to cooler.")
    return created_ids


def update_keg(
    db_path: str,
    keg_id: int,
    plu: str,
    beverage_name: str,
    size_oz: float,
    keg_cost: float,
    vendor: str = "",
    category: str = "Beer",
    retail_per_oz: float = 0.0,
    received_date: str = None,
    notes: str = None,
    distributor: str = None
):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE keg_inventory_active
        SET plu = ?, beverage_name = ?, category = ?, vendor = ?, distributor = COALESCE(?, distributor),
            size_oz = ?, keg_cost = ?, retail_per_oz = ?,
            received_date = COALESCE(NULLIF(?, ''), received_date), notes = COALESCE(?, notes)
        WHERE keg_id = ? AND status = 'IN_COOLER';
        """,
        (plu, beverage_name, category, vendor, distributor, size_oz, keg_cost, retail_per_oz, received_date, notes, keg_id)
    )
    if cur.rowcount == 0:
        conn.close()
        raise ValueError(f"Cooler keg #{keg_id} not found (it may already be tapped - edit it from the ledger instead).")
    log_edit(conn, keg_id, "edit_cooler", None, {"plu": plu, "beverage_name": beverage_name, "size_oz": size_oz,
                                                 "keg_cost": keg_cost, "received_date": received_date})
    conn.commit()
    conn.close()
    print(f"[UPDATE] Updated cooler keg #{keg_id} ('{beverage_name}').")


def delete_cooler_keg(db_path: str, keg_id: int):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("DELETE FROM keg_inventory_active WHERE keg_id = ? AND status = 'IN_COOLER';", (keg_id,))
    if cur.rowcount:
        returned = return_bottles_for_keg(conn, keg_id)
        log_edit(conn, keg_id, "delete_cooler", None, {"bottles_returned": returned} if returned else None)
    conn.commit()
    conn.close()
    print(f"[DELETE] Voided/deleted cooler keg #{keg_id}.")


# ---------------------------------------------------------------------------
# Bottles (e.g. margarita mix poured into custom kegs)
# ---------------------------------------------------------------------------
BOTTLE_SIZES_OZ = {"1.75 L": 59.2, "1 L": 33.8, "750 mL": 25.4, "375 mL": 12.7}


def _lot_match_sql(plu, name):
    """Lots of the same product: same PLU when one is given, else same name among PLU-less lots."""
    plu = str(plu or "").strip()
    if plu:
        return "TRIM(COALESCE(plu,''))=?", (plu,)
    return "TRIM(COALESCE(plu,''))='' AND LOWER(TRIM(beverage_name))=LOWER(TRIM(?))", (name or "",)


def take_bottles(conn, plu, name, bottles, keg_id, kind, when):
    """Take bottles from stock, oldest lot first. Returns (oz, cost, [(lot_id, qty)])."""
    bottles = float(bottles)
    if bottles <= 0:
        raise ValueError("Number of bottles must be more than 0.")
    where, args = _lot_match_sql(plu, name)
    lots = conn.execute(f"SELECT lot_id, qty_left, bottle_oz, bottle_cost FROM bottle_lots WHERE {where} AND qty_left > 0 "
                        f"ORDER BY received_date, lot_id", args).fetchall()
    have = sum(l[1] for l in lots)
    if have + 1e-9 < bottles:
        raise ValueError(f"Only {have:g} bottle(s) of {name or 'PLU ' + str(plu)} in stock; receive the bottles first.")
    need, oz, cost, used = bottles, 0.0, 0.0, []
    for lot_id, left, b_oz, b_cost in lots:
        if need <= 1e-9:
            break
        take = min(left, need)
        conn.execute("UPDATE bottle_lots SET qty_left = qty_left - ? WHERE lot_id=?", (take, lot_id))
        conn.execute("INSERT INTO bottle_moves (lot_id, keg_id, qty, kind, moved_at) VALUES (?,?,?,?,?)",
                     (lot_id, keg_id, take, kind, when))
        oz += take * b_oz
        cost += take * b_cost
        used.append((lot_id, take))
        need -= take
    return round(oz, 2), round(cost, 2), used


def return_bottles_for_keg(conn, keg_id):
    """Put the bottles used to fill or top up a deleted keg back into stock. Returns bottles returned."""
    moves = conn.execute("SELECT move_id, lot_id, qty FROM bottle_moves WHERE keg_id=? AND kind IN ('fill','top_up')",
                         (keg_id,)).fetchall()
    for move_id, lot_id, qty in moves:
        conn.execute("UPDATE bottle_lots SET qty_left = qty_left + ? WHERE lot_id=?", (qty, lot_id))
        conn.execute("DELETE FROM bottle_moves WHERE move_id=?", (move_id,))
    return round(sum(m[2] for m in moves), 3)


def save_bottle_lot(db_path, body):
    """Receive bottles (new lot) or correct a lot that was entered wrong."""
    name = str(body.get("beverage_name") or "").strip()
    if not name:
        raise ValueError("Product name is required.")
    b_oz = float(body.get("bottle_oz") or 0)
    if b_oz <= 0:
        raise ValueError("Bottle size (oz) must be more than 0.")
    qty = float(body.get("qty_received") or 0)
    if qty <= 0:
        raise ValueError("Number of bottles must be more than 0.")
    if body.get("total_cost") not in (None, "") and body.get("bottle_cost") in (None, ""):
        b_cost = float(body["total_cost"]) / qty
    else:
        b_cost = float(body.get("bottle_cost") or 0)
    if b_cost < 0:
        raise ValueError("Bottle cost cannot be negative.")
    recv = (norm_ts(body.get("received_date"), "Received date", allow_blank=True)
            or datetime.now().strftime("%Y-%m-%d %H:%M:%S"))[:10]
    fields = {"plu": str(body.get("plu") or "").strip(), "beverage_name": name,
              "category": str(body.get("category") or "Liquor"), "vendor": str(body.get("vendor") or ""),
              "distributor": str(body.get("distributor") or "").strip(), "bottle_oz": round(b_oz, 2),
              "bottle_cost": round(b_cost, 4), "received_date": recv, "notes": str(body.get("notes") or "")}
    conn = sqlite3.connect(db_path)
    try:
        lot_id = int(body["lot_id"]) if str(body.get("lot_id") or "").strip() else None
        if lot_id:
            old = conn.execute("SELECT qty_received, qty_left FROM bottle_lots WHERE lot_id=?", (lot_id,)).fetchone()
            if not old:
                raise ValueError(f"Bottle lot #{lot_id} not found.")
            new_left = old[1] + (qty - old[0])
            if new_left < -1e-9:
                raise ValueError(f"{old[0] - old[1]:g} bottle(s) of this lot were already used; it can't be less than that.")
            conn.execute(f"UPDATE bottle_lots SET {', '.join(k + '=?' for k in fields)}, qty_received=?, qty_left=? "
                         f"WHERE lot_id=?", list(fields.values()) + [qty, round(new_left, 3), lot_id])
            log_edit(conn, None, "edit_bottle_lot", {"lot_id": lot_id, "qty_received": old[0]}, dict(fields, qty_received=qty))
        else:
            cur = conn.execute(f"INSERT INTO bottle_lots ({', '.join(fields)}, qty_received, qty_left) "
                               f"VALUES ({', '.join('?' * (len(fields) + 2))})", list(fields.values()) + [qty, qty])
            lot_id = cur.lastrowid
            log_edit(conn, None, "receive_bottles", None, dict(fields, lot_id=lot_id, qty_received=qty))
        conn.commit()
        print(f"[BOTTLES] Lot #{lot_id}: {qty:g} x {fields['beverage_name']} ({b_oz:g} oz @ ${b_cost:.2f}).")
        return lot_id
    finally:
        conn.close()


def adjust_bottle_lot(db_path, lot_id, bottles_left, reason):
    """Broken bottle, spill or count correction: set how many bottles are really left."""
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute("SELECT qty_left FROM bottle_lots WHERE lot_id=?", (int(lot_id),)).fetchone()
        if not row:
            raise ValueError(f"Bottle lot #{lot_id} not found.")
        left = float(bottles_left)
        if left < 0:
            raise ValueError("Bottles left cannot be negative.")
        removed = row[0] - left
        conn.execute("UPDATE bottle_lots SET qty_left=? WHERE lot_id=?", (left, int(lot_id)))
        conn.execute("INSERT INTO bottle_moves (lot_id, keg_id, qty, kind, moved_at, notes) VALUES (?,?,?,?,?,?)",
                     (int(lot_id), None, removed, "adjust", datetime.now().strftime("%Y-%m-%d %H:%M:%S"), reason or ""))
        log_edit(conn, None, "adjust_bottles", {"lot_id": int(lot_id), "bottles_left": row[0]},
                 {"bottles_left": left, "reason": reason or ""})
        conn.commit()
        return f"Lot #{lot_id}: {left:g} bottle(s) left ({-removed:+g})."
    finally:
        conn.close()


def delete_bottle_lot(db_path, lot_id):
    conn = sqlite3.connect(db_path)
    try:
        used = conn.execute("SELECT COUNT(*) FROM bottle_moves WHERE lot_id=?", (int(lot_id),)).fetchone()[0]
        if used:
            raise ValueError("Bottles from this lot were already used or adjusted, so it can't be deleted. "
                             "Use Adjust to set the bottles left instead.")
        conn.execute("DELETE FROM bottle_lots WHERE lot_id=?", (int(lot_id),))
        log_edit(conn, None, "delete_bottle_lot", {"lot_id": int(lot_id)}, None)
        conn.commit()
        return f"Bottle lot #{lot_id} deleted."
    finally:
        conn.close()


def fill_keg_from_bottles(db_path, body):
    """Pour bottles into a (custom) keg: creates a cooler keg whose size and cost are the bottles',
    takes the bottles out of stock, and optionally puts the keg on a tap straight away."""
    plu, name = str(body.get("plu") or "").strip(), str(body.get("beverage_name") or "").strip()
    bottles = float(body.get("bottles") or 0)
    when = norm_ts(body.get("filled_at"), "Fill time", allow_blank=True) or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(db_path)
    try:
        where, args = _lot_match_sql(plu, name)
        lot = conn.execute(f"SELECT beverage_name, category, vendor, distributor FROM bottle_lots WHERE {where} "
                           f"ORDER BY received_date, lot_id LIMIT 1", args).fetchone()
        if not lot:
            raise ValueError("No bottles of that product have been received.")
        retail = conn.execute("SELECT retail_per_oz FROM plu_catalog WHERE plu=?", (plu,)).fetchone() if plu else None
        cur = conn.execute(
            """INSERT INTO keg_inventory_active (plu, beverage_name, category, vendor, distributor, size_oz, keg_cost,
                   retail_per_oz, received_date, status, notes, source) VALUES (?,?,?,?,?,1,0,?,?, 'IN_COOLER', ?, 'bottles')""",
            (plu, str(body.get("keg_name") or "").strip() or lot[0], lot[1] or "Liquor", lot[2] or "", lot[3] or "",
             (retail[0] if retail else 0) or 0, when[:10], ""))
        keg_id = cur.lastrowid
        oz, cost, used = take_bottles(conn, plu, name, bottles, keg_id, "fill", when)
        note = f"Filled from {bottles:g} bottle(s) on {when[:16]}" + (f" | {body['notes']}" if body.get("notes") else "")
        conn.execute("UPDATE keg_inventory_active SET size_oz=?, keg_cost=?, notes=? WHERE keg_id=?", (oz, cost, note, keg_id))
        log_edit(conn, keg_id, "fill_from_bottles", None, {"plu": plu, "bottles": bottles, "size_oz": oz, "keg_cost": cost,
                                                           "lots": used})
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    msg = f"Keg #{keg_id} filled from {bottles:g} bottle(s): {oz:g} oz, ${cost:.2f}."
    if str(body.get("tap_number") or "").strip():
        tap_keg(db_path, int(body["tap_number"]), keg_id, tapped_at=body.get("tapped_at") or when)
        msg += f" It is now on tap {body['tap_number']}."
    else:
        msg += " It is in the cooler: re-tap the line in PourMyBev and the next import puts it on tap."
    print(f"[BOTTLES] {msg}")
    return keg_id, msg


def set_keg_credit(db_path, keg_id, body):
    """v43: record (or clear, with amount 0) a distributor credit on a keg in the ledger, e.g. for a bad keg."""
    keg_id = int(keg_id)
    try:
        amount = round(float(body.get("credit_amount") or 0), 2)
    except (TypeError, ValueError):
        raise ValueError("Credit amount must be a number.")
    if amount < 0:
        raise ValueError("Enter the credit as a positive amount.")
    cdate = (body.get("credit_date") or "").strip()[:10]
    note = (body.get("credit_note") or "").strip()
    if amount:
        try:
            datetime.strptime(cdate, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Credit date is required (the date on the credit memo).")
    else:
        cdate, note = None, None
    conn = sqlite3.connect(db_path)
    try:
        r = conn.execute("SELECT keg_cost, credit_amount, credit_date, credit_note FROM tap_keg_ledger WHERE keg_id=?",
                         (keg_id,)).fetchone()
        if not r:
            raise ValueError(f"Keg #{keg_id} is not in the ledger (credits are for kegs that have been on a tap).")
        if amount > (r[0] or 0) + 0.005:
            raise ValueError(f"The credit (${amount:.2f}) is more than the keg's cost (${r[0] or 0:.2f}).")
        conn.execute("UPDATE tap_keg_ledger SET credit_amount=?, credit_date=?, credit_note=? WHERE keg_id=?",
                     (amount, cdate, note, keg_id))
        log_edit(conn, keg_id, "keg_credit", {"credit_amount": r[1] or 0, "credit_date": r[2], "credit_note": r[3]},
                 {"credit_amount": amount, "credit_date": cdate, "credit_note": note})
        conn.commit()
        rebuild_archive(conn)
        conn.commit()
        return (f"Keg #{keg_id}: credit ${amount:.2f} dated {cdate} saved." if amount
                else f"Keg #{keg_id}: credit removed.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


KICK_REASONS = {"empty": "Empty (normal)", "ran_dry": "Ran dry early - it held less (no waste)",
                "bad": "Bad keg - distributor credit expected", "stale": "Old / stale - spoiled",
                "other": "Other"}
# v48: days a keg stays good once tapped, per planning group (starting points from common draft guidance; change
# them on the Planning tab, or per product). They drive the freshness warnings and the keg sizes Planning suggests.
FRESHNESS_DEFAULTS = {"Light lager / easy-drinking": 90, "IPA / pale ale": 45, "Wheat / fruit beer": 60,
                      "Dark / malty / seasonal": 90, "Cider / seltzer": 90, "Margaritas": 180, "Wine": 60,
                      "Non-alcoholic": 30, "Other": 60}


def freshness_defaults(conn):
    out = dict(FRESHNESS_DEFAULTS)
    try:
        saved = json.loads(get_setting(conn, "freshness_days", "{}") or "{}")
        out.update({k: float(v) for k, v in saved.items() if k in out and float(v) > 0})
    except (ValueError, TypeError):
        pass
    return out


def product_freshness(conn):
    """plu -> {"group", "days", "from"}: a product's own freshness life if set on the Planning tab, else its group's."""
    defaults = freshness_defaults(conn)
    saved = {str(p): (st, se, d) for p, st, se, d in conn.execute("SELECT plu, style, seasonal, shelf_life_days FROM product_styles")}
    out = {}
    for plu, name, cat, pst in conn.execute("SELECT plu, name, category, pmb_style FROM plu_catalog"):
        sv = saved.get(str(plu))
        group = product_style(name, cat, (sv[0], sv[1]) if sv else None, pst)
        own = sv[2] if sv and sv[2] else None
        if not own and re.search(r"root beer|soda", (name or "").lower()):
            out[str(plu)] = {"group": group, "days": 120.0, "from": "soda"}       # sodas keep far longer than cold brew
            continue
        out[str(plu)] = {"group": group, "days": float(own or defaults.get(group, 60)), "from": "product" if own else "group"}
    return out


def keg_poured_oz(conn, keg_id):
    """Ounces that have left a keg so far, as PMB Inventory Manager counts them (paid + comp, plus cleaning loss)."""
    return conn.execute("SELECT COALESCE(SUM(total_volume_oz), 0) FROM daily_tap_sales WHERE keg_id=?", (keg_id,)).fetchone()[0]


def set_keg_size(db_path, keg_id, new_size, action, why=""):
    """v48: change a keg's size (oz). Its cost stays the same, so its cost per oz = cost / new size; daily sales,
    the archive and Month-End follow. Used for 'ran dry early' (size = what was poured) and for applying the
    capacity set on the PMB Wall when the keg held more than recorded."""
    new_size = round(float(new_size), 1)
    if new_size <= 0:
        raise ValueError("The size must be more than 0 oz.")
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute("SELECT size_oz, keg_cost, cost_per_oz FROM tap_keg_ledger WHERE keg_id=?", (keg_id,)).fetchone()
        in_ledger = row is not None
        if not in_ledger:
            row = conn.execute("SELECT size_oz, keg_cost, cost_per_oz FROM keg_inventory_active WHERE keg_id=?", (keg_id,)).fetchone()
        if not row:
            raise ValueError(f"Keg #{keg_id} not found.")
        old_size, cost, old_cpo = row
        cpo = round((cost or 0) / new_size, 4)
        if in_ledger:
            conn.execute("UPDATE tap_keg_ledger SET size_oz=?, cost_per_oz=? WHERE keg_id=?", (new_size, cpo, keg_id))
        conn.execute("UPDATE keg_inventory_active SET size_oz=? WHERE keg_id=?", (new_size, keg_id))
        log_edit(conn, keg_id, action, {"size_oz": old_size, "cost_per_oz": old_cpo},
                 {"size_oz": new_size, "cost_per_oz": cpo, "why": why})
        conn.execute("UPDATE size_suggestions SET status='applied' WHERE keg_id=? AND status='open'", (keg_id,))
        conn.commit()
        recompute_all(conn)
    finally:
        conn.close()
    return old_size, new_size


def keg_ran_dry(db_path, keg_id):
    """v48: a finished keg ran dry before its recorded size (it held less; no waste): set its size to what was poured."""
    conn = sqlite3.connect(db_path)
    try:
        r = conn.execute("SELECT size_oz, kicked_at, COALESCE(credit_amount, 0) FROM tap_keg_ledger WHERE keg_id=?",
                         (keg_id,)).fetchone()
        if not r:
            raise ValueError(f"Keg #{keg_id} is not in the ledger.")
        if not r[1]:
            raise ValueError(f"Keg #{keg_id} is still on tap - this is for a keg that has come off.")
        if r[2]:
            raise ValueError(f"Keg #{keg_id} has a distributor credit, so it was a bad keg: the beer left in it was lost "
                             "(waste, offset by the credit) - its size is not changed.")
        poured = keg_poured_oz(conn, keg_id)
        conn.execute("UPDATE tap_keg_ledger SET kick_reason='ran_dry' WHERE keg_id=?", (keg_id,))
        conn.commit()
    finally:
        conn.close()
    if poured <= 0:
        raise ValueError(f"Keg #{keg_id} has no pours recorded.")
    if poured >= r[0] - 0.5:
        return None
    return set_keg_size(db_path, keg_id, poured, "ran_dry_early",
                        f"ran dry before its recorded {r[0]:g} oz; it held {poured:.1f} oz (no waste)")


def set_kick_reason(db_path, keg_id, reason, note=""):
    """v48: record why a keg came off the tap (shown on Month-End next to its unaccounted beer; used by Planning)."""
    if reason not in KICK_REASONS:
        raise ValueError("Unknown reason.")
    conn = sqlite3.connect(db_path)
    try:
        r = conn.execute("SELECT kick_reason, kick_note, notes FROM tap_keg_ledger WHERE keg_id=?", (keg_id,)).fetchone()
        if not r:
            raise ValueError(f"Keg #{keg_id} is not in the ledger.")
        notes = r[2] or ""
        if reason == "bad" and "credit expected" not in notes.lower():
            notes = ("Bad keg - distributor credit expected" + (f" | {notes}" if notes else ""))
        conn.execute("UPDATE tap_keg_ledger SET kick_reason=?, kick_note=?, notes=? WHERE keg_id=?",
                     (reason, (note or "").strip() or None, notes, keg_id))
        log_edit(conn, keg_id, "came_off", {"reason": r[0], "note": r[1]}, {"reason": reason, "note": note})
        conn.commit()
    finally:
        conn.close()


def top_up_keg_from_bottles(db_path, keg_id, body):
    """Add bottles to a keg that is on tap (or in the cooler): its size and cost grow by the bottles'."""
    keg_id = int(keg_id)
    when = norm_ts(body.get("filled_at"), "Top-up time", allow_blank=True) or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(db_path)
    try:
        led = _ledger_row(conn, keg_id)
        cool = conn.execute("SELECT plu, beverage_name, size_oz, keg_cost FROM keg_inventory_active WHERE keg_id=? "
                            "AND status='IN_COOLER'", (keg_id,)).fetchone()
        if led and led["kicked_at"]:
            raise ValueError(f"Keg #{keg_id} is already finished; top up the keg on tap instead.")
        if not led and not cool:
            raise ValueError(f"Keg #{keg_id} not found.")
        plu = str(body.get("plu") if body.get("plu") is not None else (led or {}).get("plu") or (cool[0] if cool else ""))
        name = body.get("beverage_name") or (led["beverage_name"] if led else cool[1])
        oz, cost, used = take_bottles(conn, plu, name, body.get("bottles"), keg_id, "top_up", when)
        note = f"Topped up {float(body.get('bottles')):g} bottle(s) ({oz:g} oz, ${cost:.2f}) on {when[:16]}"
        if led:
            size, total = led["size_oz"] + oz, led["keg_cost"] + cost
            conn.execute("UPDATE tap_keg_ledger SET size_oz=?, keg_cost=?, cost_per_oz=?, "
                         "notes=TRIM(COALESCE(notes,'') || ' | ' || ?, ' |') WHERE keg_id=?",
                         (round(size, 2), round(total, 2), round(total / size, 4), note, keg_id))
        conn.execute("UPDATE keg_inventory_active SET size_oz=size_oz+?, keg_cost=keg_cost+?, "
                     "notes=TRIM(COALESCE(notes,'') || ' | ' || ?, ' |') WHERE keg_id=?", (oz, cost, note, keg_id))
        log_edit(conn, keg_id, "top_up_from_bottles", None, {"bottles": float(body.get("bottles")), "oz": oz,
                                                             "cost": cost, "lots": used})
        conn.commit()
        recompute_all(conn)
        return f"Keg #{keg_id} topped up with {oz:g} oz (${cost:.2f})."
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def bottle_stock(conn):
    return query_dicts(conn, """SELECT l.*, ROUND(l.qty_left * l.bottle_cost, 2) AS value_left,
                                       ROUND(l.qty_left * l.bottle_oz, 1) AS oz_left
                                FROM bottle_lots l ORDER BY l.beverage_name, l.received_date, l.lot_id""")


def log_edit(conn, keg_id, action, before, after):
    conn.execute(
        "INSERT INTO keg_edit_log (keg_id, action, before_json, after_json) VALUES (?,?,?,?)",
        (keg_id, action, json.dumps(before, default=str) if before is not None else None,
         json.dumps(after, default=str) if after is not None else None),
    )


def norm_ts(value, field="timestamp", allow_blank=False):
    """Accept 'YYYY-MM-DD', 'YYYY-MM-DDTHH:MM' or 'YYYY-MM-DD HH:MM:SS' -> 'YYYY-MM-DD HH:MM:SS'."""
    v = (value or "").strip().replace("T", " ")
    if not v:
        if allow_blank:
            return None
        raise ValueError(f"{field} is required.")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(v, fmt).strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            pass
    raise ValueError(f"{field} '{value}' is not a valid date/time (use YYYY-MM-DD HH:MM:SS).")


MOVE_MIN_LEFT = 0.10      # an import treats a beer that left one tap and appeared on another as a moved keg
                          # when the keg still had more than this share left; otherwise it counts as kicked


def keg_segments(conn, keg_id=None):
    """keg_id -> [(tap, start, end)] in time order: where each keg was. A keg that was never moved has one
    segment (its tap, tapped_at, kicked_at); each move ends a segment and starts one on the new tap."""
    moves = {}
    for kid, f, t, m in conn.execute("SELECT keg_id, from_tap, to_tap, moved_at FROM keg_moves ORDER BY moved_at, move_id"):
        moves.setdefault(kid, []).append((f, t, m))
    sql = "SELECT keg_id, tap_number, tapped_at, kicked_at FROM tap_keg_ledger" + (" WHERE keg_id=?" if keg_id else "")
    out = {}
    for kid, tap, t0, t1 in conn.execute(sql, (keg_id,) if keg_id else ()):
        mv = moves.get(kid)
        if not mv:
            out[kid] = [(tap, t0, t1)]
            continue
        segs, start, here = [], t0, mv[0][0]
        for f, t, m in mv:
            segs.append((here, start, m))
            here, start = t, m
        segs.append((here, start, t1))
        out[kid] = segs
    return out


def keg_tap_path(conn):
    """keg_id -> 'A→B' for kegs that were moved between taps."""
    out = {}
    for kid, segs in keg_segments(conn).items():
        if len(segs) > 1:
            out[kid] = "→".join(str(t) for t, _, _ in segs)
    return out


def validate_tap_windows(conn, tap_number):
    """Kegs on one tap must not overlap, and only the newest may be open (still on tap).
    A moved keg occupies each tap only for the time it was there."""
    names = dict(conn.execute("SELECT keg_id, beverage_name FROM tap_keg_ledger"))
    rows = sorted(((kid, names.get(kid, ""), t0, t1) for kid, segs in keg_segments(conn).items()
                   for tap, t0, t1 in segs if tap == tap_number), key=lambda r: (r[2], r[0]))
    open_kegs = [r for r in rows if r[3] is None]
    if len(open_kegs) > 1:
        raise ValueError(f"Tap {tap_number} would have {len(open_kegs)} kegs on tap at once: "
                         + ", ".join(f"#{r[0]} {r[1]}" for r in open_kegs) + ". Set a kicked time on the older one.")
    for keg_id, bev, t0, t1 in rows:
        if t1 is not None and t1 <= t0:
            raise ValueError(f"Keg #{keg_id} ({bev}): kicked time {t1} must be after tapped time {t0}.")
    for a, b in zip(rows, rows[1:]):
        end_a = a[3] or "9999-12-31 23:59:59"
        if end_a > b[2]:
            raise ValueError(f"Tap {tap_number}: keg #{a[0]} ({a[1]}, {a[2]} -> {a[3] or 'still on tap'}) overlaps "
                             f"keg #{b[0]} ({b[1]}, tapped {b[2]}).")


def _ledger_row(conn, keg_id):
    conn.row_factory = sqlite3.Row
    r = conn.execute("SELECT * FROM tap_keg_ledger WHERE keg_id=?", (keg_id,)).fetchone()
    conn.row_factory = None
    return dict(r) if r else None


def _upsert_tapped_active_row(conn, k):
    """Keep the TAPPED row in keg_inventory_active in step with an open ledger keg."""
    conn.execute(
        """INSERT OR REPLACE INTO keg_inventory_active
             (keg_id, plu, beverage_name, category, vendor, distributor, size_oz, keg_cost, retail_per_oz,
              received_date, status, tap_number, tapped_at, notes, source)
           VALUES (?,?,?,?,?,?,?,?,?,?, 'TAPPED', ?,?,?,?)""",
        (k["keg_id"], k["plu"], k["beverage_name"], k["category"], k["vendor"], k.get("distributor"), k["size_oz"], k["keg_cost"],
         k["retail_per_oz"], k["received_date"], k["tap_number"], k["tapped_at"], k.get("notes"), k.get("source")),
    )


def _clean_keg_fields(body, existing=None):
    """Validate/normalise keg fields coming from the web form."""
    e = existing or {}
    def g(name, default=None):
        v = body.get(name)
        return e.get(name, default) if v is None else v
    try:
        tap = int(g("tap_number"))
    except (TypeError, ValueError):
        raise ValueError("Tap number is required.")
    if not 1 <= tap <= 30:
        raise ValueError("Tap number must be 1-30.")
    plu = str(g("plu", "") or "").strip()
    name = str(g("beverage_name", "")).strip()
    if not name:
        raise ValueError("Beverage name is required.")
    size = float(g("size_oz") or 0)
    if size <= 0:
        raise ValueError("Keg size (oz) must be greater than 0.")
    cost = float(g("keg_cost") or 0)
    if cost < 0:
        raise ValueError("Keg cost cannot be negative.")
    tapped = norm_ts(g("tapped_at"), "Tapped time")
    kicked = norm_ts(body["kicked_at"] if "kicked_at" in body else e.get("kicked_at"), "Kicked time", allow_blank=True)
    received = (norm_ts(g("received_date"), "Received date", allow_blank=True) or tapped)[:10]
    if not plu and kicked is not None:
        raise ValueError("A finished (kicked) keg needs its PLU, otherwise none of its pours can be counted.")
    return {
        "tap_number": tap, "line_name": f"Line {tap}", "plu": plu, "beverage_name": name,
        "category": str(g("category", "Beer") or "Beer"), "vendor": str(g("vendor", "") or ""),
        "distributor": str(g("distributor", "") or "").strip(),
        "size_oz": size, "keg_cost": round(cost, 2), "cost_per_oz": round(cost / size, 4),
        "retail_per_oz": float(g("retail_per_oz") or 0), "received_date": received,
        "tapped_at": tapped, "kicked_at": kicked, "notes": str(g("notes", "") or ""),
    }


LEDGER_FIELDS = ["tap_number", "line_name", "plu", "beverage_name", "category", "vendor", "distributor", "size_oz", "keg_cost",
                 "cost_per_oz", "retail_per_oz", "received_date", "tapped_at", "kicked_at", "notes"]


def update_ledger_keg(db_path, keg_id, body, shift_neighbors=True):
    """Correct a keg that is (or was) on a tap. Re-flows daily sales and the archive afterwards."""
    conn = sqlite3.connect(db_path)
    try:
        old = _ledger_row(conn, keg_id)
        if not old:
            raise ValueError(f"Keg #{keg_id} is not in the tap ledger.")
        new = _clean_keg_fields(body, old)
        cur = conn.cursor()
        segs = keg_segments(conn, keg_id).get(keg_id) or [(old["tap_number"], old["tapped_at"], old["kicked_at"])]
        first_tap = segs[0][0]
        if len(segs) > 1:
            moves = [s[1] for s in segs[1:]]
            if new["tap_number"] != old["tap_number"]:
                raise ValueError(f"Keg #{keg_id} was moved between taps ({'→'.join(str(s[0]) for s in segs)}). "
                                 "Use Undo move, or Move it again, instead of changing the tap here.")
            if new["tapped_at"] >= moves[0]:
                raise ValueError(f"Tapped time must be before the keg was moved to another tap ({moves[0]}).")
            if new["kicked_at"] and new["kicked_at"] <= moves[-1]:
                raise ValueError(f"Kicked time must be after the keg's last move ({moves[-1]}).")
        if shift_neighbors and new["tap_number"] == old["tap_number"]:
            if new["tapped_at"] != old["tapped_at"]:
                cur.execute("UPDATE tap_keg_ledger SET kicked_at=? WHERE tap_number=? AND kicked_at=? AND keg_id<>?",
                            (new["tapped_at"], first_tap, old["tapped_at"], keg_id))
            if old["kicked_at"] and new["kicked_at"] and new["kicked_at"] != old["kicked_at"]:
                cur.execute("UPDATE tap_keg_ledger SET tapped_at=? WHERE tap_number=? AND tapped_at=? AND keg_id<>?",
                            (new["kicked_at"], old["tap_number"], old["kicked_at"], keg_id))
                cur.execute("UPDATE keg_inventory_active SET tapped_at=? WHERE status='TAPPED' AND tap_number=? AND tapped_at=?",
                            (new["kicked_at"], old["tap_number"], old["kicked_at"]))
        cur.execute(f"UPDATE tap_keg_ledger SET {', '.join(f + '=?' for f in LEDGER_FIELDS)} WHERE keg_id=?",
                    [new[f] for f in LEDGER_FIELDS] + [keg_id])
        if new["kicked_at"] is None:
            _upsert_tapped_active_row(conn, dict(new, keg_id=keg_id, source=old.get("source")))
        else:
            cur.execute("DELETE FROM keg_inventory_active WHERE keg_id=?", (keg_id,))
        for tap in {old["tap_number"], new["tap_number"]} | {s[0] for s in segs}:
            validate_tap_windows(conn, tap)
        log_edit(conn, keg_id, "edit_ledger", old, new)
        conn.commit()
        recompute_all(conn)
        print(f"[EDIT] Keg #{keg_id} corrected ({new['beverage_name']}, tap {new['tap_number']}).")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _check_after_cutoff(conn, k):
    cutoff = get_data_start(conn)
    if cutoff and k["kicked_at"] is not None and k["kicked_at"] <= cutoff:
        raise ValueError(f"That keg was kicked before the data start date ({cutoff[:10]}); "
                         f"its pours were purged, so there is nothing to attach it to.")


def add_historical_keg(db_path, body):
    """Insert a keg that was on a tap in the past (or is on now) directly into the ledger.
    With body['cooler_keg_id'] the keg is that received cooler keg: it keeps its keg number and
    leaves the cooler (the form has already been filled with its cost, size and details)."""
    conn = sqlite3.connect(db_path)
    try:
        new = _clean_keg_fields(body)
        _check_after_cutoff(conn, new)
        cur = conn.cursor()
        cooler_id = body.get("cooler_keg_id")
        cooler_id = int(cooler_id) if str(cooler_id or "").strip() else None
        if cooler_id:
            row = cur.execute("SELECT beverage_name, source FROM keg_inventory_active WHERE keg_id=? AND status='IN_COOLER'",
                              (cooler_id,)).fetchone()
            if not row:
                raise ValueError(f"Keg #{cooler_id} is no longer in the cooler (refresh the page).")
            keg_id = cooler_id
            new["source"] = row[1]
            cur.execute("DELETE FROM keg_inventory_active WHERE keg_id=?", (keg_id,))
        else:
            # Allocate a keg_id from the same AUTOINCREMENT sequence as received kegs.
            cur.execute("INSERT INTO keg_inventory_active (plu, beverage_name, size_oz, keg_cost, received_date) VALUES ('0','tmp',1,0,'2000-01-01')")
            keg_id = cur.lastrowid
            cur.execute("DELETE FROM keg_inventory_active WHERE keg_id=?", (keg_id,))
        cur.execute(f"INSERT INTO tap_keg_ledger (keg_id, {', '.join(LEDGER_FIELDS)}) VALUES (?{', ?' * len(LEDGER_FIELDS)})",
                    [keg_id] + [new[f] for f in LEDGER_FIELDS])
        cur.execute("UPDATE tap_keg_ledger SET source=? WHERE keg_id=?", (new.get("source"), keg_id))
        if new["kicked_at"] is None:
            _upsert_tapped_active_row(conn, dict(new, keg_id=keg_id))
        validate_tap_windows(conn, new["tap_number"])
        log_edit(conn, keg_id, "add_historical_from_cooler" if cooler_id else "add_historical", None, new)
        conn.commit()
        recompute_all(conn)
        print(f"[EDIT] Added historical keg #{keg_id} ({new['beverage_name']}) on tap {new['tap_number']}"
              + (" from the cooler." if cooler_id else "."))
        return keg_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def split_run_into_kegs(db_path, body):
    """Backfill several historical kegs at once: walk the pours of this PLU on the tap's controller
    between tapped_at and kicked_at and start a new keg every time the poured volume reaches the
    keg size. Costs/sizes are what you enter; yields will be ~100% by construction (estimates)."""
    base = _clean_keg_fields(body)
    if base["kicked_at"] is None:
        raise ValueError("Set a kicked time for the end of the run before splitting it into kegs.")
    conn = sqlite3.connect(db_path)
    try:
        _check_after_cutoff(conn, base)
        dev = conn.execute("SELECT device_id FROM tap_line_config WHERE tap_number=?", (base["tap_number"],)).fetchone()
        if dev and dev[0] is not None:
            where, arg = "device_id=?", dev[0]
        else:
            where, arg = "tap_number=?", base["tap_number"]
        pours = conn.execute(
            f"SELECT local_ts, volume_oz FROM pour_log WHERE {where} AND plu=? AND local_ts>=? AND local_ts<? ORDER BY local_ts",
            (arg, base["plu"], base["tapped_at"], base["kicked_at"]),
        ).fetchall()
        if not pours:
            raise ValueError("No pours of that PLU on that tap's controller in the chosen window.")
        windows, start, cum = [], base["tapped_at"], 0.0
        for i, (ts, vol) in enumerate(pours):
            cum += vol
            if cum >= base["size_oz"] and i + 1 < len(pours):
                nxt = pours[i + 1][0]
                windows.append((start, nxt))
                start, cum = nxt, 0.0
        windows.append((start, base["kicked_at"]))
        if len(windows) > 200:
            raise ValueError(f"That would create {len(windows)} kegs - check the keg size.")
        cur = conn.cursor()
        ids = []
        for n, (t0, t1) in enumerate(windows, 1):
            k = dict(base, tapped_at=t0, kicked_at=t1, received_date=t0[:10],
                     notes=(base["notes"] + " " if base["notes"] else "") + f"[estimated split {n}/{len(windows)} by volume]")
            cur.execute("INSERT INTO keg_inventory_active (plu, beverage_name, size_oz, keg_cost, received_date) VALUES ('0','tmp',1,0,'2000-01-01')")
            keg_id = cur.lastrowid
            cur.execute("DELETE FROM keg_inventory_active WHERE keg_id=?", (keg_id,))
            cur.execute(f"INSERT INTO tap_keg_ledger (keg_id, {', '.join(LEDGER_FIELDS)}) VALUES (?{', ?' * len(LEDGER_FIELDS)})",
                        [keg_id] + [k[f] for f in LEDGER_FIELDS])
            log_edit(conn, keg_id, "add_historical_split", None, k)
            ids.append(keg_id)
        validate_tap_windows(conn, base["tap_number"])
        conn.commit()
        recompute_all(conn)
        print(f"[EDIT] Split run of PLU {base['plu']} on tap {base['tap_number']} into {len(ids)} kegs: {ids}")
        return ids
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def merge_cooler_into_ledger(db_path, ledger_keg_id, cooler_keg_id):
    """The import put an auto-created keg on tap, but the real keg was waiting in the cooler: copy the
    cooler keg's cost, size, vendor, received date and notes onto the tapped keg and remove the duplicate."""
    conn = sqlite3.connect(db_path)
    try:
        old = _ledger_row(conn, ledger_keg_id)
        if not old:
            raise ValueError(f"Keg #{ledger_keg_id} is not in the tap ledger.")
        conn.row_factory = sqlite3.Row
        c = conn.execute("SELECT * FROM keg_inventory_active WHERE keg_id=? AND status='IN_COOLER'",
                         (cooler_keg_id,)).fetchone()
        conn.row_factory = None
        if not c:
            raise ValueError(f"Keg #{cooler_keg_id} is not in the cooler.")
        c = dict(c)
        notes = " | ".join(x for x in (c.get("notes"), f"Merged from cooler keg #{cooler_keg_id}") if x)
        body = {"size_oz": c["size_oz"], "keg_cost": c["keg_cost"], "vendor": c["vendor"] or old["vendor"],
                "distributor": c.get("distributor") or old.get("distributor") or "",
                "category": c["category"] or old["category"], "received_date": c["received_date"],
                "notes": notes, "kicked_at": old["kicked_at"] or ""}
        if not str(old["plu"] or "").strip() and str(c["plu"] or "").strip():
            body["plu"] = c["plu"]
        if not float(old["retail_per_oz"] or 0) and c["retail_per_oz"]:
            body["retail_per_oz"] = c["retail_per_oz"]
        new = _clean_keg_fields(body, old)
        cur = conn.cursor()
        cur.execute(f"UPDATE tap_keg_ledger SET {', '.join(f + '=?' for f in LEDGER_FIELDS)} WHERE keg_id=?",
                    [new[f] for f in LEDGER_FIELDS] + [ledger_keg_id])
        if new["kicked_at"] is None:
            _upsert_tapped_active_row(conn, dict(new, keg_id=ledger_keg_id))
        cur.execute("DELETE FROM keg_inventory_active WHERE keg_id=?", (cooler_keg_id,))
        if c.get("source") == "bottles":
            cur.execute("UPDATE tap_keg_ledger SET source='bottles' WHERE keg_id=?", (ledger_keg_id,))
            cur.execute("UPDATE keg_inventory_active SET source='bottles' WHERE keg_id=?", (ledger_keg_id,))
            cur.execute("UPDATE bottle_moves SET keg_id=? WHERE keg_id=?", (ledger_keg_id, cooler_keg_id))
        log_edit(conn, ledger_keg_id, "merge_cooler_keg", old, dict(new, merged_cooler_keg=cooler_keg_id))
        conn.commit()
        recompute_all(conn)
        print(f"[EDIT] Cooler keg #{cooler_keg_id} merged into tapped keg #{ledger_keg_id}.")
        return (f"Keg #{ledger_keg_id} now uses cooler keg #{cooler_keg_id}'s cost (${new['keg_cost']:.2f}), "
                f"size and details; #{cooler_keg_id} was removed from the cooler.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_ledger_keg(db_path, keg_id):
    """Remove a keg entered by mistake. Its pours become unassigned until another keg covers them."""
    conn = sqlite3.connect(db_path)
    try:
        old = _ledger_row(conn, keg_id)
        if not old:
            raise ValueError(f"Keg #{keg_id} is not in the tap ledger.")
        conn.execute("DELETE FROM tap_keg_ledger WHERE keg_id=?", (keg_id,))
        conn.execute("DELETE FROM keg_performance_archive WHERE keg_id=?", (keg_id,))
        conn.execute("DELETE FROM keg_inventory_active WHERE keg_id=?", (keg_id,))
        conn.execute("DELETE FROM keg_moves WHERE keg_id=?", (keg_id,))
        returned = return_bottles_for_keg(conn, keg_id)
        log_edit(conn, keg_id, "delete_ledger", old, {"bottles_returned": returned} if returned else None)
        conn.commit()
        recompute_all(conn)
        print(f"[EDIT] Deleted keg #{keg_id} from ledger.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def untap_keg(db_path, keg_id):
    """Undo a mistaken swap: put the keg back in the cooler and re-open the keg it replaced."""
    conn = sqlite3.connect(db_path)
    try:
        old = _ledger_row(conn, keg_id)
        if not old or old["kicked_at"] is not None:
            raise ValueError(f"Keg #{keg_id} is not currently on a tap.")
        if conn.execute("SELECT COUNT(*) FROM keg_moves WHERE keg_id=?", (keg_id,)).fetchone()[0]:
            raise ValueError(f"Keg #{keg_id} was moved between taps, so it has been in use - it can't go back to the "
                             "cooler. Use Undo move first if the move was the mistake.")
        cur = conn.cursor()
        cur.execute("DELETE FROM tap_keg_ledger WHERE keg_id=?", (keg_id,))
        cur.execute(
            """INSERT OR REPLACE INTO keg_inventory_active
                 (keg_id, plu, beverage_name, category, vendor, size_oz, keg_cost, retail_per_oz, received_date, status, notes)
               VALUES (?,?,?,?,?,?,?,?,?, 'IN_COOLER', ?)""",
            (keg_id, old["plu"], old["beverage_name"], old["category"], old["vendor"], old["size_oz"], old["keg_cost"],
             old["retail_per_oz"], old["received_date"], old.get("notes")),
        )
        cur.execute("UPDATE keg_inventory_active SET distributor=?, source=? WHERE keg_id=?",
                    (old.get("distributor"), old.get("source"), keg_id))
        prev = cur.execute("SELECT keg_id FROM tap_keg_ledger WHERE tap_number=? AND kicked_at=?",
                           (old["tap_number"], old["tapped_at"])).fetchone()
        if prev:
            cur.execute("UPDATE tap_keg_ledger SET kicked_at=NULL WHERE keg_id=?", (prev[0],))
            cur.execute("DELETE FROM keg_performance_archive WHERE keg_id=?", (prev[0],))
            _upsert_tapped_active_row(conn, _ledger_row(conn, prev[0]))
        validate_tap_windows(conn, old["tap_number"])
        log_edit(conn, keg_id, "untap", old, {"reopened_keg": prev[0] if prev else None})
        conn.commit()
        recompute_all(conn)
        print(f"[EDIT] Keg #{keg_id} returned to cooler" + (f"; keg #{prev[0]} back on tap {old['tap_number']}." if prev else "."))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _start_on_current_tap(conn, keg_id, tapped_at):
    r = conn.execute("SELECT MAX(moved_at) FROM keg_moves WHERE keg_id=?", (keg_id,)).fetchone()
    return max(tapped_at, r[0]) if r and r[0] else tapped_at


def _apply_moves(conn, moves, source, epochs=None, notes=""):
    """moves = [(keg_id, to_tap, moved_at)], all applied together (so two kegs can trade places).
    A keg on a destination tap that is not itself moving is finished (kicked) at the move time.
    Returns (list of (keg_id, from_tap, to_tap, moved_at), list of kicked keg ids)."""
    epochs = epochs or {}
    cur = conn.cursor()
    moves = [(int(k), int(t), m) for k, t, m in moves]
    moving = {m[0] for m in moves}
    # Kegs trading places are re-tapped a minute or two apart in PourMyBev: a keg leaves its tap no
    # later than the keg replacing it arrives, so the two never overlap on one tap.
    when = {k: m for k, t, m in moves}
    cur_tap = {k: r[0] for k in moving for r in [cur.execute("SELECT tap_number FROM tap_keg_ledger WHERE keg_id=?", (k,)).fetchone() or (None,)]}
    for _ in range(len(moves)):
        for k, t, m in moves:
            for k2, t2, m2 in moves:
                if t2 == cur_tap.get(k) and when[k2] < when[k]:
                    when[k] = when[k2]
    moves = [(k, t, when[k]) for k, t, m in moves]
    plan = []
    for keg_id, to_tap, moved_at in moves:
        k = _ledger_row(conn, keg_id)
        if not k or k["kicked_at"] is not None:
            raise ValueError(f"Keg #{keg_id} is not on a tap.")
        if not 1 <= to_tap <= 30:
            raise ValueError("Tap number must be 1-30.")
        if to_tap == k["tap_number"]:
            raise ValueError(f"Keg #{keg_id} is already on tap {to_tap}.")
        start = _start_on_current_tap(conn, keg_id, k["tapped_at"])
        if moved_at <= start:
            raise ValueError(f"Keg #{keg_id} went on tap {k['tap_number']} at {start}; the move time must be later.")
        plan.append((keg_id, k["tap_number"], to_tap, moved_at, k))
    if len({p[2] for p in plan}) < len(plan):
        raise ValueError("Two kegs can't move to the same tap.")
    kicked = []
    for keg_id, from_tap, to_tap, moved_at, k in plan:
        occ = cur.execute("SELECT keg_id FROM tap_keg_ledger WHERE tap_number=? AND kicked_at IS NULL", (to_tap,)).fetchone()
        if occ and occ[0] not in moving:
            cur.execute("UPDATE tap_keg_ledger SET kicked_at=? WHERE keg_id=?", (moved_at, occ[0]))
            cur.execute("DELETE FROM keg_inventory_active WHERE keg_id=?", (occ[0],))
            kicked.append(occ[0])
    batch = f"{source}-{datetime.now().strftime('%Y%m%d%H%M%S%f')}-{plan[0][0]}"
    for keg_id, from_tap, to_tap, moved_at, k in plan:
        cur.execute("INSERT INTO keg_moves (keg_id, from_tap, to_tap, moved_at, batch, source, notes) VALUES (?,?,?,?,?,?,?)",
                    (keg_id, from_tap, to_tap, moved_at, batch, source, notes))
        cur.execute("UPDATE tap_keg_ledger SET tap_number=?, line_name=?, pos_tapped_epoch=? WHERE keg_id=?",
                    (to_tap, f"Line {to_tap}", epochs.get(keg_id), keg_id))
        cur.execute("UPDATE keg_inventory_active SET tap_number=? WHERE keg_id=? AND status='TAPPED'", (to_tap, keg_id))
        cur.execute("UPDATE tap_line_config SET current_plu=COALESCE(NULLIF(?, ''), current_plu), beverage_name=?, "
                    "category=?, vendor=?, updated_at=? WHERE tap_number=?",
                    (str(k["plu"] or ""), k["beverage_name"], k["category"], k["vendor"], moved_at, to_tap))
    for tap in {p[1] for p in plan} | {p[2] for p in plan}:
        validate_tap_windows(conn, tap)
    for tap in {p[1] for p in plan} - {p[2] for p in plan}:
        # The keg left this tap and nothing replaced it: show it as empty until something goes on.
        cur.execute("UPDATE tap_line_config SET current_plu=NULL, beverage_name=NULL, category=NULL, vendor=NULL, updated_at=? "
                    "WHERE tap_number=?", (moves[0][2], tap))
    for keg_id, from_tap, to_tap, moved_at, k in plan:
        log_edit(conn, keg_id, "move_keg", {"tap_number": from_tap},
                 {"tap_number": to_tap, "moved_at": moved_at, "source": source, "batch": batch,
                  "finished_kegs": kicked, "together_with": [p[0] for p in plan if p[0] != keg_id]})
    return [(p[0], p[1], p[2], p[3]) for p in plan], kicked


def move_keg(db_path, keg_id, to_tap, moved_at=None, other="kick"):
    """Move a keg that is on tap to another tap. It stays the same keg: cost, size and pours so far go with it.
    A keg already on the destination is either moved to this keg's old tap (other='swap') or finished
    there (other='kick')."""
    moved_at = norm_ts(moved_at, "Move time") if moved_at else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(db_path)
    try:
        k = _ledger_row(conn, int(keg_id))
        if not k or k["kicked_at"] is not None:
            raise ValueError(f"Keg #{keg_id} is not on a tap.")
        to_tap = int(to_tap)
        moves = [(int(keg_id), to_tap, moved_at)]
        occ = conn.execute("SELECT keg_id, beverage_name FROM tap_keg_ledger WHERE tap_number=? AND kicked_at IS NULL",
                           (to_tap,)).fetchone()
        if occ and other == "swap":
            moves.append((occ[0], k["tap_number"], moved_at))
        done, kicked = _apply_moves(conn, moves, "portal")
        conn.commit()
        recompute_all(conn)
        msg = f"Keg #{keg_id} ({k['beverage_name']}) moved from tap {k['tap_number']} to tap {to_tap}"
        if occ and other == "swap":
            msg += f"; keg #{occ[0]} ({occ[1]}) moved to tap {k['tap_number']}"
        elif kicked:
            msg += f"; keg #{occ[0]} ({occ[1]}) on tap {to_tap} was finished at {moved_at[:16]}"
        msg += ". In PourMyBev, assign each beer to its new line with Configure Valves (don't use Change Keg)."
        print(f"[MOVE] {msg}")
        return msg
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def undo_move(db_path, keg_id):
    """Undo the last move of a keg (and of any keg moved with it in a swap); a keg the move finished goes back on."""
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        last = cur.execute("SELECT batch, moved_at FROM keg_moves WHERE keg_id=? ORDER BY moved_at DESC, move_id DESC LIMIT 1",
                           (int(keg_id),)).fetchone()
        if not last:
            raise ValueError(f"Keg #{keg_id} has not been moved.")
        batch, moved_at = last
        rows = cur.execute("SELECT move_id, keg_id, from_tap, to_tap FROM keg_moves WHERE batch=?", (batch,)).fetchall()
        ids = {r[1] for r in rows}
        for move_id, kid, f, t in rows:
            later = cur.execute("SELECT COUNT(*) FROM keg_moves WHERE keg_id=? AND (moved_at>? OR (moved_at=? AND move_id>?))",
                                (kid, moved_at, moved_at, move_id)).fetchone()[0]
            k = _ledger_row(conn, kid)
            if later or not k or k["tap_number"] != t:
                raise ValueError(f"Keg #{kid} has been moved again since; undo its later move first.")
            if k["kicked_at"] is not None:
                raise ValueError(f"Keg #{kid} has been kicked since the move; clear its kicked time first.")
            occ = cur.execute("SELECT keg_id FROM tap_keg_ledger WHERE tap_number=? AND kicked_at IS NULL", (f,)).fetchone()
            if occ and occ[0] not in ids:
                raise ValueError(f"Tap {f} has keg #{occ[0]} on it now, so keg #{kid} can't go back there.")
        reopened = []
        for move_id, kid, f, t in rows:
            cur.execute("DELETE FROM keg_moves WHERE move_id=?", (move_id,))
            cur.execute("UPDATE tap_keg_ledger SET tap_number=?, line_name=?, pos_tapped_epoch=NULL WHERE keg_id=?",
                        (f, f"Line {f}", kid))
            cur.execute("UPDATE keg_inventory_active SET tap_number=? WHERE keg_id=? AND status='TAPPED'", (f, kid))
        for move_id, kid, f, t in rows:
            if t in {r[2] for r in rows}:
                continue                    # a swap partner comes back to this tap
            prev = cur.execute("SELECT keg_id FROM tap_keg_ledger WHERE tap_number=? AND kicked_at=?", (t, moved_at)).fetchone()
            if prev:
                cur.execute("UPDATE tap_keg_ledger SET kicked_at=NULL WHERE keg_id=?", (prev[0],))
                cur.execute("DELETE FROM keg_performance_archive WHERE keg_id=?", (prev[0],))
                _upsert_tapped_active_row(conn, _ledger_row(conn, prev[0]))
                reopened.append(prev[0])
        for tap in {r[2] for r in rows} | {r[3] for r in rows}:
            validate_tap_windows(conn, tap)
        for move_id, kid, f, t in rows:
            log_edit(conn, kid, "undo_move", {"tap_number": t, "moved_at": moved_at}, {"tap_number": f, "reopened": reopened})
        conn.commit()
        recompute_all(conn)
        msg = "; ".join(f"keg #{kid} back on tap {f}" for _, kid, f, _ in rows).capitalize()
        if reopened:
            msg += "; " + ", ".join(f"keg #{r}" for r in reopened) + " back on tap (no longer kicked)"
        print(f"[MOVE] Undo: {msg}")
        return msg + "."
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _plus_1s(ts):
    return (datetime.strptime(ts, "%Y-%m-%d %H:%M:%S") + timedelta(seconds=1)).strftime("%Y-%m-%d %H:%M:%S")


def estimate_move_time(conn, plu, from_tap, to_tap, start, pmb_time):
    """When did a keg move from from_tap to to_tap? PourMyBev's tapping date for the new line if it is newer
    than the keg (the line was re-tapped); otherwise (Configure Valves without Change Keg) from the pours:
    the first pour of this product on the new tap's controller, or just after the last pour of the keg it
    replaced, or just after its own last pour on the old tap. Returns (time, how) or (None, None)."""
    prev = conn.execute("SELECT keg_id, plu, tapped_at FROM tap_keg_ledger WHERE tap_number=? AND kicked_at IS NULL",
                        (to_tap,)).fetchone()
    prev_start = _start_on_current_tap(conn, prev[0], prev[2]) if prev else ""
    # A tapping date only counts if it is newer than the keg already on that line (otherwise it is that keg's date).
    if pmb_time and pmb_time > start and pmb_time > prev_start:
        return pmb_time, "PourMyBev tapping date"
    prev = prev[1:] if prev else None
    dev = dict(conn.execute("SELECT tap_number, device_id FROM tap_line_config"))
    da, db = dev.get(from_tap), dev.get(to_tap)
    if db is not None and db != da:
        r = conn.execute("SELECT MIN(local_ts) FROM pour_log WHERE device_id=? AND plu=? AND local_ts>?",
                         (db, str(plu), start)).fetchone()[0]
        if r:
            return r, "first pour on the new tap"
    if prev and db is not None and str(prev[0]) != str(plu):
        r = conn.execute("SELECT MAX(local_ts) FROM pour_log WHERE device_id=? AND plu=? AND local_ts>=?",
                         (db, str(prev[0]), prev[1])).fetchone()[0]
        if r and r >= start:
            return _plus_1s(r), "just after the last pour of the keg it replaced"
    if da is not None:
        r = conn.execute("SELECT MAX(local_ts) FROM pour_log WHERE device_id=? AND plu=? AND local_ts>?",
                         (da, str(plu), start)).fetchone()[0]
        if r:
            return _plus_1s(r), "just after its last pour on the old tap"
    return None, None


def detect_moves(master_db_path, changes, lines):
    """Import: find kegs that were moved to another tap in PourMyBev since the last import.
    1. A product that left tap A (PourMyBev shows something else there, or A was re-tapped) and appears on
       tap B is the same keg moved, when it still had more than MOVE_MIN_LEFT left.
    2. A keg on tap A that is being replaced (A re-tapped) whose product was poured on another controller
       since, on a tap B that was also re-tapped after those pours, moved to B and ran out there (PourMyBev
       never showed it on B).
    Applies the moves and returns the taps that need no other handling (B keeps its own change when it was
    re-tapped after the move: that change finishes the moved keg and puts the next keg on)."""
    pmb_plu = {l["tap"]: str(l["plu"]) for l in lines}
    retapped = {ln["tap"]: tl for kind, ln, p, tl in changes if kind == "swap" and ln.get("tapped_epoch")}
    by_tap = {ln["tap"]: (kind, ln, tl) for kind, ln, p, tl in changes}
    conn = sqlite3.connect(master_db_path)
    try:
        open_kegs = conn.execute("SELECT keg_id, tap_number, plu, size_oz, beverage_name, tapped_at FROM tap_keg_ledger "
                                 "WHERE kicked_at IS NULL").fetchall()
        wanted = [(kind, ln, tl if ln.get("tapped_epoch") else None) for kind, ln, p, tl in changes if kind in ("swap", "seed")]
        shown_elsewhere = any(str(k[2]) == str(ln["plu"]) and k[1] != ln["tap"]
                              and (pmb_plu.get(k[1]) != str(ln["plu"]) or k[1] in retapped)
                              for _, ln, _ in wanted for k in open_kegs)
        if not shown_elsewhere and not any(k[1] in retapped for k in open_kegs):
            return set()
        rebuild_daily_sales(conn)          # poured so far, including the pours just imported
        poured = dict(conn.execute("SELECT keg_id, SUM(total_volume_oz) FROM daily_tap_sales WHERE keg_id<>0 GROUP BY keg_id"))
        dev = dict(conn.execute("SELECT tap_number, device_id FROM tap_line_config"))
        used, planned = set(), []

        def cap_at_old_line(kid, a, start, when, how):
            cap = retapped.get(a)
            if cap and cap > start and (not when or when > cap):
                return cap, "when its old line got a new keg (Change Keg)"
            return when, how

        # 1. the product shows up on another line
        for kind, ln, tapped_local in sorted(wanted, key=lambda w: w[2] or ""):
            plu, b = str(ln["plu"]), ln["tap"]
            for kid, a, kplu, size, name, t0 in open_kegs:
                if kid in used or a == b or str(kplu) != plu:
                    continue
                if pmb_plu.get(a) == plu and a not in retapped:
                    continue                       # the old tap still pours this keg: not a move
                left = (size or 0) - (poured.get(kid) or 0)
                if not size or left / size <= MOVE_MIN_LEFT:
                    print(f"[SYNC] Tap {b}: '{name}' left tap {a} with {max(left, 0):.0f} oz ({max(left, 0) / (size or 1):.0%}) "
                          f"left - treated as kicked there and a new keg here, not a move.")
                    continue
                start = _start_on_current_tap(conn, kid, t0)
                when, how = estimate_move_time(conn, kplu, a, b, start, tapped_local)
                when, how = cap_at_old_line(kid, a, start, when, how)
                if not when or when <= start:
                    continue
                used.add(kid)
                planned.append((kid, b, when, ln["tapped_epoch"] or None, a, name, left, how))
                break

        # 2. no line shows it any more, but its pours turned up on another controller
        for kid, a, kplu, size, name, t0 in open_kegs:
            if kid in used or a not in retapped:
                continue
            start = _start_on_current_tap(conn, kid, t0)
            runs = conn.execute("SELECT device_id, MIN(first_ts), MAX(last_ts), SUM(pour_count) FROM unassigned_pour_runs "
                                "WHERE plu=? AND device_id IS NOT NULL AND device_id<>? AND first_ts>? GROUP BY device_id",
                                (str(kplu), dev.get(a), start)).fetchall()
            for d, first, last, n in runs:
                cands = []
                for b, tl in retapped.items():
                    if b == a or dev.get(b) != d or tl <= last:
                        continue
                    occ = conn.execute("SELECT keg_id, tapped_at FROM tap_keg_ledger WHERE tap_number=? AND kicked_at IS NULL",
                                       (b,)).fetchone()
                    if occ and (occ[0] in used or _start_on_current_tap(conn, occ[0], occ[1]) >= first):
                        continue
                    cands.append(b)
                if len(cands) != 1:
                    if cands:
                        print(f"[SYNC WARNING] '{name}' (keg #{kid}) was poured on taps {cands}' controller after leaving tap {a}; "
                              f"can't tell which tap - fix it with Move in the portal.")
                    continue
                b = cands[0]
                when, how = cap_at_old_line(kid, a, start, first, "first pour on the new tap")
                if when <= start:
                    continue
                used.add(kid)
                planned.append((kid, b, when, None, a, name, (size or 0) - (poured.get(kid) or 0), how))
                print(f"[SYNC] Tap {b}: '{name}' (keg #{kid}) is not on any line in PourMyBev now, but {n} pour(s) of it came "
                      f"from tap {b}'s controller after it left tap {a} - it was moved there and has been replaced since.")
                break

        if not planned:
            return set()
        _apply_moves(conn, [(kid, b, t) for kid, b, t, *_ in planned], "import",
                     epochs={kid: ep for kid, b, t, ep, *_ in planned},
                     notes="moved in PourMyBev (found by import)")
        conn.commit()
        done = set()
        for kid, b, t, ep, a, name, left, how in planned:
            print(f"[SYNC] Tap {b}: keg #{kid} '{name}' moved here from tap {a} at {t} ({how}; {left:.0f} oz left) - same keg.")
            kind, ln, tl = by_tap.get(b, (None, None, None))
            later_retap = (b in retapped and retapped[b] > t and ln is not None and dev.get(b) is not None and
                           conn.execute("SELECT COUNT(*) FROM pour_log WHERE device_id=? AND plu=? AND local_ts>? AND local_ts<?",
                                        (dev[b], str(conn.execute("SELECT plu FROM tap_keg_ledger WHERE keg_id=?", (kid,)).fetchone()[0]),
                                         t, retapped[b])).fetchone()[0] > 0)
            if later_retap:
                print(f"[SYNC] Tap {b}: re-tapped in PourMyBev at {retapped[b]}, after keg #{kid} poured there - "
                      f"it ran out and the next keg goes on.")
            else:
                done.add(b)
        return done
    finally:
        conn.close()


def tap_keg(db_path: str, tap_number: int, new_keg_id: int, tapped_at: str = None,
            pos_tapped_epoch: int = None, recompute: bool = True, plu: str = None):
    tapped_at = norm_ts(tapped_at, "Tapped time") if tapped_at else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    if plu and str(plu).strip():
        cur.execute("UPDATE keg_inventory_active SET plu=? WHERE keg_id=? AND status='IN_COOLER' "
                    "AND TRIM(COALESCE(plu,''))=''", (str(plu).strip(), new_keg_id))
        conn.commit()

    cur.execute(
        """
        SELECT keg_id, plu, beverage_name, category, vendor, size_oz, keg_cost, cost_per_oz, retail_per_oz, received_date, status, notes
        FROM keg_inventory_active
        WHERE keg_id = ?;
        """,
        (new_keg_id,),
    )
    new_keg = cur.fetchone()
    if not new_keg:
        conn.close()
        raise ValueError(f"keg_id={new_keg_id} not found in cooler inventory.")
    if new_keg[10] == "TAPPED":
        conn.close()
        raise ValueError(f"keg_id={new_keg_id} is already TAPPED.")

    try:
        cur.execute(
            "SELECT keg_id, beverage_name, plu FROM tap_keg_ledger WHERE tap_number = ? AND kicked_at IS NULL;",
            (tap_number,),
        )
        old_active = cur.fetchone()

        if old_active:
            old_keg_id, old_bev, old_plu = old_active
            print(f"[TAP] Kicking old keg on Tap {tap_number}: #{old_keg_id} ({old_bev}, PLU {old_plu}) at {tapped_at}")
            cur.execute("UPDATE tap_keg_ledger SET kicked_at = ? WHERE keg_id = ?;", (tapped_at, old_keg_id))
            cur.execute("DELETE FROM keg_inventory_active WHERE keg_id = ?;", (old_keg_id,))

        keg_id, plu, bev, cat, vendor, size_oz, keg_cost, cost_per_oz, retail_per_oz, rec_date, _, notes = new_keg
        line_name = f"Line {tap_number}"

        cur.execute(
            "UPDATE keg_inventory_active SET status = 'TAPPED', tap_number = ?, tapped_at = ? WHERE keg_id = ?;",
            (tap_number, tapped_at, keg_id),
        )

        cur.execute(
            """
            INSERT INTO tap_keg_ledger (
                keg_id, tap_number, line_name, plu, beverage_name, category, vendor,
                size_oz, keg_cost, cost_per_oz, retail_per_oz, received_date, tapped_at, kicked_at,
                notes, pos_tapped_epoch
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?);
            """,
            (keg_id, tap_number, line_name, plu, bev, cat, vendor, size_oz, keg_cost, cost_per_oz, retail_per_oz,
             rec_date, tapped_at, notes, pos_tapped_epoch),
        )
        cur.execute("UPDATE tap_keg_ledger SET distributor=(SELECT distributor FROM keg_inventory_active WHERE keg_id=?), "
                    "source=(SELECT source FROM keg_inventory_active WHERE keg_id=?) WHERE keg_id=?", (keg_id, keg_id, keg_id))

        cur.execute(
            """
            UPDATE tap_line_config
            SET current_plu = ?, beverage_name = ?, category = ?, vendor = ?,
                default_keg_size_oz = ?, default_keg_cost = ?,
                retail_per_oz = COALESCE(NULLIF(?, 0), retail_per_oz), updated_at = ?
            WHERE tap_number = ?;
            """,
            (plu, bev, cat, vendor, size_oz, keg_cost, retail_per_oz, tapped_at, tap_number),
        )
        validate_tap_windows(conn, tap_number)
        conn.commit()
        if recompute:
            recompute_all(conn)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    print(f"[TAP] Tap {tap_number} now pouring keg_id={keg_id} ('{bev}', PLU {plu}).")


# ---------------------------------------------------------------------------
# PourMyBev backup ingestion
# ---------------------------------------------------------------------------
# Real backup layout (verified against a 2026-11-08 backup):
#   data_raw.sqlite3 / taptransactions  -> one row per pour
#       tst_start / tst_stop  = UNIX epoch seconds (UTC)
#       volume_amount         = thousandths of an oz  (volume_amount_dp = 3)
#       money_amount          = cents
#       plu, device_id        = product + controller box (NO line column)
#       PRIMARY KEY (card_id, tst_start, plu)
#   config.sqlite3 / products                    -> PLU -> name, brewery, type, price/oz (cents)
#   config.sqlite3 / config_client_device_lines  -> (device_id, line_num) -> tap label "1".."30"
#   config.sqlite3 / client_device_lines2plus    -> (device_id, line_num) -> PLU now on that line,
#                                                   keg size (oz) and tapping_date (epoch)

PRODUCT_TYPE_CATEGORY = {1: "Beer", 2: "Wine", 3: "Liquor", 4: "Non-Alcoholic"}


def ro_uri(path) -> str:
    """Read-only SQLite URI that works on Windows (drive letters, backslashes, spaces, % and #) and Linux/Mac."""
    return Path(os.path.abspath(path)).as_uri() + "?mode=ro"


def local_ts(epoch) -> str:
    return datetime.fromtimestamp(int(epoch), LOCAL_TZ).strftime("%Y-%m-%d %H:%M:%S")


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def lookup_default_cost(name: str, size_oz: float):
    """Reuse the hand-curated keg costs in INITIAL_30_TAPS (matched by beverage name), scaled to keg size."""
    n = _norm(name)
    if not n:
        return 0.0
    for _, _, _, bev, _, _, init_size, init_cost, _ in INITIAL_30_TAPS:
        b = _norm(bev)
        if b and (b in n or n in b) and init_size:
            return round(init_cost / init_size * size_oz, 2)
    return 0.0


def find_backup_files(backup_source: str):
    """Return ({lowercase filename: path}, temp_dir_or_None)."""
    temp_dir = None
    search_root = backup_source
    if zipfile.is_zipfile(backup_source):
        print("[INGEST] Detected valid ZIP archive. Extracting to temporary directory...")
        temp_dir = tempfile.mkdtemp(prefix="beer_backup_")
        with zipfile.ZipFile(backup_source, "r") as z:
            z.extractall(temp_dir)
        search_root = temp_dir
    found = {}
    if os.path.isfile(search_root):
        found[os.path.basename(search_root).lower()] = search_root
    else:
        # A backup folder (or an unzipped archive) holds data_raw.sqlite3 + config.sqlite3, possibly one level down.
        homes = backup_folders_in(search_root, max_depth=2)
        if len(homes) > 1 and not temp_dir:
            names = ", ".join(os.path.relpath(h, search_root) for h in homes[:5])
            raise ValueError(f"That folder holds {len(homes)} backups ({names}{', ...' if len(homes) > 5 else ''}). "
                             "Pick the folder of one backup.")
        home = homes[0] if homes else search_root
        for f in os.listdir(home):
            p = os.path.join(home, f)
            if os.path.isfile(p) and f.lower().endswith((".sqlite3", ".sqlite", ".db")):
                found[f.lower()] = p
    return found, temp_dir


def backup_folders_in(root, max_depth=2):
    """Folders at or below root (up to max_depth levels) that directly contain a PourMyBev data_raw.sqlite3,
    newest first."""
    out = []
    base = root.rstrip(os.sep).count(os.sep)
    for r, dirs, files in os.walk(root):
        if r.count(os.sep) - base >= max_depth:
            dirs[:] = []
        if any(f.lower() == "data_raw.sqlite3" for f in files):
            out.append(r)
    def mtime(d):
        try:
            return max(os.path.getmtime(os.path.join(d, f)) for f in os.listdir(d) if f.lower() == "data_raw.sqlite3")
        except (OSError, ValueError):
            return 0
    return sorted(out, key=mtime, reverse=True)


def load_pos_config(config_path: str):
    """Read products + current tap wall from the backup's config.sqlite3."""
    products, lines = {}, []
    if not config_path:
        return products, lines
    c = sqlite3.connect(ro_uri(config_path), uri=True)
    try:
        pcols = {r[1] for r in c.execute("PRAGMA table_info(products)")}
        extra = ", ".join(x if x in pcols else f"NULL AS {x}" for x in ("style", "abv", "ibu"))   # v47
        for plu, name, brewery, ptype, price, style, abv, ibu in c.execute(
            f"SELECT plu, name, brewery, product_type, price_per_unit, {extra} FROM products"
        ):
            products[int(plu)] = {
                "name": name or f"PLU {plu}",
                "vendor": brewery or "",
                "category": PRODUCT_TYPE_CATEGORY.get(ptype, "Beer"),
                "retail_per_oz": (price or 0) / 100.0,
                "style": (style or "").strip(),
                "abv": (abv / 100.0) if isinstance(abv, (int, float)) and abv > 0 else None,     # 450 -> 4.5 %
                "ibu": ibu if isinstance(ibu, (int, float)) and ibu > 0 else None,
            }
        q = """
            SELECT l.line_name, l.device_id, p.line_num, p.plu,
                   p.fill_level_keg_size, p.fill_level_perc, p.tapping_date
            FROM config_client_device_lines l
            JOIN client_device_lines2plus p
              ON p.device_id = l.device_id AND p.line_num = l.line_num
            ORDER BY CAST(l.line_name AS INTEGER)
        """
        for line_name, device_id, line_num, plu, size, fill, tapped in c.execute(q):
            m = re.search(r"\d+", str(line_name))
            if not m or not plu:
                continue
            lines.append({
                "tap": int(m.group(0)), "device_id": int(device_id), "line_num": int(line_num),
                "plu": int(plu), "size_oz": float(size or 0), "fill_pct": (fill or 0) / 100.0,
                "tapped_epoch": int(tapped or 0),
            })
    finally:
        c.close()
    return products, lines


def names_match(a: str, b: str) -> bool:
    """Loose beverage-name match: one name contains the other ('Two Hearted' / 'Two Hearted IPA'),
    or they share at least two significant words ('Sierra N Hazy Little Thing' / 'Hazy Little Thing')."""
    na, nb = _norm(a), _norm(b)
    if not na or not nb:
        return False
    if na in nb or nb in na:
        return True
    words = lambda x: {w for w in re.findall(r"[a-z0-9]+", (x or "").lower()) if len(w) >= 3}
    return len(words(a) & words(b)) >= 2


def find_cooler_match(conn, plu, name):
    """Cooler keg to put on tap when the POS shows `plu`/`name` on a line: same PLU first, else a
    'PLU pending' keg whose name matches. Oldest delivery first. Returns (keg_id, how) or (None, None)."""
    rows = conn.execute(
        "SELECT keg_id, plu, beverage_name FROM keg_inventory_active WHERE status='IN_COOLER' "
        "ORDER BY received_date, keg_id").fetchall()
    for kid, kplu, kname in rows:
        if str(kplu or "").strip() == str(plu):
            return kid, "same PLU"
    for kid, kplu, kname in rows:
        if not str(kplu or "").strip() and names_match(kname, name):
            return kid, f"name match ('{kname}')"
    return None, None


def _previous_plu_on_tap(cur, tap):
    r = cur.execute("SELECT plu FROM tap_keg_ledger WHERE tap_number=? AND kicked_at IS NOT NULL "
                    "ORDER BY kicked_at DESC LIMIT 1", (tap,)).fetchone()
    return str(r[0]) if r else None


LEVEL_JUMP = 3.0           # level points the PourMyBev level must rise (beyond pours) to count as "set"
LEVEL_NEW = 85.0           # new date on a line (Configure Valves) with the level set at least this high...
REDATE_SHARE = 0.5         #    ...and a keg of that beer waiting in the cooler or the old keg this much used = new keg
JUMP_SHARE_COOLER = 0.7    # level raised (Set Keg Levels only): new keg if a keg waits in the cooler and the old one is this used
SHARE_EMPTY = 0.9          # either case: new keg if the portal's keg is at least this much sold + comped
# PourMyBev's own level is NOT trusted on its own: it counts cleaning pours (mostly water) and its keg sizes can be
# wrong, so staff reset drained levels on kegs that are far from empty.
SYNC_NOTES = []            # messages from the last sync, shown in the import result


def _line_pours(conn, device_id, plu, after, until=None):
    """All pours (incl. cleaning: PourMyBev's level counts them) of plu on a controller after a time, oldest first."""
    sql = "SELECT local_ts, volume_oz FROM pour_log WHERE device_id=? AND plu=? AND local_ts>?"
    args = [device_id, str(plu), after]
    if until:
        sql += " AND local_ts<=?"
        args.append(until)
    return conn.execute(sql + " ORDER BY local_ts", args).fetchall()


def _keg_used_share(conn, keg_id):
    """Share of a keg already poured as the portal counts it (paid + comp, plus cleaning only when Settings
    counts cleaning as waste), from the current daily_tap_sales."""
    r = conn.execute("SELECT l.size_oz, COALESCE(SUM(d.total_volume_oz),0) FROM tap_keg_ledger l "
                     "LEFT JOIN daily_tap_sales d ON d.keg_id=l.keg_id WHERE l.keg_id=? GROUP BY l.keg_id", (keg_id,)).fetchone()
    if not r or not r[0]:
        return 0.0
    return r[1] / r[0]


def _new_keg_or_correction(conn, keg_id, level_set, kind, cooler_waiting):
    """PourMyBev's keg level was set on a line that keeps the same beer: new keg or correction?
    kind 'redate' = the line also got a new date (Configure Valves); 'jump' = only Set Keg Levels.
    PourMyBev's level isn't trusted on its own (it counts cleaning pours and can use a wrong keg size), so the
    portal's own keg usage (sold + comped) and a received keg waiting in the cooler decide."""
    share = _keg_used_share(conn, keg_id)
    if share >= SHARE_EMPTY:
        return True, f"old keg {share:.0%} used", share
    if kind == "redate" and level_set is not None and level_set >= LEVEL_NEW and (cooler_waiting or share >= REDATE_SHARE):
        return True, (f"line re-coupled at {level_set:.0f}%" + (" with a keg of this beer waiting in the cooler" if cooler_waiting
                      else f", old keg {share:.0%} used")), share
    if kind == "jump" and cooler_waiting and share >= JUMP_SHARE_COOLER:
        return True, f"level set back up, a keg of this beer was waiting in the cooler and the old keg is {share:.0%} used", share
    detail = f"old keg only {share:.0%} used"
    if level_set is not None:
        detail += f", level set to {level_set:.0f}%"
    return False, detail, share


def sync_catalog_and_taps(conn, products, lines, backup_latest=None):
    """Refresh PLU catalog + tap_line_config from the POS. Returns list of (tap, line dict) whose
    keg differs from the open ledger keg (i.e. needs seeding / swapping)."""
    cur = conn.cursor()
    for plu, p in products.items():
        cur.execute(
            """INSERT INTO plu_catalog (plu, name, vendor, category, retail_per_oz, pmb_style, abv, ibu) VALUES (?,?,?,?,?,?,?,?)
               ON CONFLICT(plu) DO UPDATE SET name=excluded.name, vendor=excluded.vendor,
                    category=excluded.category, retail_per_oz=excluded.retail_per_oz,
                    pmb_style=excluded.pmb_style, abv=excluded.abv, ibu=excluded.ibu""",
            (str(plu), p["name"], p["vendor"], p["category"], p["retail_per_oz"], p.get("style"), p.get("abv"), p.get("ibu")),
        )
    changes = []
    SYNC_NOTES.clear()
    # PourMyBev's levels in this backup are as of its own latest pour (an older backup imported later must not
    # look like levels going back up).
    latest_pour = backup_latest or cur.execute("SELECT MAX(local_ts) FROM pour_log").fetchone()[0] or ""
    if lines:
        rebuild_daily_sales(conn)      # keg usage including the pours just imported (for level checks)
    if lines:
        # Lines PourMyBev has no product on are empty: forget the last beer shown there.
        assigned = {ln["tap"] for ln in lines}
        for (tap,) in cur.execute("SELECT tap_number FROM tap_line_config").fetchall():
            if tap not in assigned:
                cur.execute("UPDATE tap_line_config SET current_plu=NULL, beverage_name=NULL, category=NULL, vendor=NULL, "
                            "updated_at=DATETIME('now') WHERE tap_number=? AND current_plu IS NOT NULL", (tap,))
    for ln in lines:
        p = products.get(ln["plu"], {"name": f"PLU {ln['plu']}", "vendor": "", "category": "Beer", "retail_per_oz": 0.0})
        prev = cur.execute("SELECT current_plu, pmb_level, pmb_level_size, pmb_level_asof FROM tap_line_config WHERE tap_number=?",
                           (ln["tap"],)).fetchone() or (None, None, None, None)
        level_now = ln.get("fill_pct")
        if prev[3] and latest_pour and latest_pour < prev[3]:
            prev = (prev[0], None, None, None)          # older backup than the last one: no level comparison
        else:
            cur.execute("UPDATE tap_line_config SET pmb_level=?, pmb_level_size=?, pmb_level_asof=? WHERE tap_number=?",
                        (level_now, ln["size_oz"] or None, latest_pour, ln["tap"]))
        cur.execute(
            """UPDATE tap_line_config SET current_plu=?, beverage_name=?, category=?, vendor=?,
                   default_keg_size_oz=?, retail_per_oz=?, updated_at=DATETIME('now'), device_id=?, line_num=?
               WHERE tap_number=?""",
            (str(ln["plu"]), p["name"], p["category"], p["vendor"], ln["size_oz"], p["retail_per_oz"],
             ln["device_id"], ln["line_num"], ln["tap"]),
        )
        cur.execute(
            "SELECT keg_id, plu, tapped_at, pos_tapped_epoch FROM tap_keg_ledger WHERE tap_number=? AND kicked_at IS NULL",
            (ln["tap"],),
        )
        open_keg = cur.fetchone()
        tapped_local = local_ts(ln["tapped_epoch"]) if ln["tapped_epoch"] else "2000-01-01 00:00:00"
        if open_keg is None:
            gone = cur.execute(
                "SELECT m.keg_id, k.plu, m.moved_at FROM keg_moves m JOIN tap_keg_ledger k USING (keg_id) "
                "WHERE m.from_tap=? ORDER BY m.moved_at DESC LIMIT 1", (ln["tap"],)).fetchone()
            last_kick = cur.execute("SELECT MAX(kicked_at) FROM tap_keg_ledger WHERE tap_number=?", (ln["tap"],)).fetchone()[0]
            if (gone and str(gone[1]) == str(ln["plu"]) and (not last_kick or last_kick <= gone[2])
                    and (not ln["tapped_epoch"] or tapped_local <= gone[2])):
                print(f"[SYNC] Tap {ln['tap']}: keg #{gone[0]} was moved off this tap at {gone[2]}; PourMyBev still shows "
                      f"PLU {ln['plu']} here (not updated yet) - nothing to do.")
                continue
            done = cur.execute("SELECT keg_id, kicked_at FROM tap_keg_ledger WHERE tap_number=? AND plu=? AND kicked_at IS NOT NULL "
                               "ORDER BY kicked_at DESC LIMIT 1", (ln["tap"], str(ln["plu"]))).fetchone()
            if done and (not last_kick or last_kick <= done[1]) and (not ln["tapped_epoch"] or tapped_local <= done[1]):
                # The keg was marked finished in the portal and PourMyBev hasn't been re-tapped since. A new keg shows
                # as pours after the finish time or as PourMyBev's level going back up.
                later = cur.execute("SELECT MIN(local_ts) FROM pour_log WHERE device_id=? AND plu=? AND local_ts>?",
                                    (ln["device_id"], str(ln["plu"]), done[1])).fetchone()[0]
                rose = (prev[1] is not None and level_now is not None and prev[2] and prev[3] and str(prev[0]) == str(ln["plu"])
                        and level_now > prev[1] - sum(v for _, v in _line_pours(conn, ln["device_id"], ln["plu"], prev[3])) / prev[2] * 100 + LEVEL_JUMP)
                if later or rose:
                    when = (datetime.strptime(later, "%Y-%m-%d %H:%M:%S") - timedelta(seconds=1)).strftime("%Y-%m-%d %H:%M:%S") if later \
                        else (latest_pour or done[1])
                    msg = (f"Tap {ln['tap']}: keg #{done[0]} was finished at {done[1][:16]}; "
                           + ("it has poured again since" if later else "PourMyBev's level went back up") +
                           f" - a new keg of '{p['name']}' went on around {when[:16]}.")
                    print(f"[SYNC] {msg}")
                    SYNC_NOTES.append(msg)
                    changes.append(("seed", ln, p, when))
                else:
                    print(f"[SYNC] Tap {ln['tap']}: keg #{done[0]} was marked finished at {done[1][:16]} and PourMyBev hasn't had a "
                          f"new keg put on since - nothing to do.")
                continue
            changes.append(("seed", ln, p, tapped_local))
            continue
        keg_id, keg_plu, keg_tapped, keg_pos_epoch = open_keg
        moved_in = cur.execute("SELECT MAX(moved_at) FROM keg_moves WHERE keg_id=? AND to_tap=?",
                               (keg_id, ln["tap"])).fetchone()[0]
        if moved_in:
            keg_tapped = max(keg_tapped, moved_in)      # it has been on THIS tap since the move
            if str(keg_plu or "").strip() and str(keg_plu) != str(ln["plu"]) and (
                    not ln["tapped_epoch"] or tapped_local < moved_in):
                print(f"[SYNC] Tap {ln['tap']}: keg #{keg_id} was moved here at {moved_in}; PourMyBev still shows the "
                      f"previous product (PLU {ln['plu']}) - waiting for the line to be re-tapped there.")
                continue
        if not str(keg_plu or "").strip():
            # Keg tapped in the portal before it had a PLU. Take the PLU the POS now shows on this line,
            # unless the POS still shows the previous keg's product (not updated yet) - then keep waiting.
            prev_plu = _previous_plu_on_tap(cur, ln["tap"])
            pos_not_updated = (prev_plu == str(ln["plu"]) and
                               (not ln["tapped_epoch"] or tapped_local < keg_tapped))
            if pos_not_updated:
                print(f"[SYNC] Tap {ln['tap']}: keg #{keg_id} is waiting for its PLU - the POS still shows "
                      f"the previous product (PLU {ln['plu']}).")
                continue
            before = {"plu": keg_plu}
            cur.execute("UPDATE tap_keg_ledger SET plu=?, pos_tapped_epoch=?, "
                        "retail_per_oz=CASE WHEN COALESCE(retail_per_oz,0)=0 THEN ? ELSE retail_per_oz END "
                        "WHERE keg_id=?", (str(ln["plu"]), ln["tapped_epoch"] or None, p["retail_per_oz"], keg_id))
            cur.execute("UPDATE keg_inventory_active SET plu=?, "
                        "retail_per_oz=CASE WHEN COALESCE(retail_per_oz,0)=0 THEN ? ELSE retail_per_oz END "
                        "WHERE keg_id=?", (str(ln["plu"]), p["retail_per_oz"], keg_id))
            log_edit(conn, keg_id, "plu_assigned_from_pos", before, {"plu": str(ln["plu"]), "pos_name": p["name"]})
            changes.append(("assigned", ln, p, tapped_local))
            print(f"[SYNC] Tap {ln['tap']}: keg #{keg_id} now has PLU {ln['plu']} ('{p['name']}') from the POS.")
            continue
        size_pmb = ln["size_oz"] or 0
        # v48: staff re-set PourMyBev's capacity for this line (the keg holds more or less than PMB was told) - the same
        # keg: never read the level change that goes with it as a new keg, and offer to use the new capacity.
        capacity_changed = bool(prev[2] and size_pmb and str(prev[0]) == str(ln["plu"])
                                and abs(size_pmb - prev[2]) / prev[2] > 0.02)
        if capacity_changed:
            ksize = cur.execute("SELECT size_oz FROM tap_keg_ledger WHERE keg_id=?", (keg_id,)).fetchone()[0]
            if ksize and abs(size_pmb - ksize) / ksize > 0.02 and not cur.execute(
                    "SELECT 1 FROM size_suggestions WHERE keg_id=? AND pmb_size=? AND status<>'open'", (keg_id, size_pmb)).fetchone():
                cur.execute("DELETE FROM size_suggestions WHERE keg_id=? AND status='open'", (keg_id,))
                cur.execute("INSERT INTO size_suggestions (keg_id, tap_number, keg_size, pmb_size, pmb_old_size, found_at) "
                            "VALUES (?,?,?,?,?,?)", (keg_id, ln["tap"], ksize, size_pmb, prev[2], latest_pour or ""))
                msg = (f"Tap {ln['tap']}: PourMyBev's capacity for this line was changed from {prev[2]:.0f} to {size_pmb:.0f} oz; "
                       f"keg #{keg_id} is {ksize:.0f} oz in PMB Inventory Manager - see the tap wall to apply the new size.")
                print(f"[SYNC] {msg}")
                SYNC_NOTES.append(msg)
        def level_before(at):
            """PourMyBev's level just before `at`, from the last import's level minus the pours since."""
            if prev[1] is None or not prev[2] or not prev[3] or str(prev[0]) != str(ln["plu"]) or at <= prev[3]:
                return None
            used = sum(v for _, v in _line_pours(conn, ln["device_id"], ln["plu"], prev[3], at))
            return prev[1] - used / prev[2] * 100

        def same_beer_redated():
            """The line got a new PourMyBev date but kept the beer: new keg or just a level fix?"""
            level_set = None
            if level_now is not None and size_pmb:
                level_set = level_now + sum(v for _, v in _line_pours(conn, ln["device_id"], ln["plu"], tapped_local)) / size_pmb * 100
            waiting = bool(find_cooler_match(conn, ln["plu"], p["name"])[0])
            new, why, share = _new_keg_or_correction(conn, keg_id, level_set, "redate", waiting)
            if new and capacity_changed:
                new, why = False, f"PourMyBev's capacity was changed to {size_pmb:.0f} oz at the same time - the same keg, re-set"
            if new:
                changes.append(("swap", ln, p, tapped_local))
                return
            cur.execute("UPDATE tap_keg_ledger SET pos_tapped_epoch=? WHERE keg_id=?", (ln["tapped_epoch"], keg_id))
            note_correction(level_set, why, tapped_local)

        def note_correction(level_set, why, when):
            log_edit(conn, keg_id, "pmb_level_correction", None,
                     {"tap": ln["tap"], "level_now": level_now, "level_set": round(level_set, 1) if level_set is not None else None,
                      "pmb_size_oz": size_pmb, "when": when, "why": why})
            msg = (f"Tap {ln['tap']}: PourMyBev's keg level was changed (now {level_now:.0f}%) but keg #{keg_id} is kept - "
                   f"treated as a level correction ({why}). If a new keg did go on, use Swap on that tap with the time.")
            ksize = cur.execute("SELECT size_oz FROM tap_keg_ledger WHERE keg_id=?", (keg_id,)).fetchone()[0]
            if size_pmb and ksize and abs(size_pmb - ksize) / ksize > 0.02:
                msg += f" PourMyBev now says this keg is {size_pmb:.0f} oz; the portal has {ksize:.0f} oz - Edit keg #{keg_id} if {size_pmb:.0f} is right."
            print(f"[SYNC] {msg}")
            SYNC_NOTES.append(msg)

        def level_jump_check():
            """Same beer, same date: did someone set PourMyBev's level back up since the last import?"""
            if level_now is None or prev[1] is None or not prev[2] or not prev[3] or str(prev[0]) != str(ln["plu"]):
                return
            since = _line_pours(conn, ln["device_id"], ln["plu"], prev[3])
            expected = prev[1] - sum(v for _, v in since) / prev[2] * 100
            if level_now <= expected + LEVEL_JUMP:
                return
            waiting = bool(find_cooler_match(conn, ln["plu"], p["name"])[0])
            new, why, share = _new_keg_or_correction(conn, keg_id, None, "jump", waiting)
            if new and capacity_changed:
                new, why = False, f"PourMyBev's capacity was changed to {size_pmb:.0f} oz at the same time - the same keg, re-set"
            if not new:
                note_correction(None, why, f"between {prev[3][:16]} and {latest_pour[:16]}")
                return
            # When was the new keg put on? Assume it was set to 100%: the latest pours that add up to the level
            # used since then belong to the new keg; it went on just before the first of them.
            target = (100 - level_now) / 100 * (size_pmb or prev[2])
            first_new, acc = None, 0.0
            for ts, v in reversed(since):
                if acc >= target - 0.5:
                    break
                acc += v
                first_new = ts
            when_dt = datetime.strptime(first_new, "%Y-%m-%d %H:%M:%S") - timedelta(seconds=1) if first_new else \
                datetime.strptime(latest_pour or prev[3], "%Y-%m-%d %H:%M:%S")
            when = max(when_dt, datetime.strptime(prev[3], "%Y-%m-%d %H:%M:%S") + timedelta(seconds=1)).strftime("%Y-%m-%d %H:%M:%S")
            if when <= keg_tapped:
                return
            msg = (f"Tap {ln['tap']}: PourMyBev's keg level went back up to {level_now:.0f}% ({why}) - a new keg of "
                   f"'{p['name']}' went on " + (f"around {when[:16]}." if first_new else
                   f"after {prev[3][:16]} (no pours of it yet; recorded at {when[:16]} - Edit the tapped time if you know it)."))
            print(f"[SYNC] {msg}")
            SYNC_NOTES.append(msg)
            changes.append(("swap", ln, p, when))

        if str(keg_plu) != str(ln["plu"]):
            changes.append(("swap", ln, p, tapped_local))
        elif ln["tapped_epoch"] and keg_pos_epoch:
            # POS re-tap is detected by its own tapping date changing, so hand-corrected
            # tapped_at values on our side never trigger a phantom swap.
            if ln["tapped_epoch"] - keg_pos_epoch > 3600:
                same_beer_redated()
            else:
                level_jump_check()
        elif ln["tapped_epoch"] and tapped_local > keg_tapped and (
            datetime.strptime(tapped_local, "%Y-%m-%d %H:%M:%S") - datetime.strptime(keg_tapped, "%Y-%m-%d %H:%M:%S")
        ).total_seconds() > 3600:
            gap_h = (datetime.strptime(tapped_local, "%Y-%m-%d %H:%M:%S")
                     - datetime.strptime(keg_tapped, "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
            if gap_h <= 24:
                # Swapped in the portal, then re-tapped in PourMyBev later the same day: the same keg.
                cur.execute("UPDATE tap_keg_ledger SET pos_tapped_epoch=? WHERE keg_id=?", (ln["tapped_epoch"], keg_id))
                print(f"[SYNC] Tap {ln['tap']}: PourMyBev re-tap at {tapped_local} matches keg #{keg_id} "
                      f"swapped in the portal at {keg_tapped} ({gap_h:.1f} h earlier) - same keg.")
            else:
                same_beer_redated()
        elif ln["tapped_epoch"]:
            # Same keg as the POS reports: remember the POS tapping date for future comparisons.
            cur.execute("UPDATE tap_keg_ledger SET pos_tapped_epoch=? WHERE keg_id=?", (ln["tapped_epoch"], keg_id))
            level_jump_check()
    conn.commit()
    if SYNC_NOTES:
        print(f"[SYNC] {len(SYNC_NOTES)} note(s) about PourMyBev keg levels.")
    return changes


def apply_keg_changes(master_db_path: str, changes, lines=None):
    """Seed first-time kegs or auto-swap kegs the POS says were re-tapped. Uses tap_keg() so the
    outgoing keg is closed in the ledger (the archive is rebuilt afterwards). Kegs moved from one
    tap to another in PourMyBev are recognised first and stay the same keg."""
    moved_to = set()
    if lines:
        try:
            moved_to = detect_moves(master_db_path, changes, lines)
        except Exception as e:
            print(f"[SYNC WARNING] Could not apply kegs moved between taps ({e}); handling them as new kegs instead.")
    for kind, ln, p, tapped_local in changes:
        if ln["tap"] in moved_to:
            continue
        if kind == "assigned":
            continue                                   # PLU was filled in on the keg already on tap
        conn = sqlite3.connect(master_db_path)
        cur = conn.cursor()
        match_id, how = find_cooler_match(conn, ln["plu"], p["name"])
        if match_id:
            before = dict(zip(("plu", "beverage_name"), cur.execute(
                "SELECT plu, beverage_name FROM keg_inventory_active WHERE keg_id=?", (match_id,)).fetchone()))
            cur.execute("UPDATE keg_inventory_active SET plu=?, "
                        "retail_per_oz=CASE WHEN COALESCE(retail_per_oz,0)=0 THEN ? ELSE retail_per_oz END "
                        "WHERE keg_id=?", (str(ln["plu"]), p["retail_per_oz"], match_id))
            log_edit(conn, match_id, "auto_tapped_from_cooler", before,
                     {"plu": str(ln["plu"]), "tap": ln["tap"], "matched_by": how, "pos_name": p["name"]})
            conn.commit()
            conn.close()
            print(f"[SYNC] Tap {ln['tap']}: {kind} -> cooler keg #{match_id} ({how}) is now on tap as "
                  f"'{p['name']}' (PLU {ln['plu']}), tapped {tapped_local}")
            try:
                tap_keg(master_db_path, ln["tap"], match_id, tapped_at=tapped_local,
                        pos_tapped_epoch=ln["tapped_epoch"] or None, recompute=False)
                continue
            except ValueError as e:
                print(f"[SYNC WARNING] Tap {ln['tap']}: could not tap cooler keg #{match_id}: {e}")
                continue
        cost = lookup_default_cost(p["name"], ln["size_oz"])
        cur.execute(
            """INSERT INTO keg_inventory_active (plu, beverage_name, category, vendor, size_oz, keg_cost,
                   retail_per_oz, received_date, status, notes)
               VALUES (?,?,?,?,?,?,?,?, 'IN_COOLER', ?)""",
            (str(ln["plu"]), p["name"], p["category"], p["vendor"], max(ln["size_oz"], 1.0), cost,
             p["retail_per_oz"], tapped_local[:10],
             "Auto-created from POS backup (no matching keg in the cooler)" + ("" if cost else " - COST UNKNOWN, edit keg cost")),
        )
        keg_id = cur.lastrowid
        dist = default_distributor(conn, ln["plu"], p["vendor"], p["name"])
        if dist:
            cur.execute("UPDATE keg_inventory_active SET distributor=? WHERE keg_id=?", (dist, keg_id))
        conn.commit()
        conn.close()
        print(f"[SYNC] Tap {ln['tap']}: {kind} -> '{p['name']}' (PLU {ln['plu']}) tapped {tapped_local}, cost ${cost:.2f}"
              + (f", vendor {dist}" if dist else ""))
        try:
            tap_keg(master_db_path, ln["tap"], keg_id, tapped_at=tapped_local,
                    pos_tapped_epoch=ln["tapped_epoch"] or None, recompute=False)
        except ValueError as e:
            # e.g. the POS tapping date is older than a keg you entered by hand on that tap.
            print(f"[SYNC WARNING] Tap {ln['tap']}: could not auto-tap keg #{keg_id}: {e} "
                  f"It was left IN_COOLER - fix the times in the ledger and tap it manually.")


def get_setting(conn, key, default=None):
    try:
        r = conn.execute("SELECT value FROM app_settings WHERE key=?", (key,)).fetchone()
    except sqlite3.OperationalError:
        return default
    return r[0] if r and r[0] is not None else default


def set_setting(conn, key, value):
    conn.execute("INSERT INTO app_settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                 (key, str(value)))


ALERT_DEFAULTS = {"yield_alert_pct": 90.0, "comp_alert_pct": 50.0, "cost_alert_pct": 5.0}   # v54 (Phase 5)


def alert_levels(conn) -> dict:
    """Waste-watch and supplier-cost alert levels (Settings): yield below %, comps / cleaning up %, keg cost up %."""
    out = {}
    for k, d in ALERT_DEFAULTS.items():
        try:
            out[k] = float(get_setting(conn, k, d))
        except (TypeError, ValueError):
            out[k] = d
    return out


def cleaning_counts_as_waste(conn) -> bool:
    return get_setting(conn, "cleaning_as_waste", "0") == "1"


def cleaning_loss_oz(conn) -> float:
    """Beer lost from the keg each time a line is cleaned (the beer in the line before cleaning plus re-priming),
    used when cleaning pours themselves are not counted as beer. 0 = off."""
    try:
        return max(float(get_setting(conn, "cleaning_loss_oz", "0") or 0), 0.0)
    except ValueError:
        return 0.0


def store_staff_cards(conn, config_path):
    """Copy the backup's named cards (staff_cards) into our staff_cards table (names can change; cards are kept)."""
    if not config_path:
        return 0
    c = sqlite3.connect(ro_uri(config_path), uri=True)
    try:
        rows = c.execute("SELECT card_id, card_type, card_name, card_creator, tst_created, tst_lastused FROM staff_cards").fetchall()
    except sqlite3.OperationalError:
        return 0
    finally:
        c.close()
    conn.executemany(
        """INSERT INTO staff_cards (card_id, card_type, card_name, card_creator, created, last_used) VALUES (?,?,?,?,?,?)
           ON CONFLICT(card_id) DO UPDATE SET card_type=excluded.card_type, card_name=excluded.card_name,
               card_creator=excluded.card_creator, created=excluded.created, last_used=excluded.last_used""",
        [(int(cid), ctype, (name or "").strip() or f"card ...{str(cid)[-4:]}", creator or "",
          local_ts(cr) if cr else None, local_ts(lu) if lu else None) for cid, ctype, name, creator, cr, lu in rows])
    conn.commit()
    return len(rows)


def cards_by_day(conn, start, end):
    """Pours per day per named card (customer cards on one 'Customers' line), with ounces, $ charged and the
    beer's cost (each pour at the cost per oz of the keg it came from). start/end = 'YYYY-MM-DD', inclusive."""
    start, end = norm_ts(start, "Start date")[:10], norm_ts(end, "End date")[:10]
    if end < start:
        start, end = end, start
    names = {cid: (name, ctype) for cid, name, ctype in conn.execute("SELECT card_id, card_name, card_type FROM staff_cards")}
    cls = dict(conn.execute("SELECT card_type, class FROM card_types"))
    # Card types used by named (staff/admin/cleaning) cards; a pour on one of these types by a card that is no longer
    # in PourMyBev's list (deleted card) is an unnamed staff card, not a customer.
    staff_types = {t for _, t in names.values() if t is not None} | {t for t, k in cls.items() if k == "cleaning"}
    cpo = dict(conn.execute("SELECT keg_id, cost_per_oz FROM tap_keg_ledger"))
    keg_for = build_keg_matcher(conn)
    clean_waste = cleaning_counts_as_waste(conn)
    loss = 0.0 if clean_waste else cleaning_loss_oz(conn)
    seen_sessions = set()
    kind_label = {"comp": "Staff / comp", "cleaning": "Cleaning"}
    days, cards, no_cost_oz = {}, {}, 0.0
    for ts, card_id, ctype, dev, pour_tap, plu, oz, money in conn.execute(
            "SELECT local_ts, card_id, card_type, device_id, tap_number, plu, volume_oz, money FROM pour_log "
            "WHERE local_ts>=? AND local_ts<=? ORDER BY local_ts", (start, end + " 23:59:59")):
        if card_id in names:
            name, nt = names[card_id]
            kind = kind_label.get(cls.get(nt if nt is not None else ctype), "Staff")
            key = (name, kind, card_id)
        elif ctype in staff_types:
            key = (f"Unnamed card ...{str(card_id)[-4:]}", kind_label.get(cls.get(ctype), "Staff"), card_id)
        else:
            key = ("Customers (all customer cards)", "Customer", 0)
        _, keg_id = keg_for(dev, pour_tap, str(plu), ts)
        if key[1] == "Cleaning" and not clean_waste:
            # Cleaning pours are mostly water/cleaner: only the set beer loss per line per cleaning session costs beer.
            cost = 0.0
            sess = (ts[:10], dev, str(plu))
            if loss and sess not in seen_sessions:
                seen_sessions.add(sess)
                cost = loss * (cpo.get(keg_id) or 0)
        else:
            cost = oz * (cpo.get(keg_id) or 0)
            if not keg_id or not cpo.get(keg_id):
                no_cost_oz += oz
        for bucket in (days.setdefault((ts[:10],) + key, [0, 0.0, 0.0, 0.0]), cards.setdefault(key, [0, 0.0, 0.0, 0.0, set()])):
            bucket[0] += 1
            bucket[1] += oz
            bucket[2] += money
            bucket[3] += cost
        cards[key][4].add(ts[:10])
    order = lambda k: (k[1] == "Customer", k[1], k[0].lower())
    rows = [{"date": d, "card": n, "kind": k, "pours": v[0], "oz": round(v[1], 1), "sales": round(v[2], 2), "cost": round(v[3], 2)}
            for (d, n, k, _), v in sorted(days.items(), key=lambda x: (x[0][0], order(x[0][1:])), reverse=False)]
    totals = [{"card": n, "kind": k, "days": len(v[4]), "pours": v[0], "oz": round(v[1], 1), "sales": round(v[2], 2), "cost": round(v[3], 2)}
              for (n, k, _), v in sorted(cards.items(), key=lambda x: order(x[0]))]
    latest = conn.execute("SELECT MAX(local_ts) FROM pour_log").fetchone()[0]
    return {"start": start, "end": end, "rows": rows, "totals": totals, "no_cost_oz": round(no_cost_oz, 1), "cleaning_costed": clean_waste,
            "cleaning_loss_oz": loss,
            "named_cards": len(names), "data_through": latest}


def cards_csv_bytes(rep) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Date", "Card", "Kind", "Pours", "Ounces", "Charged $", "Beer cost $"])
    for r in rep["rows"]:
        w.writerow([r["date"], r["card"], r["kind"], r["pours"], r["oz"], f"{r['sales']:.2f}", f"{r['cost']:.2f}"])
    w.writerow([])
    w.writerow([f"Totals {rep['start']} to {rep['end']}", "Card", "Kind", "Pours", "Ounces", "Charged $", "Beer cost $", "Days"])
    for t in rep["totals"]:
        w.writerow(["", t["card"], t["kind"], t["pours"], t["oz"], f"{t['sales']:.2f}", f"{t['cost']:.2f}", t["days"]])
    return buf.getvalue().encode("utf-8-sig")


def load_pos_extras(config_path):
    """Staff cards (card type + name) and happy-hour events from the backup's config.sqlite3."""
    staff, happy = [], []
    if not config_path:
        return staff, happy
    c = sqlite3.connect(ro_uri(config_path), uri=True)
    try:
        try:
            staff = list(c.execute("SELECT card_type, card_name FROM staff_cards"))
        except sqlite3.OperationalError:
            pass
        try:
            for hid, name, sd, st, ed, et, level, plus in c.execute(
                    "SELECT happy_id, happy_name, start_date, start_time, end_date, end_time, price_level, affected_plus "
                    "FROM happyhours"):
                if not sd or not ed:
                    print(f"[INGEST] Happy hour '{name}' repeats weekly; only dated events are tracked - skipped.")
                    continue
                happy.append((hid, name, f"{sd} {int(st or 0) // 60:02d}:{int(st or 0) % 60:02d}:00",
                              f"{ed} {int(et or 0) // 60:02d}:{int(et or 0) % 60:02d}:00", level, plus or ""))
        except sqlite3.OperationalError:
            pass
    finally:
        c.close()
    return staff, happy


def refresh_card_types(conn, staff):
    """Classify each card type for $0 pours: 'cleaning' when most of its staff cards are named like
    cleaning cards ('James Cleaning', 'Test Clean'), otherwise 'comp'. A class you set in Settings is kept."""
    names = {}
    for ctype, cname in staff:
        names.setdefault(int(ctype), []).append(cname or "")
    for ctype, pours, zero, oz, zero_oz in conn.execute(
            "SELECT card_type, COUNT(*), SUM(money = 0), SUM(volume_oz), SUM(CASE WHEN money = 0 THEN volume_oz ELSE 0 END) "
            "FROM pour_log WHERE card_type IS NOT NULL GROUP BY card_type").fetchall():
        nm = names.get(int(ctype), [])
        cleaning = nm and sum(1 for n in nm if "clean" in n.lower()) * 2 >= len(nm)
        auto = "cleaning" if cleaning else "comp"
        conn.execute(
            """INSERT INTO card_types (card_type, class, auto_class, user_set, staff_names, pours, zero_pours, oz, zero_oz)
               VALUES (?, ?, ?, 0, ?, ?, ?, ?, ?)
               ON CONFLICT(card_type) DO UPDATE SET auto_class=excluded.auto_class,
                   class=CASE WHEN card_types.user_set=1 THEN card_types.class ELSE excluded.auto_class END,
                   staff_names=excluded.staff_names, pours=excluded.pours, zero_pours=excluded.zero_pours,
                   oz=excluded.oz, zero_oz=excluded.zero_oz""",
            (int(ctype), auto, auto, ", ".join(nm[:8]) + (f" (+{len(nm) - 8} more)" if len(nm) > 8 else ""),
             pours, zero or 0, round(oz or 0, 1), round(zero_oz or 0, 1)))
    conn.commit()


def store_happy_hours(conn, happy):
    if not happy:
        return
    conn.execute("DELETE FROM happy_hours")
    conn.executemany("INSERT INTO happy_hours (happy_id, name, start_ts, end_ts, price_level, affected_plus) "
                     "VALUES (?,?,?,?,?,?)", happy)
    conn.commit()


def save_settings(db_path, body):
    """Settings window: whether cleaning pours count against kegs, and the class of each card type."""
    conn = sqlite3.connect(db_path)
    try:
        before = {"cleaning_as_waste": get_setting(conn, "cleaning_as_waste", "0"),
                  "cleaning_loss_oz": get_setting(conn, "cleaning_loss_oz", "0"),
                  "classes": dict(conn.execute("SELECT card_type, class FROM card_types"))}
        if "cleaning_as_waste" in body:
            set_setting(conn, "cleaning_as_waste", "1" if body["cleaning_as_waste"] in (True, "1", 1, "true", "yes") else "0")
        if "cleaning_loss_oz" in body:
            try:
                loss = float(body["cleaning_loss_oz"] or 0)
            except (TypeError, ValueError):
                raise ValueError("Beer lost per cleaning must be a number of ounces (0 = off).")
            if not 0 <= loss <= 64:
                raise ValueError("Beer lost per cleaning must be between 0 and 64 oz.")
            set_setting(conn, "cleaning_loss_oz", f"{loss:g}")
        for k_, (lo_, hi_) in {"yield_alert_pct": (1, 100), "comp_alert_pct": (1, 1000), "cost_alert_pct": (0.1, 100)}.items():
            if k_ in body:                               # v54 (Phase 5): alert levels
                try:
                    v_ = float(body[k_])
                except (TypeError, ValueError):
                    raise ValueError(f"{k_.replace('_', ' ')} must be a number.")
                if not lo_ <= v_ <= hi_:
                    raise ValueError(f"{k_.replace('_', ' ')} must be between {lo_:g} and {hi_:g}.")
                set_setting(conn, k_, f"{v_:g}")
        if "opening_hours" in body:                      # v54 (Phase 5): [first hour, closing hour], e.g. [7, 22]
            try:
                o_, c_ = (int(x) for x in body["opening_hours"])
            except (TypeError, ValueError):
                raise ValueError("Opening hours must be two whole hours, e.g. 7 and 22.")
            if not 0 <= o_ < c_ <= 24:
                raise ValueError("Opening hours: the opening hour must be before the closing hour (0-24).")
            set_setting(conn, "opening_hours", f"{o_}-{c_}")
        for ctype, cls in (body.get("card_classes") or {}).items():
            if cls not in ("comp", "cleaning"):
                raise ValueError(f"Card type {ctype}: class must be comp or cleaning.")
            conn.execute("UPDATE card_types SET class=?, user_set=CASE WHEN class<>? THEN 1 ELSE user_set END "
                         "WHERE card_type=?", (cls, cls, int(ctype)))
        after = {"cleaning_as_waste": get_setting(conn, "cleaning_as_waste", "0"),
                 "cleaning_loss_oz": get_setting(conn, "cleaning_loss_oz", "0"),
                 "classes": dict(conn.execute("SELECT card_type, class FROM card_types"))}
        log_edit(conn, None, "settings", before, after)
        conn.commit()
        recompute_all(conn)
    finally:
        conn.close()
    return "Settings saved - sales, kegs and reports recalculated."


def get_data_start(conn):
    """The 'data starts on' cutoff ('YYYY-MM-DD 00:00:00') or None when all history is kept."""
    try:
        r = conn.execute("SELECT data_start_date FROM sync_state WHERE id=1").fetchone()
    except sqlite3.OperationalError:
        return None
    return r[0] if r and r[0] else None


def build_keg_matcher(conn):
    """Returns keg_for(device_id, pour_tap, plu, local_ts) -> (tap_number, keg_id or 0)."""
    cur = conn.cursor()
    device_taps = {}
    for tap, dev in cur.execute("SELECT tap_number, device_id FROM tap_line_config WHERE device_id IS NOT NULL"):
        device_taps.setdefault(dev, []).append(tap)
    kegs = {}
    segs = keg_segments(conn)
    for keg_id, plu in cur.execute("SELECT keg_id, plu FROM tap_keg_ledger"):
        for tap, t0, t1 in segs.get(keg_id, ()):
            kegs.setdefault((tap, str(plu)), []).append((t0, t1, keg_id))
    for v in kegs.values():
        v.sort(key=lambda x: x[0])

    def keg_for(dev, pour_tap, plu, ts):
        taps = list(device_taps.get(dev, ()))
        if pour_tap and pour_tap not in taps:
            taps.append(pour_tap)
        for tap in taps:
            for t0, t1, keg_id in kegs.get((tap, plu), ()):
                if ts >= t0 and (t1 is None or ts < t1):
                    return tap, keg_id
        return pour_tap, 0
    return keg_for


def purge_before(db_path, start_date):
    """Set the 'data starts on' date and remove everything older:
    - kegs kicked on/before that date (ledger + archive),
    - pours before that date, EXCEPT pours belonging to a keg that was still on tap at the cutoff
      (so its poured-to-date, % remaining and yield stay correct).
    Future imports skip pours older than the date. A copy of the database is saved first."""
    cutoff = norm_ts(start_date, "Data start date")
    if cutoff[11:] != "00:00:00":
        cutoff = cutoff[:10] + " 00:00:00"
    backup = None
    if os.path.exists(db_path):
        backup = f"{os.path.splitext(db_path)[0]}.before-purge-{datetime.now().strftime('%Y%m%d-%H%M%S')}.sqlite3"
        src = sqlite3.connect(db_path)
        dst = sqlite3.connect(backup)
        src.backup(dst)
        dst.close()
        src.close()
        print(f"[PURGE] Saved a copy of the database to {backup}")
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        old = get_data_start(conn)
        old_kegs = cur.execute("SELECT keg_id FROM tap_keg_ledger WHERE kicked_at IS NOT NULL AND kicked_at <= ?",
                               (cutoff,)).fetchall()
        for (kid,) in old_kegs:
            cur.execute("DELETE FROM keg_performance_archive WHERE keg_id=?", (kid,))
        cur.execute("DELETE FROM tap_keg_ledger WHERE kicked_at IS NOT NULL AND kicked_at <= ?", (cutoff,))
        cur.execute("DELETE FROM keg_moves WHERE keg_id NOT IN (SELECT keg_id FROM tap_keg_ledger)")
        keg_for = build_keg_matcher(conn)
        doomed = []
        for card_id, t0, plu, dev, tap, ts in cur.execute(
                "SELECT card_id, tst_start, plu, device_id, tap_number, local_ts FROM pour_log WHERE local_ts < ?",
                (cutoff,)).fetchall():
            if keg_for(dev, tap, str(plu), ts)[1] == 0:
                doomed.append((card_id, t0, plu))
        cur.executemany("DELETE FROM pour_log WHERE card_id=? AND tst_start=? AND plu=?", doomed)
        cur.execute("UPDATE sync_state SET data_start_date=? WHERE id=1", (cutoff,))
        kept = cur.execute("SELECT COUNT(*) FROM pour_log WHERE local_ts < ?", (cutoff,)).fetchone()[0]
        log_edit(conn, None, "purge_before", {"data_start_date": old},
                 {"data_start_date": cutoff, "kegs_removed": len(old_kegs), "pours_removed": len(doomed),
                  "pre_cutoff_pours_kept_for_open_kegs": kept, "backup_file": backup})
        conn.commit()
        recompute_all(conn)
        conn.execute("VACUUM")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    msg = (f"Data now starts {cutoff[:10]}: removed {len(old_kegs)} kicked keg(s) and {len(doomed):,} older pours "
           f"(kept {kept:,} pre-{cutoff[:10]} pours that belong to kegs still on tap at that date). "
           f"Backup saved as {os.path.basename(backup) if backup else 'n/a'}.")
    print(f"[PURGE] {msg}")
    return msg


def rebuild_daily_sales(conn):
    """Recompute daily_tap_sales from pour_log + ledger. Safe to run repeatedly.

    A pour belongs to a ledger keg when the keg's tap is fed by the same POS controller (device),
    the PLU matches and the pour falls in the keg's [tapped_at, kicked_at) window. This lets
    historical kegs you enter by hand pick up pours of products that are no longer on the wall."""
    cur = conn.cursor()
    keg_for = build_keg_matcher(conn)
    cutoff = get_data_start(conn) or ""
    cleaning_types = {r[0] for r in cur.execute("SELECT card_type FROM card_types WHERE class='cleaning'")}
    count_cleaning = cleaning_counts_as_waste(conn)
    happy = []
    for st, et, plus in cur.execute("SELECT start_ts, end_ts, affected_plus FROM happy_hours WHERE price_level > 0"):
        happy.append((st, et, {p.strip() for p in (plus or "").split(",") if p.strip()} or None))

    def in_happy_hour(ts, plu):
        return any(st <= ts < et and (plus is None or plu in plus) for st, et, plus in happy)

    # bucket: [pours, oz out of keg, sales, paid n, paid oz, comp n, comp oz, clean n, clean oz, hh n, hh oz, hh sales]
    buckets = {}
    runs, open_run = [], {}
    cur.execute("SELECT local_ts, device_id, tap_number, plu, volume_oz, money, card_type FROM pour_log ORDER BY local_ts")
    for ts, dev, pour_tap, plu, vol, money, ctype in cur.fetchall():
        tap, keg_id = keg_for(dev, pour_tap, str(plu), ts)
        key = (ts[:10], tap, f"Line {tap}" if tap else "Off-wall (retired/unmapped)", plu, keg_id)
        b = buckets.setdefault(key, [0, 0.0, 0.0, 0, 0.0, 0, 0.0, 0, 0.0, 0, 0.0, 0.0])
        if money > 0:
            kind = "paid"
        elif ctype in cleaning_types:
            kind = "cleaning"
        else:
            kind = "comp"
        if kind != "cleaning" or count_cleaning:
            b[0] += 1
            b[1] += vol
        b[2] += money
        if kind == "paid":
            b[3] += 1
            b[4] += vol
            if happy and in_happy_hour(ts, str(plu)):
                b[9] += 1
                b[10] += vol
                b[11] += money
        elif kind == "comp":
            b[5] += 1
            b[6] += vol
        else:
            b[7] += 1
            b[8] += vol
        rk = (dev, str(plu))
        if ts < cutoff or kind == "cleaning":
            continue                      # line cleaning never asks you to create a keg
        if keg_id:
            open_run.pop(rk, None)        # an assigned pour ends the current unassigned run
        else:
            r = open_run.get(rk)
            if r is None:
                r = open_run[rk] = {"device_id": dev, "plu": str(plu), "current_tap": pour_tap or 0,
                                    "first_ts": ts, "last_ts": ts, "n": 0, "oz": 0.0, "money": 0.0}
                runs.append(r)
            r["last_ts"] = ts
            r["n"] += 1
            r["oz"] += vol
            r["money"] += money
    loss = 0.0 if count_cleaning else cleaning_loss_oz(conn)
    if loss > 0:
        # One cleaning session per line (controller + product) per day: that much beer left the keg on the line.
        sessions = {}
        for ts, dev, pour_tap, plu, ctype in cur.execute(
                "SELECT local_ts, device_id, tap_number, plu, card_type FROM pour_log WHERE money=0 ORDER BY local_ts"):
            if ctype in cleaning_types and ts >= cutoff:
                sessions.setdefault((ts[:10], dev, str(plu)), (ts, pour_tap))
        for (day, dev, plu), (ts, pour_tap) in sessions.items():
            tap, keg_id = keg_for(dev, pour_tap, plu, ts)
            if not keg_id:
                continue                      # no keg known on that line: nothing to charge
            b = buckets.setdefault((day, tap, f"Line {tap}" if tap else "Off-wall (retired/unmapped)", plu, keg_id),
                                   [0, 0.0, 0.0, 0, 0.0, 0, 0.0, 0, 0.0, 0, 0.0, 0.0])
            b[1] += loss
    cur.execute("DELETE FROM daily_tap_sales")
    cur.executemany(
        "INSERT INTO daily_tap_sales (sale_date, tap_number, line_name, plu, keg_id, pour_count, total_volume_oz, gross_sales,"
        " paid_pours, paid_oz, comp_pours, comp_oz, clean_pours, clean_oz, hh_pours, hh_oz, hh_sales)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(d, t, ln, p, k, v[0], round(v[1], 2), round(v[2], 2), v[3], round(v[4], 2), v[5], round(v[6], 2),
          v[7], round(v[8], 2), v[9], round(v[10], 2), round(v[11], 2)) for (d, t, ln, p, k), v in buckets.items()],
    )
    cur.execute("DELETE FROM unassigned_pour_runs")
    cur.executemany(
        "INSERT INTO unassigned_pour_runs (device_id, plu, current_tap, first_ts, last_ts, pour_count, volume_oz, money)"
        " VALUES (?,?,?,?,?,?,?,?)",
        [(r["device_id"], r["plu"], r["current_tap"], r["first_ts"], r["last_ts"], r["n"], round(r["oz"], 2),
          round(r["money"], 2)) for r in runs],
    )
    conn.commit()
    return len(buckets)


def rebuild_archive(conn):
    """Recompute performance for every kicked keg from the (possibly corrected) ledger."""
    cur = conn.cursor()
    cur.execute("DELETE FROM keg_performance_archive")
    cur.execute(
        """
        INSERT INTO keg_performance_archive (
            keg_id, tap_number, line_name, plu, beverage_name, category, vendor,
            received_date, tapped_at, kicked_at, days_on_tap, size_oz, poured_oz,
            variance_oz, yield_pct, oz_per_day_velocity, keg_cost, cost_per_oz,
            cogs_poured, gross_revenue, net_profit_actual, gross_margin_pct, paid_oz, comp_oz, clean_oz, distributor
        )
        SELECT
            l.keg_id, l.tap_number, l.line_name, l.plu, l.beverage_name, l.category, l.vendor,
            l.received_date, l.tapped_at, l.kicked_at,
            ROUND(MAX(julianday(l.kicked_at) - julianday(l.tapped_at), 0.1), 2),
            l.size_oz,
            ROUND(COALESCE(SUM(d.total_volume_oz), 0), 2),
            ROUND(COALESCE(SUM(d.total_volume_oz), 0) - l.size_oz, 2),
            ROUND((COALESCE(SUM(d.total_volume_oz), 0) / NULLIF(l.size_oz, 0)) * 100, 1),
            ROUND(COALESCE(SUM(d.total_volume_oz), 0) / MAX(julianday(l.kicked_at) - julianday(l.tapped_at), 0.1), 2),
            l.keg_cost, l.cost_per_oz,
            ROUND(COALESCE(SUM(d.total_volume_oz), 0) * l.cost_per_oz, 2),
            ROUND(COALESCE(SUM(d.gross_sales), 0), 2),
            ROUND(COALESCE(SUM(d.gross_sales), 0) - l.keg_cost + COALESCE(l.credit_amount, 0), 2),
            ROUND(((COALESCE(SUM(d.gross_sales), 0) - l.keg_cost + COALESCE(l.credit_amount, 0)) / NULLIF(SUM(d.gross_sales), 0)) * 100, 1),
            ROUND(COALESCE(SUM(d.paid_oz), 0), 2), ROUND(COALESCE(SUM(d.comp_oz), 0), 2), ROUND(COALESCE(SUM(d.clean_oz), 0), 2),
            l.distributor
        FROM tap_keg_ledger l
        LEFT JOIN daily_tap_sales d ON l.keg_id = d.keg_id
        WHERE l.kicked_at IS NOT NULL
        GROUP BY l.keg_id
        """
    )
    conn.commit()


def recompute_all(conn):
    n = rebuild_daily_sales(conn)
    rebuild_archive(conn)
    return n


# ---------------------------------------------------------------------------
# Month-end (EOM) inventory & profitability report
# ---------------------------------------------------------------------------
CATEGORY_ORDER = ["Beer", "Liquor", "Wine", "Non-Alcoholic"]


def month_bounds(month: str):
    """'2026-09' -> ('2026-09-01 00:00:00', '2026-10-01 00:00:00')."""
    m = re.fullmatch(r"(\d{4})-(\d{2})", (month or "").strip())
    if not m:
        raise ValueError(f"Month '{month}' must look like YYYY-MM.")
    y, mo = int(m.group(1)), int(m.group(2))
    if not 1 <= mo <= 12:
        raise ValueError(f"Month '{month}' is not a valid month.")
    ny, nmo = (y + 1, 1) if mo == 12 else (y, mo + 1)
    return f"{y:04d}-{mo:02d}-01 00:00:00", f"{ny:04d}-{nmo:02d}-01 00:00:00"


def eom_months(conn):
    """Months that have sales or kegs, newest first."""
    rows = conn.execute(
        """SELECT DISTINCT m FROM (
               SELECT SUBSTR(sale_date,1,7) AS m FROM daily_tap_sales
               UNION SELECT SUBSTR(tapped_at,1,7) FROM tap_keg_ledger
               UNION SELECT SUBSTR(received_date,1,7) FROM keg_inventory_active)
           WHERE m IS NOT NULL ORDER BY m DESC"""
    ).fetchall()
    cutoff = (get_data_start(conn) or "")[:7]
    return [r[0] for r in rows if r[0] >= cutoff]


def eom_report(conn, month: str) -> dict:
    """Beginning/ending inventory, purchases, sold oz, COGS, sales and shrink per keg for one month.

    Inventory at a moment = full kegs received and not yet tapped + (size - poured so far) for kegs on
    tap. Kicked kegs hold 0; whatever they did not pour shows as 'unaccounted' (waste / over-pour /
    wrong keg size) in the month they were kicked. EOM of one month is exactly BOM of the next."""
    start, end = month_bounds(month)
    sd, ed = start[:10], end[:10]
    sales = {}
    inm = "sale_date >= ? AND sale_date < ?"
    for (keg_id, before_oz, used_oz, paid_oz, comp_oz, in_sales, paid_pours, hh_sales) in conn.execute(
            f"""SELECT keg_id,
                      SUM(CASE WHEN sale_date < ? THEN total_volume_oz ELSE 0 END),
                      SUM(CASE WHEN {inm} THEN total_volume_oz ELSE 0 END),
                      SUM(CASE WHEN {inm} THEN paid_oz ELSE 0 END),
                      SUM(CASE WHEN {inm} THEN comp_oz ELSE 0 END),
                      SUM(CASE WHEN {inm} THEN gross_sales ELSE 0 END),
                      SUM(CASE WHEN {inm} THEN paid_pours ELSE 0 END),
                      SUM(CASE WHEN {inm} THEN hh_sales ELSE 0 END)
               FROM daily_tap_sales WHERE keg_id <> 0 GROUP BY keg_id""",
            (sd, sd, ed, sd, ed, sd, ed, sd, ed, sd, ed, sd, ed)):
        used_oz, paid_oz, comp_oz = used_oz or 0.0, paid_oz or 0.0, comp_oz or 0.0
        sales[keg_id] = {"before": before_oz or 0.0, "used": used_oz, "paid": paid_oz, "comp": comp_oz,
                         "clean": max(used_oz - paid_oz - comp_oz, 0.0), "sales": in_sales or 0.0,
                         "pours": paid_pours or 0, "hh": hh_sales or 0.0}

    catalog_retail = dict(conn.execute("SELECT plu, retail_per_oz FROM plu_catalog"))
    plu_to_tap = {str(p): t for t, p in conn.execute(
        "SELECT tap_number, current_plu FROM tap_line_config WHERE current_plu IS NOT NULL")}
    moved_path = keg_tap_path(conn)

    kegs = []
    for r in conn.execute(
            """SELECT keg_id, tap_number, plu, beverage_name, category, vendor, size_oz, keg_cost, cost_per_oz,
                      retail_per_oz, received_date, tapped_at, kicked_at, notes, distributor, source,
                      COALESCE(credit_amount, 0), credit_date, credit_note, kick_reason, kick_note FROM tap_keg_ledger"""):
        kegs.append(r)
    for r in conn.execute(
            """SELECT keg_id, NULL, plu, beverage_name, category, vendor, size_oz, keg_cost, cost_per_oz,
                      retail_per_oz, received_date, NULL, NULL, notes, distributor, source, 0, NULL, NULL, NULL, NULL
               FROM keg_inventory_active WHERE status = 'IN_COOLER'"""):
        kegs.append(r)

    topups = {}
    for keg_id_, moved_at, oz_ in conn.execute(
            "SELECT m.keg_id, m.moved_at, m.qty * l.bottle_oz FROM bottle_moves m JOIN bottle_lots l USING (lot_id) "
            "WHERE m.kind='top_up'"):
        topups.setdefault(keg_id_, []).append((moved_at, oz_))

    rows = []
    for (keg_id, tap, plu, name, cat, vendor, size, cost, cpo, retail, received, tapped, kicked, notes, distributor,
         source, credit_amt, credit_date, credit_note, kick_reason, kick_note) in kegs:
        size = float(size or 0)
        cpo = float(cpo if cpo is not None else (cost or 0) / size if size else 0)
        recv = (received or (tapped or "")[:10] or "9999-12-31")[:10]
        if tapped and tapped[:10] < recv:
            recv = tapped[:10]
        if recv >= ed:
            continue                                   # arrived after this month
        # v43: a distributor credit counts in the month on the credit memo
        credit = round(float(credit_amt or 0), 2) if (credit_amt and credit_date and sd <= credit_date[:10] < ed) else 0.0
        credit_only = bool(kicked and kicked <= start)  # finished earlier; only here for this month's credit
        if credit_only and not credit:
            continue                                   # finished before this month
        sv = sales.get(keg_id, {"before": 0.0, "used": 0.0, "paid": 0.0, "comp": 0.0, "clean": 0.0, "sales": 0.0,
                                "pours": 0, "hh": 0.0})
        before_oz, used_oz, sold_oz, sales_amt, pours = sv["before"], sv["used"], sv["paid"], sv["sales"], sv["pours"]
        # Kegs topped up from bottles were smaller before the top-up; kegs filled from bottles are a
        # transfer out of bottle stock, not a purchase.
        tops = topups.get(keg_id, [])
        orig_size = size - sum(o for _, o in tops)
        size_at = lambda t: orig_size + sum(o for m, o in tops if m < t)
        s_start, s_end = size_at(start), size_at(end)
        from_bottles = source == "bottles"
        in_bom = recv < sd
        if not in_bom:
            bom_oz = 0.0
        elif tapped and tapped < start:
            bom_oz = s_start - before_oz
        else:
            bom_oz = s_start
        new_this_month = sd <= recv < ed
        purchased_oz = orig_size if (new_this_month and not from_bottles) else 0.0
        transfer_oz = (orig_size if (new_this_month and from_bottles) else 0.0) + (s_end - (s_start if in_bom else orig_size))
        if kicked and kicked < end:
            eom_oz, status = 0.0, f"Kicked {kicked[5:10]}"
        elif tapped and tapped < end:
            eom_oz, status = s_end - before_oz - used_oz, "On tap"
        else:
            eom_oz, status = s_end, "In cooler"
        if credit_only:
            bom_oz = purchased_oz = transfer_oz = eom_oz = 0.0
            used_oz = sold_oz = sales_amt = 0.0
            pours = 0
            sv = dict(sv, comp=0.0, clean=0.0, hh=0.0)
            status = f"Kicked {kicked[:10]}"
        unaccounted = bom_oz + purchased_oz + transfer_oz - used_oz - eom_oz
        if tap:
            line = moved_path.get(keg_id) or str(tap)
        else:
            spare_for = plu_to_tap.get(str(plu))
            line = f"Cooler (tap {spare_for})" if spare_for else "Cooler"
        retail = float(retail or catalog_retail.get(str(plu)) or 0)
        cogs = sold_oz * cpo
        flags = []
        if not cost:
            flags.append("no keg cost")
        if eom_oz < -0.5:
            flags.append("poured more than keg size")
        if credit:
            notes = (f"Credit ${credit:,.2f} on {credit_date[:10]}" + (f": {credit_note}" if credit_note else "")
                     + (f" | {notes}" if notes else ""))
        came_off = ""
        if kick_reason and kick_reason != "empty" and kicked and start <= kicked < end and not credit_only:
            came_off = KICK_REASONS.get(kick_reason, kick_reason) + (f" ({kick_note})" if kick_note else "")
            notes = f"Came off: {came_off}" + (f" | {notes}" if notes else "")
        rows.append({
            "line": line, "tap_sort": tap if tap else (plu_to_tap.get(str(plu)) or 99) + 0.5,
            "keg_id": keg_id, "status": status, "plu": plu, "beverage_name": name,
            "category": cat if cat in CATEGORY_ORDER else ("Non-Alcoholic" if (cat or "").lower().startswith("non") else (cat or "Beer")),
            "vendor": vendor or "", "distributor": distributor or "", "keg_cost": round(float(cost or 0), 2), "size_oz": size, "cost_per_oz": round(cpo, 4),
            "received_date": recv, "tapped_at": (tapped or "")[:10], "kicked_at": (kicked or "")[:10],
            "bom_oz": round(bom_oz, 1), "bom_value": round(bom_oz * cpo, 2),
            "purchased_oz": round(purchased_oz, 1), "purchased_value": round(purchased_oz * cpo, 2),
            "transfer_oz": round(transfer_oz, 1), "transfer_value": round(transfer_oz * cpo, 2),
            "from_bottles": from_bottles, "lot_id": None,
            "sold_oz": round(sold_oz, 1), "pours": pours, "cogs": round(cogs, 2), "sales": round(sales_amt, 2),
            "comp_oz": round(sv["comp"], 1), "comp_cost": round(sv["comp"] * cpo, 2),
            "clean_oz": round(sv["clean"], 1), "clean_cost": round(sv["clean"] * cpo, 2),
            "used_oz": round(used_oz, 1), "hh_sales": round(sv["hh"], 2),
            "eom_oz": round(eom_oz, 1), "eom_value": round(eom_oz * cpo, 2),
            "unaccounted_oz": round(unaccounted, 1), "unaccounted_value": round(unaccounted * cpo - credit, 2),
            "credit_value": credit,
            "retail_per_oz": round(retail, 4),
            "actual_per_oz": round(sales_amt / sold_oz, 4) if sold_oz else None,
            "markup": round(retail / cpo, 2) if cpo and retail else None,
            "pour_cost_pct": round(cogs / sales_amt * 100, 1) if sales_amt else None,
            "gross_profit": round(sales_amt - used_oz * cpo, 2),
            "flags": ", ".join(flags), "notes": notes or "", "came_off": came_off,
        })

    lot_moves = {}
    for lot_id_, moved_at, qty_, kind_ in conn.execute("SELECT lot_id, moved_at, qty, kind FROM bottle_moves"):
        lot_moves.setdefault(lot_id_, []).append((moved_at, qty_, kind_))
    for (lot_id, plu, name, cat, vendor, distributor, b_oz, b_cost, qty_received, received, notes) in conn.execute(
            """SELECT lot_id, plu, beverage_name, category, vendor, distributor, bottle_oz, bottle_cost, qty_received,
                      received_date, notes FROM bottle_lots"""):
        recv = (received or "")[:10]
        if recv >= ed:
            continue
        mv = lot_moves.get(lot_id, [])
        qty_at = lambda t: qty_received - sum(q for m, q, _ in mv if m < t)
        bom_b = qty_at(start) if recv < sd else 0.0
        purch_b = qty_received if sd <= recv < ed else 0.0
        out_b = sum(q for m, q, k in mv if start <= m < end and k in ("fill", "top_up"))
        eom_b = qty_at(end)
        if bom_b < 1e-9 and purch_b == 0 and eom_b < 1e-9 and not any(start <= m < end for m, _, _ in mv):
            continue
        unacc_b = bom_b + purch_b - out_b - eom_b
        cpo_b = b_cost / b_oz if b_oz else 0
        retail = float(catalog_retail.get(str(plu)) or 0)
        rows.append({
            "line": "Bottles", "tap_sort": 300, "keg_id": 0, "lot_id": lot_id, "from_bottles": False,
            "status": f"{eom_b:g} bottle(s) left", "plu": plu or "", "beverage_name": name,
            "category": cat if cat in CATEGORY_ORDER else "Liquor", "vendor": vendor or "", "distributor": distributor or "",
            "keg_cost": round(b_cost, 2), "size_oz": b_oz, "cost_per_oz": round(cpo_b, 4), "received_date": recv,
            "tapped_at": "", "kicked_at": "",
            "bom_oz": round(bom_b * b_oz, 1), "bom_value": round(bom_b * b_cost, 2),
            "purchased_oz": round(purch_b * b_oz, 1), "purchased_value": round(purch_b * b_cost, 2),
            "transfer_oz": round(-out_b * b_oz, 1), "transfer_value": round(-out_b * b_cost, 2),
            "sold_oz": 0.0, "pours": 0, "cogs": 0.0, "sales": 0.0, "comp_oz": 0.0, "comp_cost": 0.0,
            "clean_oz": 0.0, "clean_cost": 0.0, "used_oz": 0.0, "hh_sales": 0.0,
            "eom_oz": round(eom_b * b_oz, 1), "eom_value": round(eom_b * b_cost, 2),
            "unaccounted_oz": round(unacc_b * b_oz, 1), "unaccounted_value": round(unacc_b * b_cost, 2), "credit_value": 0.0,
            "retail_per_oz": round(retail, 4), "actual_per_oz": None,
            "markup": round(retail / cpo_b, 2) if cpo_b and retail else None, "pour_cost_pct": None,
            "gross_profit": 0.0, "flags": "", "notes": notes or "",
        })

    order = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    rows.sort(key=lambda r: (order.get(r["category"], 9), r["category"], r["tap_sort"], r["tapped_at"] or "9", r["keg_id"]))

    def summarize(rs):
        s = {k: round(sum(r[k] for r in rs), 2) for k in
             ("bom_value", "purchased_value", "cogs", "sales", "eom_value", "unaccounted_value", "gross_profit",
              "sold_oz", "bom_oz", "eom_oz", "comp_oz", "comp_cost", "clean_oz", "clean_cost", "used_oz", "hh_sales",
              "transfer_value", "credit_value")}
        s["kegs"] = len(rs)
        s["book_usage"] = round(s["bom_value"] + s["purchased_value"] - s["credit_value"] - s["eom_value"], 2)
        s["pour_cost_pct"] = round(s["cogs"] / s["sales"] * 100, 1) if s["sales"] else None
        s["actual_pour_cost_pct"] = round(s["book_usage"] / s["sales"] * 100, 1) if s["sales"] else None
        return s

    cats = [c for c in CATEGORY_ORDER if any(r["category"] == c for r in rows)]
    cats += sorted({r["category"] for r in rows} - set(cats))
    by_cat = [{"category": c, **summarize([r for r in rows if r["category"] == c])} for c in cats]

    unassigned = []
    for plu, name, cat, oz, amt, pours in conn.execute(
            """SELECT d.plu, COALESCE(pc.name, 'PLU ' || d.plu), COALESCE(pc.category, ''),
                      SUM(d.total_volume_oz), SUM(d.gross_sales), SUM(d.pour_count)
               FROM daily_tap_sales d LEFT JOIN plu_catalog pc ON pc.plu = d.plu
               WHERE d.keg_id = 0 AND d.sale_date >= ? AND d.sale_date < ?
               GROUP BY d.plu ORDER BY SUM(d.gross_sales) DESC""", (sd, ed)):
        unassigned.append({"plu": plu, "beverage_name": name, "category": cat, "sold_oz": round(oz or 0, 1),
                           "sales": round(amt or 0, 2), "pours": pours})

    latest = conn.execute("SELECT MAX(local_ts) FROM pour_log WHERE local_ts < ?", (end,)).fetchone()[0]
    data_through = conn.execute("SELECT MAX(local_ts) FROM pour_log").fetchone()[0]
    total = summarize(rows)
    total["unassigned_sales"] = round(sum(u["sales"] for u in unassigned), 2)
    total["unassigned_oz"] = round(sum(u["sold_oz"] for u in unassigned), 1)
    warnings = []
    notes = []
    incomplete, incomplete_msg = None, ""
    # The month is complete once any pour from after it has been imported (the last day of a month can
    # legitimately have no pours, e.g. closed on the 31st).
    if data_through and data_through >= end:
        pass
    elif datetime.now().strftime("%Y-%m-%d %H:%M:%S") < end:
        incomplete = "running"
        incomplete_msg = f"This month isn't over yet - figures run to {(data_through or 'no data')[:16]}."
        notes.append(incomplete_msg)
    else:
        incomplete = "needs_import"
        incomplete_msg = (f"The imported data ends at {(data_through or 'no data')[:16]}, before this month ended - "
                          f"import a backup taken after the last day of the month before closing.")
        warnings.append(incomplete_msg)
    if not cleaning_counts_as_waste(conn):
        cl = conn.execute(f"SELECT COALESCE(SUM(clean_oz),0) FROM daily_tap_sales WHERE {inm}", (sd, ed)).fetchone()[0]
        loss = cleaning_loss_oz(conn)
        if cl and loss:
            notes.append(f"{cl:,.0f} oz of line-cleaning pours this month (mostly water/cleaner) are not counted; instead each "
                         f"cleaning of a line counts {loss:g} oz of beer lost from its keg (Settings).")
        elif cl:
            warnings.append(f"{cl:,.0f} oz of line-cleaning pours this month are not counted against kegs, and no beer lost "
                            f"per cleaning is set (Settings: cleaning counts as waste = off, beer lost per cleaning = 0).")
    n_nocost = sum(1 for r in rows if not r["keg_cost"])
    if n_nocost:
        warnings.append(f"{n_nocost} keg(s) have no cost; their inventory and COGS show as $0.")
    if unassigned:
        warnings.append(f"{total['unassigned_oz']:,.0f} oz / ${total['unassigned_sales']:,.2f} of sales are not tied to a keg, "
                        f"so they carry no cost and are not in the keg rows.")
    return {"month": month, "start": sd, "end": ed, "latest_pour": latest, "data_through": data_through,
            "notes": notes, "rows": rows, "by_category": by_cat,
            "total": total, "unassigned": unassigned, "warnings": warnings,
            "incomplete": incomplete, "incomplete_msg": incomplete_msg,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M")}


EOM_COLUMNS = [
    # (header, key, width, number_format)   - first 16 follow the existing EOM spreadsheet
    ("Line", "line", 14, None), ("Beverage Name", "beverage_name", 28, None), ("Vendor", "distributor", 16, None),
    ("Cost Per Keg/btl", "keg_cost", 12, "money"), ("Oz purchased", "size_oz", 10, "oz"),
    ("Cost per oz", "cost_per_oz", 10, "money4"), ("BOM balance/oz", "bom_oz", 11, "oz"),
    ("BOM Balance/$", "bom_value", 12, "money"), ("Current sold/oz", "sold_oz", 11, "oz"),
    ("Current sold/$ (COGS)", "cogs", 12, "money"), ("Current EOM Inventory/oz", "eom_oz", 12, "oz"),
    ("Current EOM/$", "eom_value", 12, "money"), ("Tapped Date", "tapped_at", 11, None),
    ("Retail $/oz", "retail_per_oz", 9, "money"), ("Gross retail sold/$", "sales", 12, "money"),
    ("Profitability (markup x)", "markup", 11, "x"),
    # extras
    ("Status at EOM", "status", 13, None), ("Brewery", "vendor", 18, None), ("Keg #", "keg_id", 7, None), ("PLU", "plu", 6, None),
    ("Received", "received_date", 11, None), ("Kicked", "kicked_at", 11, None),
    ("Purchased this month/$", "purchased_value", 12, "money"), ("Credits/$", "credit_value", 10, "money"),
    ("Paid pours", "pours", 7, None),
    ("Comp oz (staff/free)", "comp_oz", 10, "oz"), ("Comp/$", "comp_cost", 10, "money"),
    ("Cleaning waste oz", "clean_oz", 10, "oz"), ("Cleaning waste/$", "clean_cost", 10, "money"),
    ("Happy hour sales/$", "hh_sales", 11, "money"),
    ("Moved between bottles and kegs/$", "transfer_value", 12, "money"),
    ("Actual $/oz", "actual_per_oz", 9, "money"), ("Gross profit/$", "gross_profit", 12, "money"),
    ("Pour cost %", "pour_cost_pct", 9, "pct"), ("Unaccounted oz", "unaccounted_oz", 11, "oz"),
    ("Unaccounted/$", "unaccounted_value", 12, "money"), ("Physical count oz (optional)", None, 13, "oz"),
    ("Count minus book oz", None, 12, "oz"), ("Flags / notes", "flags", 34, None),
]


def eom_csv_bytes(rep) -> bytes:
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow([c[0] for c in EOM_COLUMNS if c[1]] + ["Category"])
    for r in rep["rows"]:
        w.writerow([r[c[1]] if r[c[1]] is not None else "" for c in EOM_COLUMNS if c[1]] + [r["category"]])
    w.writerow([])
    w.writerow(["Category", "Kegs", "BOM $", "Purchases $", "Credits $", "EOM $", "Book usage $", "COGS $ (paid)", "Comps $",
                "Cleaning waste $", "Unaccounted $", "Sales $", "Happy hour sales $", "Gross profit $", "Pour cost %",
                "Actual pour cost %"])
    for s in rep["by_category"] + [dict(rep["total"], category="TOTAL")]:
        w.writerow([s["category"], s["kegs"], s["bom_value"], s["purchased_value"], s["credit_value"], s["eom_value"], s["book_usage"],
                    s["cogs"], s["comp_cost"], s["clean_cost"], s["unaccounted_value"], s["sales"], s["hh_sales"],
                    s["gross_profit"], s["pour_cost_pct"], s["actual_pour_cost_pct"]])
    if rep["unassigned"]:
        w.writerow([])
        w.writerow(["Pours not tied to a keg (no cost)", "PLU", "oz", "Sales $", "Pours"])
        for u in rep["unassigned"]:
            w.writerow([u["beverage_name"], u["plu"], u["sold_oz"], u["sales"], u["pours"]])
    return out.getvalue().encode("utf-8-sig")


def eom_xlsx_bytes(rep) -> bytes:
    """Excel workbook laid out like the hand-kept EOM sheet, with live formulas. Needs openpyxl."""
    try:
        import openpyxl
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter
    except ImportError:
        raise ValueError("Excel export needs the openpyxl package: run  pip install openpyxl  (CSV download works without it).")
    fmt = {"money": '"$"#,##0.00_);[Red]("$"#,##0.00)', "money4": '"$"#,##0.0000', "oz": '#,##0.0',
           "pct": '0.0"%"', "x": '0.00"x"', "date": "mm-dd-yy"}
    bold = Font(bold=True)
    head_fill = PatternFill("solid", fgColor="FFDDEBF7")
    cat_fill = PatternFill("solid", fgColor="FFFFF2CC")
    sub_fill = PatternFill("solid", fgColor="FFF2F2F2")
    thin = Side(style="thin", color="FFBFBFBF")
    month_label = datetime.strptime(rep["month"], "%Y-%m").strftime("%B %Y")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"EOM {datetime.strptime(rep['month'], '%Y-%m').strftime('%b %Y')}"
    col = {c[0]: get_column_letter(i + 1) for i, c in enumerate(EOM_COLUMNS)}
    L = lambda header: col[header]
    ws["A1"] = f"Month-End Keg Inventory & Profitability - {month_label}"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = (f"Period {rep['start']} to {rep['end']} (exclusive). Last pour in this month: {rep['latest_pour'] or 'none'}; "
                f"data imported through {rep['data_through'] or 'none'}. "
                f"Generated {rep['generated_at']} by PMB Inventory Manager {APP_VERSION}.")
    ws["A3"] = "Keg sizes: 1/6 bbl = 660 oz | 1/4 bbl = 992 oz | 1/2 bbl = 1984 oz. BOM = this month's opening stock = last month's EOM."
    r0 = 4
    if rep.get("incomplete"):
        # v41: an incomplete month gets the same warning as the page, as a banner near the top.
        head = ("INCOMPLETE MONTH - NOT FINAL: " if rep["incomplete"] == "needs_import"
                else "MONTH NOT OVER YET - PARTIAL FIGURES: ")
        c = ws.cell(row=r0, column=1, value=head + rep["incomplete_msg"])
        c.font = Font(bold=True, size=12, color="FF9C0006")
        c.fill = PatternFill("solid", fgColor="FFFFC7CE")
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.merge_cells(start_row=r0, start_column=1, end_row=r0, end_column=16)
        ws.row_dimensions[r0].height = 36
        r0 += 1
    for w_ in rep["warnings"]:
        if w_ == rep.get("incomplete_msg"):
            continue                                   # already shown in the banner above
        ws.cell(row=r0, column=1, value="WARNING: " + w_).font = Font(bold=True, color="FFC00000")
        r0 += 1
    hdr = r0 + 1
    for i, (h, key, width, nf) in enumerate(EOM_COLUMNS, 1):
        c = ws.cell(row=hdr, column=i, value=h)
        c.font, c.fill = bold, head_fill
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.row_dimensions[hdr].height = 45
    ws.freeze_panes = ws.cell(row=hdr + 1, column=3)

    r = hdr + 1
    subtotal_rows = {}
    for cat in [s["category"] for s in rep["by_category"]]:
        ws.cell(row=r, column=2, value=cat).font = Font(bold=True, size=12)
        for i in range(1, len(EOM_COLUMNS) + 1):
            ws.cell(row=r, column=i).fill = cat_fill
        r += 1
        first = r
        for k in [x for x in rep["rows"] if x["category"] == cat]:
            for i, (h, key, width, nf) in enumerate(EOM_COLUMNS, 1):
                v = k[key] if key else None
                if key in ("tapped_at", "received_date", "kicked_at") and v:
                    v = datetime.strptime(v, "%Y-%m-%d").date()
                    nf = "date"
                cell = ws.cell(row=r, column=i, value=v if v != "" else None)
                if nf:
                    cell.number_format = fmt[nf]
            # live formulas so hand corrections recalculate like the old sheet
            cpo = f"{L('Cost per oz')}{r}"
            ws[f"{L('Cost per oz')}{r}"] = f"=IF({L('Oz purchased')}{r}=0,0,{L('Cost Per Keg/btl')}{r}/{L('Oz purchased')}{r})"
            ws[f"{L('BOM Balance/$')}{r}"] = f"={L('BOM balance/oz')}{r}*{cpo}"
            ws[f"{L('Current sold/$ (COGS)')}{r}"] = f"={L('Current sold/oz')}{r}*{cpo}"
            ws[f"{L('Current EOM/$')}{r}"] = f"={L('Current EOM Inventory/oz')}{r}*{cpo}"
            ws[f"{L('Profitability (markup x)')}{r}"] = f"=IF({cpo}=0,\"\",{L('Retail $/oz')}{r}/{cpo})"
            y, m, _ = rep["start"].split("-")
            if k.get("lot_id") or k.get("from_bottles"):
                ws[f"{L('Purchased this month/$')}{r}"] = k["purchased_value"]
            else:
                ws[f"{L('Purchased this month/$')}{r}"] = f"=IF({L('Received')}{r}>=DATE({int(y)},{int(m)},1),{L('Cost Per Keg/btl')}{r},0)"
            ws[f"{L('Comp/$')}{r}"] = f"={L('Comp oz (staff/free)')}{r}*{cpo}"
            ws[f"{L('Cleaning waste/$')}{r}"] = f"={L('Cleaning waste oz')}{r}*{cpo}"
            ws[f"{L('Gross profit/$')}{r}"] = (f"={L('Gross retail sold/$')}{r}-{L('Current sold/$ (COGS)')}{r}"
                                              f"-{L('Comp/$')}{r}-{L('Cleaning waste/$')}{r}")
            ws[f"{L('Pour cost %')}{r}"] = f"=IF({L('Gross retail sold/$')}{r}=0,\"\",{L('Current sold/$ (COGS)')}{r}/{L('Gross retail sold/$')}{r}*100)"
            ws[f"{L('Actual $/oz')}{r}"] = f"=IF({L('Current sold/oz')}{r}=0,\"\",{L('Gross retail sold/$')}{r}/{L('Current sold/oz')}{r})"
            ws[f"{L('Unaccounted/$')}{r}"] = f"={L('Unaccounted oz')}{r}*{cpo}-{L('Credits/$')}{r}"
            pc = f"{L('Physical count oz (optional)')}{r}"
            ws[f"{L('Count minus book oz')}{r}"] = f"=IF({pc}=\"\",\"\",{pc}-{L('Current EOM Inventory/oz')}{r})"
            if k["flags"]:
                for i in range(1, len(EOM_COLUMNS) + 1):
                    ws.cell(row=r, column=i).font = Font(color="FFC00000")
            r += 1
        last = r - 1
        ws.cell(row=r, column=2, value=f"{cat} total").font = bold
        for h in ("BOM balance/oz", "BOM Balance/$", "Current sold/oz", "Current sold/$ (COGS)",
                  "Current EOM Inventory/oz", "Current EOM/$", "Gross retail sold/$", "Purchased this month/$",
                  "Gross profit/$", "Unaccounted/$", "Cost Per Keg/btl", "Comp oz (staff/free)", "Comp/$",
                  "Cleaning waste oz", "Cleaning waste/$", "Happy hour sales/$", "Moved between bottles and kegs/$",
                  "Credits/$"):
            c = ws[f"{L(h)}{r}"]
            c.value = f"=SUM({L(h)}{first}:{L(h)}{last})" if last >= first else 0
            c.font = bold
            c.number_format = fmt["oz" if "oz" in h else "money"]
        ws[f"{L('Pour cost %')}{r}"] = f"=IF({L('Gross retail sold/$')}{r}=0,\"\",{L('Current sold/$ (COGS)')}{r}/{L('Gross retail sold/$')}{r}*100)"
        ws[f"{L('Pour cost %')}{r}"].number_format = fmt["pct"]
        for i in range(1, len(EOM_COLUMNS) + 1):
            ws.cell(row=r, column=i).fill = sub_fill
            ws.cell(row=r, column=i).border = Border(top=thin)
        subtotal_rows[cat] = r
        r += 2

    # Summary block (like the old Beer / Liquor / Wine / Non Alcoholic / BW EOM Total), but full P&L view
    r += 1
    ws.cell(row=r, column=2, value="Month-end summary").font = Font(bold=True, size=12)
    r += 1
    heads = ["Category", "BOM $", "Purchases $", "Credits $\n(from distributors)", "EOM $", "Book usage $\n(BOM+Purch-Credits-EOM)",
             "COGS $\n(paid pours x cost)", "Comps $\n(staff/free)", "Cleaning waste $", "Unaccounted $\n(usage - all of these)",
             "Gross sales $", "Happy hour sales $", "Gross profit $", "Pour cost %\n(COGS/sales)", "Actual pour cost %\n(usage/sales)"]
    for i, h in enumerate(heads, 2):
        c = ws.cell(row=r, column=i, value=h)
        c.font, c.fill = bold, head_fill
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 58
    r += 1
    sum_first = r
    C = get_column_letter

    for cat, sr in subtotal_rows.items():
        ref = lambda h: f"={L(h)}{sr}"
        # columns: 2 Category, 3 BOM, 4 Purchases, 5 Credits, 6 EOM, 7 Book usage, 8 COGS, 9 Comps, 10 Cleaning,
        # 11 Unaccounted, 12 Sales, 13 Happy hour, 14 Gross profit, 15 Pour cost %, 16 Actual pour cost %
        vals = [cat, ref("BOM Balance/$"), ref("Purchased this month/$"), ref("Credits/$"), ref("Current EOM/$"),
                f"={C(3)}{r}+{C(4)}{r}-{C(5)}{r}-{C(6)}{r}", ref("Current sold/$ (COGS)"), ref("Comp/$"), ref("Cleaning waste/$"),
                f"={C(7)}{r}-{C(8)}{r}-{C(9)}{r}-{C(10)}{r}", ref("Gross retail sold/$"), ref("Happy hour sales/$"),
                f"={C(12)}{r}-{C(8)}{r}-{C(9)}{r}-{C(10)}{r}",
                f"=IF({C(12)}{r}=0,\"\",{C(8)}{r}/{C(12)}{r}*100)", f"=IF({C(12)}{r}=0,\"\",{C(7)}{r}/{C(12)}{r}*100)"]
        for i, v in enumerate(vals, 2):
            c = ws.cell(row=r, column=i, value=v)
            c.number_format = fmt["pct"] if i >= 15 else fmt["money"]
        r += 1
    tot = ["BW EOM Total"] + [f"=SUM({C(i)}{sum_first}:{C(i)}{r - 1})" for i in range(3, 15)] + \
          [f"=IF({C(12)}{r}=0,\"\",{C(8)}{r}/{C(12)}{r}*100)", f"=IF({C(12)}{r}=0,\"\",{C(7)}{r}/{C(12)}{r}*100)"]
    for i, v in enumerate(tot, 2):
        c = ws.cell(row=r, column=i, value=v)
        c.font = bold
        c.fill = sub_fill
        c.number_format = fmt["pct"] if i >= 15 else fmt["money"]
    r += 2
    notes = [
        "Book usage = what left inventory in $ (BOM + purchases - credits - EOM). COGS = ounces poured on paid pours x cost per oz.",
        "Credits = distributor credits (for example for a bad keg), counted in the month of the credit memo; they lower book usage and unaccounted.",
        "Comps = $0 pours on staff/admin cards. Cleaning waste = $0 pours on cleaning cards, only when Settings counts them as waste.",
        "Unaccounted = book usage - COGS - comps - cleaning: foam, waste outside the POS, or a wrong keg size/kick time.",
        "Happy hour sales are already in gross sales at the discounted price actually charged.",
        "Bottles: lines marked 'Bottles' are bottle stock. Pouring bottles into a keg moves their value from the bottle line to the keg line (not a new purchase).",
        "Pour cost % = COGS / sales. Actual pour cost % = book usage / sales (includes unaccounted product).",
        "EOM oz for kegs on tap = keg size - ounces metered by the POS. Enter a physical count to see the difference.",
    ]
    for n in notes:
        ws.cell(row=r, column=2, value=n).font = Font(italic=True, color="FF595959")
        r += 1

    if rep["unassigned"]:
        r += 1
        ws.cell(row=r, column=2, value="Pours not tied to a keg this month (no cost - not included above)").font = Font(bold=True, color="FFC00000")
        r += 1
        for i, h in enumerate(["Beverage", "PLU", "oz", "Gross sales $", "Pours"], 2):
            ws.cell(row=r, column=i, value=h).font = bold
        r += 1
        for u in rep["unassigned"]:
            for i, v in enumerate([u["beverage_name"], u["plu"], u["sold_oz"], u["sales"], u["pours"]], 2):
                c = ws.cell(row=r, column=i, value=v)
                if i == 5:
                    c.number_format = fmt["money"]
            r += 1

    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = f"{hdr}:{hdr}"
    bio = io.BytesIO()
    wb.save(bio)
    return bio.getvalue()


def write_eom_files(db_path, month, out_dir="csv_exports"):
    conn = sqlite3.connect(db_path)
    try:
        rep = eom_report(conn, month)
    finally:
        conn.close()
    target = os.path.abspath(os.path.expanduser(out_dir))
    os.makedirs(target, exist_ok=True)
    tag = datetime.strptime(month, "%Y-%m").strftime("%b_%Y")
    written = []
    with open(os.path.join(target, f"EOM_{tag}.csv"), "wb") as f:
        f.write(eom_csv_bytes(rep))
    written.append(f"EOM_{tag}.csv")
    try:
        with open(os.path.join(target, f"EOM_{tag}.xlsx"), "wb") as f:
            f.write(eom_xlsx_bytes(rep))
        written.append(f"EOM_{tag}.xlsx")
    except ValueError as e:
        print(f"[EOM] {e}")
    return f"Wrote {', '.join(written)} to {target}"


IMPORT_LOCK = threading.Lock()
AUTO_IMPORT_TIMES = []               # ["00:30", ...] from --auto-import
BACKUP_TO = None                     # folder for daily backup copies (--backup-to)
BACKUP_KEEP = 30                     # how many daily copies to keep there (--keep-backups; 0 = all)
BACKUP_AT = []                       # times for the copy when there is no --auto-import (--backup-at, default 01:00)
BACKUP_LAST = [None]                 # result of the last backup copy (shown on the page)


def make_backup_copy(db_path, folder, keep=30):
    """Save a complete, consistent copy of the database into `folder` as <name>-backup-YYYY-MM-DD.sqlite3 (one per day,
    a later copy the same day replaces it). Uses SQLite's backup method, so it is safe while the portal runs; the copy is
    checked, written under a temporary name and only then renamed, so a cloud-drive sync never picks up a partial file.
    Keeps the newest `keep` copies (0 = keep all). Returns a message."""
    os.makedirs(folder, exist_ok=True)
    base = os.path.splitext(os.path.basename(db_path))[0]
    final = os.path.join(folder, f"{base}-backup-{datetime.now().strftime('%Y-%m-%d')}.sqlite3")
    tmp = final + ".partial"
    src = sqlite3.connect(db_path)
    dst = sqlite3.connect(tmp)
    try:
        src.backup(dst)
        tag_as_copy(dst, db_path, state_fingerprint(src))   # v44: a laptop opening this copy shows where/when it came from
        dst.commit()
        check = dst.execute("PRAGMA quick_check").fetchone()[0]
    finally:
        dst.close()
        src.close()
    if check != "ok":
        os.remove(tmp)
        raise ValueError(f"the copy failed its check ({check}); the previous backups were kept")
    os.replace(tmp, final)
    removed = 0
    if keep and keep > 0:
        pat = re.compile(re.escape(base) + r"-backup-\d{4}-\d{2}-\d{2}\.sqlite3$")
        copies = sorted(f for f in os.listdir(folder) if pat.match(f))
        for f in copies[:-keep]:
            try:
                os.remove(os.path.join(folder, f))
                removed += 1
            except OSError:
                pass
    size = os.path.getsize(final) / 1024 / 1024
    return (f"Backup copy saved: {final} ({size:.1f} MB)" + (f"; {removed} older copy(ies) removed (keeping {keep})" if removed else ""))


def run_backup_copy(db_path):
    try:
        msg = make_backup_copy(db_path, BACKUP_TO, BACKUP_KEEP)
    except Exception as e:
        msg = f"Backup copy FAILED: {e}"
    BACKUP_LAST[0] = f"{datetime.now().strftime('%Y-%m-%d %H:%M')}: {msg}"
    print(f"[BACKUP] {BACKUP_LAST[0]}")
    return msg
# ---------------------------------------------------------------------------
# v45: keg deliveries from a CSV file (the template), dropped into a folder or uploaded on the page
# ---------------------------------------------------------------------------
DELIVERIES_DIR = None               # folder watched for delivery CSVs (--deliveries-dir; default <backup-to>\Keg Deliveries)
DELIVERY_POLL_SECONDS = 120
DELIVERY_LAST = [None]              # result of the last file picked up from the folder (shown on the page)
DELIVERY_WATCHED = [None]           # the folder actually being watched (None = not watching)
NO_AUTO_UPDATE = False              # --no-auto-update
DELIVERY_COLUMNS = ["beverage_name", "quantity", "size", "keg_cost_each", "plu", "brewery", "distributor",
                    "category", "retail_per_oz", "received_date", "notes"]
DELIVERY_HELP = ("One row per beer; quantity = number of kegs of it. Required: beverage_name (or a PLU that PourMyBev "
                 "knows), size, keg_cost_each. size: ounces (1984) or 1/2 bbl, 1/4 bbl, 1/6 bbl, 5 gal, 50 L. "
                 "received_date: blank = the day it is imported. Rows whose beverage_name starts with EXAMPLE are skipped.")
DELIVERY_TEMPLATE = (",".join(DELIVERY_COLUMNS) + "\r\n"
                     "EXAMPLE Example Cream Ale,2,1/6 bbl,98.00,34,Example Brewing,Example Distributor,Beer,,2026-11-25,invoice 12345\r\n"
                     "EXAMPLE Coors Light,1,1984,144.00,,,Example Distributor,Beer,0.375,,\r\n")
_DELIVERY_ALIASES = {
    "beverage_name": ("beveragename", "beverage", "name", "beer", "product", "item"),
    "quantity": ("quantity", "qty", "kegs", "count", "number"),
    "size": ("size", "sizeoz", "oz", "kegsize", "ounces"),
    "keg_cost_each": ("kegcosteach", "kegcost", "cost", "costeach", "price", "priceeach", "unitcost", "costperkeg"),
    "plu": ("plu",),
    "brewery": ("brewery", "brewer", "maker", "brand"),
    "distributor": ("distributor", "vendordistributor", "vendor", "supplier"),
    "category": ("category", "type"),
    "retail_per_oz": ("retailperoz", "retail", "retailoz", "priceperoz"),
    "received_date": ("receiveddate", "date", "received", "deliverydate", "delivered"),
    "notes": ("notes", "note", "invoice", "comments", "comment"),
}
_SIZE_WORDS = [(r"1\s*/\s*2|half", 1984.0), (r"1\s*/\s*4|quarter|pony", 992.0), (r"1\s*/\s*6|sixth|sixtel", 660.0)]


def _delivery_size(text):
    t = str(text or "").strip().lower()
    if not t:
        raise ValueError("size is empty")
    for pat, oz in _SIZE_WORDS:
        if re.search(pat, t):
            return oz
    m = re.match(r"^([\d.]+)\s*(oz|ounces?)?$", t)
    if m:
        return float(m.group(1))
    m = re.match(r"^([\d.]+)\s*(l|liters?|litres?)$", t)
    if m:
        return round(float(m.group(1)) * 33.814, 1)
    m = re.match(r"^([\d.]+)\s*(gal|gallons?)$", t)
    if m:
        return float(m.group(1)) * 128.0
    raise ValueError(f"size '{text}' not understood (use ounces like 1984, or 1/2 bbl, 1/6 bbl, 5 gal, 50 L)")


def _delivery_money(text, what):
    t = str(text or "").strip().replace("$", "").replace(",", "")
    if not t:
        return None
    try:
        return float(t)
    except ValueError:
        raise ValueError(f"{what} '{text}' is not a number")


def _delivery_date(text):
    t = str(text or "").strip()
    if not t:
        return datetime.now().strftime("%Y-%m-%d")
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y/%m/%d", "%m-%d-%Y", "%d-%b-%Y", "%b %d %Y", "%B %d %Y"):
        try:
            return datetime.strptime(t.replace(",", ""), fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    raise ValueError(f"received_date '{text}' not understood (use 2026-11-25 or 11/25/2026)")


def parse_delivery_csv(raw: bytes, conn):
    """Read a delivery CSV (the template; Excel / Google Sheets 'CSV'). Returns (rows, errors); a row is a dict for
    receive_keg(). Nothing is saved here."""
    for enc in ("utf-8-sig", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.reader(io.StringIO(text), dialect)
    header = None
    rows, errors = [], []
    catalog = {str(r[0]): r for r in conn.execute("SELECT plu, name, vendor, category, retail_per_oz FROM plu_catalog")}
    for line_no, cells in enumerate(reader, start=1):
        if not any(c.strip() for c in cells):
            continue
        if header is None:
            keys = [re.sub(r"[^a-z]", "", c.lower()) for c in cells]
            header = {}
            for col, aliases in _DELIVERY_ALIASES.items():
                for i, k in enumerate(keys):
                    if k in aliases and col not in header:
                        header[col] = i
            missing = [c for c in ("size", "keg_cost_each") if c not in header]
            if "beverage_name" not in header and "plu" not in header:
                missing.insert(0, "beverage_name")
            if missing:
                return [], [f"The first row must be the column names; missing: {', '.join(missing)}. "
                            "Start from the template (Receive Keg Delivery -> Download CSV template)."]
            continue
        g = lambda col: (cells[header[col]].strip() if col in header and header[col] < len(cells) else "")
        name = g("beverage_name")
        if name.upper().startswith("EXAMPLE"):
            continue
        try:
            plu = g("plu")
            if plu.endswith(".0"):
                plu = plu[:-2]
            cat = catalog.get(plu)
            if not name and cat:
                name = cat[1] or ""
            if not name:
                raise ValueError("beverage_name is empty (and the PLU is not one PourMyBev knows)")
            qty_t = g("quantity") or "1"
            try:
                qty = int(float(qty_t))
            except ValueError:
                raise ValueError(f"quantity '{qty_t}' is not a whole number")
            if not 1 <= qty <= 50:
                raise ValueError(f"quantity {qty} must be between 1 and 50")
            size = _delivery_size(g("size"))
            if size <= 0:
                raise ValueError("size must be more than 0")
            cost = _delivery_money(g("keg_cost_each"), "keg_cost_each")
            if cost is None:
                raise ValueError("keg_cost_each is empty (the cost of ONE keg, from the invoice)")
            if cost < 0:
                raise ValueError("keg_cost_each cannot be negative")
            retail = _delivery_money(g("retail_per_oz"), "retail_per_oz")
            if retail is None:
                retail = (cat[4] if cat and cat[4] else 0.0)
            category = g("category") or (cat[3] if cat and cat[3] else "Beer")
            rows.append({"line": line_no, "plu": plu, "beverage_name": name, "size_oz": size, "keg_cost": round(cost, 2),
                         "vendor": g("brewery") or (cat[2] if cat and cat[2] else ""), "distributor": g("distributor"),
                         "category": category, "retail_per_oz": retail, "received_date": _delivery_date(g("received_date")),
                         "quantity": qty, "notes": g("notes")})
        except ValueError as e:
            errors.append(f"Row {line_no}: {e}")
    if header is None:
        errors.append("The file is empty.")
    elif not rows and not errors:
        errors.append("No kegs in the file (only the header or EXAMPLE rows).")
    return rows, errors


def import_delivery_csv(db_path, raw: bytes, file_name: str, source="upload"):
    """All or nothing: every row must be valid, and the same file content is never imported twice.
    Returns (ok, message, keg_ids)."""
    sha = hashlib.sha1(raw).hexdigest()
    conn = sqlite3.connect(db_path)
    try:
        prev = conn.execute("SELECT file_name, imported_at, kegs FROM delivery_imports WHERE file_sha1=?", (sha,)).fetchone()
        if prev:
            return False, (f"Not imported: this file was already imported on {prev[1]} (as '{prev[0]}', {prev[2]} keg(s)). "
                           "Nothing was added."), []
        rows, errors = parse_delivery_csv(raw, conn)
        if errors:
            return False, "Not imported (nothing was added) - fix these and try again:\n" + "\n".join(errors), []
        ids = []
        cur = conn.cursor()
        for r in rows:
            for _ in range(r["quantity"]):
                cur.execute("""INSERT INTO keg_inventory_active (plu, beverage_name, category, vendor, distributor, size_oz,
                                   keg_cost, retail_per_oz, received_date, status, notes)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'IN_COOLER', ?)""",
                            (r["plu"], r["beverage_name"], r["category"], r["vendor"], r["distributor"], r["size_oz"],
                             r["keg_cost"], r["retail_per_oz"], r["received_date"], r["notes"]))
                ids.append(cur.lastrowid)
                log_edit(conn, cur.lastrowid, "receive_csv", None, {**{k: v for k, v in r.items() if k != "line"},
                                                                     "file": file_name})
        conn.execute("INSERT INTO delivery_imports (file_name, file_sha1, kegs, keg_ids, source) VALUES (?,?,?,?,?)",
                     (file_name, sha, len(ids), ",".join(map(str, ids)), source))
        conn.commit()
    finally:
        conn.close()
    total = sum(r["quantity"] * r["keg_cost"] for r in rows)
    lines = "; ".join(f"{r['quantity']} x {r['beverage_name']}" for r in rows)
    span = f"#{ids[0]}" if len(ids) == 1 else f"#{ids[0]}-#{ids[-1]}"
    msg = f"Imported '{file_name}': {len(ids)} keg(s) into the cooler ({span}), ${total:,.2f}: {lines}."
    print(f"[DELIVERY] {msg}")
    return True, msg, ids


def deliveries_dir():
    if DELIVERIES_DIR:
        return DELIVERIES_DIR
    if BACKUP_TO:
        return os.path.join(BACKUP_TO, "Keg Deliveries")
    return None


def prepare_deliveries_dir(folder):
    """Create the drop folder, its Imported / Problems subfolders, and a template + how-to inside 'Template'."""
    for sub in ("", "Imported", "Problems", "Template"):
        os.makedirs(os.path.join(folder, sub), exist_ok=True)
    tpl = os.path.join(folder, "Template", "keg_delivery_template.csv")
    if not os.path.exists(tpl):
        with open(tpl, "w", encoding="utf-8-sig", newline="") as f:
            f.write(DELIVERY_TEMPLATE)
    how = os.path.join(folder, "Template", "HOW TO USE THIS FOLDER.txt")
    if not os.path.exists(how):
        with open(how, "w", encoding="utf-8") as f:
            f.write("PMB Inventory Manager - keg deliveries from a CSV file\r\n\r\n"
                    "1. Copy keg_delivery_template.csv (this folder), fill in one row per beer, save it as CSV.\r\n"
                    "2. Put the file in the 'Keg Deliveries' folder (one level up from here).\r\n"
                    "3. Within a few minutes PMB Inventory Manager adds the kegs to the cooler and moves the file to\r\n"
                    "   'Imported' (with the result in a .txt next to it), or to 'Problems' with a .txt saying what to fix.\r\n"
                    "   Nothing is added from a file with a problem: fix it and put it back in 'Keg Deliveries'.\r\n\r\n"
                    + DELIVERY_HELP + "\r\n")


def _move_with_note(folder, name, sub, note):
    stamp = datetime.now().strftime("%Y-%m-%d %H%M")
    base, ext = os.path.splitext(name)
    dest = os.path.join(folder, sub, f"{stamp} {base}{ext}")
    os.replace(os.path.join(folder, name), dest)
    with open(os.path.splitext(dest)[0] + (" - RESULT.txt" if sub == "Imported" else " - PROBLEMS.txt"), "w",
              encoding="utf-8") as f:
        f.write(note.replace("\n", "\r\n") + "\r\n")


def scan_deliveries_dir(db_path):
    """Import every CSV that has sat in the folder for at least 30 seconds (so a file still being written or synced
    by Google Drive is left for the next round)."""
    folder = deliveries_dir()
    if not folder or not os.path.isdir(folder):
        return
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if not name.lower().endswith(".csv") or not os.path.isfile(path) or name.startswith((".", "~$")):
            continue
        try:
            if time.time() - os.path.getmtime(path) < 30:
                continue
            with open(path, "rb") as f:
                raw = f.read()
        except OSError:
            continue
        if not IMPORT_LOCK.acquire(blocking=False):      # a backup import is running: next round
            return
        with ACTIVE_WRITES_LOCK:
            ACTIVE_WRITES[0] += 1
        try:
            try:
                ok, msg, _ = import_delivery_csv(db_path, raw, name, source="folder")
            except Exception as e:
                ok, msg = False, f"Not imported: {e}"
            finally:
                IMPORT_LOCK.release()
            if ok:
                note_change("deliveries", f"delivery file {name}")
            try:
                _move_with_note(folder, name, "Imported" if ok else "Problems", msg)
            except OSError as e:
                print(f"[DELIVERY] Could not move {name}: {e}")
        finally:
            with ACTIVE_WRITES_LOCK:
                ACTIVE_WRITES[0] -= 1
        DELIVERY_LAST[0] = f"{datetime.now().strftime('%Y-%m-%d %H:%M')}: {' '.join(msg.splitlines())}"
        print(f"[DELIVERY] {DELIVERY_LAST[0]}")


def deliveries_loop(db_path):
    while True:
        try:
            scan_deliveries_dir(db_path)
        except Exception as e:
            print(f"[DELIVERY] Folder check failed: {e}")
        time.sleep(DELIVERY_POLL_SECONDS)


# ---------------------------------------------------------------------------
# v47: Planning - sales history by day and product (kept through purges) and the seasonal purchase plan
# ---------------------------------------------------------------------------
SEASON_OF_MONTH = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring", 5: "Spring",
                   6: "Summer", 7: "Summer", 8: "Summer", 9: "Fall", 10: "Fall", 11: "Fall"}
SEASON_ORDER = ["Winter", "Spring", "Summer", "Fall"]
SEASON_SORT = ["Spring", "Summer", "Fall", "Winter"]      # within a year (a winter is named after its December)
PLAN_STYLES = ["Light lager / easy-drinking", "IPA / pale ale", "Wheat / fruit beer", "Dark / malty / seasonal",
               "Cider / seltzer", "Margaritas", "Wine", "Non-alcoholic", "Other"]
# Styles of the beers poured so far (a best guess from the names; change any of them on the Planning tab).
DEFAULT_STYLES = {
    "Light lager / easy-drinking": ["Modelo Especial", "Coors Light", "Corona", "Corona Extra", "Miller Lite", "Bud Light",
                                    "Michelob Ultra", "Yuengling"],
    "Wheat / fruit beer": ["Blue Moon", "White Rascal", "Hefe-Weizen", "Paulaner", "Leinenkugel Summer Shandy", "Rübæus"],
    "IPA / pale ale": ["All Day IPA", "Two Hearted IPA", "Hazy Little Thing", "Celebration", "Lagunitas IPA", "Voodoo Ranger"],
    "Dark / malty / seasonal": ["Breakfast Stout", "Edmund Fitzgerald", "Oktoberfest", "Guinness"],
    "Cider / seltzer": ["Truly Wild Berry", "Angry Orchard", "White Claw"],
}
DEFAULT_SEASONAL = {"Oktoberfest": "Fall", "Celebration": "Winter"}
_STYLE_WORDS = [(r"ipa|pale|hazy|neipa|hop", "IPA / pale ale"), (r"lager|pils|light|lite|kolsch|kölsch|cream ale|blonde|helles", "Light lager / easy-drinking"),
                (r"wheat|weiz|wit|hefe|shandy|radler|berry|peach|mango|raspberr|strawberr|lemon|fruit", "Wheat / fruit beer"),
                (r"stout|porter|bock|oktober|marzen|märzen|amber|brown|red|scotch|wee heavy|dunkel", "Dark / malty / seasonal"),
                (r"cider|seltzer|truly|white claw|orchard", "Cider / seltzer")]
# PourMyBev's style (untappd names such as "Hazy IPA", "Lager - Mexican", "Wheat Beer - Hefeweizen") -> planning group.
_PMB_STYLE_GROUPS = [(r"non.?alcohol|kombucha|cold brew|root beer|soda|\bna\b|crafty", "Non-alcoholic"),
                     (r"margarita|cocktail", "Margaritas"),
                     (r"chardonnay|pinot|sauvignon|riesling|moscato|merlot|cabernet|sangria|ros[eé]|prosecco|wine|dry-white|dry-red", "Wine"),
                     (r"cider|seltzer|perry|mead", "Cider / seltzer"),
                     (r"wheat|weiz|hefe|wit\b|witbier|white ale|fruit|sour|gose|shandy|radler|berliner", "Wheat / fruit beer"),
                     (r"ipa|pale ale|hazy|apa\b|bitter", "IPA / pale ale"),
                     (r"stout|porter|marzen|märzen|oktoberfest|dunkel|dunkle|bock|scotch|scottish|red ale|amber|brown|barleywine|dubbel|quad|tripel|schwarz|smoked", "Dark / malty / seasonal"),
                     (r"lager|pils|kolsch|kölsch|cream ale|blonde|golden|helles|light|export|vienna|mexican", "Light lager / easy-drinking")]
_SEASONAL_WORDS = [(r"oktober|octoberfest|marzen|märzen|festbier|pumpkin|harvest", "Fall"), (r"celebration|christmas|holiday|winter|snow", "Winter")]
PLAN_KEG_SIZES = [(1984.0, "1/2 bbl"), (992.0, "1/4 bbl"), (660.0, "1/6 bbl")]


def season_of(day):
    """'2026-01-15' -> ('Winter', 2025): a winter is named after the year its December falls in."""
    y, m = int(day[:4]), int(day[5:7])
    return SEASON_OF_MONTH[m], (y - 1 if m in (1, 2) else y)


def season_label(name, year):
    return f"Winter {year}-{str(year + 1)[2:]}" if name == "Winter" else f"{name} {year}"


def update_sales_history(conn, pours, cleaning_types):
    """Daily totals per product from EVERY pour in a PourMyBev backup (also older than the data start date), so
    Planning keeps the whole history after a purge. Cleaning pours are left out. `pours` = raw taptransactions rows."""
    agg = {}
    for card_id, t0, plu, dev, vol, dp, money, ctype in pours:
        if ctype in cleaning_types:
            continue
        day = local_ts(t0)[:10]
        a = agg.setdefault((day, str(plu)), [0, 0.0, 0.0, 0.0])
        oz = (vol or 0) / (10 ** (dp or 0))
        a[0] += 1
        a[1] += oz
        if money:
            a[2] += money / 100.0
            a[3] += oz
    if not agg:
        return 0
    days = sorted({d for d, _ in agg})
    conn.execute("DELETE FROM sales_history WHERE sale_date BETWEEN ? AND ?", (days[0], days[-1]))
    conn.executemany("INSERT INTO sales_history (sale_date, plu, pours, oz, sales, paid_oz) VALUES (?,?,?,?,?,?)",
                     [(d, p, v[0], round(v[1], 2), round(v[2], 2), round(v[3], 2)) for (d, p), v in agg.items()])
    conn.commit()
    return len(agg)


def seed_sales_history(conn):
    """First start of v47: fill the history from the pours already in the database (until the next import adds the rest)."""
    if conn.execute("SELECT COUNT(*) FROM sales_history").fetchone()[0]:
        return
    cleaning = [r[0] for r in conn.execute("SELECT card_type FROM card_types WHERE class='cleaning'")] or [-999]
    conn.execute(f"""INSERT INTO sales_history (sale_date, plu, pours, oz, sales, paid_oz)
                     SELECT SUBSTR(local_ts, 1, 10), plu, COUNT(*), ROUND(SUM(volume_oz), 2), ROUND(SUM(money), 2),
                            ROUND(SUM(CASE WHEN money > 0 THEN volume_oz ELSE 0 END), 2)
                     FROM pour_log WHERE COALESCE(card_type, 0) NOT IN ({','.join('?' * len(cleaning))})
                     GROUP BY 1, 2""", cleaning)
    conn.commit()


def rebuild_sales_history_from(db_path, source):
    """Fill the sales history from one PourMyBev backup (zip or folder) without importing anything else."""
    found, temp_dir = find_backup_files(source)
    try:
        raw_path = found.get("data_raw.sqlite3")
        if not raw_path:
            raise ValueError("No data_raw.sqlite3 in that backup.")
        raw = sqlite3.connect(ro_uri(raw_path), uri=True)
        pours = raw.execute("SELECT card_id, tst_start, plu, device_id, volume_amount, volume_amount_dp, money_amount, card_type "
                            "FROM taptransactions").fetchall()
        raw.close()
        conn = sqlite3.connect(db_path)
        try:
            cleaning = {r[0] for r in conn.execute("SELECT card_type FROM card_types WHERE class='cleaning'")}
            n = update_sales_history(conn, pours, cleaning)
        finally:
            conn.close()
        return n
    finally:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)


def pmb_style_group(pmb_style):
    t = (pmb_style or "").lower()
    if not t:
        return None
    for pat, group in _PMB_STYLE_GROUPS:
        if re.search(pat, t):
            return group
    return None


def product_style(name, category, saved, pmb_style=None):
    """Planning group: your choice on the Planning tab, else PourMyBev's style, else a guess from the name."""
    if saved and saved[0]:
        return saved[0]
    g = pmb_style_group(pmb_style)
    if g:
        return g
    for style, names in DEFAULT_STYLES.items():
        if name in names:
            return style
    cat = (category or "").lower()
    if cat.startswith("liquor"):
        return "Margaritas"
    if cat.startswith("wine"):
        return "Wine"
    if cat.startswith("non"):
        return "Non-alcoholic"
    for pat, style in _STYLE_WORDS:
        if re.search(pat, (name or "").lower()):
            return style
    return "Other"


def product_seasonal(name, saved, pmb_style=None):
    if saved and saved[1] is not None:
        return saved[1]
    if name in DEFAULT_SEASONAL:
        return DEFAULT_SEASONAL[name]
    if re.search(r"marzen|märzen|oktoberfest|festbier|pumpkin", (pmb_style or "").lower()):
        return "Fall"
    for pat, s in _SEASONAL_WORDS:
        if re.search(pat, (name or "").lower()):
            return s
    return ""


DEFAULT_OPENING_HOURS = (7, 22)        # v54 (Phase 5): 7 am to 10 pm (hours 07:00-21:59); Settings can change it


def opening_hours(conn):
    """(first hour, closing hour) for the busy-times grid, e.g. (7, 22)."""
    try:
        a, b = (int(x) for x in str(get_setting(conn, "opening_hours", "") or "").split("-"))
        if 0 <= a < b <= 24:
            return a, b
    except ValueError:
        pass
    return DEFAULT_OPENING_HOURS


TREND_GROUPS = ("day", "week", "month")


def _period_key(day, by):
    if by == "month":
        return day[:7]
    if by == "week":                                    # the Monday the week starts on
        d = datetime.strptime(day, "%Y-%m-%d")
        return (d - timedelta(days=d.weekday())).strftime("%Y-%m-%d")
    return day


def _year_before(day):
    d = datetime.strptime(day, "%Y-%m-%d")
    try:
        return d.replace(year=d.year - 1).strftime("%Y-%m-%d")
    except ValueError:                                  # Feb 29
        return d.replace(year=d.year - 1, day=28).strftime("%Y-%m-%d")


def trends_report(conn, start=None, end=None, by="day"):
    """v54 (Phase 5, feature 1; docs/PHASE5_FEATURES.md §1): sales trends and busy times for a date range.
    Day, beer and style totals come from sales_history (every pour of every backup, cleaning left out, kept after a
    purge); the busy-times grid and happy hours need each pour's time, so they use pour_log (paid + comp pours,
    cleaning card types left out). Nothing here changes how anything is counted."""
    by = by if by in TREND_GROUPS else "day"
    last = conn.execute("SELECT MAX(sale_date) FROM sales_history").fetchone()[0] or datetime.now().strftime("%Y-%m-%d")
    end = (end or last)[:10]
    start = (start or (datetime.strptime(end, "%Y-%m-%d") - timedelta(days=89)).strftime("%Y-%m-%d"))[:10]
    for v, label in ((start, "Start"), (end, "End")):
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"{label} date '{v}' is not a date (YYYY-MM-DD).")
    if start > end:
        start, end = end, start
    n_days = (datetime.strptime(end, "%Y-%m-%d") - datetime.strptime(start, "%Y-%m-%d")).days + 1
    prev_end = (datetime.strptime(start, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    prev_start = (datetime.strptime(prev_end, "%Y-%m-%d") - timedelta(days=n_days - 1)).strftime("%Y-%m-%d")
    ly_start, ly_end = _year_before(start), _year_before(end)

    # product names and planning groups
    info = {}
    saved = {plu: (st, se) for plu, st, se in conn.execute("SELECT plu, style, seasonal FROM product_styles")}
    for plu, name, cat, pst in conn.execute("SELECT plu, name, category, pmb_style FROM plu_catalog"):
        info[str(plu)] = (name or f"PLU {plu}", cat or "Beer", product_style(name or "", cat or "", saved.get(str(plu)), pst))

    def history(a, b):
        return conn.execute("SELECT sale_date, plu, pours, oz, sales FROM sales_history WHERE sale_date BETWEEN ? AND ?",
                            (a, b)).fetchall()

    def series(rows):
        agg = {}
        for day, _plu, pours, oz, sales in rows:
            k = _period_key(day, by)
            a = agg.setdefault(k, [0, 0.0, 0.0, set()])
            a[0] += pours; a[1] += oz; a[2] += sales; a[3].add(day)
        return [{"period": k, "pours": v[0], "oz": round(v[1], 1), "sales": round(v[2], 2), "days": len(v[3])}
                for k, v in sorted(agg.items())]

    def totals(rows):
        return {"pours": sum(r[2] for r in rows), "oz": round(sum(r[3] for r in rows), 1),
                "sales": round(sum(r[4] for r in rows), 2), "days": len({r[0] for r in rows})}

    cur_rows, prev_rows, ly_rows = history(start, end), history(prev_start, prev_end), history(ly_start, ly_end)

    def by_key(rows, key):
        agg = {}
        for _day, plu, pours, oz, sales in rows:
            k = key(str(plu))
            a = agg.setdefault(k, [0, 0.0, 0.0])
            a[0] += pours; a[1] += oz; a[2] += sales
        return agg

    def ranking(key, label):
        cur, prev = by_key(cur_rows, key), by_key(prev_rows, key)
        tot_oz = sum(v[1] for v in cur.values()) or 1
        tot_sales = sum(v[2] for v in cur.values()) or 1
        out = []
        for k, (pours, oz, sales) in cur.items():
            p = prev.get(k, [0, 0.0, 0.0])
            out.append({label: k, "pours": pours, "oz": round(oz, 1), "sales": round(sales, 2),
                        "share_oz": round(oz / tot_oz * 100, 1), "share_sales": round(sales / tot_sales * 100, 1),
                        "prev_oz": round(p[1], 1), "prev_sales": round(p[2], 2),
                        "change_oz_pct": round((oz - p[1]) / p[1] * 100, 1) if p[1] else None})
        return sorted(out, key=lambda r: -r["oz"])

    beers = ranking(lambda plu: plu, "plu")
    for r in beers:
        name, cat, style = info.get(r["plu"], (f"PLU {r['plu']}", "Beer", "Other"))
        r.update(name=name, category=cat, style=style)

    # busy times: weekday x hour, from each pour's local time
    cleaning_types = {r[0] for r in conn.execute("SELECT card_type FROM card_types WHERE class='cleaning'")}
    open_h, close_h = opening_hours(conn)
    grid = [[[0, 0.0, 0.0] for _ in range(24)] for _ in range(7)]
    days_open = [set() for _ in range(7)]
    outside = [0, 0.0, 0.0]
    first_pour = None
    pours = conn.execute("SELECT local_ts, volume_oz, money, card_type, plu FROM pour_log WHERE local_ts BETWEEN ? AND ?",
                         (start, end + " 23:59:59")).fetchall()
    for ts, oz, money, ctype, _plu in pours:
        if ctype in cleaning_types:
            continue
        d = datetime.strptime(ts[:19], "%Y-%m-%d %H:%M:%S")
        wd, hr = d.weekday(), d.hour
        first_pour = min(first_pour or ts, ts)
        days_open[wd].add(ts[:10])
        cell = grid[wd][hr]
        cell[0] += 1; cell[1] += oz or 0; cell[2] += money or 0
        if not open_h <= hr < close_h:
            outside[0] += 1; outside[1] += oz or 0; outside[2] += money or 0
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heat = []
    for wd in range(7):
        n = len(days_open[wd])
        heat.append({"weekday": names[wd], "days_open": n,
                     "hours": [{"hour": h, "pours": c[0], "oz": round(c[1], 1), "sales": round(c[2], 2),
                                "avg_oz": round(c[1] / n, 1) if n else 0.0, "avg_sales": round(c[2] / n, 2) if n else 0.0}
                               for h, c in enumerate(grid[wd])]})
    cells = [(heat[wd]["hours"][h]["avg_oz"], names[wd], h) for wd in range(7) for h in range(open_h, close_h)
             if heat[wd]["days_open"]]
    cells.sort(reverse=True)
    fmt_h = lambda h: f"{(h % 12) or 12} {'am' if h < 12 else 'pm'}"
    busiest = [{"weekday": w, "hour": h, "label": f"{w} {fmt_h(h)}-{fmt_h(h + 1)}", "avg_oz": a} for a, w, h in cells[:5]]
    quietest = [{"weekday": w, "hour": h, "label": f"{w} {fmt_h(h)}-{fmt_h(h + 1)}", "avg_oz": a} for a, w, h in cells[-5:][::-1]]

    # happy hours: per hour during each one, against the same hours on comparable days without one
    hh_rows = conn.execute("SELECT happy_id, name, start_ts, end_ts, price_level, affected_plus FROM happy_hours "
                           "WHERE price_level > 0 AND start_ts BETWEEN ? AND ? ORDER BY start_ts",
                           (start, end + " 23:59:59")).fetchall()
    all_hh = [(st, et) for st, et in conn.execute("SELECT start_ts, end_ts FROM happy_hours WHERE price_level > 0")]
    pour_days = {ts[:10] for ts, *_ in conn.execute("SELECT local_ts FROM pour_log")}

    def window(a, b, plus):
        n, oz, money = 0, 0.0, 0.0
        for ts, v, m, ctype, plu in conn.execute("SELECT local_ts, volume_oz, money, card_type, plu FROM pour_log "
                                                  "WHERE local_ts >= ? AND local_ts < ?", (a, b)):
            if ctype in cleaning_types or (plus and str(plu) not in plus):
                continue
            n += 1; oz += v or 0; money += m or 0
        return n, oz, money

    happy = []
    for hid, name, st, et, level, plus_txt in hh_rows:
        plus = {p.strip() for p in (plus_txt or "").split(",") if p.strip()} or None
        s_dt, e_dt = datetime.strptime(st[:19], "%Y-%m-%d %H:%M:%S"), datetime.strptime(et[:19], "%Y-%m-%d %H:%M:%S")
        hours = max((e_dt - s_dt).total_seconds() / 3600, 0.25)
        n, oz, money = window(st, et, plus)
        comp = []
        for k in (-14, -7, 7, 14):
            a, b = s_dt + timedelta(days=k), e_dt + timedelta(days=k)
            a_s, b_s = a.strftime("%Y-%m-%d %H:%M:%S"), b.strftime("%Y-%m-%d %H:%M:%S")
            if a_s[:10] not in pour_days or any(x < b_s and y > a_s for x, y in all_hh):
                continue
            comp.append(window(a_s, b_s, plus))
        c_oz = sum(c[1] for c in comp) / len(comp) if comp else None
        c_money = sum(c[2] for c in comp) / len(comp) if comp else None
        happy.append({"name": name, "start": st[:16], "end": et[:16], "hours": round(hours, 2),
                      "products": f"PLUs {plus_txt}" if plus else "all", "oz_per_hour": round(oz / hours, 1),
                      "sales_per_hour": round(money / hours, 2), "compare_days": len(comp),
                      "usual_oz_per_hour": round(c_oz / hours, 1) if c_oz is not None else None,
                      "usual_sales_per_hour": round(c_money / hours, 2) if c_money is not None else None,
                      "lift_oz_pct": round((oz - c_oz) / c_oz * 100, 1) if c_oz else None,
                      "lift_sales_pct": round((money - c_money) / c_money * 100, 1) if c_money else None})

    data_start = (get_data_start(conn) or "")[:10]
    return {"start": start, "end": end, "by": by, "days": n_days,
            "previous": {"start": prev_start, "end": prev_end}, "last_year": {"start": ly_start, "end": ly_end},
            "series": series(cur_rows), "previous_series": series(prev_rows), "last_year_series": series(ly_rows),
            "totals": totals(cur_rows), "previous_totals": totals(prev_rows), "last_year_totals": totals(ly_rows),
            "by_beer": beers, "by_style": ranking(lambda plu: info.get(plu, ("", "Beer", "Other"))[2], "style"),
            "by_category": ranking(lambda plu: info.get(plu, ("", "Beer", "Other"))[1], "category"),
            "opening_hours": [open_h, close_h], "heat": heat, "busiest": busiest, "quietest": quietest,
            "outside_hours": {"pours": outside[0], "oz": round(outside[1], 1), "sales": round(outside[2], 2)},
            "heat_from": max(start, (first_pour or start)[:10]), "data_start_date": data_start,
            "happy_hours": happy, "history_first_day": conn.execute("SELECT MIN(sale_date) FROM sales_history").fetchone()[0]}


def _dismissed(conn):
    return {k: (lvl, at) for k, lvl, at in conn.execute("SELECT alert_key, level, dismissed_at FROM alert_dismissals")}


def supplier_costs_report(conn):
    """v54 (Phase 5, feature 2; docs/PHASE5_FEATURES.md §2): what each keg cost per ounce, by beer and
    distributor. Cost per oz = keg cost / size (as everywhere); credits are shown beside it, never subtracted."""
    level = alert_levels(conn)["cost_alert_pct"]
    rows = conn.execute("""
        SELECT keg_id, plu, beverage_name, COALESCE(distributor, ''), received_date, size_oz, keg_cost, COALESCE(credit_amount, 0),
               COALESCE(source, ''), kicked_at IS NULL FROM tap_keg_ledger
        UNION ALL
        SELECT keg_id, plu, beverage_name, COALESCE(distributor, ''), received_date, size_oz, keg_cost, 0, COALESCE(source, ''), 1
        FROM keg_inventory_active WHERE status = 'IN_COOLER'""").fetchall()
    kegs, missing = [], []
    for keg_id, plu, name, dist, recv, size, cost, credit, source, current in rows:
        k = {"keg_id": keg_id, "plu": str(plu or ""), "name": name, "distributor": dist.strip(), "received_date": (recv or "")[:10],
             "size_oz": size, "keg_cost": round(cost or 0, 2), "credit": round(credit or 0, 2), "source": source}
        if not cost or not size:
            if current:
                missing.append(k)
            continue
        k["cost_per_oz"] = round(cost / size, 4)
        kegs.append(k)
    latest_day = max((k["received_date"] for k in kegs), default="")
    year_ago = (datetime.strptime(latest_day, "%Y-%m-%d") - timedelta(days=365)).strftime("%Y-%m-%d") if latest_day else ""
    by_beer = {}
    for k in kegs:
        by_beer.setdefault(k["plu"] or k["name"], []).append(k)
    beers, increases, sources = [], [], []
    for key, ks in by_beer.items():
        ks.sort(key=lambda k: (k["received_date"], k["keg_id"]))
        last, prev = ks[-1], (ks[-2] if len(ks) > 1 else None)
        earlier = [k["cost_per_oz"] for k in ks[:-1] if k["received_date"] >= (
            (datetime.strptime(last["received_date"], "%Y-%m-%d") - timedelta(days=365)).strftime("%Y-%m-%d") if last["received_date"] else "")]
        avg = sum(earlier) / len(earlier) if earlier else None
        b = {"key": key, "plu": last["plu"], "name": last["name"], "kegs": len(ks), "latest_date": last["received_date"],
             "latest_distributor": last["distributor"], "latest_cost_per_oz": last["cost_per_oz"],
             "previous_cost_per_oz": prev["cost_per_oz"] if prev else None,
             "change_pct": round((last["cost_per_oz"] - prev["cost_per_oz"]) / prev["cost_per_oz"] * 100, 1) if prev else None,
             "avg_year_before": round(avg, 4) if avg else None,
             "change_vs_avg_pct": round((last["cost_per_oz"] - avg) / avg * 100, 1) if avg else None, "history": ks}
        beers.append(b)
        if b["change_pct"] is not None and b["change_pct"] > level:
            increases.append({k_: b[k_] for k_ in ("key", "plu", "name", "latest_date", "latest_distributor", "latest_cost_per_oz",
                                                   "previous_cost_per_oz", "change_pct")})
        recent = [k for k in ks if k["distributor"] and k["received_date"] >= year_ago]
        dists = {}
        for k in recent:
            dists.setdefault(k["distributor"], []).append(k["cost_per_oz"])
        if len(dists) > 1:
            opts = sorted(({"distributor": d, "kegs": len(v), "avg_cost_per_oz": round(sum(v) / len(v), 4)} for d, v in dists.items()),
                          key=lambda o: o["avg_cost_per_oz"])
            sources.append({"key": key, "name": last["name"], "cheapest": opts[0]["distributor"], "options": opts,
                            "saving_pct": round((opts[-1]["avg_cost_per_oz"] - opts[0]["avg_cost_per_oz"]) / opts[-1]["avg_cost_per_oz"] * 100, 1)})
    beers.sort(key=lambda b: b["name"].lower())
    increases.sort(key=lambda b: -b["change_pct"])
    return {"cost_alert_pct": level, "beers": beers, "increases": increases, "sources": sources, "missing": missing,
            "since": year_ago}


def waste_watch_report(conn):
    """v54 (Phase 5, feature 2): kegs and weeks worth a look - low yield, comps or cleaning loss creeping up,
    missing costs. Read-only; a dismissed alert stays hidden unless it gets worse (alert_dismissals)."""
    lv = alert_levels(conn)
    dismissed = _dismissed(conn)
    last = conn.execute("SELECT MAX(local_ts) FROM pour_log").fetchone()[0]
    end = (last or datetime.now().strftime("%Y-%m-%d"))[:10]
    end_d = datetime.strptime(end, "%Y-%m-%d")
    d = lambda n: (end_d - timedelta(days=n)).strftime("%Y-%m-%d")
    alerts = []

    def add(key, kind, level, worse_if, **info):
        prev = dismissed.get(key)
        hidden = prev is not None and not (level is not None and prev[0] is not None and
                                           (level < prev[0] - 0.05 if worse_if == "lower" else level > prev[0] + 0.05))
        alerts.append({"key": key, "kind": kind, "level": level, "dismissed": hidden,
                       "dismissed_at": prev[1] if prev else None, **info})

    # 1. low-yield finished kegs (last 90 days), unless bad (credit expected) or already sized to what they poured
    for keg_id, tap, name, kicked, size, poured, yld, reason, credit in conn.execute("""
            SELECT a.keg_id, a.tap_number, a.beverage_name, a.kicked_at, a.size_oz, a.poured_oz, a.yield_pct,
                   COALESCE(l.kick_reason, ''), COALESCE(l.credit_amount, 0)
            FROM keg_performance_archive a LEFT JOIN tap_keg_ledger l ON l.keg_id = a.keg_id
            WHERE a.kicked_at >= ? ORDER BY a.kicked_at DESC""", (d(90),)):
        if yld < lv["yield_alert_pct"] and reason not in ("bad", "ran_dry") and not credit:
            add(f"yield:{keg_id}", "low_yield", round(yld, 1), "lower", keg_id=keg_id, tap_number=tap,
                title=f"Keg #{keg_id} {name} poured {yld:.1f}% of its size",
                detail=f"{poured:,.0f} of {size:,.0f} oz; came off {kicked[:10]} on tap {tap}. Waste, over-pouring, a wrong size "
                       f"(if it ran dry early, say so in the keg editor), or a bad keg (record the credit).")

    # 2. comps creeping up: last 7 days vs the weekly average of the 4 weeks before (beer cost included)
    cleaning_types = {r[0] for r in conn.execute("SELECT card_type FROM card_types WHERE class='cleaning'")}
    names = {cid: n for cid, n in conn.execute("SELECT card_id, card_name FROM staff_cards")}

    def comps(a, b):
        tot, cards = 0.0, {}
        for cid, ctype, v in conn.execute("SELECT card_id, card_type, volume_oz FROM pour_log WHERE money = 0 AND local_ts BETWEEN ? AND ?",
                                          (a, b + " 23:59:59")):
            if ctype in cleaning_types:
                continue
            tot += v or 0
            cards[cid] = cards.get(cid, 0) + (v or 0)
        return tot, cards
    now_oz, now_cards = comps(d(6), end)
    before_oz, _ = comps(d(34), d(7))
    week_avg = before_oz / 4
    comp_info = {"last_7_days_oz": round(now_oz, 1), "weekly_average_oz": round(week_avg, 1),
                 "window": [d(6), end], "compared_with": [d(34), d(7)]}
    if week_avg > 0 and now_oz > week_avg * (1 + lv["comp_alert_pct"] / 100):
        up = round((now_oz - week_avg) / week_avg * 100, 1)
        top = sorted(now_cards.items(), key=lambda x: -x[1])[:5]
        add(f"comps:{end}", "comps_up", up, "higher", **comp_info,
            title=f"Comps up {up:.0f}% this week",
            detail=f"{now_oz:,.0f} oz of comps in the 7 days to {end}, against {week_avg:,.0f} oz a week before. Cards: " +
                   ", ".join(f"{names.get(cid, f'card {cid}')} {oz_:,.0f} oz" for cid, oz_ in top) + ".")

    # 3. cleaning loss (only when it is counted: beer lost per cleaning set, or cleaning counts as waste)
    if cleaning_loss_oz(conn) > 0 or cleaning_counts_as_waste(conn):
        def clean(a, b):
            return conn.execute("SELECT COALESCE(SUM(clean_oz), 0) FROM daily_tap_sales WHERE sale_date BETWEEN ? AND ?", (a, b)).fetchone()[0]
        c_now, c_avg = clean(d(6), end), clean(d(34), d(7)) / 4
        if c_avg > 0 and c_now > c_avg * (1 + lv["comp_alert_pct"] / 100):
            up = round((c_now - c_avg) / c_avg * 100, 1)
            add(f"cleaning:{end}", "cleaning_up", up, "higher", title=f"Cleaning loss up {up:.0f}% this week",
                detail=f"{c_now:,.0f} oz counted as cleaning loss in the 7 days to {end}, against {c_avg:,.0f} oz a week before.")

    # 4. kegs with no cost, on tap or finished this month (their cost of goods and margins are wrong)
    month = end[:7] + "-01"
    for keg_id, tap, name, kicked in conn.execute("""SELECT keg_id, tap_number, beverage_name, kicked_at FROM tap_keg_ledger
            WHERE COALESCE(keg_cost, 0) = 0 AND (kicked_at IS NULL OR kicked_at >= ?) ORDER BY tap_number""", (month,)):
        add(f"nocost:{keg_id}", "missing_cost", None, "never", keg_id=keg_id, tap_number=tap,
            title=f"Keg #{keg_id} {name} has no cost",
            detail=("On tap " + str(tap) if not kicked else f"Came off {kicked[:10]}") +
                   ": its cost of goods and margin are wrong until its cost is entered (keg editor).")
    return {"levels": lv, "as_of": end, "comps": comp_info, "alerts": alerts,
            "open": sum(1 for a in alerts if not a["dismissed"])}


def dismiss_alert(db_path, key, level=None):
    conn = sqlite3.connect(db_path)
    try:
        if not key:
            raise ValueError("No alert given.")
        conn.execute("INSERT OR REPLACE INTO alert_dismissals (alert_key, level, dismissed_at) VALUES (?, ?, ?)",
                     (str(key), None if level in (None, "") else float(level), datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
    finally:
        conn.close()
    return "Dismissed - it comes back only if it gets worse."


def planning_report(conn, today=None):
    """Everything the Planning tab shows: monthly trend, style mix per season, next three seasons' purchase plans,
    margins, past favorites and a written summary. Uses sales_history (all PourMyBev history), keg costs from the
    ledger and cooler, and the styles set on the Planning tab."""
    seed_sales_history(conn)
    hist = conn.execute("SELECT sale_date, plu, pours, oz, sales, paid_oz FROM sales_history ORDER BY sale_date").fetchall()
    if not hist:
        return {"empty": True}
    catalog = {str(p): (n or f"PLU {p}", c or "") for p, n, c in conn.execute("SELECT plu, name, category FROM plu_catalog")}
    pmb = {str(p): (st or "", abv, ibu) for p, st, abv, ibu in conn.execute("SELECT plu, pmb_style, abv, ibu FROM plu_catalog")}
    saved = {str(p): (s, z) for p, s, z in conn.execute("SELECT plu, style, seasonal FROM product_styles")}
    last_day = hist[-1][0]
    today = today or last_day
    first_day = hist[0][0]

    def pname(plu):
        return catalog.get(plu, (f"PLU {plu}", ""))[0]
    # merge products that are the same beer under two PLUs (same name)
    key_of = {}
    for plu, (n, c) in catalog.items():
        key_of[plu] = n.strip().lower()
    names, cats, plus_of = {}, {}, collections.defaultdict(list)
    for d, plu, *_ in hist:
        k = key_of.get(plu, f"plu {plu}")
        names.setdefault(k, pname(plu))
        cats.setdefault(k, catalog.get(plu, ("", ""))[1])
        if plu not in plus_of[k]:
            plus_of[k].append(plu)
    names = {k: v for k, v in names.items() if not v.lower().startswith("coming soon")}

    # ---- monthly trend
    months = collections.OrderedDict()
    for d, plu, n, oz, usd, paid in hist:
        m = months.setdefault(d[:7], {"oz": 0.0, "usd": 0.0, "days": set()})
        m["oz"] += oz
        m["usd"] += usd
        m["days"].add(d)
    monthly = [{"month": k, "oz": round(v["oz"]), "sales": round(v["usd"], 2), "days": len(v["days"]),
                "oz_day": round(v["oz"] / len(v["days"]), 1), "sales_day": round(v["usd"] / len(v["days"]), 2)}
               for k, v in months.items()]
    y0, m0 = int(first_day[:4]), int(first_day[5:7])
    missing = []
    while (y0, m0) <= (int(last_day[:4]), int(last_day[5:7])):
        k = f"{y0}-{m0:02d}"
        if k not in months:
            missing.append(k)
        y0, m0 = (y0 + 1, 1) if m0 == 12 else (y0, m0 + 1)

    # ---- per product, per season
    per = collections.defaultdict(lambda: collections.defaultdict(lambda: {"oz": 0.0, "usd": 0.0, "paid_oz": 0.0, "weeks": set(), "days": set()}))
    seas_tot = collections.defaultdict(lambda: {"oz": 0.0, "days": set()})
    style_mix = collections.defaultdict(collections.Counter)
    first_seen, last_seen = {}, {}
    for d, plu, n, oz, usd, paid in hist:
        k = key_of.get(plu, f"plu {plu}")
        if k not in names:
            continue
        s = season_label(*season_of(d))
        a = per[k][s]
        a["oz"] += oz
        a["usd"] += usd
        a["paid_oz"] += paid
        a["weeks"].add(datetime.strptime(d, "%Y-%m-%d").isocalendar()[:2])
        a["days"].add(d)
        seas_tot[s]["oz"] += oz
        seas_tot[s]["days"].add(d)
        first_seen[k] = min(first_seen.get(k, d), d)
        last_seen[k] = max(last_seen.get(k, d), d)
    pmb_of = {k: next((pmb[p] for p in plus_of[k] if pmb.get(p, ("",))[0]), pmb.get(plus_of[k][0], ("", None, None))) for k in names}
    style_of = {k: product_style(names[k], cats.get(k), saved.get(plus_of[k][0]), pmb_of[k][0]) for k in names}
    seasonal_of = {k: product_seasonal(names[k], saved.get(plus_of[k][0]), pmb_of[k][0]) for k in names}
    fresh_all = product_freshness(conn)                                     # v48: freshness life per product
    fresh_def = freshness_defaults(conn)
    fresh_of = {k: next((fresh_all[p] for p in plus_of[k] if p in fresh_all),
                        {"days": fresh_def.get(style_of[k], 60), "from": "group"}) for k in names}

    def keg_for_rate(rate, k):
        """Largest keg this beer empties while still fresh (margaritas and wine: the size last bought)."""
        if style_of[k] in ("Margaritas", "Wine") and k in sizes:
            return sizes[k], f"{sizes[k]:g} oz (as last bought)"
        life = fresh_of[k]["days"]
        return next(((sz, lab) for sz, lab in PLAN_KEG_SIZES if sz / rate * 7 <= life), PLAN_KEG_SIZES[-1])
    for k, ss in per.items():
        for s, a in ss.items():
            style_mix[s][style_of[k]] += a["oz"]
    season_list = sorted(seas_tot, key=lambda s: (int(s.split()[1][:4]), SEASON_SORT.index(s.split()[0])))

    # ---- margins: price actually charged vs keg cost per oz
    costs = collections.defaultdict(list)
    sizes = {}
    for n, size, cost, when in conn.execute(
            "SELECT beverage_name, size_oz, keg_cost, COALESCE(received_date, tapped_at) FROM tap_keg_ledger WHERE keg_cost > 0 AND size_oz > 0 "
            "UNION ALL SELECT beverage_name, size_oz, keg_cost, received_date FROM keg_inventory_active WHERE keg_cost > 0 AND size_oz > 0 "
            "ORDER BY 4"):
        k = (n or "").strip().lower()
        costs[k].append(cost / size)
        sizes[k] = size
    econ = {}
    for k in names:
        paid_oz = sum(a["paid_oz"] for a in per[k].values())
        usd = sum(a["usd"] for a in per[k].values())
        price = usd / paid_oz if paid_oz else None
        cost = statistics.median(costs[k]) if costs.get(k) else None
        econ[k] = {"price_oz": round(price, 3) if price else None, "cost_oz": round(cost, 3) if cost else None,
                   "margin_oz": round(price - cost, 3) if price and cost else None,
                   "cost_pct": round(100 * cost / price) if price and cost else None}

    # ---- forecasts for the next three seasons
    def oz_per_day(day_from, day_to):
        tot, days = 0.0, set()
        for d, plu, n, oz, usd, paid in hist:
            if day_from <= d <= day_to:
                tot += oz
                days.add(d)
        return (tot / len(days)) if days else None
    end = datetime.strptime(today, "%Y-%m-%d")
    recent_from = (end - timedelta(days=91)).strftime("%Y-%m-%d")
    recent_lvl = oz_per_day(recent_from, today) or 1.0
    carried_from = (end - timedelta(days=150)).strftime("%Y-%m-%d")
    cur_name, cur_year = season_of(today)
    plans = []
    # recent rate per product: oz per week over the weeks it poured in the last 13 weeks
    rec_oz, rec_weeks = collections.defaultdict(float), collections.defaultdict(set)
    for d, plu, n, oz, usd, paid in hist:
        if d >= recent_from:
            k = key_of.get(plu, f"plu {plu}")
            rec_oz[k] += oz
            rec_weeks[k].add(datetime.strptime(d, "%Y-%m-%d").isocalendar()[:2])
    seq = []
    nm, yr = cur_name, cur_year
    for _ in range(3):
        idx = SEASON_ORDER.index(nm) + 1
        if idx == 4:
            idx = 0
        nm = SEASON_ORDER[idx]
        if nm == "Spring":            # spring follows the winter that started the previous December
            yr = yr + 1
        seq.append((nm, yr))
    for nm, yr in seq:
        label = season_label(nm, yr)
        prev = [s for s in season_list if s.split()[0] == nm]
        same_lvl = None
        if prev:
            same_lvl = seas_tot[prev[-1]]["oz"] / len(seas_tot[prev[-1]]["days"])
        factor = (same_lvl / recent_lvl) if same_lvl else 1.0
        rows = []
        for k in names:
            if last_seen.get(k, "") < carried_from:
                continue
            if seasonal_of[k] and seasonal_of[k] != nm:
                continue
            same = None
            for s in reversed(prev):
                a = per[k].get(s)
                if a and len(a["weeks"]) >= 3:
                    same = a["oz"] / len(a["weeks"])
                    break
            rec = (rec_oz[k] / len(rec_weeks[k]) * factor) if len(rec_weeks[k]) >= 3 else None
            if same is None and rec is None:
                continue
            rate = (same + rec) / 2 if (same and rec) else (same or rec)
            basis = ("last year's " + nm.lower() + " + recent weeks" if same and rec else
                     ("last year's " + nm.lower() if same else "recent weeks, adjusted for the season"))
            size = keg_for_rate(rate, k)
            kegs = rate * 13 / size[0]
            e = econ[k]
            rows.append({"name": names[k], "style": style_of[k], "oz_week": round(rate), "oz_season": round(rate * 13),
                         "keg": size[1], "weeks_per_keg": round(size[0] / rate, 1), "kegs": round(kegs, 1),
                         "buy": max(1, math.ceil(kegs - 0.15)), "price_oz": e["price_oz"], "margin_oz": e["margin_oz"],
                         "cost_pct": e["cost_pct"], "profit": round(rate * 13 * e["margin_oz"]) if e["margin_oz"] else None,
                         "basis": basis, "fresh_days": round(fresh_of[k]["days"])})
        rows.sort(key=lambda r: -r["oz_week"])
        plans.append({"season": label, "factor": round(factor, 2), "rows": rows})

    # ---- seasonal beers held back, past favorites, new-beer bumps
    held = [{"name": names[k], "season": seasonal_of[k],
             "oz_week": round(max((a["oz"] / len(a["weeks"]) for a in per[k].values() if a["weeks"]), default=0))}
            for k in names if seasonal_of[k] and last_seen.get(k, "") >= carried_from]
    past = []
    for k in names:
        if last_seen.get(k, "") >= carried_from:
            continue
        best = max(per[k].items(), key=lambda kv: kv[1]["oz"] / max(len(kv[1]["weeks"]), 1))
        if len(best[1]["weeks"]) < 3:
            continue
        rate_ = best[1]["oz"] / len(best[1]["weeks"])
        past.append({"name": names[k], "style": style_of[k], "season": best[0],
                     "oz_week": round(rate_), "weeks": len(best[1]["weeks"]),
                     "last": last_seen[k], "keg": keg_for_rate(rate_, k)[1], "fresh_days": round(fresh_of[k]["days"])})
    past.sort(key=lambda p: -p["oz_week"])
    bumps = []
    for k in names:
        f0 = datetime.strptime(first_seen[k], "%Y-%m-%d")
        if f0 < datetime.strptime(first_day, "%Y-%m-%d") + timedelta(days=30):
            continue                                 # on the wall since opening: no "new beer" period to compare
        early, late = collections.defaultdict(float), collections.defaultdict(float)
        for d, plu, n, oz, usd, paid in hist:
            if key_of.get(plu) != k:
                continue
            wkno = datetime.strptime(d, "%Y-%m-%d").isocalendar()[:2]
            (early if datetime.strptime(d, "%Y-%m-%d") < f0 + timedelta(days=42) else late)[wkno] += oz
        if len(early) >= 3 and len(late) >= 6:
            e_r, l_r = sum(early.values()) / len(early), sum(late.values()) / len(late)
            if e_r >= 1.5 * l_r and e_r >= 60:
                bumps.append({"name": names[k], "first_weeks": round(e_r), "later": round(l_r)})
    bumps.sort(key=lambda b: -b["first_weeks"] / max(b["later"], 1))

    # ---- written summary
    seas_rate = {s: seas_tot[s]["oz"] / len(seas_tot[s]["days"]) for s in season_list}
    by_type = collections.defaultdict(list)
    for s, r in seas_rate.items():
        by_type[s.split()[0]].append(r)
    type_rate = {t: sum(v) / len(v) for t, v in by_type.items()}
    busiest = max(type_rate, key=type_rate.get)
    quietest = min(type_rate, key=type_rate.get)
    best_month = max(monthly, key=lambda m: m["sales_day"])
    low_month = min(monthly, key=lambda m: m["oz_day"]) if monthly else None
    summary = {"overall": [], "profit": [], "trust": [], "freshness": []}
    # v48: freshness - kegs on tap now, what came off stale or bad, and what that says about each beer's life
    fc_ = runout_forecast(conn)
    past_ = sorted([f_ for f_ in fc_ if f_.get("fresh_status") == "past"], key=lambda f_: -(f_["days_on_tap"] - f_["fresh_days"]))
    risk_ = [f_ for f_ in fc_ if f_.get("fresh_status") == "risk"]
    if past_:
        summary["freshness"].append(f"{len(past_)} keg(s) on tap are past their freshness - test them: " + "; ".join(
            f"tap {f_['tap_number']} {f_['beverage_name']} ({f_['days_on_tap']} days on, fresh for {f_['fresh_days']:.0f}, {f_['pct_remaining']}% left)"
            for f_ in past_) + ".")
    if risk_:
        summary["freshness"].append(f"{len(risk_)} more will probably go stale before they are empty at today's pace (promote them, or buy a "
                                    "smaller keg next time): " + ", ".join(f"tap {f_['tap_number']} {f_['beverage_name']}" for f_ in risk_) + ".")
    if len(past_) + len(risk_) > len(fc_) / 2:
        summary["freshness"].append("Most kegs on the wall outlast their freshness at the current pace: smaller kegs (1/4 and 1/6 bbl), "
                                    "as the season plans suggest, would cut stale-beer waste.")
    off = collections.defaultdict(list)
    for kid, n, plu, t0, t1, why, credit in conn.execute(
            "SELECT keg_id, beverage_name, plu, tapped_at, kicked_at, kick_reason, COALESCE(credit_amount, 0) FROM tap_keg_ledger "
            "WHERE kick_reason IN ('stale', 'bad') AND kicked_at IS NOT NULL ORDER BY kicked_at"):
        days = (datetime.strptime(t1[:10], "%Y-%m-%d") - datetime.strptime(t0[:10], "%Y-%m-%d")).days
        off[(n or "").strip().lower()].append((kid, n, plu, days, why, credit, t1[:10]))
        if why == "bad" and not credit:
            summary["freshness"].append(f"Keg #{kid} {n} came off as a bad keg on {t1[:10]}: no distributor credit entered yet.")
    for key, items in off.items():
        stale = [x for x in items if x[4] == "stale"]
        if not stale:
            continue
        life = (fresh_all.get(str(stale[-1][2])) or {}).get("days") or fresh_def.get(product_style(stale[-1][1], "", None), 60)
        shortest = min(x[3] for x in stale)
        msg = (f"{stale[-1][1]} went stale {len(stale)} time(s), after {', '.join(str(x[3]) for x in stale)} days on tap "
               f"(its freshness is set to {life:.0f} days)")
        if shortest < life:
            msg += f": consider lowering it to about {shortest} days (Beer styles, planning groups and seasonals)."
        else:
            msg += "."
        summary["freshness"].append(msg)
    if not summary["freshness"]:
        summary["freshness"].append("No keg on tap is past its freshness or at risk, and no keg has been recorded as stale or bad yet.")
    summary["overall"].append(
        f"{busiest} is the busiest season ({type_rate[busiest]:.0f} oz poured per open day on average) and {quietest} the quietest "
        f"({type_rate[quietest]:.0f} oz). The best month was {best_month['month']} (${best_month['sales_day']:.0f} of sales per day); "
        f"the slowest was {low_month['month']} ({low_month['oz_day']:.0f} oz per day).")
    lm = monthly[-1]
    ly = next((m for m in monthly if m["month"] == f"{int(lm['month'][:4]) - 1}{lm['month'][4:]}"), None)
    if ly:
        ch = (lm["oz_day"] / ly["oz_day"] - 1) * 100 if ly["oz_day"] else 0
        trend = "about the same as" if abs(ch) < 8 else (f"{ch:.0f}% more than" if ch > 0 else f"{-ch:.0f}% less than")
        summary["overall"].append(f"{lm['month']} is selling {trend} {ly['month']} ({lm['oz_day']:.0f} vs {ly['oz_day']:.0f} oz per day), "
                                  "so the plans assume each season repeats last year's level.")
    seas_full = [s for s in season_list if len(seas_tot[s]["days"]) >= 30]
    if len(seas_full) >= 2:
        b = seas_full[-1]
        same_type = [s for s in seas_full[:-1] if s.split()[0] == b.split()[0]]
        a = same_type[-1] if same_type else seas_full[-2]
        ta, tb = sum(style_mix[a].values()) or 1, sum(style_mix[b].values()) or 1
        shifts = sorted(((st, 100 * style_mix[a][st] / ta, 100 * style_mix[b][st] / tb) for st in PLAN_STYLES),
                        key=lambda x: -abs(x[2] - x[1]))
        top = max(PLAN_STYLES, key=lambda st: style_mix[b][st])
        summary["overall"].append(f"{top} is the biggest group ({100 * style_mix[b][top] / tb:.0f}% of ounces in {b}). Biggest changes "
                                  f"from {a} to {b}: " + "; ".join(f"{st} {x:.0f}% -> {y:.0f}%" for st, x, y in shifts[:3]) + ".")
    if plans and plans[0]["rows"]:
        best = plans[0]["rows"][0]
        summary["overall"].append(f"Volume per beer is small: even {best['name']}, the top seller for {plans[0]['season']}, is expected to "
                                  f"pour about {best['oz_week']} oz a week, so a 1/2 barrel would take about {1984 / best['oz_week']:.0f} weeks. "
                                  "Keg sizes are chosen so a keg empties while still fresh (each beer's freshness, see Freshness), which means mostly 1/4 and 1/6 barrels.")
    ranked = [(names[k], e) for k, e in econ.items() if e["margin_oz"] is not None and last_seen.get(k, "") >= carried_from]
    goodm = sorted(ranked, key=lambda x: -x[1]["margin_oz"])[:6]
    if goodm:
        summary["profit"].append("Best margins: " + "; ".join(f"{n} {e['margin_oz'] * 100:.0f}¢/oz (keg cost {e['cost_pct']}% of price)" for n, e in goodm) + ".")
    thin = sorted([x for x in ranked if (x[1]["cost_pct"] or 0) >= 45 or x[1]["margin_oz"] < 0.18], key=lambda x: x[1]["margin_oz"])[:6]
    if thin:
        summary["profit"].append("Thin margins: " + "; ".join(f"{n} {e['margin_oz'] * 100:.0f}¢/oz (keg cost {e['cost_pct']}% of price)" for n, e in thin) + ".")
    nocost = sorted(names[k] for k in names if econ[k]["margin_oz"] is None and last_seen.get(k, "") >= carried_from)
    if nocost:
        summary["profit"].append(f"No keg cost entered, so no margin shown: {', '.join(nocost)}.")
    for h in held:
        summary["profit"].append(f"{h['name']} is a {h['season'].lower()} seasonal ({h['oz_week']} oz a week at its best): it is left out of the other seasons' "
                                 "plans; use that tap for each season's seasonal beer.")
    if past:
        summary["profit"].append("Sold well but not on the wall now: " + "; ".join(f"{p['name']} ({p['oz_week']} oz/week, {p['season']})" for p in past[:4]) + ".")
    summary["trust"].append(f"Based on {len(monthly)} months of PourMyBev history ({first_day} to {last_day}), cleaning pours left out."
                            + (f" No data at all for {', '.join(missing)}." if missing else ""))
    for b_ in bumps[:3]:
        summary["trust"].append(f"New beers sell faster at first: {b_['name']} did {b_['first_weeks']} oz a week in its first six weeks, then about {b_['later']}.")
    summary["trust"].append("Plans blend last year's same season with the last 13 weeks; treat the keg counts as a starting point and adjust as the season goes.")
    styles_tbl = [{"plu": plus_of[k][0], "name": names[k], "style": style_of[k], "seasonal": seasonal_of[k],
                   "pmb_style": pmb_of[k][0], "abv": pmb_of[k][1], "ibu": pmb_of[k][2],
                   "fresh_days": round(fresh_of[k]["days"]), "fresh_from": fresh_of[k]["from"],
                   "fresh_own": fresh_of[k]["from"] == "product",
                   "source": ("your choice" if saved.get(plus_of[k][0], (None,))[0] else
                              ("PourMyBev style" if pmb_style_group(pmb_of[k][0]) else "guess from the name")),
                   "carried": last_seen.get(k, "") >= carried_from} for k in sorted(names, key=lambda k: names[k].lower())]
    # what's missing for the beers on the wall lately, and where to fix it
    missing_info = []
    for k in sorted(names, key=lambda k: names[k].lower()):
        if last_seen.get(k, "") < carried_from:
            continue
        gaps, fixes = [], []
        alcoholic = style_of[k] not in ("Non-alcoholic",)
        if not pmb_of[k][0]:
            gaps.append("style in PMB")
            fixes.append("PMB Portal → product → Style" + ("" if saved.get(plus_of[k][0], (None,))[0] else
                                                                    " (or pick its Planning group below)"))
        if alcoholic and not pmb_of[k][1]:
            gaps.append("ABV in PMB")
            fixes.append("PMB Portal → product → ABV")
        if econ[k]["margin_oz"] is None:
            gaps.append("keg cost")
            fixes.append("PMB Inventory Manager → Keg Ledger tab → Edit the keg on tap → Keg Cost (no keg on file: enter the cost when the next one is received)")
        if gaps:
            missing_info.append({"plu": plus_of[k][0], "name": names[k], "missing": gaps, "fix": fixes,
                                 "group": style_of[k]})
    if missing_info:
        summary["trust"].insert(1, f"{len(missing_info)} beers on the wall lately are missing a style, ABV or keg cost "
                                   "(see Missing information); without a keg cost their margin and profit are blank.")
    mix = [{"style": st, **{s: round(100 * style_mix[s][st] / (sum(style_mix[s].values()) or 1)) for s in season_list}} for st in PLAN_STYLES
           if any(style_mix[s][st] for s in season_list)]
    ranking = []
    for k, ss in per.items():
        for s, a in ss.items():
            ranking.append({"season": s, "name": names[k], "style": style_of[k], "oz": round(a["oz"]), "sales": round(a["usd"], 2),
                            "weeks": len(a["weeks"]), "oz_week": round(a["oz"] / max(len(a["weeks"]), 1))})
    ranking.sort(key=lambda r: (season_list.index(r["season"]), -r["oz"]))
    return {"empty": False, "first_day": first_day, "last_day": last_day, "missing_months": missing, "monthly": monthly,
            "seasons": season_list, "style_mix": mix, "plans": plans, "held": held, "past": past, "bumps": bumps,
            "summary": summary, "styles": styles_tbl, "missing_info": missing_info, "style_names": PLAN_STYLES, "ranking": ranking,
            "data_start_date": (get_data_start(conn) or "")[:10], "freshness_defaults": fresh_def}


def planning_workbook_bytes(conn):
    """The Planning tab as an Excel workbook: Summary (the written analysis + top picks), one sheet per season,
    Past favorites, Style mix, Monthly trend, Season ranking."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        raise ValueError("Excel export needs the openpyxl package: run  pip install openpyxl")
    rep = planning_report(conn)
    if rep.get("empty"):
        raise ValueError("No sales history yet - import a PourMyBev backup first.")
    wb = Workbook()
    head, fill, bold = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F2937"), Font(bold=True)

    def table(ws, headers, rows, widths):
        ws.append(headers)
        for i in range(1, len(headers) + 1):
            c = ws.cell(row=ws.max_row, column=i)
            c.font, c.fill = head, fill
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for r in rows:
            ws.append(r)
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    ws = wb.active
    ws.title = "Summary"
    ws.column_dimensions["A"].width = 150
    ws.append([f"PMB Inventory Manager - planning ({rep['first_day']} to {rep['last_day']}), generated {datetime.now():%Y-%m-%d %H:%M}"])
    ws["A1"].font = Font(bold=True, size=14)
    for title, key in (("What the data says overall", "overall"), ("Worth knowing for profit", "profit"),
                       ("Freshness", "freshness"), ("How much to trust it", "trust")):
        ws.append([])
        ws.append([title])
        ws.cell(row=ws.max_row, column=1).font = Font(bold=True, size=12)
        for line in rep["summary"][key]:
            ws.append(["• " + line])
            ws.cell(row=ws.max_row, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    ws.append([])
    ws.append(["Top picks per season (expected oz per week -> suggested keg)"])
    ws.cell(row=ws.max_row, column=1).font = Font(bold=True, size=12)
    tp = wb.create_sheet("Top picks")
    table(tp, [p["season"] for p in rep["plans"]],
          [[(f"{p['rows'][i]['name']} {p['rows'][i]['oz_week']} -> {p['rows'][i]['keg']}" if i < len(p["rows"]) else "") for p in rep["plans"]]
           for i in range(10)], [42] * len(rep["plans"]))
    ws.append(["(see the 'Top picks' sheet, and one sheet per season for every beer)"])
    for p in rep["plans"]:
        s = wb.create_sheet(p["season"][:31])
        table(s, ["Beer", "Style", "Expected oz / week", "Expected oz (13 weeks)", "Suggested keg", "Weeks per keg", "Fresh for (days)",
                  "Kegs for the season", "Buy", "Price $/oz", "Margin $/oz", "Keg cost % of price", "Expected gross profit $", "Based on"],
              [[r["name"], r["style"], r["oz_week"], r["oz_season"], r["keg"], r["weeks_per_keg"], r["fresh_days"], r["kegs"], r["buy"],
                r["price_oz"], r["margin_oz"], r["cost_pct"], r["profit"], r["basis"]] for r in p["rows"]],
              [28, 26, 10, 12, 18, 9, 9, 10, 6, 9, 9, 10, 11, 36])
        s.append([])
        s.append(["Total", "", sum(r["oz_week"] for r in p["rows"]), sum(r["oz_season"] for r in p["rows"]), "", "", "",
                  sum(r["buy"] for r in p["rows"])])
        for c in s[s.max_row]:
            c.font = bold
    s = wb.create_sheet("Missing info")
    table(s, ["Beer", "PLU", "Missing", "Where to fix it"],
          [[m["name"], m["plu"], ", ".join(m["missing"]), "; ".join(m["fix"])] for m in rep["missing_info"]], [28, 8, 30, 90])
    s = wb.create_sheet("Past favorites")
    table(s, ["Beer", "Style", "Best season", "oz / week then", "Weeks on tap", "Last poured", "Keg to buy if brought back", "Fresh for (days)"],
          [[p["name"], p["style"], p["season"], p["oz_week"], p["weeks"], p["last"], p["keg"], p["fresh_days"]] for p in rep["past"]],
          [28, 26, 16, 12, 12, 12, 22, 12])
    s = wb.create_sheet("Freshness")
    table(s, ["Planning group", "Fresh for (days) once tapped"], [[g, d] for g, d in rep["freshness_defaults"].items()], [32, 22])
    s = wb.create_sheet("Style mix")
    table(s, ["Style"] + rep["seasons"], [[m["style"]] + [m[x] / 100 for x in rep["seasons"]] for m in rep["style_mix"]],
          [28] + [13] * len(rep["seasons"]))
    for row in s.iter_rows(min_row=2, min_col=2):
        for c in row:
            c.number_format = "0%"
    s = wb.create_sheet("Monthly trend")
    table(s, ["Month", "Ounces", "Sales $", "Days with pours", "Ounces per day", "Sales $ per day"],
          [[m["month"], m["oz"], m["sales"], m["days"], m["oz_day"], m["sales_day"]] for m in rep["monthly"]], [10, 10, 10, 10, 12, 12])
    s = wb.create_sheet("Season ranking")
    table(s, ["Season", "Beer", "Style", "Ounces", "Sales $", "Weeks poured", "oz / week"],
          [[r["season"], r["name"], r["style"], r["oz"], r["sales"], r["weeks"], r["oz_week"]] for r in rep["ranking"]],
          [16, 28, 26, 10, 10, 10, 10])
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


# ---------------------------------------------------------------------------
# v50: automatic updates from the public releases repository (no GitHub Actions needed)
# ---------------------------------------------------------------------------
UPDATE_CHANNEL = ""                 # where releases are published (folder URL holding latest.json); empty = updates off.
                                    # Set it here, with --update-channel, or in Settings -> Updates.
                                    # Example: "https://raw.githubusercontent.com/<owner>/<releases-repo>/main"
UPDATE_AT = "03:30"                 # after the 01:30 import, its backup copy and the 02:00 zip
UPDATE_LAST = [None]                # result of the last check / install (shown in Settings)
UPDATE_PENDING_FILE = ".keg_update_pending.json"   # next to the program while a new version proves it starts
UPDATE_FILES = ("beer_manager.py", "CHANGELOG.md", "docs/PMB_Inventory_Manager_Guide.pdf")


def version_tuple(v):
    """'v49' -> (49,), 'v49.1' -> (49, 1); anything without digits -> (0,)."""
    nums = re.findall(r"\d+", str(v or ""))
    return tuple(int(n) for n in nums) or (0,)


def update_channel(conn=None):
    try:
        if conn is not None:
            return (get_setting(conn, "update_channel", "") or "").strip().rstrip("/") or UPDATE_CHANNEL
    except Exception:
        pass
    return UPDATE_CHANNEL


def _http_get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "PMBInventoryManager-updater", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def check_for_update(channel=None):
    """Read latest.json from the releases repository. Returns a dict: available, version, current, notes, ..."""
    channel = (channel or UPDATE_CHANNEL).rstrip("/")
    if not channel:
        raise ValueError("no update channel is set (start the program with --update-channel URL)")
    man = json.loads(_http_get(f"{channel}/latest.json?t={int(time.time())}").decode("utf-8"))
    newer = version_tuple(man.get("version")) > version_tuple(APP_VERSION)
    return {"available": newer, "version": man.get("version"), "current": APP_VERSION, "date": man.get("date"),
            "notes": man.get("notes") or "", "manifest": man, "channel": channel}


def _program_dir():
    return os.path.dirname(os.path.abspath(__file__))


def install_update(info, db_path=None, quiet=False):
    """Download the files of a newer version, check them, keep the current program as beer_manager.prev.py and put
    the new files in place. The caller restarts. Returns a message. Raises ValueError when nothing was changed."""
    say = (lambda m: None) if quiet else (lambda m: print(f"[UPDATE] {m}"))
    home = _program_dir()
    if os.path.isdir(os.path.join(home, ".git")):
        raise ValueError(f"{home} is a Git checkout - update it with 'git pull' instead.")
    man, channel = info["manifest"], info["channel"]
    files = man.get("files") or {}
    if "beer_manager.py" not in files:
        raise ValueError("The release has no beer_manager.py.")
    tmp = tempfile.mkdtemp(prefix="keg_update_")
    try:
        got = {}
        for rel, meta in files.items():
            if rel not in UPDATE_FILES:
                continue
            data = _http_get(f"{channel}/{rel}?v={info['version']}", timeout=120)
            if meta.get("sha256") and hashlib.sha256(data).hexdigest() != meta["sha256"]:
                raise ValueError(f"{rel} did not download correctly (fingerprint mismatch) - nothing was changed.")
            dest = os.path.join(tmp, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as f:
                f.write(data)
            got[rel] = dest
        new_prog = got["beer_manager.py"]
        # it must be a Python program that starts and reports the version it claims to be
        r = subprocess.run([sys.executable, new_prog, "--version"], capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, BEER_PORTAL_CHILD=""))
        if r.returncode != 0 or info["version"] not in (r.stdout + r.stderr):
            raise ValueError(f"The downloaded program did not start correctly ({(r.stderr or r.stdout).strip()[-200:]}) - nothing was changed.")
        if db_path and os.path.exists(db_path):            # a copy of the database first
            base = os.path.splitext(os.path.abspath(db_path))[0]
            dst = f"{base}.before-update-{info['version']}.sqlite3"
            src_c, dst_c = sqlite3.connect(db_path), sqlite3.connect(dst)
            try:
                src_c.backup(dst_c)
            finally:
                dst_c.close()
                src_c.close()
            olds = sorted(f for f in os.listdir(os.path.dirname(dst)) if ".before-update-" in f and f.endswith(".sqlite3"))
            for f in olds[:-3]:
                try:
                    os.remove(os.path.join(os.path.dirname(dst), f))
                except OSError:
                    pass
            say(f"Database copy saved: {dst}")
        cur_prog = os.path.abspath(__file__)
        prev = os.path.join(home, "beer_manager.prev.py")
        shutil.copy2(cur_prog, prev)
        for rel, src in got.items():
            dest = os.path.join(home, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            os.replace(src, dest) if os.path.dirname(src) == os.path.dirname(dest) else shutil.copyfile(src, dest)
        with open(os.path.join(home, UPDATE_PENDING_FILE), "w", encoding="utf-8") as f:
            json.dump({"from": APP_VERSION, "to": info["version"], "at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}, f)
        msg = f"Installed {info['version']} (was {APP_VERSION})."
        say(msg)
        return msg
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def confirm_update_started():
    """The new version is up and serving: the update worked, so forget the pending rollback."""
    path = os.path.join(_program_dir(), UPDATE_PENDING_FILE)
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                info = json.load(f)
            os.remove(path)
            UPDATE_LAST[0] = f"{info.get('at', '')[:16]}: updated from {info.get('from')} to {info.get('to')}"
            print(f"[UPDATE] {UPDATE_LAST[0]} - started fine.")
        except (OSError, ValueError):
            pass


def rollback_failed_update():
    """Supervisor: the new version stopped before it was serving - put the previous program back. Returns True if done."""
    home = _program_dir()
    path, prev = os.path.join(home, UPDATE_PENDING_FILE), os.path.join(home, "beer_manager.prev.py")
    if not (os.path.exists(path) and os.path.exists(prev)):
        return False
    try:
        try:
            with open(path, encoding="utf-8") as f:
                failed = json.load(f).get("to")
        except (OSError, ValueError):
            failed = None
        shutil.copyfile(prev, os.path.join(home, "beer_manager.py"))
        os.remove(path)
        if failed:                                  # never try that version again automatically
            with open(os.path.join(home, ".keg_update_skip"), "a", encoding="utf-8") as f:
                f.write(failed + "\n")
        with open(os.path.join(home, "update_failed.txt"), "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}: the new version did not start; the previous program was put back.\n")
        print("[UPDATE] The new version did not start - the previous version was put back.")
        return True
    except OSError as e:
        print(f"[UPDATE] Could not put the previous version back: {e}")
        return False


def skipped_versions():
    try:
        with open(os.path.join(_program_dir(), ".keg_update_skip"), encoding="utf-8") as f:
            return {ln.strip() for ln in f if ln.strip()}
    except OSError:
        return set()


def auto_update_enabled(conn):
    return (get_setting(conn, "auto_update", "1") or "1") == "1"


def update_loop(db_path):
    """Live system only: once a night at UPDATE_AT, install a newer release and restart (when nothing is being saved)."""
    done = set()
    while True:
        now = datetime.now()
        slot_dt = now.replace(hour=int(UPDATE_AT[:2]), minute=int(UPDATE_AT[3:]), second=0, microsecond=0)
        slot = slot_dt.strftime("%Y-%m-%d")
        if slot not in done and slot_dt <= now < slot_dt + timedelta(hours=2):
            done.add(slot)
            try:
                conn = sqlite3.connect(db_path)
                try:
                    enabled, channel = auto_update_enabled(conn), update_channel(conn)
                finally:
                    conn.close()
                if enabled:
                    info = check_for_update(channel)
                    if info["available"] and info["version"] in skipped_versions():
                        UPDATE_LAST[0] = (f"{now:%Y-%m-%d %H:%M}: {info['version']} is available but did not start here before - "
                                          "skipped (install it from Settings when a fixed version is published).")
                    elif info["available"]:
                        for _ in range(60):                     # wait for imports / saves in progress
                            if not ACTIVE_WRITES[0] and not IMPORT_LOCK.locked():
                                break
                            time.sleep(10)
                        UPDATE_LAST[0] = f"{now:%Y-%m-%d %H:%M}: " + install_update(info, db_path)
                        if SUPERVISED:
                            request_exit(RESTART_EXIT_CODE, f"Restarting into {info['version']}")
                        else:
                            UPDATE_LAST[0] += " Restart PMB Inventory Manager to use it."
                    else:
                        UPDATE_LAST[0] = f"{now:%Y-%m-%d %H:%M}: up to date ({APP_VERSION})."
            except Exception as e:
                UPDATE_LAST[0] = f"{now:%Y-%m-%d %H:%M}: update check failed - {e}"
            print(f"[UPDATE] {UPDATE_LAST[0]}")
        time.sleep(60)


# ---------------------------------------------------------------------------
# v53: the live system on Windows checks its Task Scheduler tasks and re-creates the start-up task
# ---------------------------------------------------------------------------
START_TASK = "PMB Inventory Manager Service"   # starts PMB Inventory Manager when the computer starts (made by Setup.exe)
OLD_START_TASK = "Keg Management Service"      # the same task before v1.0.2 (when it was called Keg Inventory Manager)
BACKUP_TASK = "PMB Backup to Google Drive"     # 2:00 am zip of PourMyBev's backup (optional in Setup.exe)
TASKS_LAST = [None]                            # result of the last check (shown in Settings -> Updates)
NO_TASK_REPAIR = False                         # --no-task-repair

# The same task Setup.exe creates (installers/windows-server/Install-PMBInventoryManager-Server.ps1). Paths and the
# account come in through environment variables, so nothing needs quoting inside the script.
_START_TASK_PS = r"""
$ErrorActionPreference = 'Stop'
$user = $env:PIM_TASK_USER
$logon = if ($user -eq 'NT AUTHORITY\SYSTEM') { 'ServiceAccount' } else { 'S4U' }
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType $logon -RunLevel Highest
$arg = '/c ""' + $env:PIM_TASK_BAT + '" > "' + $env:PIM_TASK_LOG + '" 2>&1"'
$act = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument $arg -WorkingDirectory $env:PIM_TASK_DIR
$trg = New-ScheduledTaskTrigger -AtStartup
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
        -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -DisallowHardTerminate
Register-ScheduledTask -TaskName $env:PIM_TASK_NAME -Action $act -Trigger $trg -Settings $set -Principal $principal -Force | Out-Null
'ok'
"""


def _task_exists(name, run=subprocess.run):
    r = run(["schtasks", "/Query", "/TN", name], capture_output=True, text=True, timeout=60)
    return r.returncode == 0


def _task_account():
    user = os.environ.get("USERNAME", "")
    if not user or user.upper() == "SYSTEM" or user.endswith("$"):
        return "NT AUTHORITY\\SYSTEM"
    return f"{os.environ.get('COMPUTERNAME') or socket.gethostname()}\\{user}"


def check_scheduled_tasks(db_path, run=subprocess.run, now=None):
    """Live system on Windows: re-create the start-up task if it is missing (the program keeps running when its task
    is deleted, but would not start after the next restart); warn if the 2:00 am backup task is missing.
    Returns the message shown in Settings -> Updates."""
    now = now or datetime.now()
    home = _program_dir()
    bat = os.path.join(home, "windows", "start_pmb_inventory_manager.bat")
    task, log_name = START_TASK, "start_pmb_inventory_manager.log"
    old_bat = os.path.join(home, "windows", "start_keg_management.bat")
    if not os.path.exists(bat) and os.path.exists(old_bat):
        # installed before v1.0.2 and updated in place: keep its own task and start script
        bat, task, log_name = old_bat, OLD_START_TASK, "start_keg_management.log"
    data_dir = os.path.dirname(os.path.abspath(db_path))
    stamp = f"{now:%Y-%m-%d %H:%M}"
    if not os.path.exists(bat):
        return f"{stamp}: tasks not checked - this copy was not installed with the PMB-Server Setup.exe (no {bat})."
    notes = []
    try:
        if _task_exists(task, run):
            notes.append(f"start-up task '{task}' is there")
        else:
            env = dict(os.environ, PIM_TASK_NAME=task, PIM_TASK_BAT=bat, PIM_TASK_DIR=data_dir,
                       PIM_TASK_LOG=os.path.join(data_dir, log_name), PIM_TASK_USER=_task_account())
            r = run(["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", _START_TASK_PS],
                    capture_output=True, text=True, timeout=120, env=env)
            if r.returncode == 0 and _task_exists(task, run):
                notes.append(f"start-up task '{task}' was missing and has been RE-CREATED (runs as {env['PIM_TASK_USER']})")
            else:
                err = ((r.stderr or "") + (r.stdout or "")).strip().splitlines()
                notes.append(f"start-up task '{task}' is MISSING and could not be re-created ({err[-1] if err else 'no message'}) - "
                             "run the PMB-Server Setup.exe on this computer, or PMB Inventory Manager will not start after a restart")
        if not _task_exists(BACKUP_TASK, run):
            notes.append(f"the 2:00 am task '{BACKUP_TASK}' is missing: PourMyBev's backups are not being zipped to Google Drive "
                         "(run the PMB-Server Setup.exe and leave its backup task ticked)")
    except (OSError, subprocess.SubprocessError) as e:
        notes.append(f"could not check the tasks ({e})")
    return f"{stamp}: " + "; ".join(notes) + "."


def task_check_loop(db_path):
    """Check the tasks a minute after starting, then once a day."""
    time.sleep(60)
    while True:
        try:
            TASKS_LAST[0] = check_scheduled_tasks(db_path)
        except Exception as e:                  # never let this stop the program
            TASKS_LAST[0] = f"{datetime.now():%Y-%m-%d %H:%M}: could not check the tasks ({e})."
        print(f"[TASKS] {TASKS_LAST[0]}")
        time.sleep(24 * 3600)


AUTO_IMPORT_LAST = [None]            # result of the last scheduled import (shown in Settings)


def newest_server_backup():
    """Path and label of the newest backup (zip or backup folder) in --backup-dir, or (None, None)."""
    b = list_server_backups(limit=1)
    if not b:
        return None, None
    path = os.path.normpath(os.path.join(BACKUP_DIR, b[0]["name"]))
    label = os.path.basename(path) if b[0]["name"] != "." else os.path.basename(os.path.normpath(BACKUP_DIR))
    return path, label + (" (folder)" if os.path.isdir(path) else "")


def run_scheduled_import(db_path):
    """Import the newest backup in --backup-dir unless it is the one imported last. Returns a message."""
    path, label = newest_server_backup()
    if not path:
        return "Scheduled import: no backups found in the backup folder."
    conn = sqlite3.connect(db_path)
    try:
        last = conn.execute("SELECT last_backup_source, last_sync_timestamp FROM sync_state WHERE id=1").fetchone()
    finally:
        conn.close()
    try:
        mtime = datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M:%S")
    except OSError:
        mtime = ""
    if last and last[0] == label and last[1] and mtime and mtime <= last[1]:
        return f"Scheduled import: newest backup {label} was already imported - nothing to do."
    return ingest_backup(db_path, path, display_name=label)


def auto_import_loop(db_path):
    """Background thread: once a day at each --auto-import time (or within the hour after it, e.g. after a restart)
    import the newest backup, then save the daily backup copy if --backup-to is set. Without --auto-import, the copy is
    made at the --backup-at times. Shares the page's import lock, so an import never runs at the same time as one
    started from the page (it then tries again a minute later)."""
    jobs = [(t, True) for t in AUTO_IMPORT_TIMES] or [(t, False) for t in BACKUP_AT]
    done = set()
    while True:
        now = datetime.now()
        for hhmm, do_import in jobs:
            slot_dt = now.replace(hour=int(hhmm[:2]), minute=int(hhmm[3:]), second=0, microsecond=0)
            slot = slot_dt.strftime("%Y-%m-%d ") + hhmm
            if slot in done or not (slot_dt <= now < slot_dt + timedelta(hours=1)):
                continue
            if do_import:
                with ACTIVE_WRITES_LOCK:
                    ACTIVE_WRITES[0] += 1
                try:
                    msg = ingest_backup_locked(lambda: run_scheduled_import(db_path))
                    done.add(slot)
                except ValueError as e:          # an import from the page is running: try again next minute
                    msg = f"postponed - {e}"
                except Exception as e:
                    msg = f"failed - {e}"
                    done.add(slot)
                finally:
                    with ACTIVE_WRITES_LOCK:
                        ACTIVE_WRITES[0] -= 1
                AUTO_IMPORT_LAST[0] = f"{now.strftime('%Y-%m-%d %H:%M')}: {msg}"
                print(f"[AUTO-IMPORT] {AUTO_IMPORT_LAST[0]}")
                if slot not in done:
                    continue
            else:
                done.add(slot)
            if BACKUP_TO:
                run_backup_copy(db_path)
        time.sleep(30)
ACTIVE_WRITES = [0]                 # requests that change data (imports, edits, restores) still running
ACTIVE_WRITES_LOCK = threading.Lock()


# v49: change notifications. Every saved change (a page/app request, an import, a delivery file) gets the next
# revision number. Windows ask GET /api/changes?since=N (optionally waiting for one) and reload only what changed.
# Kept in memory: a restart gives a new ENGINE_ID, and clients then reload everything.
CHANGES_KEEP = 500
CHANGES = {"rev": 0, "log": collections.deque(maxlen=CHANGES_KEEP)}
CHANGES_COND = threading.Condition()

# What each saving request changes, so a window knows what to reload:
#   kegs = cooler, tap wall, ledger, keg figures; bottles = bottle stock; products = styles/seasons/freshness;
#   settings = settings and card types; deliveries = a delivery file (kegs too); import = a PourMyBev backup
#   (pours, taps, kegs, sales: everything); database = restore or purge (everything).
CHANGE_KINDS = {
    "/api/receive": "kegs", "/api/update_keg": "kegs", "/api/delete_keg": "kegs", "/api/move_keg": "kegs",
    "/api/undo_move": "kegs", "/api/update_ledger_keg": "kegs", "/api/add_ledger_keg": "kegs",
    "/api/merge_cooler_keg": "kegs", "/api/delete_ledger_keg": "kegs", "/api/untap_keg": "kegs",
    "/api/swap": "kegs", "/api/keg_reason": "kegs", "/api/keg_ran_dry": "kegs", "/api/keg_size": "kegs",
    "/api/dismiss_size_suggestion": "kegs", "/api/keg_credit": "kegs", "/api/bottles/top_up": "kegs",
    "/api/bottles/save": "bottles", "/api/bottles/adjust": "bottles", "/api/bottles/delete": "bottles",
    "/api/bottles/fill": "bottles",
    "/api/product_style": "products", "/api/freshness": "products", "/api/rebuild_sales_history": "products",
    "/api/settings": "settings", "/api/dismiss_alert": "settings",
    "/api/update_settings": "settings",     # v50
    "/api/import_delivery_csv": "deliveries",
    "/api/import_server_backup": "import", "/api/upload_backup": "import", "/api/upload_backup_folder": "import",
    "/api/restore_db": "database", "/api/purge_before": "database",
}


def note_change(kind: str, what: str = ""):
    """Record one saved change and wake every window waiting in /api/changes."""
    with CHANGES_COND:
        CHANGES["rev"] += 1
        CHANGES["log"].append({"rev": CHANGES["rev"], "kind": kind, "what": what,
                               "at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
        CHANGES_COND.notify_all()


def changes_since(since, engine_id=None, wait=0.0) -> dict:
    """Answer for GET /api/changes. 'reload_all' is true when the client must reload everything: it has no number
    yet, the engine restarted (different engine_id), or more changes happened than are kept."""
    wait = max(0.0, min(float(wait or 0), 30.0))
    with CHANGES_COND:
        if wait and since is not None and since == CHANGES["rev"] and engine_id in (None, ENGINE_ID):
            CHANGES_COND.wait_for(lambda: CHANGES["rev"] != since, timeout=wait)
        rev = CHANGES["rev"]
        log = list(CHANGES["log"])
    stale = since is None or (engine_id not in (None, ENGINE_ID)) or since > rev
    if not stale and since < rev and (not log or log[0]["rev"] > since + 1):
        stale = True
    items = [] if stale else [c for c in log if c["rev"] > since]
    return {"engine_id": ENGINE_ID, "rev": rev, "reload_all": stale,
            "kinds": sorted({c["kind"] for c in items}), "changes": items}


def ingest_backup_locked(fn):
    """Only one import at a time (several people may share the portal)."""
    if not IMPORT_LOCK.acquire(blocking=False):
        raise ValueError("Another import is already running - wait for it to finish and try again.")
    try:
        return fn()
    finally:
        IMPORT_LOCK.release()
        note_change("import", "PourMyBev backup import")


def ingest_backup(master_db_path: str, backup_source: str, display_name: str = None) -> str:
    print(f"\n[INGEST] Starting backup import from: {backup_source}")
    if not os.path.exists(backup_source):
        err = f"Backup path not found: {backup_source}"
        print(f"[INGEST ERROR] {err}")
        return err
    source_label = display_name or os.path.basename(backup_source)
    if os.path.isfile(backup_source) and not zipfile.is_zipfile(backup_source):
        with open(backup_source, "rb") as f:
            if not f.read(16).startswith(b"SQLite format 3"):
                err = f"'{source_label}' is not a valid ZIP archive or SQLite database."
                print(f"[INGEST ERROR] {err}")
                return err

    temp_dir = None
    try:
        found, temp_dir = find_backup_files(backup_source)
        print(f"[INGEST] SQLite files in backup: {sorted(found)}")
        raw_path = found.get("data_raw.sqlite3")
        if not raw_path:
            err = f"No data_raw.sqlite3 found in '{source_label}' (found: {sorted(found)})."
            print(f"[INGEST ERROR] {err}")
            return err

        products, lines = load_pos_config(found.get("config.sqlite3"))
        staff_cards, happy_hours = load_pos_extras(found.get("config.sqlite3"))
        print(f"[INGEST] POS config: {len(products)} products, {len(lines)} lines currently assigned.")
        device_plu_to_tap = {(l["device_id"], l["plu"]): l["tap"] for l in lines}

        raw = sqlite3.connect(ro_uri(raw_path), uri=True)
        pours = raw.execute(
            "SELECT card_id, tst_start, plu, device_id, volume_amount, volume_amount_dp, money_amount, card_type "
            "FROM taptransactions ORDER BY tst_start"
        ).fetchall()
        raw.close()
        print(f"[INGEST] Read {len(pours)} pour records from taptransactions.")

        conn = sqlite3.connect(master_db_path)
        cur = conn.cursor()
        conn.execute("PRAGMA foreign_keys = ON;")
        cur.execute("SELECT last_transaction_id FROM sync_state WHERE id = 1;")
        prev_mark = cur.fetchone()[0] or 0

        cutoff = get_data_start(conn)
        before = conn.total_changes
        rows = []
        skipped_old = 0
        for card_id, t0, plu, dev, vol, dp, money, ctype in pours:
            if cutoff and local_ts(t0) < cutoff:
                skipped_old += 1
                continue
            rows.append((card_id, t0, str(plu), dev, device_plu_to_tap.get((dev, plu), 0), local_ts(t0),
                         (vol or 0) / (10 ** (dp or 0)), (money or 0) / 100.0, ctype))
        cur.executemany(
            "INSERT OR IGNORE INTO pour_log (card_id, tst_start, plu, device_id, tap_number, local_ts, volume_oz, money, card_type)"
            " VALUES (?,?,?,?,?,?,?,?,?)", rows)
        new_count = conn.total_changes - before
        # Re-tag tap_number for older pours using the latest line mapping (e.g. after a line is reassigned).
        for (dev, plu), tap in device_plu_to_tap.items():
            cur.execute("UPDATE pour_log SET tap_number=? WHERE device_id=? AND plu=? AND tap_number<>?",
                        (tap, dev, str(plu), tap))
        conn.commit()
        print(f"[INGEST] {new_count} new pours stored ({len(rows) - new_count} already known, "
              f"{skipped_old} older than data start date {cutoff or '-'} skipped).")

        refresh_card_types(conn, staff_cards)
        try:                                                        # v47: Planning keeps all history, even after a purge
            update_sales_history(conn, pours, {r[0] for r in conn.execute("SELECT card_type FROM card_types WHERE class='cleaning'")})
        except Exception as e:
            print(f"[INGEST] Sales history not updated: {e}")
        store_staff_cards(conn, found.get("config.sqlite3"))
        store_happy_hours(conn, happy_hours)
        backup_latest = local_ts(max(t for _, t, *_ in pours)) if pours else None
        changes = sync_catalog_and_taps(conn, products, lines, backup_latest)
        conn.close()
        if changes:
            apply_keg_changes(master_db_path, changes, lines)
        conn = sqlite3.connect(master_db_path)
        n_rows = recompute_all(conn)                   # pass 2: attribute pours to the final ledger + rebuild archive
        cur = conn.cursor()
        cur.execute("SELECT MAX(tst_start) FROM pour_log")
        max_ts = cur.fetchone()[0] or prev_mark
        cur.execute("SELECT COUNT(*), COALESCE(SUM(volume_oz),0), COALESCE(SUM(money),0) FROM pour_log")
        tot_n, tot_oz, tot_money = cur.fetchone()
        cur.execute(
            "UPDATE sync_state SET last_transaction_id=?, last_sync_timestamp=?, last_backup_source=? WHERE id=1",
            (max_ts, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), source_label),
        )
        conn.commit()
        conn.close()
        conn = sqlite3.connect(master_db_path)
        un_n, un_money = conn.execute(
            "SELECT COALESCE(SUM(pour_count),0), COALESCE(SUM(money),0) FROM unassigned_pour_runs").fetchone()
        conn.close()
        msg = (f"Imported {new_count} new pours ({tot_n} total, {tot_oz:,.0f} oz, ${tot_money:,.2f}) into {n_rows} daily rows. "
               f"{len(changes)} keg update(s) from the POS (new kegs on tap or PLUs filled in). "
               + (" ".join(SYNC_NOTES) + " " if SYNC_NOTES else "") +
               f"{un_n} pours (${un_money:,.2f}) are not tied to a keg yet - "
               f"see the Unassigned Pours tab. Latest pour: {local_ts(max_ts)}.")
        print(f"[INGEST SUCCESS] {msg}")
        return msg
    except Exception as e:
        traceback.print_exc()
        err = f"Ingestion error: {e}"
        print(f"[INGEST ERROR] {err}")
        return err
    finally:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)


TAB_QUERIES = {
    "Live_Tap_Velocity_Profit": "SELECT * FROM v_live_tap_status;",
    "Active_Keg_Inventory": """
        SELECT keg_id, status, tap_number, plu, beverage_name, category, vendor AS brewery, distributor AS vendor,
               size_oz, keg_cost, cost_per_oz, retail_per_oz, received_date, tapped_at, notes
        FROM keg_inventory_active
        ORDER BY CASE WHEN status = 'TAPPED' THEN 0 ELSE 1 END, tap_number ASC, received_date ASC;
    """,
    "Historical_Keg_Ledger": """
        SELECT ledger_id, keg_id, tap_number, line_name, plu, beverage_name, vendor AS brewery, distributor AS vendor,
               size_oz, keg_cost, cost_per_oz, received_date, tapped_at,
               COALESCE(kicked_at, 'ACTIVE ON TAP') AS kicked_at
        FROM tap_keg_ledger
        ORDER BY tapped_at DESC, tap_number ASC;
    """,
    "Keg_Archive_Performance": "SELECT * FROM keg_performance_archive ORDER BY kicked_at DESC;",
    "Daily_Tap_Sales_Summary": "SELECT * FROM v_daily_profitability LIMIT 5000;",
    "Monthly_EOM_Rollup": "SELECT * FROM v_monthly_eom_summary;",
    "Unassigned_Pours": """
        SELECT u.*, pc.name AS beverage_name FROM unassigned_pour_runs u
        LEFT JOIN plu_catalog pc ON pc.plu = u.plu ORDER BY u.volume_oz DESC;
    """,
    "Keg_Edit_Log": "SELECT * FROM keg_edit_log ORDER BY log_id DESC;",
    "Bottle_Stock": """SELECT lot_id, plu, beverage_name, category, vendor AS brand, distributor AS vendor, bottle_oz,
                              bottle_cost, qty_received, qty_left, ROUND(qty_left * bottle_cost, 2) AS value_left,
                              received_date, notes FROM bottle_lots ORDER BY beverage_name, received_date;""",
}


FORECAST_WINDOW_DAYS = 14


def runout_forecast(conn, window_days=FORECAST_WINDOW_DAYS):
    """When will each keg on tap run out?

    Velocity = ounces poured over the last `window_days` days of data (or since tapping, if the keg is
    newer), falling back to the since-tapped average for kegs on tap under 3 days. Days are counted
    from the latest imported pour, so a late import does not make kegs look slower."""
    latest = conn.execute("SELECT MAX(local_ts) FROM pour_log").fetchone()[0]
    as_of = datetime.strptime(latest[:10], "%Y-%m-%d") if latest else datetime.now()
    as_of = as_of.replace(hour=0, minute=0, second=0, microsecond=0)
    win_start = (as_of - timedelta(days=window_days - 1)).strftime("%Y-%m-%d")
    recent = dict(conn.execute(
        "SELECT keg_id, SUM(total_volume_oz) FROM daily_tap_sales WHERE keg_id <> 0 AND sale_date >= ? AND sale_date <= ? "
        "GROUP BY keg_id", (win_start, as_of.strftime("%Y-%m-%d"))))
    spares = {}
    for plu, n in conn.execute("SELECT plu, COUNT(*) FROM keg_inventory_active WHERE status='IN_COOLER' GROUP BY plu"):
        spares[str(plu)] = n
    bottles_by_plu = {str(p): q for p, q in conn.execute(
        "SELECT plu, SUM(qty_left) FROM bottle_lots WHERE TRIM(COALESCE(plu,''))<>'' GROUP BY plu")}
    pending_names = [r[0] for r in conn.execute(
        "SELECT beverage_name FROM keg_inventory_active WHERE status='IN_COOLER' AND TRIM(COALESCE(plu,''))=''")]
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    lag_days = (today - as_of).days
    fresh = product_freshness(conn)                  # v48
    fresh_default = freshness_defaults(conn)
    out = []
    cur = conn.execute(
        "SELECT tap_number, keg_id, plu, beverage_name, vendor, distributor, tapped_at, initial_keg_oz, poured_to_date_oz, "
        "est_remaining_oz, pct_remaining, velocity_oz_per_day FROM v_live_tap_status WHERE keg_id IS NOT NULL")
    cols = [d[0] for d in cur.description]
    for r in cur.fetchall():
        r = dict(zip(cols, r))
        tapped = datetime.strptime(r["tapped_at"][:10], "%Y-%m-%d")
        days_on = max((as_of - tapped).days + 1, 1)
        span = min(window_days, days_on)
        recent_v = (recent.get(r["keg_id"]) or 0.0) / span
        life_v = r["velocity_oz_per_day"] or 0.0
        if days_on >= 3 and recent_v > 0:
            v, basis = recent_v, f"last {span} days"
        else:
            v, basis = life_v, "since tapped"
        remaining = max(r["est_remaining_oz"] or 0.0, 0.0)
        days_left = remaining / v if v > 0 else None            # from the end of the as-of day
        from_today = round(days_left - lag_days + 1, 1) if days_left is not None else None
        runout = (as_of + timedelta(days=1 + days_left)).strftime("%Y-%m-%d") if days_left is not None else None
        fr = fresh.get(str(r["plu"])) or {"days": fresh_default.get(product_style(r["beverage_name"], "", None), 60)}
        life = fr["days"]
        on_days = (today - tapped).days
        fresh_until = (tapped + timedelta(days=life)).strftime("%Y-%m-%d")
        fresh_status = ("past" if on_days > life else
                        ("risk" if (runout and runout > fresh_until) or (days_left is None and on_days > life * 0.75) else ""))
        out.append({
            "tap_number": r["tap_number"], "keg_id": r["keg_id"], "plu": r["plu"], "beverage_name": r["beverage_name"],
            "vendor": r["vendor"], "distributor": r["distributor"] or "", "size_oz": r["initial_keg_oz"],
            "remaining_oz": round(remaining, 1),
            "pct_remaining": r["pct_remaining"], "recent_velocity": round(recent_v, 1), "lifetime_velocity": round(life_v, 1),
            "velocity_used": round(v, 1), "velocity_basis": basis,
            "days_left": from_today, "runout_date": runout,
            "fresh_days": life, "days_on_tap": on_days, "fresh_until": fresh_until, "fresh_status": fresh_status,
            "spares_in_cooler": spares.get(str(r["plu"]), 0) if str(r["plu"] or "").strip() else 0,
            "spares_pending": sum(1 for n in pending_names if names_match(n, r["beverage_name"])),
            "spare_bottles": round(bottles_by_plu.get(str(r["plu"]), 0) or 0, 2),
            "data_as_of": latest,
        })
    out.sort(key=lambda x: (x["days_left"] is None, x["days_left"] if x["days_left"] is not None else 0))
    return out


# ---------------------------------------------------------------------------
# Pricing planner workbook (v31): predicts velocity, run-out and profit at prices you try
# ---------------------------------------------------------------------------
PRICING_LOOKBACK_DAYS = 180


def pricing_planner_bytes(conn) -> bytes:
    """Excel what-if workbook for the beers on tap: weekly ounces, profit, keg life and a suggested price at a
    price you type in, plus a happy-hour model. Each beer's base period starts when its current price began
    (at most PRICING_LOOKBACK_DAYS back), so today's prices are the starting point. Needs openpyxl."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
        from openpyxl.worksheet.datavalidation import DataValidation
        from openpyxl.comments import Comment
        from openpyxl.chart import LineChart, Reference
        from openpyxl.formatting.rule import CellIsRule
    except ImportError:
        raise ValueError("The pricing planner needs the openpyxl package: run  pip install openpyxl")
    c = conn
    LOOKBACK_DAYS = PRICING_LOOKBACK_DAYS
    GAP_DAYS = 10
    D = lambda s: datetime.fromisoformat(s)
    latest = c.execute("SELECT MAX(local_ts) FROM pour_log").fetchone()[0]
    if not latest:
        raise ValueError("No sales imported yet - import a PourMyBev backup first.")
    WIN_END = latest[:10]
    look0 = (D(WIN_END) - timedelta(days=LOOKBACK_DAYS - 1)).strftime("%Y-%m-%d")
    cls = dict(c.execute("SELECT card_type, class FROM card_types"))
    hh_windows = c.execute("SELECT start_ts, end_ts FROM happy_hours WHERE price_level > 0").fetchall()
    in_hh = lambda ts: any(a <= ts < b for a, b in hh_windows)
    taps = c.execute("""SELECT v.tap_number, v.keg_id, v.beverage_name, v.plu, v.category, v.initial_keg_oz, v.keg_cost,
                               v.cost_per_oz, v.est_remaining_oz, pc.retail_per_oz
                        FROM v_live_tap_status v LEFT JOIN plu_catalog pc ON pc.plu = v.plu ORDER BY v.tap_number""").fetchall()
    rows, starts = [], []
    for tap, keg, name, plu, cat, size, cost, cpo, rem, price in taps:
        name = name or "(empty)"
        price = price or 0
        cost_note = ""
        if not cpo and plu:
            r = c.execute("SELECT cost_per_oz FROM tap_keg_ledger WHERE plu=? AND cost_per_oz>0 ORDER BY tapped_at DESC LIMIT 1", (plu,)).fetchone()
            if r:
                cpo, cost_note = r[0], "keg cost $0 - used last cost paid for this beer"
            else:
                cpo, cost_note = None, "keg cost unknown - enter cost/oz"
        # base period: from the day after the last full-price pour at a different price (happy hours ignored)
        start = look0
        if plu and price:
            for ts, vol, money in c.execute("SELECT local_ts, volume_oz, money FROM pour_log WHERE plu=? AND money>0 AND volume_oz>2 "
                                            "AND local_ts>=? ORDER BY local_ts DESC", (plu, look0)):
                if abs(money / vol - price) > 0.015 and not in_hh(ts):
                    start = (D(ts[:10]) + timedelta(days=1)).strftime("%Y-%m-%d")
                    break
        if start != look0:
            starts.append(start)
        pours = c.execute("SELECT local_ts, volume_oz, money, card_type FROM pour_log WHERE plu=? AND local_ts>=? AND local_ts<=? ORDER BY local_ts",
                          (plu, start, WIN_END + " 23:59:59")).fetchall() if plu else []
        paid_oz = sum(v for t, v, m, ct in pours if m > 0)
        paid_usd = sum(m for t, v, m, ct in pours if m > 0)
        comp_oz = sum(v for t, v, m, ct in pours if m == 0 and cls.get(ct, "comp") == "comp")
        sold = [t for t, v, m, ct in pours if m > 0 or cls.get(ct, "comp") == "comp"]
        sell_days = 0
        if sold:
            seg0 = prev = sold[0]
            for t in sold[1:] + [None]:
                if t is None or (D(t) - D(prev)).days > GAP_DAYS:
                    end = prev
                    if t is None and (D(WIN_END + " 23:59:59") - D(prev)).days <= GAP_DAYS:
                        end = WIN_END + " 23:59:59"          # still selling at the end of the data
                    sell_days += (D(end[:10]) - D(seg0[:10])).days + 1
                    if t is not None:
                        seg0 = t
                if t is not None:
                    prev = t
        rows.append(dict(tap=tap, keg=keg, name=name, plu=plu or "", cat=cat or "", size=size or 0, cpo=cpo, cost_note=cost_note,
                         rem=max(rem or 0, 0), price=price, paid_oz=round(paid_oz, 1), paid_usd=round(paid_usd, 2),
                         comp_oz=round(comp_oz, 1), sell_days=sell_days, pours=len(sold), start=start))
    WIN_START = min(r["start"] for r in rows) if rows else look0
    open_days = c.execute("SELECT COUNT(DISTINCT substr(local_ts,1,10)) FROM pour_log WHERE local_ts>=? AND local_ts<=?",
                          (WIN_START, WIN_END + " 23:59:59")).fetchone()[0]
    win_days = (D(WIN_END) - D(WIN_START)).days + 1

    def period(a, b):
        oz, usd = c.execute("SELECT COALESCE(SUM(volume_oz),0), COALESCE(SUM(money),0) FROM pour_log WHERE money>0 AND local_ts>=? AND local_ts<?",
                            (a, b)).fetchone()
        days = c.execute("SELECT COUNT(DISTINCT substr(local_ts,1,10)) FROM pour_log WHERE local_ts>=? AND local_ts<?", (a, b)).fetchone()[0]
        return round(oz), round(usd, 2), days

    # a price change shared by several beers (same week): compare up to 90 days before and after it
    change = None
    if starts:
        best = max(set(starts), key=lambda s: sum(1 for x in starts if abs((D(x) - D(s)).days) <= 7))
        n = sum(1 for x in starts if abs((D(best) - D(x)).days) <= 7)
        if n >= 3:
            cd = min(x for x in starts if abs((D(best) - D(x)).days) <= 7)
            a0 = (D(cd) - timedelta(days=90)).strftime("%Y-%m-%d")
            a1 = min(D(cd) + timedelta(days=90), D(WIN_END) + timedelta(days=1)).strftime("%Y-%m-%d")
            bef, aft = period(a0, cd), period(cd, a1)
            if bef[0] and aft[0]:
                change = {"date": cd, "n": n, "before": bef, "after": aft, "p0": bef[1] / bef[0], "p1": aft[1] / aft[0],
                          "lab0": f"{a0} to {(D(cd) - timedelta(days=1)).strftime('%Y-%m-%d')} (before)",
                          "lab1": f"{cd} to {(D(a1) - timedelta(days=1)).strftime('%Y-%m-%d')} (after)"}
    if change and change["before"][2] and change["after"][2]:
        oz0, oz1 = change["before"][0] / change["before"][2], change["after"][0] / change["after"][2]
        ev_note = (f"Your price change around {change['date']} (average paid $/oz {change['p0']:.3f} -> {change['p1']:.3f}) was followed by "
                   f"{(oz1 / oz0 - 1) * 100:+.0f}% paid ounces per open day (season and the beers on tap also changed): see the Evidence tab. ")
    else:
        ev_note = "Your data has no recent price change to learn from yet (see the Evidence tab). "

    # discount events
    events = []
    for hid, ename, st_, et_, lvl, plus in c.execute("SELECT happy_id, name, start_ts, end_ts, price_level, affected_plus FROM happy_hours ORDER BY start_ts").fetchall():
        s_, e_ = D(st_), D(et_)
        def stats(a, b_):
            return c.execute("SELECT COALESCE(SUM(volume_oz),0), COALESCE(SUM(money),0) FROM pour_log WHERE money>0 AND local_ts>=? AND local_ts<?",
                             (a.isoformat(' '), b_.isoformat(' '))).fetchone()
        oz, usd = stats(s_, e_)
        base = []
        for k in list(range(-8, 0)) + list(range(1, 9)):
            s2, e2 = s_ + timedelta(weeks=k), e_ + timedelta(weeks=k)
            if c.execute("SELECT COUNT(*) FROM happy_hours WHERE start_ts<? AND end_ts>?", (e2.isoformat(' '), s2.isoformat(' '))).fetchone()[0]:
                continue
            base.append(stats(s2, e2))
        events.append((ename, st_[:16], et_[:16], "discount" if lvl else "no discount", plus or "all", round(oz), round(usd, 2),
                       round(sum(x[0] for x in base) / len(base)) if base else 0, round(sum(x[1] for x in base) / len(base), 2) if base else 0, len(base)))

    # ------------------------------------------------------------------ workbook
    wb = Workbook()
    F = "Arial"
    f_norm = Font(name=F, size=10)
    f_bold = Font(name=F, size=10, bold=True)
    f_title = Font(name=F, size=14, bold=True)
    f_h = Font(name=F, size=10, bold=True, color="FFFFFF")
    f_in = Font(name=F, size=10, color="0000FF")
    f_link = Font(name=F, size=10, color="008000")
    fill_h = PatternFill("solid", fgColor="1F3864")
    fill_in = PatternFill("solid", fgColor="FFFF00")
    fill_tot = PatternFill("solid", fgColor="D9E1F2")
    fill_note = PatternFill("solid", fgColor="F2F2F2")
    thin = Side(style="thin", color="BFBFBF")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    wrap = Alignment(wrap_text=True, vertical="top")
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    USD = '$#,##0;($#,##0);-'
    USD2 = '$#,##0.00;($#,##0.00);-'
    OZP = '$0.00'
    OZC = '$0.000'
    PCT = '0.0%;(0.0%);-'
    NUM = '#,##0;(#,##0);-'
    NUM1 = '#,##0.0;(#,##0.0);-'
    DAYS = '#,##0;(#,##0);-'

    def style_all(ws):
        for row in ws.iter_rows():
            for cell in row:
                if cell.font == Font() or cell.font.name != F:
                    cell.font = Font(name=F, size=cell.font.size or 10, bold=cell.font.bold, italic=cell.font.italic,
                                     color=cell.font.color)

    def header(ws, r, labels, widths=None):
        for i, lab in enumerate(labels, 1):
            cell = ws.cell(row=r, column=i, value=lab)
            cell.font, cell.fill, cell.alignment, cell.border = f_h, fill_h, center, box
        if widths:
            for i, w in enumerate(widths, 1):
                ws.column_dimensions[get_column_letter(i)].width = w

    def inp(cell, value, fmt=None, note=None):
        cell.value = value
        cell.font, cell.fill, cell.border = f_in, fill_in, box
        if fmt:
            cell.number_format = fmt
        if note:
            cell.comment = Comment(note, "Pricing planner")

    # ---------------- How to use
    ws = wb.active
    ws.title = "How to use"
    lines = [
        ("Pricing Planner", f_title),
        (f"Downloaded from the portal on {datetime.now().strftime('%Y-%m-%d %H:%M')} (sales data through {latest[:16]}). Each beer's sales base period starts when its current price began (at most {LOOKBACK_DAYS} days back), so the starting point is today's prices.", f_norm),
        ("", f_norm),
        ("What it does", f_bold),
        ("For each beer on the 30 taps it predicts weekly ounces, sales, cost, profit and how long a keg lasts at a price you choose, and suggests a price that should earn more, within limits you set. The Happy Hour tab shows what a discounted window would do to each beer.", f_norm),
        ("", f_norm),
        ("Colors", f_bold),
        ("Yellow cells with blue numbers are the ones to change. Everything else is a formula and updates by itself. Green numbers are pulled from another tab.", f_norm),
        ("", f_norm),
        ("How to use it", f_bold),
        ("1. Settings tab: check the assumptions (how strongly customers react to price, how much lost volume moves to other taps, how far prices may move, happy-hour terms).", f_norm),
        ("2. Price Planner tab: type a new price per ounce in the yellow 'New price/oz' column for any beer. Read the predicted weekly profit, the change for the whole bar, and the days a keg lasts. Columns at the right show the suggested price.", f_norm),
        ("3. Price Curve tab: pick a beer in the yellow box to see profit at prices from 30% below to 30% above today's, as a table and a chart.", f_norm),
        ("4. Happy Hour tab: set the discount and window in Settings, choose which beers take part (Y/N), and compare weekly profit with and without the happy hour.", f_norm),
        ("5. Evidence tab: what your own data says about price changes and past discount events.", f_norm),
        ("", f_norm),
        ("How the prediction works", f_bold),
        ("Weekly paid ounces at a new price = today's weekly ounces x (new price / today's price) ^ elasticity. An elasticity of -2.0 means a 10% price rise loses about 19% of that beer's ounces, and a 10% cut gains about 23%.", f_norm),
        ("Customers who skip one beer usually drink another. 'Share of lost volume that moves to other taps' counts that: the profit those ounces earn on other taps is added back (or, for a price cut, the profit taken from other taps is subtracted). 'Net change for the bar' is the number to decide on.", f_norm),
        ("Suggested price = the profit-maximizing price for that elasticity, after counting the margin other taps would make on moved volume, then limited to the allowed range in Settings and rounded to the cent.", f_norm),
        ("Comps are kept at today's weekly ounces whatever the price. Cleaning pours are not counted (as in the portal's default setting).", f_norm),
        ("", f_norm),
        ("Important", f_bold),
        ("The elasticity is an assumption, not something your data proves yet: prices rarely change and past discounts fell on event days with big crowds. Treat suggestions as ideas to test. Change one or a few beers at a time, keep the new price for 3-4 weeks, then compare velocity in the portal (tap wall / Kicked Keg Archive) and update the elasticity here.", f_norm),
        ("Beers with fewer than 21 selling days in the base period are marked 'low data': their weekly ounces are less reliable.", f_norm),
        ("This file is a snapshot: download it again from the portal (Live 30-Tap Wall, 'Pricing planner') after the next import to refresh it. Your changes in the yellow cells are not carried over.", f_norm),
    ]
    for i, (t, f) in enumerate(lines, 1):
        cell = ws.cell(row=i, column=1, value=t)
        cell.font, cell.alignment = f, Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 120

    # ---------------- Settings
    st = wb.create_sheet("Settings")
    st.column_dimensions["A"].width = 66
    st.column_dimensions["B"].width = 14
    st.column_dimensions["C"].width = 90
    st["A1"] = "Settings (yellow = change these)"; st["A1"].font = f_title
    header(st, 3, ["Setting", "Value", "What it means / where it comes from"])
    S = {}
    def setting(r, key, label, value, fmt, note, is_input=True):
        st.cell(row=r, column=1, value=label).font = f_norm
        st.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical='center')
        cell = st.cell(row=r, column=2)
        if is_input:
            inp(cell, value, fmt)
        else:
            cell.value, cell.number_format, cell.font, cell.border = value, fmt, f_norm, box
        st.cell(row=r, column=3, value=note).alignment = wrap
        st.cell(row=r, column=3).font = f_norm
        S[key] = f"Settings!$B${r}"
    st.cell(row=4, column=1, value="Price response").font = f_bold
    setting(5, "e", "Elasticity: how strongly a beer's sales react to its price", -2.0, '0.00',
            "Assumption. -2.0 = a 10% price rise loses ~19% of that beer's ounces. Single beers on a 30-tap wall react more than beer overall, because customers switch taps. "
            + ev_note +
            "Override per beer on the Price Planner.")
    setting(6, "div", "Share of lost volume that moves to other taps", 0.6, '0%',
            "Assumption. When a beer gets pricier, this share of the ounces it loses is bought on other taps instead (and when it gets cheaper, this share of its extra ounces comes from other taps). 0% = every lost ounce is gone; 100% = customers always switch.")
    setting(7, "up", "Largest price increase to suggest", 0.25, '0%', "Suggested prices never go above today's price x (1 + this).")
    setting(8, "down", "Largest price cut to suggest", 0.2, '0%', "Suggested prices never go below today's price x (1 - this).")
    setting(9, "m", "Average profit per ounce on the other taps", "=IFERROR(SUMPRODUCT(Data!$I$5:$I$34-Data!$G$5:$G$34*Data!$H$5:$H$34)/SUM(Data!$H$5:$H$34),0)", '$0.000',
            "Formula from the Data tab: (paid sales - cost of paid ounces) / paid ounces, across all taps in the base period. Used to value ounces that move between taps.", is_input=False)
    st.cell(row=9, column=2).font = f_link
    st.cell(row=11, column=1, value="Happy hour").font = f_bold
    setting(12, "hh_share", "Share of a normal week's sales that fall in the happy-hour window", 0.10, '0%',
            "Assumption. If the window is e.g. Mon-Thu 4-6 pm, about this share of a week's ounces are normally sold then. Check it on the portal's Daily Sales tab.")
    setting(13, "hh_disc", "Happy-hour discount", 0.10, '0%', "Your past events used about 10% off (e.g. $0.49 -> $0.44/oz); Cinco de Mayo was 50% off on 4 beers.")
    setting(14, "hh_e", "Elasticity during happy hour", -2.5, '0.00',
            "Assumption. Discounts that are advertised usually draw a stronger response than a quiet price change, so this is set a bit stronger than the elasticity above.")
    setting(15, "hh_lift", "Extra visitors brought in by the happy hour", 0.0, '0%',
            "Assumption. Additional ounces in the window from people who would not have come otherwise (on top of the price effect). Past events were tournaments, so they can't tell us this.")
    setting(16, "hh_shift", "Share of extra happy-hour ounces that would have been bought later at full price", 0.5, '0%',
            "Assumption. Some happy-hour buyers just drink earlier/cheaper instead of later at full price. This share of the extra ounces is taken out of full-price sales.")
    st.cell(row=18, column=1, value="Base period (from your data)").font = f_bold
    setting(19, "start", "Base period start (earliest)", WIN_START, '@', f"Each beer starts on the day its current price began, at most {LOOKBACK_DAYS} days back: see 'Base period from' on the Data tab.", is_input=False)
    setting(20, "end", "Base period end", WIN_END, '@', "Latest imported pour.", is_input=False)
    setting(21, "open", "Days with any sales (earliest start to end)", open_days, '0', f"Out of {win_days} calendar days.", is_input=False)
    setting(22, "gap", "Days without a pour that count as 'not on tap'", GAP_DAYS, '0',
            "Used to measure each beer's selling days: a gap longer than this (keg empty, beer off the wall) is not counted, so empty time doesn't lower its velocity.", is_input=False)

    # ---------------- Data
    dt = wb.create_sheet("Data")
    dt["A1"] = f"Data snapshot from the portal database (base period {WIN_START} to {WIN_END}; tap wall as of {latest[:16]})"; dt["A1"].font = f_bold
    dt["A2"] = "Values, not formulas: they come from the database. Cost/oz is the keg now on tap (yellow where the keg had no cost - enter it)."; dt["A2"].font = f_norm
    header(dt, 4, ["Tap", "Keg #", "Beer", "PLU", "Category", "Price/oz now (PourMyBev)", "Cost/oz (keg on tap)", "Paid oz (base period)",
                   "Paid sales $ (base period)", "Comp oz (base period)", "Selling days", "Keg size (oz)", "Oz left in keg now", "Pours", "Note"],
           [6, 7, 28, 6, 13, 12, 12, 12, 12, 12, 10, 10, 11, 8, 44, 12])
    dt.cell(row=4, column=16, value="Base period from").font = f_h
    dt.cell(row=4, column=16).fill, dt.cell(row=4, column=16).alignment, dt.cell(row=4, column=16).border = fill_h, center, box
    for i, r in enumerate(rows):
        R = 5 + i
        vals = [r['tap'], r['keg'], r['name'], r['plu'], r['cat'], r['price'], r['cpo'], r['paid_oz'], r['paid_usd'], r['comp_oz'],
                r['sell_days'], r['size'], round(r['rem'], 1), r['pours'], r['cost_note'] or ("low data (fewer than 21 selling days)" if r['sell_days'] < 21 else "")]
        vals.append(r['start'])
        fmts = ['0', '0', '@', '@', '@', OZP, OZC, NUM, USD2, NUM, DAYS, NUM, NUM, NUM, '@', '@']
        for j, (v, fm) in enumerate(zip(vals, fmts), 1):
            cell = dt.cell(row=R, column=j, value=v)
            cell.number_format, cell.font, cell.border = fm, f_norm, box
        if r['cost_note']:
            inp(dt.cell(row=R, column=7), r['cpo'], OZC, r['cost_note'])
    N = len(rows)
    LAST = 4 + N

    # ---------------- Price Planner
    pp = wb.create_sheet("Price Planner")
    pp["A1"] = "Price Planner - type a new price per ounce in the yellow column"; pp["A1"].font = f_title
    pp["A2"] = "Weekly figures. 'Net change for the bar' counts ounces that move to or from other taps. Suggested price = most profit for the bar within the limits on the Settings tab."; pp["A2"].font = f_norm
    cols = ["Tap", "Beer", "Data", "Cost/oz", "Price/oz now", "Paid oz/week now", "Comp oz/week", "Elasticity override (blank = Settings)",
            "Elasticity used", "New price/oz", "New price per 16 oz", "Price change", "Predicted paid oz/week", "Sales $/week", "Cost $/week",
            "Profit $/week", "Profit $/week now", "Change for this beer", "Effect on other taps", "Net change for the bar", "Pour cost %",
            "Days a full keg lasts", "Days left on keg now", "Suggested price/oz", "Suggested change", "Net change for the bar at suggested price"]
    header(pp, 4, cols, [5, 26, 9, 9, 9, 10, 9, 12, 9, 10, 10, 9, 11, 10, 10, 10, 10, 10, 10, 11, 9, 9, 9, 10, 9, 13])
    pp.row_dimensions[4].height = 58
    for i in range(N):
        R, dR = 5 + i, 5 + i
        d = lambda col: f"Data!${col}${dR}"
        f = {}
        f['A'] = f"={d('A')}"
        f['B'] = f"={d('C')}"
        f['C'] = f'=IF({d("G")}=0,"no cost",IF({d("K")}<21,"low data","ok"))'
        f['D'] = f"={d('G')}"
        f['E'] = f"={d('F')}"
        f['F'] = f"=IF({d('K')}>0,{d('H')}/{d('K')}*7,0)"
        f['G'] = f"=IF({d('K')}>0,{d('J')}/{d('K')}*7,0)"
        f['I'] = f"=IF(ISNUMBER(H{R}),H{R},{S['e']})"
        f['K'] = f"=J{R}*16"
        f['L'] = f"=IF(E{R}>0,J{R}/E{R}-1,0)"
        f['M'] = f"=IF(AND(E{R}>0,J{R}>0),F{R}*(J{R}/E{R})^I{R},0)"
        f['N'] = f"=M{R}*J{R}"
        f['O'] = f"=D{R}*(M{R}+G{R})"
        f['P'] = f"=N{R}-O{R}"
        f['Q'] = f"=F{R}*E{R}-D{R}*(F{R}+G{R})"
        f['R'] = f"=P{R}-Q{R}"
        f['S'] = f"=-{S['div']}*(M{R}-F{R})*{S['m']}"
        f['T'] = f"=R{R}+S{R}"
        f['U'] = f"=IF(N{R}>0,D{R}*M{R}/N{R},0)"
        f['V'] = f"=IF(M{R}+G{R}>0,{d('L')}/((M{R}+G{R})/7),0)"
        f['W'] = f"=IF(M{R}+G{R}>0,{d('M')}/((M{R}+G{R})/7),0)"
        # profit-maximizing price with the margin of moved volume counted as a cost: p* = c' e/(1+e), c' = c + div*m
        f['X'] = (f"=IF(E{R}>0,ROUND(MIN(E{R}*(1+{S['up']}),MAX(E{R}*(1-{S['down']}),"
                  f"IF(I{R}<-1,(D{R}+{S['div']}*{S['m']})*I{R}/(1+I{R}),E{R}*(1+{S['up']})))),2),0)")
        f['Y'] = f"=IF(E{R}>0,X{R}/E{R}-1,0)"
        f['Z'] = (f"=IF(AND(E{R}>0,X{R}>0),(F{R}*(X{R}/E{R})^I{R}*X{R}-D{R}*(F{R}*(X{R}/E{R})^I{R}+G{R}))-Q{R}"
                  f"-{S['div']}*(F{R}*(X{R}/E{R})^I{R}-F{R})*{S['m']},0)")
        fmt = {'A': '0', 'B': '@', 'C': '@', 'D': OZC, 'E': OZP, 'F': NUM, 'G': NUM, 'I': '0.00', 'K': USD2, 'L': PCT, 'M': NUM,
               'N': USD, 'O': USD, 'P': USD, 'Q': USD, 'R': USD, 'S': USD, 'T': USD, 'U': PCT, 'V': DAYS, 'W': DAYS, 'X': OZP, 'Y': PCT, 'Z': USD}
        for col, val in f.items():
            cell = pp[f"{col}{R}"]
            cell.value, cell.number_format, cell.border = val, fmt[col], box
            cell.font = f_link if col in ('A', 'B', 'D', 'E') else f_norm
        inp(pp[f"H{R}"], None, '0.00')
        inp(pp[f"J{R}"], rows[i]['price'], OZP)
        pp[f"T{R}"].font = f_bold
    TR = 5 + N
    pp[f"B{TR}"] = "Total (all taps)"
    for col in "FGMNOPQRSTZ":
        pp[f"{col}{TR}"] = f"=SUM({col}5:{col}{TR - 1})"
        pp[f"{col}{TR}"].number_format = NUM if col in "FGM" else USD
    for col in range(1, len(cols) + 1):
        cell = pp.cell(row=TR, column=col)
        cell.fill, cell.font, cell.border = fill_tot, f_bold, box
    pp[f"U{TR}"] = f"=IF(N{TR}>0,SUMPRODUCT(D5:D{TR-1},M5:M{TR-1})/N{TR},0)"; pp[f"U{TR}"].number_format = PCT
    pp[f"A{TR + 2}"] = "Example: Blue Moon at $0.49/oz -> type 0.52 in its 'New price/oz' cell to test a 6% increase; 'Net change for the bar' shows the weekly result."
    pp[f"A{TR + 2}"].font = Font(name=F, size=9, italic=True)
    pp[f"A{TR + 3}"] = ("Pour cost % = cost of the paid ounces / sales. Days a keg lasts include comps. Red 'Net change' = the bar earns less than today; "
                        "a price is only worth trying where it is green.")
    pp[f"A{TR + 3}"].font = Font(name=F, size=9, italic=True)
    pp.freeze_panes = "C5"
    red = Font(name=F, size=10, color="C00000", bold=True)
    green = Font(name=F, size=10, color="008000", bold=True)
    for rng in (f"T5:T{TR}", f"Z5:Z{TR}", f"R5:R{TR}"):
        pp.conditional_formatting.add(rng, CellIsRule(operator="lessThan", formula=["-0.5"], font=red))
        pp.conditional_formatting.add(rng, CellIsRule(operator="greaterThan", formula=["0.5"], font=green))

    # ---------------- Price Curve
    pc = wb.create_sheet("Price Curve")
    pc["A1"] = "Price Curve - profit at different prices for one beer"; pc["A1"].font = f_title
    pc["A3"] = "Beer:"; pc["A3"].font = f_bold
    inp(pc["B3"], rows[[r['name'] for r in rows].index('Blue Moon')]['name'] if 'Blue Moon' in [r['name'] for r in rows] else rows[0]['name'], '@')
    dv = DataValidation(type="list", formula1=f"='Price Planner'!$B$5:$B${TR - 1}", allow_blank=False)
    pc.add_data_validation(dv); dv.add("B3")
    pc["C3"] = "<- pick a beer from the list"; pc["C3"].font = Font(name=F, size=9, italic=True)
    pc["A4"] = "Row on Price Planner:"; pc["B4"] = f"=MATCH(B3,'Price Planner'!$B$5:$B${TR - 1},0)"
    labels = [("Price/oz now", 'E', OZP), ("Cost/oz", 'D', OZC), ("Paid oz/week now", 'F', NUM), ("Comp oz/week", 'G', NUM), ("Elasticity used", 'I', '0.00')]
    for k, (lab, col, fm) in enumerate(labels):
        r = 5 + k
        pc[f"A{r}"] = lab
        pc[f"B{r}"] = f"=INDEX('Price Planner'!${col}$5:${col}${TR - 1},$B$4)"
        pc[f"B{r}"].number_format, pc[f"B{r}"].font = fm, f_link
    pc["A10"] = "Keg size (oz)"; pc["B10"] = f"=INDEX(Data!$L$5:$L${LAST},$B$4)"; pc["B10"].font = f_link
    pc["A11"] = "Profit $/week now"; pc["B11"] = f"=INDEX('Price Planner'!$Q$5:$Q${TR - 1},$B$4)"; pc["B11"].number_format = USD2; pc["B11"].font = f_link
    pc["A12"] = "Suggested price/oz"; pc["B12"] = f"=INDEX('Price Planner'!$X$5:$X${TR - 1},$B$4)"; pc["B12"].number_format = OZP; pc["B12"].font = f_link
    header(pc, 14, ["Price vs now", "Price/oz", "Paid oz/week", "Sales $/week", "Profit $/week (this beer)", "Net change for the bar $/week", "Days a full keg lasts"])
    for col, w in zip("ABCDEFG", [14, 11, 13, 13, 16, 18, 14]):
        pc.column_dimensions[col].width = w
    pc.column_dimensions["A"].width = 22
    for k, mult in enumerate([x / 100 for x in range(70, 131, 5)]):
        r = 15 + k
        inp(pc[f"A{r}"], mult - 1, PCT)
        pc[f"B{r}"] = f"=ROUND($B$5*(1+A{r}),2)"
        pc[f"C{r}"] = f"=IF($B$5>0,$B$7*(B{r}/$B$5)^$B$9,0)"
        pc[f"D{r}"] = f"=C{r}*B{r}"
        pc[f"E{r}"] = f"=D{r}-$B$6*(C{r}+$B$8)"
        pc[f"F{r}"] = f"=E{r}-$B$11-{S['div']}*(C{r}-$B$7)*{S['m']}"
        pc[f"G{r}"] = f"=IF(C{r}+$B$8>0,$B$10/((C{r}+$B$8)/7),0)"
        for col, fm in zip("BCDEFG", [OZP, NUM, USD2, USD2, USD2, DAYS]):
            pc[f"{col}{r}"].number_format, pc[f"{col}{r}"].border, pc[f"{col}{r}"].font = fm, box, f_norm
    pc["A29"] = "The yellow 'Price vs now' steps can be changed (e.g. -0.05 = 5% below today's price)."; pc["A29"].font = Font(name=F, size=9, italic=True)
    ch = LineChart()
    ch.title = "Weekly profit vs price"
    ch.y_axis.title = "$ per week"
    ch.x_axis.title = "Price per oz"
    ch.height, ch.width = 9, 18
    data = Reference(pc, min_col=5, max_col=6, min_row=14, max_row=27)
    ch.add_data(data, titles_from_data=True)
    ch.set_categories(Reference(pc, min_col=2, min_row=15, max_row=27))
    ch.x_axis.number_format = '$0.00'
    ch.roundedCorners = False
    ch.legend.overlay = False
    ch.title.overlay = False
    ch.x_axis.title.overlay = False
    ch.y_axis.title.overlay = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    ch.legend.position = "b"
    pc.add_chart(ch, "I3")

    # ---------------- Happy Hour
    hh = wb.create_sheet("Happy Hour")
    hh["A1"] = "Happy Hour - weekly results with a discounted window (terms on the Settings tab)"; hh["A1"].font = f_title
    hh["A2"] = "Uses each beer's 'New price/oz' from the Price Planner as the regular price. Set 'In happy hour?' to N for beers left at full price."; hh["A2"].font = f_norm
    hcols = ["Tap", "Beer", "In happy hour? (Y/N)", "Regular price/oz", "Happy-hour price/oz", "Cost/oz", "Paid oz/week without HH",
             "Happy-hour oz/week", "Full-price oz/week", "Comp oz/week", "Sales $/week", "Profit $/week with HH", "Profit $/week without HH",
             "Change from happy hour", "Happy-hour pour cost %", "Days a full keg lasts with HH",
             "Extra visitors needed to break even", "(helper) break-even part 1", "(helper) break-even part 2"]
    header(hh, 4, hcols, [5, 26, 10, 10, 10, 9, 11, 11, 11, 9, 10, 11, 11, 11, 11, 11, 12, 10, 10])
    hh.row_dimensions[4].height = 46
    dvyn = DataValidation(type="list", formula1='"Y,N"', allow_blank=False)
    hh.add_data_validation(dvyn)
    for i in range(N):
        R = 5 + i
        P = lambda col: f"'Price Planner'!${col}${R}"
        hh[f"A{R}"] = f"={P('A')}"
        hh[f"B{R}"] = f"={P('B')}"
        inp(hh[f"C{R}"], "Y", '@'); dvyn.add(f"C{R}")
        hh[f"D{R}"] = f"={P('J')}"
        hh[f"E{R}"] = f"=IF(C{R}=\"Y\",D{R}*(1-{S['hh_disc']}),D{R})"
        hh[f"F{R}"] = f"={P('D')}"
        hh[f"G{R}"] = f"={P('M')}"
        hh[f"H{R}"] = f"=IF(C{R}=\"Y\",{S['hh_share']}*G{R}*(1-{S['hh_disc']})^{S['hh_e']}*(1+{S['hh_lift']}),0)"
        hh[f"I{R}"] = f"=IF(C{R}=\"Y\",MAX(0,(1-{S['hh_share']})*G{R}-{S['hh_shift']}*MAX(0,H{R}-{S['hh_share']}*G{R})),G{R})"
        hh[f"J{R}"] = f"={P('G')}"
        hh[f"K{R}"] = f"=I{R}*D{R}+H{R}*E{R}"
        hh[f"L{R}"] = f"=K{R}-F{R}*(H{R}+I{R}+J{R})"
        hh[f"M{R}"] = f"={P('P')}"
        hh[f"N{R}"] = f"=L{R}-M{R}"
        hh[f"O{R}"] = f"=IF(E{R}>0,F{R}/E{R},0)"
        hh[f"P{R}"] = f"=IF(H{R}+I{R}+J{R}>0,Data!$L${R}/((H{R}+I{R}+J{R})/7),0)"
        # profit change is linear in the happy-hour ounces X: change = coef*X - (1-shift)*share*G*(D-F), coef = (E-F) - shift*(D-F)
        hh[f"R{R}"] = f"=IF(C{R}=\"Y\",(1-{S['hh_shift']})*{S['hh_share']}*G{R}*(D{R}-F{R}),0)"
        hh[f"S{R}"] = f"=IF(C{R}=\"Y\",((E{R}-F{R})-{S['hh_shift']}*(D{R}-F{R}))*{S['hh_share']}*G{R}*(1-{S['hh_disc']})^{S['hh_e']},0)"
        hh[f"Q{R}"] = f"=IF(OR(C{R}<>\"Y\",G{R}=0),\"\",IF(S{R}>0,MAX(0,R{R}/S{R}-1),\"never\"))"
        for col_ in "QRS":
            hh[f"{col_}{R}"].border = box
        hh[f"Q{R}"].number_format = '0%'
        hh[f"R{R}"].number_format = hh[f"S{R}"].number_format = '0.00'
        hh[f"R{R}"].font = hh[f"S{R}"].font = Font(name=F, size=8, color="808080")
        fm = {'A': '0', 'B': '@', 'D': OZP, 'E': OZP, 'F': OZC, 'G': NUM, 'H': NUM, 'I': NUM, 'J': NUM, 'K': USD, 'L': USD, 'M': USD,
              'N': USD, 'O': PCT, 'P': DAYS}
        for col, fmt_ in fm.items():
            cell = hh[f"{col}{R}"]
            cell.number_format, cell.border = fmt_, box
            cell.font = f_link if col in 'ABDFGJM' else f_norm
        hh[f"N{R}"].font = f_bold
    HR = 5 + N
    hh[f"B{HR}"] = "Total (all taps)"
    for col in "GHIJKLMN":
        hh[f"{col}{HR}"] = f"=SUM({col}5:{col}{HR - 1})"
        hh[f"{col}{HR}"].number_format = NUM if col in "GHIJ" else USD
    for col in range(1, len(hcols) + 1):
        cell = hh.cell(row=HR, column=col)
        cell.fill, cell.font, cell.border = fill_tot, f_bold, box
    hh[f"Q{HR}"] = f"=IF(S{HR}>0,MAX(0,R{HR}/S{HR}-1),\"never\")"; hh[f"Q{HR}"].number_format = '0%'
    hh[f"R{HR}"] = f"=SUM(R5:R{HR - 1})"; hh[f"S{HR}"] = f"=SUM(S5:S{HR - 1})"
    for col_ in "RS":
        hh[f"{col_}{HR}"].number_format = '0.00'
    hh[f"A{HR + 4}"] = ("'Extra visitors needed to break even' = how much more traffic the happy-hour window must bring (on top of the discount effect) "
                        "before it earns at least what full prices earn. The Total row is for all beers set to Y together. 'never' = the discounted price is too close to cost.")
    hh[f"A{HR + 4}"].font = Font(name=F, size=9, italic=True)
    hh[f"A{HR + 2}"] = ("How it works: in the window, ounces = normal window ounces x (1 - discount)^happy-hour elasticity x (1 + extra visitors). "
                        "Part of the extra is taken out of later full-price sales (Settings). Profit uses each beer's cost per ounce.")
    hh[f"A{HR + 2}"].font = Font(name=F, size=9, italic=True)
    hh[f"A{HR + 3}"] = ("Rule of thumb: a discount pays only when the extra ounces' margin beats the margin given away on ounces you'd have sold anyway. "
                        "Beers with high pour cost (wine, margaritas) usually lose; extra visitors (row 15 in Settings) is what makes a happy hour pay.")
    hh[f"A{HR + 3}"].font = Font(name=F, size=9, italic=True)
    hh.freeze_panes = "C5"
    hh.conditional_formatting.add(f"N5:N{HR}", CellIsRule(operator="lessThan", formula=["-0.5"], font=red))
    hh.conditional_formatting.add(f"N5:N{HR}", CellIsRule(operator="greaterThan", formula=["0.5"], font=green))

    # ---------------- Evidence
    ev = wb.create_sheet("Evidence")
    ev["A1"] = "What your own data says about price"; ev["A1"].font = f_title
    if change:
        ev["A3"] = f"1. The price change around {change['date']} ({change['n']} beers on tap changed price then; average paid $/oz {change['p0']:.3f} -> {change['p1']:.3f})"
        ev["A3"].font = f_bold
        header(ev, 4, ["Period", "Paid oz", "Paid sales $", "Days open", "Paid oz per open day", "Sales $ per open day", "Average $/oz"],
               [34, 11, 12, 10, 14, 14, 12])
        for k, (lab, (oz, usd, days)) in enumerate([(change['lab0'], change['before']), (change['lab1'], change['after'])]):
            r = 5 + k
            ev[f"A{r}"], ev[f"B{r}"], ev[f"C{r}"], ev[f"D{r}"] = lab, oz, usd, days
            ev[f"E{r}"] = f"=IF(D{r}>0,B{r}/D{r},0)"; ev[f"F{r}"] = f"=IF(D{r}>0,C{r}/D{r},0)"; ev[f"G{r}"] = f"=IF(B{r}>0,C{r}/B{r},0)"
            for col, fm in zip("BCDEFG", [NUM, USD, '0', NUM1, USD2, OZC]):
                ev[f"{col}{r}"].number_format, ev[f"{col}{r}"].border = fm, box
        ev["A7"] = "Change"; ev["E7"] = "=IF(E5>0,E6/E5-1,0)"; ev["F7"] = "=IF(F5>0,F6/F5-1,0)"; ev["G7"] = "=IF(G5>0,G6/G5-1,0)"
        for col in "EFG":
            ev[f"{col}7"].number_format = PCT
        ev["A8"] = "Rough elasticity for the bar as a whole (ounce change / price change)"; ev["E8"] = "=IFERROR(LN(E6/E5)/LN(G6/G5),0)"; ev["E8"].number_format = '0.00'
        ev["A9"] = ("Read with care: season, tournaments and the beers on tap also change between the two periods, so not all of the difference is price.")
    else:
        ev["A3"] = f"1. No price change shared by several beers in the last {LOOKBACK_DAYS} days, so there is no before/after to compare yet."
        ev["A3"].font = f_bold
        ev.column_dimensions["A"].width = 34
        ev["A9"] = "When you change prices, download this file again a few weeks later: this section will compare before and after."
    ev["A9"].alignment = wrap; ev.merge_cells("A9:G9"); ev.row_dimensions[9].height = 42
    ev["A11"] = "2. Discount events in PourMyBev (paid sales in the window vs the same weekday and hours in up to 8 weeks before and after)"; ev["A11"].font = f_bold
    header(ev, 12, ["Event", "Start", "End", "Price", "Beers", "Paid oz", "Paid sales $", "Usual oz same slot", "Usual $ same slot", "Weeks compared", "Oz vs usual"])
    for col, w in zip("HIJK", [14, 14, 10, 11]):
        ev.column_dimensions[col].width = w
    for k, e in enumerate(events):
        r = 13 + k
        for j, v in enumerate(e, 1):
            ev.cell(row=r, column=j, value=v).border = box
        ev[f"K{r}"] = f"=IF(H{r}>0,F{r}/H{r},0)"; ev[f"K{r}"].number_format = '0.0"x"'
        ev[f"G{r}"].number_format = USD2; ev[f"I{r}"].number_format = USD2
    er = 13 + len(events) + 1
    ev[f"A{er}"] = ("These were tournament / event days, so the crowd - not the discount - explains most of the jump. They show events sell, "
                    "but can't tell how much a discount alone adds. To learn that, try a regular happy hour on ordinary weeks and compare the same "
                    "hours on non-happy-hour weeks (Daily Sales in the portal).")
    ev[f"A{er}"].alignment = wrap; ev.merge_cells(f"A{er}:K{er}"); ev.row_dimensions[er].height = 44

    for wsx in wb.worksheets:
        for row in wsx.iter_rows():
            for cell in row:
                if cell.value is not None and (cell.font is None or cell.font.name != F):
                    cell.font = Font(name=F, size=cell.font.size if cell.font and cell.font.size else 10, bold=cell.font.bold if cell.font else False,
                                     italic=cell.font.italic if cell.font else False, color=cell.font.color if cell.font else None)
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def forecast_csv_bytes(rows) -> bytes:
    cols = ["tap_number", "keg_id", "plu", "beverage_name", "vendor", "distributor", "size_oz", "remaining_oz", "pct_remaining",
            "recent_velocity", "lifetime_velocity", "velocity_used", "velocity_basis", "days_left", "runout_date",
            "spares_in_cooler", "spares_pending", "data_as_of"]
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(cols)
    for r in rows:
        w.writerow([r[c] if r[c] is not None else "" for c in cols])
    return out.getvalue().encode("utf-8-sig")


def export_csv_and_sync_sheets(db_path: str, out_dir: str = "csv_exports") -> str:
    target_dir = os.path.abspath(os.path.expanduser(out_dir or "csv_exports"))
    os.makedirs(target_dir, exist_ok=True)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    for tab_name, sql in TAB_QUERIES.items():
        cur.execute(sql)
        headers = [d[0] for d in cur.description]
        rows = cur.fetchall()
        with open(os.path.join(target_dir, f"{tab_name}.csv"), "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)

    with open(os.path.join(target_dir, "Keg_Runout_Forecast.csv"), "wb") as f:
        f.write(forecast_csv_bytes(runout_forecast(conn)))
    msg = f"Exported {len(TAB_QUERIES) + 1} CSV files to: {target_dir}"
    if gspread and os.path.exists(DEFAULT_CREDS_FILE):
        try:
            gc = gspread.service_account(filename=DEFAULT_CREDS_FILE)
            sh = gc.open(DEFAULT_SHEET_NAME)
            existing_tabs = {ws.title: ws for ws in sh.worksheets()}
            for tab_name, sql in TAB_QUERIES.items():
                cur.execute(sql)
                headers = [d[0] for d in cur.description]
                rows = [list(r) for r in cur.fetchall()]
                data = [headers] + rows
                ws = existing_tabs[tab_name] if tab_name in existing_tabs else sh.add_worksheet(title=tab_name, rows=500, cols=20)
                ws.clear()
                ws.update("A1", data, value_input_option="USER_ENTERED")
            msg += f" | Also pushed live to Google Sheet '{DEFAULT_SHEET_NAME}'."
        except Exception as e:
            msg += f" (Google Sheets sync skipped/failed: {e})"
    conn.close()
    return msg


# ---------------------------------------------------------------------------
# Backup / offline copy / restore, and server-side backup folder
# ---------------------------------------------------------------------------
COPY_INFO_TABLE = "db_copy_info"


class RestoreNeedsConfirm(Exception):
    """Raised when a restore would overwrite changes; the UI asks the user and resends with force."""


def state_fingerprint(conn) -> str:
    """Fingerprint of everything people enter by hand (kegs, ledger, edits, import state).
    Two databases with the same fingerprint hold the same corrections."""
    h = hashlib.sha1()
    for table in ("keg_inventory_active", "tap_keg_ledger", "sync_state", "bottle_lots", "bottle_moves"):
        for row in conn.execute(f"SELECT * FROM {table} ORDER BY 1"):
            h.update(repr(row).encode("utf-8"))
    h.update(repr(conn.execute("SELECT COUNT(*), MAX(log_id) FROM keg_edit_log").fetchone()).encode("utf-8"))
    return h.hexdigest()


def copy_info(conn):
    try:
        r = conn.execute(f"SELECT source_host, source_db, copied_at FROM {COPY_INFO_TABLE} WHERE id=1").fetchone()
    except sqlite3.OperationalError:
        return None
    return {"source_host": r[0], "source_db": r[1], "copied_at": r[2]} if r else None


def find_guide_pdf():
    """v44: the user guide PDF that ships with the program (docs/ next to beer_manager.py), or None."""
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, "docs", "PMB_Inventory_Manager_Guide.pdf"),
              os.path.join(here, "PMB_Inventory_Manager_Guide.pdf"),
              os.path.join(os.path.dirname(here), "docs", "PMB_Inventory_Manager_Guide.pdf"),
              os.path.join(here, "docs", "Keg_Inventory_Manager_Guide.pdf")):   # an install from before v1.0.2
        if os.path.isfile(p):
            return p
    return None


def tag_as_copy(dst, db_path, fingerprint):
    """Mark a database copy with the computer, file and time it was taken from (kept if it already has a tag,
    so a copy of a copy still names the original server)."""
    dst.execute(f"""CREATE TABLE IF NOT EXISTS {COPY_INFO_TABLE} (
                      id INTEGER PRIMARY KEY CHECK (id = 1), source_host TEXT, source_db TEXT,
                      copied_at TEXT, source_fingerprint TEXT)""")
    if dst.execute(f"SELECT COUNT(*) FROM {COPY_INFO_TABLE}").fetchone()[0] == 0:
        dst.execute(f"INSERT INTO {COPY_INFO_TABLE} VALUES (1, ?, ?, ?, ?)",
                    (socket.gethostname(), os.path.abspath(db_path), datetime.now().strftime("%Y-%m-%d %H:%M:%S"), fingerprint))


def data_mode(info):
    """v44: 'live' = this is the PMB computer's master database (it runs the nightly import, or reads PourMyBev's
    backup folder, and is not a tagged copy); 'copy' = a laptop or other computer opening a copy."""
    if AUTO_IMPORT_TIMES:          # only the live system imports every night
        return "live"
    if info:                       # a downloaded or daily backup copy
        return "copy"
    return "live" if BACKUP_DIR else "copy"


def snapshot_db(db_path):
    """Consistent copy of the live database (safe while the portal is running), tagged as an offline copy."""
    tmp_dir = tempfile.mkdtemp(prefix="beer_snapshot_")
    try:
        out = os.path.join(tmp_dir, "copy.sqlite3")
        src = sqlite3.connect(db_path)
        dst = sqlite3.connect(out)
        src.backup(dst)
        fp = state_fingerprint(src)
        src.close()
        now = datetime.now()
        host = socket.gethostname()
        dst.execute(f"""CREATE TABLE IF NOT EXISTS {COPY_INFO_TABLE} (
                          id INTEGER PRIMARY KEY CHECK (id = 1), source_host TEXT, source_db TEXT,
                          copied_at TEXT, source_fingerprint TEXT)""")
        # A copy of an offline copy keeps the ORIGINAL server's details, so restoring it to the server
        # checks against the server's state when the laptop first copied it.
        if dst.execute(f"SELECT COUNT(*) FROM {COPY_INFO_TABLE}").fetchone()[0] == 0:
            dst.execute(f"INSERT INTO {COPY_INFO_TABLE} VALUES (1, ?, ?, ?, ?)",
                        (host, os.path.abspath(db_path), now.strftime("%Y-%m-%d %H:%M:%S"), fp))
        else:
            host = dst.execute(f"SELECT source_host FROM {COPY_INFO_TABLE} WHERE id=1").fetchone()[0] + "-offline"
        dst.commit()
        dst.execute("VACUUM")
        dst.close()
        with open(out, "rb") as f:
            data = f.read()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    safe_host = re.sub(r"[^A-Za-z0-9_-]", "", host)[:24] or "server"
    name = f"master_beer-{safe_host}-{now.strftime('%Y%m%d-%H%M')}.sqlite3"
    print(f"[BACKUP] Database copy prepared: {name} ({len(data):,} bytes)")
    return data, name


def restore_db(db_path, raw_bytes, force=False):
    """Replace this machine's database with an uploaded copy. The current database is saved first."""
    if not raw_bytes.startswith(b"SQLite format 3"):
        raise ValueError("That file is not a SQLite database.")
    tmp_dir = tempfile.mkdtemp(prefix="beer_restore_")
    try:
        tmp = os.path.join(tmp_dir, "upload.sqlite3")
        with open(tmp, "wb") as f:
            f.write(raw_bytes)
        up = sqlite3.connect(tmp)
        tables = {r[0] for r in up.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        missing = {"pour_log", "tap_keg_ledger", "keg_inventory_active", "sync_state"} - tables
        if missing:
            up.close()
            raise ValueError(f"That database is not a keg portal database (missing {', '.join(sorted(missing))}).")
        info = None
        if COPY_INFO_TABLE in tables:
            r = up.execute(f"SELECT source_host, copied_at, source_fingerprint FROM {COPY_INFO_TABLE} WHERE id=1").fetchone()
            info = r
        cur = sqlite3.connect(db_path)
        try:
            current_fp = state_fingerprint(cur)
        except sqlite3.OperationalError:
            current_fp = None
        if not force:
            if info is None:
                up.close(); cur.close()
                raise RestoreNeedsConfirm(
                    "This file was not made with the Backup button, so the portal cannot tell whether this machine "
                    "has changed since. Restoring replaces everything here with the file's contents.")
            if current_fp and info[2] != current_fp:
                up.close(); cur.close()
                raise RestoreNeedsConfirm(
                    f"This machine's data has changed since the copy was taken on {info[1]}. "
                    f"If the only change here was importing backups, restore anyway and then import the newest backup "
                    f"again - pours always come back from the POS backups. If someone received, swapped or corrected "
                    f"kegs here since then, those changes will be lost.")
        up.execute(f"DROP TABLE IF EXISTS {COPY_INFO_TABLE}")
        up.commit()
        saved = None
        if os.path.exists(db_path):
            saved = f"{os.path.splitext(db_path)[0]}.before-restore-{datetime.now().strftime('%Y%m%d-%H%M%S')}.sqlite3"
            keep = sqlite3.connect(saved)
            cur.backup(keep)
            keep.close()
        up.backup(cur)                    # replaces the live database's contents in one step
        up.close()
        migrate_schema(cur)               # a copy made by an older version gets new columns/tables
        cur.close()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    msg = ("Database restored" + (f" from the copy taken {info[1]} on {info[0]}" if info else "") +
           (f". The previous database was saved as {os.path.basename(saved)}." if saved else "."))
    print(f"[RESTORE] {msg}")
    return msg


def list_server_backups(limit=20):
    """Newest backups in --backup-dir: zips (there and one folder level below) and unzipped backup folders
    (folders holding data_raw.sqlite3, up to two levels below)."""
    if not BACKUP_DIR or not os.path.isdir(BACKUP_DIR):
        return []
    found = []
    for d in backup_folders_in(BACKUP_DIR, max_depth=2):
        try:
            mt = max(os.path.getmtime(os.path.join(d, f)) for f in os.listdir(d) if f.lower() == "data_raw.sqlite3")
            size = sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d) if os.path.isfile(os.path.join(d, f)))
        except (OSError, ValueError):
            continue
        rel = os.path.relpath(d, BACKUP_DIR)
        found.append({"name": rel, "bytes": size, "folder": True,
                      "modified": datetime.fromtimestamp(mt).strftime("%Y-%m-%d %H:%M"), "_mtime": mt})
    root_depth = BACKUP_DIR.rstrip(os.sep).count(os.sep)
    for root, dirs, files in os.walk(BACKUP_DIR):
        if root.count(os.sep) - root_depth >= 1:
            dirs[:] = []
        for f in files:
            if f.lower().endswith(".zip"):
                p = os.path.join(root, f)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                found.append({"name": os.path.relpath(p, BACKUP_DIR), "bytes": st.st_size,
                              "modified": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
                              "_mtime": st.st_mtime})
    found.sort(key=lambda x: x["_mtime"], reverse=True)
    for x in found:
        x.pop("_mtime")
    return found[:limit]


def import_server_backup(db_path, name):
    allowed = {b["name"] for b in list_server_backups(limit=500)}
    if name not in allowed:
        raise ValueError("That backup is not in the server's backup folder (refresh the page and pick again).")
    path = os.path.normpath(os.path.join(BACKUP_DIR, name))
    label = os.path.basename(path) if name != "." else os.path.basename(os.path.normpath(BACKUP_DIR))
    return ingest_backup(db_path, path, display_name=label + (" (folder)" if os.path.isdir(path) else ""))


def get_freshness_metadata(conn) -> dict:
    cur = conn.cursor()
    cur.execute("SELECT MAX(sale_date) FROM daily_tap_sales;")
    latest_sales_date = cur.fetchone()[0]

    cur.execute("SELECT last_sync_timestamp, last_backup_source, last_transaction_id FROM sync_state WHERE id = 1;")
    sync_row = cur.fetchone() or (None, None, 0)
    last_sync_ts, last_backup_src, last_tx_id = sync_row

    cur.execute(
        """
        SELECT MAX(dt) FROM (
            SELECT MAX(received_date) AS dt FROM keg_inventory_active
            UNION ALL
            SELECT MAX(SUBSTR(tapped_at, 1, 19)) AS dt FROM keg_inventory_active
            UNION ALL
            SELECT MAX(received_date) AS dt FROM tap_keg_ledger
            UNION ALL
            SELECT MAX(SUBSTR(tapped_at, 1, 19)) AS dt FROM tap_keg_ledger
            UNION ALL
            SELECT MAX(SUBSTR(kicked_at, 1, 19)) AS dt FROM tap_keg_ledger
        );
        """
    )
    latest_inventory_date = cur.fetchone()[0]

    cur.execute("SELECT MAX(received_date) FROM keg_inventory_active;")
    latest_received_date = cur.fetchone()[0]

    cur.execute("SELECT MAX(SUBSTR(tapped_at, 1, 19)) FROM tap_keg_ledger;")
    latest_tapped_date = cur.fetchone()[0]

    return {
        "latest_keg_sales_date": latest_sales_date or "No sales imported yet",
        "last_sync_timestamp": last_sync_ts or "Never",
        "last_backup_source": last_backup_src or "None",
        "last_transaction_id": last_tx_id or 0,
        "latest_inventory_date": latest_inventory_date or "No inventory records",
        "latest_received_date": latest_received_date or "-",
        "latest_tapped_date": latest_tapped_date or "-",
        "data_start_date": (get_data_start(conn) or "")[:10],
    }


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PMB Inventory Manager</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNTYgMjU2Ij4gPGRlZnM+IDxsaW5lYXJHcmFkaWVudCBpZD0ic3RlZWwiIHgxPSIwIiB4Mj0iMSIgeTE9IjAiIHkyPSIwIj4gPHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjNmI3MjgwIi8+IDxzdG9wIG9mZnNldD0iMC4yMiIgc3RvcC1jb2xvcj0iI2QxZDVkYiIvPiA8c3RvcCBvZmZzZXQ9IjAuNDIiIHN0b3AtY29sb3I9IiNmOWZhZmIiLz4gPHN0b3Agb2Zmc2V0PSIwLjciIHN0b3AtY29sb3I9IiM5Y2EzYWYiLz4gPHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjNGI1NTYzIi8+IDwvbGluZWFyR3JhZGllbnQ+IDxsaW5lYXJHcmFkaWVudCBpZD0icmluZyIgeDE9IjAiIHgyPSIxIiB5MT0iMCIgeTI9IjAiPiA8c3RvcCBvZmZzZXQ9IjAiIHN0b3AtY29sb3I9IiM0YjU1NjMiLz4gPHN0b3Agb2Zmc2V0PSIwLjM1IiBzdG9wLWNvbG9yPSIjZTVlN2ViIi8+IDxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzM3NDE1MSIvPiA8L2xpbmVhckdyYWRpZW50PiA8L2RlZnM+IDxyZWN0IHg9IjExMCIgeT0iNiIgd2lkdGg9IjM2IiBoZWlnaHQ9IjIwIiByeD0iNCIgZmlsbD0iI2Q5NzcwNiIgc3Ryb2tlPSIjMWYyOTM3IiBzdHJva2Utd2lkdGg9IjUiLz4gPHJlY3QgeD0iNDYiIHk9IjIyIiB3aWR0aD0iMTY0IiBoZWlnaHQ9IjQ0IiByeD0iMTIiIGZpbGw9InVybCgjc3RlZWwpIiBzdHJva2U9IiMxZjI5MzciIHN0cm9rZS13aWR0aD0iNyIvPiA8cmVjdCB4PSI2NiIgeT0iMzQiIHdpZHRoPSI0MCIgaGVpZ2h0PSIxNiIgcng9IjgiIGZpbGw9IiMxZjI5MzciLz4gPHJlY3QgeD0iMTUwIiB5PSIzNCIgd2lkdGg9IjQwIiBoZWlnaHQ9IjE2IiByeD0iOCIgZmlsbD0iIzFmMjkzNyIvPiA8cGF0aCBkPSJNNTIgNjIgSDIwNCBRMjE2IDE0MCAyMDQgMjE4IEg1MiBRNDAgMTQwIDUyIDYyIFoiIGZpbGw9InVybCgjc3RlZWwpIiBzdHJva2U9IiMxZjI5MzciIHN0cm9rZS13aWR0aD0iNyIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIvPiA8cmVjdCB4PSIzOCIgeT0iMTA0IiB3aWR0aD0iMTgwIiBoZWlnaHQ9IjE4IiByeD0iOSIgZmlsbD0idXJsKCNyaW5nKSIgc3Ryb2tlPSIjMWYyOTM3IiBzdHJva2Utd2lkdGg9IjYiLz4gPHJlY3QgeD0iMzgiIHk9IjE1OCIgd2lkdGg9IjE4MCIgaGVpZ2h0PSIxOCIgcng9IjkiIGZpbGw9InVybCgjcmluZykiIHN0cm9rZT0iIzFmMjkzNyIgc3Ryb2tlLXdpZHRoPSI2Ii8+IDxyZWN0IHg9IjQ2IiB5PSIyMTIiIHdpZHRoPSIxNjQiIGhlaWdodD0iMzYiIHJ4PSIxMiIgZmlsbD0idXJsKCNzdGVlbCkiIHN0cm9rZT0iIzFmMjkzNyIgc3Ryb2tlLXdpZHRoPSI3Ii8+IDwvc3ZnPg==">
<style>
  :root {
    --bg-main: #0f172a;
    --bg-card: #1e293b;
    --border-color: #334155;
    --text-main: #f1f5f9;
    --text-muted: #94a3b8;
    --accent-amber: #fbbf24;
    --accent-emerald: #34d399;
    --accent-sky: #38bdf8;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body { background-color: var(--bg-main); color: var(--text-main); min-height: 100vh; padding-bottom: 2rem; }
  header { background-color: var(--bg-card); border-bottom: 1px solid var(--border-color); padding: 1.25rem 2rem; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 1rem; }
  h1 { font-size: 1.25rem; font-weight: bold; color: var(--accent-amber); }
  #level-form label.inl { display: flex; flex-wrap: wrap; align-items: center; gap: 0.35rem; font-size: 0.8rem; color: #cbd5e1; margin: 0.2rem 0; }
  .checkline { display: flex; gap: 0.5rem; align-items: flex-start; font-size: 0.8rem; color: #cbd5e1;
               background: #0b0f19; border: 1px solid var(--border-color); border-radius: 0.375rem; padding: 0.5rem 0.6rem; }
  .fresh-bad { color: #fca5a5; font-size: 0.72rem; font-weight: 600; margin-top: 0.15rem; }
  .fresh-risk { color: #fdba74; font-size: 0.72rem; font-weight: 500; margin-top: 0.15rem; }
  .size-box { background: #172554; border: 1px solid #3b82f6; color: #dbeafe; padding: 0.6rem 0.9rem; border-radius: 0.5rem;
              font-size: 0.82rem; margin-bottom: 0.75rem; }
  .size-box table { margin-top: 0.4rem; }
  .csv-row { display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem; font-size: 0.8rem; color: #94a3b8;
             background: #0b0f19; border: 1px solid var(--border-color); border-radius: 0.5rem; padding: 0.5rem 0.75rem; margin-bottom: 0.75rem; }
  .csv-row .hint { flex-basis: 100%; }
  .combo-list { position: fixed; z-index: 10000; background: #0f172a; border: 1px solid #475569; border-radius: 0.375rem;
                max-height: 16rem; overflow-y: auto; box-shadow: 0 10px 25px rgba(0,0,0,0.5); font-size: 0.85rem; }
  .combo-list div { padding: 0.35rem 0.6rem; cursor: pointer; color: #e2e8f0; white-space: nowrap; }
  .combo-list div small { color: #94a3b8; margin-left: 0.5rem; }
  .combo-list div.active { background: #1e40af; }
  .combo-list div:hover { background: #1e3a8a; }
  .mode-pill { display: inline-block; vertical-align: middle; margin-left: 0.6rem; padding: 0.15rem 0.65rem; border-radius: 9999px;
               font-size: 0.75rem; font-weight: 600; letter-spacing: 0.02em; cursor: help; }
  .mode-pill.hidden { display: none; }
  .mode-live { background: #052e16; border: 1px solid #16a34a; color: #86efac; }
  .mode-copy { background: #422006; border: 1px solid #d97706; color: #fde68a; }
  p.subtitle { font-size: 0.75rem; color: var(--text-muted); margin-top: 0.2rem; }
  .badges { display: flex; flex-wrap: wrap; gap: 0.75rem; margin-top: 0.5rem; font-size: 0.75rem; }
  .badge { background: #0b0f19; border: 1px solid var(--border-color); padding: 0.25rem 0.75rem; border-radius: 9999px; display: flex; align-items: center; gap: 0.5rem; }
  .dot-amber { width: 8px; height: 8px; border-radius: 50%; background: var(--accent-amber); }
  .dot-emerald { width: 8px; height: 8px; border-radius: 50%; background: var(--accent-emerald); }
  
  .header-actions { display: flex; flex-wrap: wrap; gap: 0.5rem; }
  button { cursor: pointer; font-weight: 600; padding: 0.5rem 1rem; border-radius: 0.5rem; border: none; font-size: 0.85rem; transition: background 0.15s; }
  .btn-emerald { background: #059669; color: white; } .btn-emerald:hover { background: #10b981; }
  .btn-amber { background: #f59e0b; color: #030712; } .btn-amber:hover { background: #fbbf24; }
  .btn-sky { background: #0284c7; color: white; } .btn-sky:hover { background: #0ea5e9; }
  .btn-indigo { background: #4f46e5; color: white; } .btn-indigo:hover { background: #6366f1; }
  .btn-slate { background: #334155; color: white; } .btn-slate:hover { background: #475569; }
  .btn-rose { background: #e11d48; color: white; } .btn-rose:hover { background: #f43f5e; }

  main { max-width: 80rem; margin: 2rem auto; padding: 0 1rem; display: flex; flex-direction: column; gap: 1.5rem; }
  .importer-bar { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 0.75rem; padding: 1rem 1.25rem; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem; }
  
  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; }
  .kpi-card { background: var(--bg-card); border: 1px solid var(--border-color); padding: 1rem; border-radius: 0.75rem; }
  .kpi-title { font-size: 0.75rem; color: var(--text-muted); }
  .kpi-value { font-size: 1.25rem; font-weight: bold; margin-top: 0.25rem; }

  .tabs { display: flex; flex-wrap: wrap; border-bottom: 1px solid var(--border-color); gap: 1.5rem; font-size: 0.9rem; font-weight: 500; }
  .tab-btn { background: none; border: none; color: var(--text-muted); padding-bottom: 0.75rem; border-bottom: 2px solid transparent; cursor: pointer; }
  .tab-btn.active { color: var(--accent-amber); border-bottom-color: var(--accent-amber); }

  .table-container { background: rgba(30, 41, 59, 0.7); border: 1px solid var(--border-color); border-radius: 0.75rem; padding: 1rem; overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; text-align: left; font-size: 0.8rem; }
  th { border-bottom: 1px solid var(--border-color); color: var(--text-muted); padding: 0.5rem; }
  td { border-bottom: 1px solid #1e293b; padding: 0.5rem; }
  tr:hover td { background: rgba(51, 65, 85, 0.3); }

  .modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: flex; align-items: center; justify-content: center; padding: 1rem; z-index: 50; }
  .modal-overlay.hidden { display: none; }
  .modal-box { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 0.75rem; max-width: 32rem; width: 100%; padding: 1.5rem; display: flex; flex-direction: column; gap: 1rem; }
  .modal-box h2 { font-size: 1.1rem; font-weight: bold; }
  input, select { background: #0f172a; border: 1px solid var(--border-color); color: white; padding: 0.5rem; border-radius: 0.375rem; width: 100%; font-size: 0.85rem; }
  label { font-size: 0.75rem; color: var(--text-muted); display: block; margin-bottom: 0.25rem; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; }
  .grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.75rem; }
  .banner { background: #064e3b; border: 1px solid #059669; color: #a7f3d0; padding: 0.75rem 1rem; border-radius: 0.5rem; font-size: 0.85rem; }
  .banner.hidden { display: none; }
  .banner.error { background: #4c0519; border-color: #e11d48; color: #fecdd3; }
  .btn-sm { font-size: 0.75rem; padding: 0.35rem 0.7rem; }
  .btn-xs { font-size: 0.7rem; padding: 0.2rem 0.45rem; }
  .modal-box { max-height: calc(100vh - 2rem); overflow-y: auto; }
  .modal-actions { display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.5rem; }
  .hint { font-size: 0.75rem; color: #94a3b8; line-height: 1.4; }
  .warn { background: #451a03; border: 1px solid #b45309; color: #fde68a; padding: 0.5rem 0.75rem; border-radius: 0.375rem; font-size: 0.75rem; line-height: 1.5; }
  .warn.hidden { display: none; }
  .bad { color: #f87171; font-weight: 600; }
  .pill { background: rgba(5, 150, 105, 0.3); color: #34d399; padding: 0.1rem 0.4rem; border-radius: 0.25rem; }
  .empty { padding: 1.5rem; text-align: center; color: #94a3b8; font-size: 0.85rem; }
  .toolbar { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; margin-bottom: 0.75rem; }
  /* The report in each tab scrolls in its own area so its parameter bar and column headings can stay pinned. */
  #tab-content { max-height: calc(100vh - 1.5rem); overflow: auto; padding-top: 0; }
  #tab-content > .toolbar { position: sticky; top: 0; z-index: 4; background: #1a2436; padding: 0.75rem 0 0.5rem; margin-bottom: 0.5rem;
                            box-shadow: 0 1px 0 var(--border-color); }
  #tab-content > :first-child:not(.toolbar) { margin-top: 1rem; }
  #tab-content thead th { position: sticky; top: var(--sticky-top, 0px); z-index: 3; background: #1a2436; }
  .kpi-sub { font-size: 0.7rem; color: #94a3b8; margin-top: 0.1rem; }
  .kpi-card.clickable { cursor: pointer; } .kpi-card.clickable:hover { background: #24324a; }
  .folder-row { padding: 0.5rem 0.75rem; font-size: 0.75rem; cursor: pointer; display: flex; justify-content: space-between; align-items: center; }
  .folder-row:hover { background: #1e293b; }
  .offline { background: #422006; border: 1px solid #d97706; color: #fde68a; padding: 0.75rem 1rem; border-radius: 0.5rem; font-size: 0.85rem; }
  .offline.hidden { display: none; }
  .hidden-form { display: none; }
  .panel { border: 1px solid var(--border-color); border-radius: 0.5rem; padding: 0.75rem; }
  .panel-title { font-weight: 700; font-size: 0.85rem; margin-bottom: 0.25rem; }
  ol.steps { padding-left: 1.2rem; display: flex; flex-direction: column; gap: 0.3rem; }
  code { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.75rem; background: #0b1220; padding: 0.05rem 0.3rem; border-radius: 0.25rem; color: #fcd34d; }
  tr.hl-pct td { background: rgba(225, 29, 72, 0.16); }
  tr.hl-pct td:first-child { box-shadow: inset 4px 0 0 #f43f5e; }
  tr.hl-days td { background: rgba(245, 158, 11, 0.14); }
  tr.hl-days td:first-child { box-shadow: inset 4px 0 0 #f59e0b; }
  .warn-text { color: #fbbf24; font-weight: 600; }
  .filter-bar { display: flex; justify-content: space-between; align-items: center; gap: 0.75rem; flex-wrap: wrap;
                background: #0c4a6e; border: 1px solid #0284c7; color: #e0f2fe; padding: 0.5rem 0.75rem;
                border-radius: 0.5rem; font-size: 0.85rem; margin-bottom: 0.5rem; }
  .alert-bar { background: #0b1220; border: 1px solid var(--border-color); border-radius: 0.5rem; padding: 0.5rem 0.75rem; }
  .alert-bar label.inl { display: inline-flex; align-items: center; gap: 0.35rem; margin: 0; font-size: 0.8rem; color: #cbd5e1; }
  .alert-bar input[type=number], .alert-bar input[type=text] { width: 4.5rem; padding: 0.25rem 0.4rem; }
  .legend { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
  .legend.pct { background: #f43f5e; } .legend.days { background: #f59e0b; }
  .pending { background: rgba(56,189,248,0.15); color: #7dd3fc; padding: 0.05rem 0.4rem; border-radius: 0.25rem; font-family: system-ui; font-size: 0.7rem; }
  .linkbtn { text-decoration: none; display: inline-block; border-radius: 0.5rem; font-weight: 600; }
  tr.cat-row td { background: rgba(251,191,36,0.12); color: #fcd34d; font-weight: 700; }
  tr.sub-row td { font-weight: 700; border-top: 1px solid var(--border-color); background: rgba(51,65,85,0.35); }
  tr.flagged td { background: rgba(225,29,72,0.07); }
  h3.sec { font-size: 0.85rem; color: #e2e8f0; margin: 0.25rem 0 0.5rem; }
  .plan-card { background: #0b0f19; border: 1px solid var(--border-color); border-radius: 0.5rem; padding: 0.75rem 1rem; margin-bottom: 0.75rem; }
  .plan-card h3 { font-size: 0.95rem; color: #fcd34d; margin: 0 0 0.4rem; }
  .plan-card ul { margin: 0; padding-left: 1.1rem; font-size: 0.85rem; line-height: 1.45; color: #e2e8f0; }
  .plan-card li { margin-bottom: 0.3rem; }
  details.plan-more { margin-bottom: 0.75rem; }
  details.plan-more summary { cursor: pointer; color: #93c5fd; font-size: 0.85rem; margin-bottom: 0.4rem; }
  .bar { display: inline-block; height: 0.55rem; background: #f59e0b; border-radius: 2px; vertical-align: middle; }
  input[type="datetime-local"], input[type="date"] { color-scheme: dark; }
  input, select { min-width: 0; }
  @media (max-width: 640px) { .grid-3 { grid-template-columns: 1fr 1fr; } header { padding: 1rem; } }
</style>
</head>
<body>
  <header>
    <div>
      <h1>PMB Inventory Manager (v1.0.2) <span id="mode-pill" class="mode-pill hidden"></span></h1>
      <p class="subtitle">Cooler kegs, tap swaps, cost/oz &amp; daily velocity from PourMyBev backups</p>
      <div class="badges">
        <div class="badge">
          <span class="dot-amber"></span>
          <span style="color: #94a3b8;">Latest Keg / Sales Data:</span>
          <span id="badge-keg-data-date" style="font-weight: bold; color: #fcd34d;">Loading...</span>
          <span id="badge-backup-source" style="color: #64748b;"></span>
        </div>
        <div class="badge">
          <span class="dot-emerald"></span>
          <span style="color: #94a3b8;">Latest Inventory Update:</span>
          <span id="badge-inventory-date" style="font-weight: bold; color: #6ee7b7;">Loading...</span>
        </div>
      </div>
    </div>
    <div class="header-actions">
      <button onclick="openReceiveModal()" class="btn-emerald">+ Receive Keg Delivery</button>
      <button onclick="openLotModal(null)" class="btn-emerald">+ Receive Bottles</button>
      <button onclick="openSwapModal()" class="btn-amber">&#x21C4; Tap / Swap Keg (1-30)</button>
      <button onclick="openExportModal()" class="btn-sky">&#x1F4C1; Browse &amp; Export CSVs</button>
      <button onclick="openBackupModal()" class="btn-slate">&#x1F4BE; Backup / Offline Copy</button>
      <button onclick="openSettingsModal()" class="btn-slate">&#x2699; Settings</button>
      <button onclick="openPowerModal()" class="btn-slate" title="Restart or stop the PMB Inventory Manager">&#x23FB; Stop / Restart</button>
      <button onclick="window.open('/guide.pdf', '_blank')" class="btn-sky" title="Open the user guide (PDF) in a new tab">&#x2753; Help / Guide</button>
    </div>
  </header>

  <main>
    <div id="offline-banner" class="offline hidden"></div>
    <div class="importer-bar">
      <div>
        <div style="font-size: 0.8rem; font-weight: 600; color: #fcd34d;">Incremental Backup File Importer</div>
        <div style="font-size: 0.75rem; color: #94a3b8;" id="sync-subtext">Last Synced: Never</div>
      </div>
      <form onsubmit="submitPurge(event)" style="display: flex; align-items: center; gap: 0.5rem;" title="Drop pours and kicked kegs older than this date; future imports skip them">
        <label for="data-start-input" style="margin:0; white-space:nowrap;">Data starts on</label>
        <input id="data-start-input" type="date" required style="width:auto; font-size:0.75rem;">
        <button type="submit" class="btn-rose btn-sm">Purge Older Data</button>
      </form>
      <form id="server-import-form" onsubmit="submitServerImport(event)" class="hidden-form" style="align-items: center; gap: 0.5rem;" title="Backups (zips and backup folders) found in the PourMyBev backup folder on this machine">
        <select id="server-backup-select" style="width:auto; max-width:18rem; font-size:0.75rem;"></select>
        <button type="submit" class="btn-indigo" id="server-import-btn">Import from POS folder</button>
      </form>
      <form onsubmit="submitFileUpload(event)" style="display: flex; align-items: center; gap: 0.5rem;">
        <input id="backup-file-input" type="file" accept=".zip,.sqlite3,.db" required style="font-size: 0.75rem; background: #0f172a; padding: 0.25rem;">
        <button type="submit" class="btn-indigo" id="upload-btn">Import Selected File</button>
      </form>
      <div style="display: flex; align-items: center; gap: 0.5rem;" title="PourMyBev writes each backup as a folder of .sqlite3 files: pick that folder">
        <input id="backup-folder-input" type="file" webkitdirectory directory multiple style="display:none;" onchange="submitFolderUpload(this)">
        <button type="button" class="btn-indigo" id="folder-btn" onclick="document.getElementById('backup-folder-input').click()">&#x1F4C1; Import Folder&hellip;</button>
      </div>
    </div>

    <div id="status-banner" class="banner hidden"></div>

    <div id="kpi-cards" class="kpi-grid"></div>

    <div class="tabs">
      <button onclick="switchTab('taps')" id="tab-btn-taps" class="tab-btn active">Live 30-Tap Wall</button>
      <button onclick="switchTab('cooler')" id="tab-btn-cooler" class="tab-btn">Cooler Inventory (IN_COOLER)</button>
      <button onclick="switchTab('ledger')" id="tab-btn-ledger" class="tab-btn">Keg Ledger (edit history)</button>
      <button onclick="switchTab('unassigned')" id="tab-btn-unassigned" class="tab-btn">Unassigned Pours</button>
      <button onclick="switchTab('daily')" id="tab-btn-daily" class="tab-btn">Daily Sales Summary</button>
      <button onclick="switchTab('archive')" id="tab-btn-archive" class="tab-btn">Kicked Keg Archive</button>
      <button onclick="switchTab('eom')" id="tab-btn-eom" class="tab-btn">Month-End (EOM)</button>
      <button onclick="switchTab('cards')" id="tab-btn-cards" class="tab-btn">Cards by Day</button>
      <button onclick="switchTab('planning')" id="tab-btn-planning" class="tab-btn">Planning</button>
      <button onclick="switchTab('log')" id="tab-btn-log" class="tab-btn">Edit Log</button>
    </div>

    <div id="tab-content" class="table-container">Loading data...</div>
  </main>

  <datalist id="plu-list"></datalist>
  <datalist id="distributor-list"></datalist>
  <datalist id="size-list">
    <option value="1984">1/2 bbl</option><option value="992">1/4 bbl</option><option value="660">1/6 bbl</option>
    <option value="640">5 gal</option><option value="354">Liquor (354)</option><option value="330">330</option><option value="237">237</option>
  </datalist>

  <!-- Receive Keg Modal -->
  <div id="receive-modal" class="modal-overlay hidden">
    <div class="modal-box">
      <h2 style="color: #34d399;">Receive New Keg(s) into Cooler</h2>
      <div class="csv-row">
        <span>Many kegs? Fill in the delivery template and import it:</span>
        <a href="/api/delivery_template.csv" class="btn-slate btn-sm linkbtn">&#x2B07; CSV template</a>
        <button type="button" class="btn-emerald btn-sm" onclick="document.getElementById('delivery-csv-file').click()">&#x2B06; Import a delivery CSV&hellip;</button>
        <input type="file" id="delivery-csv-file" accept=".csv,text/csv" style="display:none" onchange="importDeliveryCsv(this)">
        <div class="hint" id="delivery-folder-hint"></div>
      </div>
      <form id="receive-form" onsubmit="submitReceive(event)" style="display: flex; flex-direction: column; gap: 0.75rem;">
        <div class="grid-2">
          <div><label>PLU (leave blank if not in PourMyBev yet)</label><input name="plu" list="plu-list" placeholder="blank = PLU pending" onchange="fillFromPlu(this.form, {plu:'plu', name:'name', vendor:'vendor', category:'category', retail:'retail_oz', distributor:'distributor'})"></div>
          <div><label>Quantity</label><input name="qty" type="number" value="1" min="1" required></div>
        </div>
        <div><label>Beverage Name</label><input name="name" required placeholder="e.g. Coors Light"></div>
        <div class="grid-3">
          <div><label>Category</label>
            <select name="category"><option>Beer</option><option>Wine</option><option>Liquor</option><option>Non-Alcoholic</option></select>
          </div>
          <div><label>Brewery</label><input name="vendor" placeholder="filled from PLU"></div>
          <div><label>Vendor (distributor)</label><input name="distributor" list="distributor-list" placeholder="distributor"></div>
        </div>
        <div class="grid-3">
          <div><label>Size (oz)</label><input name="size_oz" type="number" step="any" min="1" list="size-list" value="1984" required></div>
          <div><label>Keg Cost ($)</label><input name="cost" type="number" step="0.01" min="0" required placeholder="144.00"></div>
          <div><label>Retail $/oz</label><input name="retail_oz" type="number" step="0.0001" placeholder="0.3750"></div>
        </div>
        <div class="grid-2">
          <div><label>Received Date</label><input name="received_date" type="date" required></div>
          <div><label>Notes</label><input name="notes" placeholder="invoice #, etc."></div>
        </div>
        <div style="display: flex; justify-content: flex-end; gap: 0.5rem; margin-top: 0.5rem;">
          <button type="button" onclick="closeModals()" class="btn-slate">Cancel</button>
          <button type="submit" class="btn-emerald">Save to Cooler</button>
        </div>
      </form>
    </div>
  </div>

  <!-- Edit Cooler Keg Modal -->
  <div id="edit-modal" class="modal-overlay hidden">
    <div class="modal-box">
      <h2 style="color: #38bdf8;">Edit Cooler Keg <span id="edit-title-id"></span></h2>
      <form id="edit-form" onsubmit="submitEdit(event)" style="display: flex; flex-direction: column; gap: 0.75rem;">
        <input type="hidden" name="keg_id" id="edit-keg-id">
        <div class="grid-2">
          <div><label>PLU (blank = pending)</label><input name="plu" id="edit-plu" list="plu-list" placeholder="pending" onchange="fillFromPlu(this.form, {plu:'plu', name:'name', vendor:'vendor', category:'category', retail:'retail_oz', distributor:'distributor'})"></div>
          <div><label>Size (oz)</label><input name="size_oz" id="edit-size-oz" type="number" step="any" min="1" list="size-list" required></div>
        </div>
        <div><label>Beverage Name</label><input name="name" id="edit-name" required></div>
        <div class="grid-3">
          <div><label>Category</label>
            <select name="category" id="edit-category"><option>Beer</option><option>Wine</option><option>Liquor</option><option>Non-Alcoholic</option></select>
          </div>
          <div><label>Brewery</label><input name="vendor" id="edit-vendor"></div>
          <div><label>Vendor (distributor)</label><input name="distributor" id="edit-distributor" list="distributor-list"></div>
        </div>
        <div class="grid-2">
          <div><label>Keg Cost ($)</label><input name="cost" id="edit-cost" type="number" step="0.01" min="0" required></div>
          <div><label>Retail $/oz</label><input name="retail_oz" id="edit-retail" type="number" step="0.0001"></div>
        </div>
        <div class="grid-2">
          <div><label>Received Date</label><input name="received_date" id="edit-received-date" type="date" required></div>
          <div><label>Notes</label><input name="notes" id="edit-notes"></div>
        </div>
        <div class="modal-actions">
          <button type="button" onclick="deleteCurrentCoolerKeg()" class="btn-rose btn-sm">Delete / Void Keg</button>
          <div style="display: flex; gap: 0.5rem;">
            <button type="button" onclick="closeModals()" class="btn-slate">Cancel</button>
            <button type="submit" class="btn-sky">Update Keg</button>
          </div>
        </div>
      </form>
    </div>
  </div>

  <!-- Ledger Keg (on tap / historical) Modal -->
  <div id="keg-modal" class="modal-overlay hidden">
    <div class="modal-box" style="max-width: 40rem;">
      <h2 style="color: #fbbf24;" id="keg-modal-title">Edit Keg</h2>
      <p class="hint" id="keg-modal-hint"></p>
      <form id="keg-form" onsubmit="submitKegForm(event)" style="display: flex; flex-direction: column; gap: 0.75rem;">
        <input type="hidden" name="keg_id">
        <div id="keg-cooler-row" class="panel" style="display:none;">
          <label for="keg-cooler-select" style="font-weight:600; color:#e2e8f0; font-size:0.8rem;">Use a keg from the cooler (optional)</label>
          <select id="keg-cooler-select" name="cooler_keg_id" onchange="fillFromCoolerKeg()"></select>
          <p class="hint" id="keg-cooler-note" style="margin-top:0.35rem;">Pick the received keg this was, and its cost, size, vendor and received date are filled in below. When you save, it leaves the cooler and keeps its keg number.</p>
        </div>
        <div class="grid-3">
          <div><label>Tap</label><select name="tap_number" required onchange="updateKegWarnings()"></select></div>
          <div><label>PLU</label><input name="plu" list="plu-list" placeholder="pending" onchange="fillFromPlu(this.form, {plu:'plu', name:'beverage_name', vendor:'vendor', category:'category', retail:'retail_per_oz', distributor:'distributor'}); updateKegWarnings()"></div>
          <div><label>Category</label>
            <select name="category"><option>Beer</option><option>Wine</option><option>Liquor</option><option>Non-Alcoholic</option></select>
          </div>
        </div>
        <div class="grid-3">
          <div><label>Beverage Name</label><input name="beverage_name" required></div>
          <div><label>Brewery</label><input name="vendor"></div>
          <div><label>Vendor (distributor)</label><input name="distributor" list="distributor-list"></div>
        </div>
        <div class="grid-3">
          <div><label>Size (oz)</label><input name="size_oz" type="number" step="any" min="1" list="size-list" required oninput="updateKegWarnings()"></div>
          <div><label>Keg Cost ($)</label><input name="keg_cost" type="number" step="0.01" min="0" required oninput="updateKegWarnings()"></div>
          <div><label>Retail $/oz</label><input name="retail_per_oz" type="number" step="0.0001"></div>
        </div>
        <div class="grid-3">
          <div><label>Received Date</label><input name="received_date" type="date"></div>
          <div><label>Tapped At</label><input name="tapped_at" type="datetime-local" step="1" required onchange="updateKegWarnings()"></div>
          <div><label>Kicked At <a href="#" onclick="clearKicked(event)" style="color:#38bdf8">(still on tap)</a></label><input name="kicked_at" type="datetime-local" step="1" onchange="updateKegWarnings()"></div>
        </div>
        <div><label>Notes</label><input name="notes"></div>
        <label id="keg-shift-row" style="display:flex; gap:0.5rem; align-items:center; font-size:0.8rem; color:#cbd5e1;">
          <input type="checkbox" name="shift_neighbors" checked style="width:auto;">
          When I move the tapped/kicked time, move the adjoining keg on this tap with it
        </label>
        <label id="keg-split-row" style="display:flex; gap:0.5rem; align-items:flex-start; font-size:0.8rem; color:#cbd5e1;">
          <input type="checkbox" name="split_by_size" style="width:auto; margin-top:0.15rem;">
          <span>This run was several kegs — split it automatically into one keg per <i>Size (oz)</i> of pours
          (same cost for each; marked as estimates in notes)</span>
        </label>
        <div id="keg-topup-row" class="panel" style="display:none;">
          <div class="panel-title" style="font-size:0.8rem;">Top up from bottles</div>
          <div style="display:flex; gap:0.5rem; align-items:center; flex-wrap:wrap;">
            <label style="margin:0;">Bottles added</label><input id="topup-bottles" type="number" step="any" min="0.1" style="width:6rem;">
            <button type="button" class="btn-sky btn-sm" onclick="topUpKeg()">Add to this keg</button>
            <span class="hint" id="topup-stock"></span>
          </div>
          <p class="hint" style="margin-top:0.3rem;">Adds the bottles' ounces and cost to this keg and takes them out of bottle stock. Don't re-tap PourMyBev for a top-up.</p>
        </div>
        <div id="keg-credit-row" class="panel" style="display:none;">
          <div class="panel-title" style="font-size:0.8rem;">Credit from the distributor</div>
          <div style="display:flex; gap:0.5rem; align-items:center; flex-wrap:wrap;">
            <label style="margin:0;">Credit ($)</label><input id="credit-amount" type="number" step="0.01" min="0" style="width:7rem;">
            <label style="margin:0;">Credit date</label><input id="credit-date" type="date" style="width:auto;">
            <input id="credit-note" placeholder="credit memo #, reason" style="flex:1; min-width:10rem;">
            <button type="button" class="btn-sky btn-sm" onclick="saveKegCredit()">Save credit</button>
          </div>
          <p class="hint" style="margin-top:0.3rem;">For a bad keg the distributor credits back. Counts in the month of the credit date on Month-End (Credits column): it lowers that month's book usage and unaccounted. The keg cost stays as invoiced. Set 0 to remove it.</p>
        </div>
        <div id="keg-move-row" class="panel" style="display:none;">
          <div class="panel-title" style="font-size:0.8rem;">Moved between taps</div>
          <div id="keg-move-list" class="hint"></div>
          <div style="display:flex; gap:0.5rem; margin-top:0.4rem; flex-wrap:wrap;">
            <button type="button" class="btn-slate btn-sm" id="keg-undo-move-btn" onclick="undoMoveKeg()">&#x21A9; Undo last move</button>
          </div>
        </div>
        <div id="keg-merge-row" class="panel" style="display:none;">
          <div class="panel-title" style="font-size:0.8rem;">Is this really a keg from the cooler?</div>
          <p class="hint">If the import put this keg on tap but the real one was in the cooler (for example its name didn't match), pick it here. Its cost, size, vendor and received date are copied onto this keg and it is removed from the cooler.</p>
          <div style="display:flex; gap:0.5rem; margin-top:0.4rem;">
            <select id="keg-merge-select" style="flex:1;"></select>
            <button type="button" class="btn-sky btn-sm" onclick="mergeCoolerKeg()">Use this cooler keg</button>
          </div>
        </div>
        <div id="keg-off-row" style="display:none;"><label>Came off because</label>
          <div style="display:flex; gap:0.5rem; flex-wrap:wrap;">
            <select id="keg-off-reason" style="flex:1; min-width:16rem;" onchange="saveKickReason()"><option value="empty">Empty (normal)</option><option value="ran_dry">Ran dry early - it held less than its size (no waste)</option><option value="bad">Bad keg - distributor credit expected</option><option value="stale">Old / stale - spoiled</option><option value="other">Other</option></select>
            <input id="keg-off-note" placeholder="note (optional)" style="flex:1; min-width:10rem;" onchange="saveKickReason()">
          </div>
          <div class="hint">Saved as soon as you change it. "Ran dry early" here only records the reason; use the Ran dry early button to set the size.</div>
        </div>
        <div id="keg-calc" class="hint"></div>
        <div id="keg-warnings" class="warn hidden"></div>
        <div class="modal-actions">
          <div style="display:flex; gap:0.5rem; flex-wrap:wrap;">
            <button type="button" id="keg-delete-btn" onclick="deleteLedgerKeg()" class="btn-rose btn-sm">Delete Keg</button>
            <button type="button" id="keg-untap-btn" onclick="untapLedgerKeg()" class="btn-slate btn-sm">&#x21A9; Undo Tap (back to cooler)</button>
            <button type="button" id="keg-move-btn" onclick="openMoveModal(Number(document.getElementById('keg-form').elements.keg_id.value))" class="btn-slate btn-sm">&#x21C6; Move to another tap</button>
            <button type="button" id="keg-dry-btn" onclick="kegRanDry(Number(document.getElementById('keg-form').elements.keg_id.value))" class="btn-slate btn-sm" title="It came off empty before its recorded size: it held less, no waste">Ran dry early: size = poured</button>
          </div>
          <div style="display: flex; gap: 0.5rem;">
            <button type="button" onclick="closeModals()" class="btn-slate">Cancel</button>
            <button type="submit" class="btn-amber" id="keg-save-btn">Save Keg</button>
          </div>
        </div>
      </form>
    </div>
  </div>

  <!-- v48: PMB level helper -->
  <div id="level-modal" class="modal-overlay hidden">
    <div class="modal-box" style="max-width: 34rem;">
      <h2 style="color: #38bdf8;">PMB level helper</h2>
      <p class="hint" id="level-title"></p>
      <p class="hint" id="level-facts"></p>
      <form id="level-form" onsubmit="levelApply(event)" oninput="levelCalc()" style="display:flex; flex-direction:column; gap:0.6rem;">
        <div><label>Ounces used so far</label>
          <label class="inl"><input type="radio" name="used_from" value="kim" checked style="width:auto;"> from PMB Inventory Manager:
            <input name="used_kim" type="number" step="any" style="width:6rem;"> oz (most accurate)</label>
          <label class="inl"><input type="radio" name="used_from" value="pmb" style="width:auto;"> from the PMB screen: capacity
            <input name="old_cap" type="number" step="any" style="width:5.5rem;"> oz at
            <input name="old_pct" type="number" step="any" style="width:4.5rem;"> % left</label>
        </div>
        <div><label>New capacity to set on the PMB Wall (oz)</label><input name="new_cap" type="number" step="any" list="size-list"></div>
        <div id="level-result" class="checkline" style="display:block;"></div>
        <label class="inl"><input type="checkbox" name="also_size" style="width:auto;"> Also set this keg's size in PMB Inventory Manager to the new capacity (its cost per ounce changes)</label>
        <div class="modal-actions"><span></span><div style="display:flex; gap:0.5rem;">
          <button type="button" class="btn-slate" onclick="closeModals()">Close</button>
          <button type="submit" class="btn-sky">Done</button></div></div>
      </form>
    </div>
  </div>

  <!-- Move Keg Modal -->
  <div id="move-modal" class="modal-overlay hidden">
    <div class="modal-box">
      <h2 style="color: #fbbf24;">Move Keg to Another Tap</h2>
      <p class="hint">Same keg: its cost, size and what has been poured so far go with it, and its pours on both taps count against it. In PourMyBev, assign the beer to the new line with Configure Valves (don't use Change Keg).</p>
      <form id="move-form" onsubmit="submitMove(event)" style="display: flex; flex-direction: column; gap: 0.75rem;">
        <input type="hidden" name="keg_id">
        <div class="panel" id="move-keg-desc" style="font-size:0.85rem;"></div>
        <div><label>Move to tap</label><select name="to_tap" id="move-to" onchange="syncMoveOther()" required></select></div>
        <div id="move-other-row" style="display:none;"><label id="move-other-label"></label>
          <select name="other" id="move-other"></select>
        </div>
        <div><label>Moved at (local time)</label><input name="moved_at" type="datetime-local" step="1" required></div>
        <div style="display: flex; justify-content: flex-end; gap: 0.5rem; margin-top: 0.5rem;">
          <button type="button" onclick="closeModals()" class="btn-slate">Cancel</button>
          <button type="submit" class="btn-amber" style="color: #030712;">Move Keg</button>
        </div>
      </form>
    </div>
  </div>

  <!-- Swap Keg Modal -->
  <div id="swap-modal" class="modal-overlay hidden">
    <div class="modal-box">
      <h2 style="color: #fbbf24;">Tap / Swap Keg on Line 1–30</h2>
      <p class="hint">Closes the outgoing keg on that tap and starts tracking sales against the new cooler keg's cost/oz. Made a mistake? Edit the keg on the tap wall and use "Undo Tap".</p>
      <form id="swap-form" onsubmit="submitSwap(event)" style="display: flex; flex-direction: column; gap: 0.75rem;">
        <div><label>Select Tap Number (1–30)</label>
          <select id="swap-tap-select" name="tap_number" required></select>
        </div>
        <div><label>Select Replacement Keg from Cooler (IN_COOLER)</label>
          <select id="swap-keg-select" name="keg_id" required></select>
        </div>
        <div id="swap-plu-row" style="display:none;"><label>PLU — this keg's PLU is pending. Enter it if the product is already set up in PourMyBev; otherwise leave blank and the next import fills it in.</label>
          <input id="swap-plu" name="plu" list="plu-list" placeholder="blank = fill in from the next import">
        </div>
        <div><label>Tapped Timestamp (local time)</label>
          <input id="swap-timestamp" name="tapped_at" type="datetime-local" step="1" required>
        </div>
        <div id="swap-off-row" class="checkline" style="display:none; flex-direction:column;">
          <label id="swap-off-label" style="margin:0;">Why is the keg coming off?</label>
          <div style="display:flex; gap:0.5rem; flex-wrap:wrap;">
            <select name="kick_reason" id="swap-reason" style="flex:1; min-width:16rem;"><option value="empty">Empty (normal)</option><option value="ran_dry">Ran dry early - it held less than its size (no waste)</option><option value="bad">Bad keg - distributor credit expected</option><option value="stale">Old / stale - spoiled</option><option value="other">Other</option></select>
            <input name="kick_note" id="swap-note" placeholder="note (optional)" style="flex:1; min-width:10rem;">
          </div>
          <div id="swap-reason-hint" class="hint"></div>
        </div>
        <div style="display: flex; justify-content: flex-end; gap: 0.5rem; margin-top: 0.5rem;">
          <button type="button" onclick="closeModals()" class="btn-slate">Cancel</button>
          <button type="submit" class="btn-amber" style="color: #030712;">Confirm Keg Swap</button>
        </div>
      </form>
    </div>
  </div>

  <!-- Bottle lot Modal (receive / edit / adjust) -->
  <div id="bottle-modal" class="modal-overlay hidden">
    <div class="modal-box" style="max-width: 38rem;">
      <h2 style="color: #34d399;" id="bottle-modal-title">Receive Bottles</h2>
      <p class="hint">Bottles that are poured into a custom keg (e.g. a margarita mix). They stay in stock as bottles until you use <b>Fill keg from bottles</b>.</p>
      <form id="bottle-form" onsubmit="submitLot(event)" style="display:flex; flex-direction:column; gap:0.75rem;">
        <input type="hidden" name="lot_id">
        <div class="grid-2">
          <div><label>PLU (the product's PourMyBev PLU, if it has one)</label><input name="plu" list="plu-list" placeholder="e.g. 529"
               onchange="fillFromPlu(this.form, {plu:'plu', name:'beverage_name', vendor:'vendor', distributor:'distributor'})"></div>
          <div><label>Product</label><input name="beverage_name" required placeholder="Frozen Margarita Mix"></div>
        </div>
        <div class="grid-3">
          <div><label>Category</label>
            <select name="category"><option>Liquor</option><option>Wine</option><option>Beer</option><option>Non-Alcoholic</option></select></div>
          <div><label>Brand</label><input name="vendor" placeholder="brand"></div>
          <div><label>Vendor (distributor)</label><input name="distributor" list="distributor-list" placeholder="distributor"></div>
        </div>
        <div class="grid-3">
          <div><label>Bottle size</label>
            <select name="bottle_size" onchange="lotSizeChanged()">
              <option value="59.2">1.75 L (59.2 oz)</option><option value="33.8">1 L (33.8 oz)</option>
              <option value="25.4">750 mL (25.4 oz)</option><option value="12.7">375 mL (12.7 oz)</option><option value="">Other…</option>
            </select></div>
          <div><label>Ounces per bottle</label><input name="bottle_oz" type="number" step="any" min="0.1" required oninput="lotCalc()"></div>
          <div><label>Bottles</label><input name="qty_received" type="number" step="any" min="0.1" value="1" required oninput="lotCalc()"></div>
        </div>
        <div class="grid-3">
          <div><label>Cost per bottle ($)</label><input name="bottle_cost" type="number" step="0.01" min="0" required oninput="lotCalc()"></div>
          <div><label>Received</label><input name="received_date" type="date" required></div>
          <div><label>Notes</label><input name="notes" placeholder="invoice #"></div>
        </div>
        <div class="hint" id="lot-calc"></div>
        <div id="lot-adjust-row" class="panel" style="display:none;">
          <div class="panel-title" style="font-size:0.8rem;">Count correction / broken bottle</div>
          <div style="display:flex; gap:0.5rem; align-items:center; flex-wrap:wrap;">
            <label style="margin:0;">Bottles really left</label><input id="lot-left" type="number" step="any" min="0" style="width:6rem;">
            <input id="lot-reason" placeholder="reason (broken, recount…)" style="flex:1; min-width:10rem;">
            <button type="button" class="btn-amber btn-sm" onclick="adjustLot()">Save count</button>
          </div>
          <p class="hint" style="margin-top:0.3rem;">Bottles removed this way show as Unaccounted on the bottle line of that month's Month-End report.</p>
        </div>
        <div class="modal-actions">
          <button type="button" id="lot-delete-btn" class="btn-rose btn-sm" onclick="deleteLot()">Delete lot</button>
          <div style="display:flex; gap:0.5rem;">
            <button type="button" onclick="closeModals()" class="btn-slate">Cancel</button>
            <button type="submit" class="btn-emerald" id="lot-save-btn">Save bottles</button>
          </div>
        </div>
      </form>
    </div>
  </div>

  <!-- Fill keg from bottles Modal -->
  <div id="fill-modal" class="modal-overlay hidden">
    <div class="modal-box" style="max-width: 36rem;">
      <h2 style="color: #fbbf24;">Fill keg from bottles</h2>
      <p class="hint">Creates the keg with the bottles' ounces and cost (oldest bottles first) and takes them out of bottle stock. Then re-tap the line in PourMyBev; the next import puts this keg on tap.</p>
      <form id="fill-form" onsubmit="submitFill(event)" style="display:flex; flex-direction:column; gap:0.75rem;">
        <div><label>Product</label><select name="product" required onchange="fillCalc()"></select></div>
        <div class="grid-3">
          <div><label>Bottles poured in</label><input name="bottles" type="number" step="any" min="0.1" required oninput="fillCalc()"></div>
          <div><label>Filled at</label><input name="filled_at" type="datetime-local" step="1" required></div>
          <div><label>Notes</label><input name="notes"></div>
        </div>
        <div class="hint" id="fill-calc"></div>
        <label style="display:flex; gap:0.5rem; align-items:center; font-size:0.8rem; color:#cbd5e1;">
          <input type="checkbox" name="tap_now" style="width:auto;" onchange="document.getElementById('fill-tap-row').style.display=this.checked?'':'none'">
          Put it on a tap now instead (only if PourMyBev won't be re-tapped)
        </label>
        <div id="fill-tap-row" style="display:none;"><label>Tap</label><select name="tap_number"></select></div>
        <div class="modal-actions">
          <span></span>
          <div style="display:flex; gap:0.5rem;">
            <button type="button" onclick="closeModals()" class="btn-slate">Cancel</button>
            <button type="submit" class="btn-amber">Fill keg</button>
          </div>
        </div>
      </form>
    </div>
  </div>

  <!-- Settings Modal -->
  <div id="settings-modal" class="modal-overlay hidden">
    <div class="modal-box" style="max-width: 44rem;">
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <h2 style="color: #e2e8f0;">&#x2699; Settings — $0 pours &amp; happy hours</h2>
        <button onclick="closeModals()" class="btn-slate" style="padding: 0.25rem 0.5rem;">&#x2715;</button>
      </div>
      <div class="panel">
        <div class="panel-title">Updates</div>
        <div id="upd-info" class="hint"></div>
        <label id="upd-auto-row" style="display:flex; gap:0.5rem; align-items:flex-start; font-size:0.8rem; color:#cbd5e1; margin-top:0.35rem;">
          <input type="checkbox" id="upd-auto" style="width:auto; margin-top:0.15rem;" onchange="saveUpdateAuto(this.checked)">
          <span>Install new versions automatically overnight (at <span id="upd-at"></span>, after the nightly import). A copy of the database is saved first, and if a new version does not start, the previous one is put back.</span>
        </label>
        <div style="display:flex; gap:0.5rem; margin-top:0.4rem; flex-wrap:wrap;">
          <button type="button" class="btn-slate btn-sm" onclick="checkUpdate()">Check for a new version</button>
          <button type="button" class="btn-emerald btn-sm" id="upd-install" style="display:none;" onclick="installUpdate()">Install now</button>
        </div>
        <div id="upd-result" class="hint" style="margin-top:0.35rem; white-space:pre-wrap;"></div>
      </div>
      <div class="panel">
        <div class="panel-title">Line cleaning</div>
        <label style="display:flex; gap:0.5rem; align-items:flex-start; font-size:0.8rem; color:#cbd5e1; margin-top:0.25rem;">
          <input type="checkbox" id="set-cleaning-waste" style="width:auto; margin-top:0.15rem;">
          <span>Count cleaning-card pours as beer taken from the keg (waste). Leave off if what runs through the meters while cleaning is cleaner or water.</span>
        </label>
        <div style="display:flex; gap:0.5rem; align-items:center; font-size:0.8rem; color:#cbd5e1; margin-top:0.5rem; flex-wrap:wrap;">
          <label for="set-cleaning-loss" style="margin:0;">Beer lost per line each time it's cleaned (oz)</label>
          <input id="set-cleaning-loss" type="number" min="0" max="64" step="0.5" style="width:5rem;">
        </div>
        <p class="hint" style="margin-top:0.25rem;">Used while the box above is off: the beer sitting in the line before it's flushed, plus what's poured to re-prime it afterwards. Each day a cleaning card pours on a line counts as one cleaning; that much beer comes off the keg on that line and shows as cleaning waste on Month-End. 0 = off.</p>
        <p class="hint" id="set-cleaning-note" style="margin-top:0.35rem;"></p>
      </div>
      <div class="panel">
        <div class="panel-title">Card types — what a $0 pour means</div>
        <p class="hint">Any pour that was charged is a paid pour. A $0 pour counts as a <b>comp</b> (staff, admin, free — beer given away) or <b>cleaning</b>, depending on the card type. Detected from PourMyBev's staff-card names on import; change it here if needed.</p>
        <div id="set-card-types" style="margin-top:0.5rem; overflow-x:auto;"></div>
      </div>
      <div class="panel">
        <div class="panel-title">Happy hours (from PourMyBev)</div>
        <p class="hint">Pours during these events are reported as happy-hour sales. They are already counted at the discounted price that was charged.</p>
        <div id="set-happy-hours" style="margin-top:0.5rem;"></div>
      </div>
      <div style="display:flex; justify-content:flex-end; gap:0.5rem;">
        <button type="button" onclick="closeModals()" class="btn-slate">Cancel</button>
        <button type="button" onclick="saveSettings()" class="btn-emerald">Save &amp; recalculate</button>
      </div>
    </div>
  </div>

  <!-- Stop / Restart Modal -->
  <div id="power-modal" class="modal-overlay hidden">
    <div class="modal-box" style="max-width: 32rem;">
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <h2 style="color: #e2e8f0;">&#x23FB; Stop / Restart the PMB Inventory Manager</h2>
        <button onclick="closeModals()" class="btn-slate" style="padding: 0.25rem 0.5rem;">&#x2715;</button>
      </div>
      <p class="hint" id="power-where"></p>
      <div class="panel">
        <div class="panel-title">Restart</div>
        <p class="hint">Closes the PMB Inventory Manager cleanly and starts a fresh copy a few seconds later; this page reconnects by itself. Safe from any computer. Use it if the portal misbehaves, or after replacing the program file with a fixed copy of the same name.</p>
        <button id="restart-btn" class="btn-amber btn-sm" style="margin-top:0.5rem;" onclick="powerAction('restart')">&#x21BB; Restart PMB Inventory Manager</button>
        <p class="hint" id="restart-note" style="margin-top:0.35rem;"></p>
      </div>
      <div class="panel">
        <div class="panel-title">Stop</div>
        <p class="hint">Shuts the PMB Inventory Manager down. Any import or save in progress finishes first. Nobody can use the page until it is started again on its computer.</p>
        <button id="stop-btn" class="btn-rose btn-sm" style="margin-top:0.5rem;" onclick="powerAction('stop')">&#x23FB; Stop PMB Inventory Manager</button>
        <p class="hint" id="stop-note" style="margin-top:0.35rem;"></p>
      </div>
    </div>
  </div>

  <!-- Backup / Offline Copy Modal -->
  <div id="eomdl-modal" class="modal-overlay hidden">
    <div class="modal-box" style="max-width: 36rem;">
      <h2 style="color: #fbbf24;">Month-end data is incomplete</h2>
      <div class="warn" id="eomdl-msg"></div>
      <p class="hint" id="eomdl-hint"></p>
      <div id="eomdl-import" style="display:none; flex-direction:column; gap:0.6rem; margin-top:0.5rem;">
        <div style="font-size:0.8rem; font-weight:600;">Import a PourMyBev backup taken after the month ended:</div>
        <div id="eomdl-server-row" style="display:none; gap:0.5rem; align-items:center;">
          <select id="eomdl-server-select" style="flex:1; font-size:0.75rem;"></select>
          <button type="button" class="btn-indigo btn-sm" onclick="eomImportServer()">Import from POS folder</button>
        </div>
        <div style="display:flex; gap:0.5rem; flex-wrap:wrap;">
          <input id="eomdl-file" type="file" accept=".zip,.sqlite3,.db" style="display:none;" onchange="eomImportFile(this)">
          <button type="button" class="btn-indigo btn-sm" onclick="document.getElementById('eomdl-file').click()">Choose backup file (.zip)&hellip;</button>
          <input id="eomdl-folder" type="file" webkitdirectory directory multiple style="display:none;" onchange="eomImportFolder(this)">
          <button type="button" class="btn-indigo btn-sm" onclick="document.getElementById('eomdl-folder').click()">&#x1F4C1; Choose backup folder&hellip;</button>
        </div>
        <div class="hint" id="eomdl-status"></div>
      </div>
      <div class="modal-actions" style="margin-top:0.75rem;">
        <span></span>
        <div style="display:flex; gap:0.5rem;">
          <button type="button" class="btn-slate" id="eomdl-cancel" onclick="closeModals()">Cancel</button>
          <button type="button" class="btn-indigo" id="eomdl-import-btn" onclick="eomShowImport()">Import data now</button>
          <button type="button" class="btn-amber" id="eomdl-anyway" onclick="eomExportAnyway()">Export anyway</button>
        </div>
      </div>
    </div>
  </div>

  <div id="backup-modal" class="modal-overlay hidden">
    <div class="modal-box" style="max-width: 38rem;">
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <h2 style="color: #e2e8f0;">&#x1F4BE; Backup / Offline Copy</h2>
        <button onclick="closeModals()" class="btn-slate" style="padding: 0.25rem 0.5rem;">&#x2715;</button>
      </div>
      <p class="hint" id="backup-where"></p>

      <div class="panel">
        <div class="panel-title">1. Copy to this computer</div>
        <p class="hint">Downloads a snapshot of everything — pours, kegs, costs, corrections — to the computer you are browsing from. Safe to do while others use the portal.</p>
        <div style="display:flex; gap:0.5rem; flex-wrap:wrap; margin-top:0.5rem;">
          <a href="/api/backup_db" class="btn-emerald btn-sm linkbtn" onclick="showBanner('Preparing the database copy… your browser will save it in a few seconds.')">&#x2B07; Download database copy</a>
          <a href="/api/download_app" class="btn-slate btn-sm linkbtn" id="download-app-link">&#x2B07; Download the program</a>
        </div>
      </div>

      <div class="panel">
        <div class="panel-title">2. Run it offline on a laptop</div>
        <ol class="hint steps">
          <li>Put the program and the database copy in one folder.</li>
          <li>In a terminal in that folder run:<br><code id="offline-cmd"></code></li>
          <li>Open <code id="offline-url">http://localhost:8586</code>. A yellow bar marks it as an offline copy; changes there stay on the laptop.</li>
        </ol>
      </div>

      <div class="panel">
        <div class="panel-title">3. Restore a copy onto this machine</div>
        <p class="hint">Replaces this machine's database with a copy, e.g. after doing corrections offline. The current database is saved first. You are warned if anything changed here since the copy was taken.</p>
        <form onsubmit="submitRestore(event)" style="display:flex; gap:0.5rem; align-items:center; margin-top:0.5rem; flex-wrap:wrap;">
          <input id="restore-file-input" type="file" accept=".sqlite3,.db" required style="font-size:0.75rem; flex:1;">
          <button type="submit" class="btn-rose btn-sm" id="restore-btn">Restore</button>
        </form>
      </div>
    </div>
  </div>

  <!-- Folder Browser & Export Modal -->
  <div id="export-modal" class="modal-overlay hidden">
    <div class="modal-box" style="max-width: 36rem;">
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <h2 style="color: #38bdf8;">&#x1F4C1; Select or Create Export Folder</h2>
        <button onclick="closeModals()" class="btn-slate" style="padding: 0.25rem 0.5rem;">&#x2715;</button>
      </div>
      <p style="font-size: 0.75rem; color: #94a3b8;">Browse folders on your computer, create a new folder if needed, and click export.</p>

      <div style="display: flex; align-items: center; gap: 0.5rem; background: #0f172a; border: 1px solid var(--border-color); padding: 0.5rem; border-radius: 0.375rem;">
        <button type="button" onclick="navigateParentFolder()" class="btn-slate" style="padding: 0.25rem 0.5rem; font-size: 0.75rem;">&#x2B06; Up</button>
        <div id="browser-current-path" style="font-family: monospace; font-size: 0.75rem; color: #fcd34d; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1;"></div>
      </div>

      <div id="browser-folder-list" style="border: 1px solid var(--border-color); border-radius: 0.375rem; background: #0f172a; max-height: 12rem; overflow-y: auto;"></div>

      <div style="display: flex; gap: 0.5rem;">
        <input id="new-folder-name" placeholder="New folder name (e.g. EOM_Nov_2026)" style="flex: 1;">
        <button type="button" onclick="createNewFolder()" class="btn-emerald" style="font-size: 0.75rem; white-space: nowrap;">+ Create Folder</button>
      </div>

      <div style="display: flex; justify-content: flex-end; gap: 0.5rem; border-top: 1px solid var(--border-color); padding-top: 0.75rem;">
        <button type="button" onclick="closeModals()" class="btn-slate">Cancel</button>
        <button type="button" onclick="confirmExportToFolder()" class="btn-sky">&#x2714; Export CSVs to This Folder</button>
      </div>
    </div>
  </div>

<script>
let state = { taps: [], cooler: [], ledger: [], daily: [], archive: [], unassigned: [], plus: [], tapcfg: [], editlog: [], meta: {} };
let currentTab = 'taps';
let currentBrowsePath = '';
let parentBrowsePath = '';
let ledgerFilter = { tap: '', text: '' };
// Low-keg highlighting thresholds, remembered in this browser.
let alertCfg = { pct: 20, days: 10, onlyFlagged: false };
try { Object.assign(alertCfg, JSON.parse(localStorage.getItem('kegAlertCfg') || '{}')); } catch (e) {}
alertCfg.onlyFlagged = false;   // the tap wall always opens showing all 30 taps
function saveAlertCfg() {
  try { localStorage.setItem('kegAlertCfg', JSON.stringify({ pct: alertCfg.pct, days: alertCfg.days })); } catch (e) {}
}
function setAlert(field, value) {
  if (field === 'onlyFlagged') { alertCfg.onlyFlagged = value; saveAlertCfg(); renderAll(); return; }
  // The wall is redrawn while you type: remember the box's text and cursor and put them back afterwards,
  // so digits go where you type them (not in front of the earlier ones).
  const box = document.getElementById('alert-' + field);
  const text = String(value).replace(/[^0-9.]/g, '');
  const caret = box && box.selectionStart != null ? Math.min(box.selectionStart, text.length) : text.length;
  const n = Number(text);
  alertCfg[field] = (text === '' || isNaN(n)) ? null : n;
  saveAlertCfg(); renderAll();
  const el = document.getElementById('alert-' + field);
  if (el) { el.value = text; el.focus(); try { el.setSelectionRange(caret, caret); } catch (e) {} }
}
function kegAlert(f) {
  // f = forecast row. Returns {pct: bool, days: bool}
  const pctHit = alertCfg.pct != null && f && f.pct_remaining != null && f.pct_remaining < alertCfg.pct;
  const daysHit = alertCfg.days != null && f && f.days_left != null && f.days_left <= alertCfg.days;
  return { pct: !!pctHit, days: !!daysHit, any: !!(pctHit || daysHit) };
}
const FORECAST_DAYS = 14;
const TABS = ['taps','cooler','ledger','unassigned','daily','archive','eom','cards','planning','log'];
let eomMonth = null, eomData = null, eomLoading = false;

function defaultEomMonth(months) {
  const d = new Date(); d.setDate(1); d.setMonth(d.getMonth() - 1);
  const prev = `${d.getFullYear()}-${pad(d.getMonth() + 1)}`;
  return months.includes(prev) ? prev : (months[0] || prev);
}

let cardsRange = null, cardsData = null, cardsLoading = false;
async function loadCards(start, end) {
  cardsRange = { start, end }; cardsLoading = true; renderAll();
  try {
    const res = await fetch(`/api/cards?start=${encodeURIComponent(start)}&end=${encodeURIComponent(end)}`);
    const out = await res.json();
    if (!res.ok || out.error) throw new Error(out.error || ('HTTP ' + res.status));
    cardsData = out;
  } catch (err) { cardsData = null; showBanner('Cards report failed: ' + err.message, true); }
  cardsLoading = false; renderAll();
}

// ---------- Planning (v47): what to buy for the next three seasons, from all PourMyBev history ----------
let planData = null, planLoading = false;
async function loadPlanning() {
  planLoading = true; renderAll();
  try {
    const res = await fetch('/api/planning', { cache: 'no-store' });
    const out = await res.json();
    if (!res.ok || out.error) throw new Error(out.error || ('HTTP ' + res.status));
    planData = out;
  } catch (err) { planData = null; showBanner('Planning report failed: ' + err.message, true); }
  planLoading = false; renderAll();
}
async function saveKickReason() {
  const id = Number(document.getElementById('keg-form').elements.keg_id.value);
  try {
    await api('/api/keg_reason', { keg_id: id, reason: document.getElementById('keg-off-reason').value,
                                   note: document.getElementById('keg-off-note').value });
    showBanner(`Keg #${id}: reason saved.`); loadState();
  } catch (err) { showBanner('Not saved: ' + err.message, true); }
}
function freshBadge(f) {
  if (!f || !f.fresh_status) return '';
  return f.fresh_status === 'past'
    ? `<div class="fresh-bad" title="Fresh for ${Math.round(f.fresh_days)} days once tapped (Planning tab sets this per beer)">&#x23F3; ${f.days_on_tap} days on tap, past its ${Math.round(f.fresh_days)}-day freshness: test it</div>`
    : `<div class="fresh-risk" title="Runs out around ${esc(f.runout_date || '?')} at the current pace">&#x23F3; may go stale before empty (fresh until ${esc(f.fresh_until)})</div>`;
}
async function saveFreshDefaults() {
  const days = {};
  document.querySelectorAll('[data-fresh-group]').forEach(i => { if (i.value) days[i.dataset.freshGroup] = Number(i.value); });
  try { await api('/api/freshness', { group_days: days }); showBanner('Freshness saved - plans and warnings recalculated.'); loadPlanning(); loadState(); }
  catch (err) { showBanner('Not saved: ' + err.message, true); }
}

async function savePlanStyle(plu, field, value) {
  try {
    await api('/api/product_style', { plu, [field]: value });
    showBanner('Saved - the plans are recalculated.');
    loadPlanning();
  } catch (err) { showBanner('Not saved: ' + err.message, true); }
}
async function rebuildSalesHistory() {
  try {
    const out = await api('/api/rebuild_sales_history', {});
    showBanner(out.message);
    loadPlanning();
  } catch (err) { showBanner('Sales history not rebuilt: ' + err.message, true); }
}
function renderPlanning(container) {
  if (!planData && !planLoading) { loadPlanning(); return; }
  if (planLoading && !planData) { container.innerHTML = '<div class="empty">Working out the plans&hellip;</div>'; return; }
  const p = planData;
  if (!p || p.empty) {
    container.innerHTML = `<div class="empty">No sales history yet. Import a PourMyBev backup (import bar) and the whole history is read from it.</div>`;
    return;
  }
  const sys = state.system || {};
  const openKeys = new Set([...container.querySelectorAll('details[data-key]')].filter(d => d.open).map(d => d.dataset.key));
  const det = key => `<details class="plan-more" data-key="${key}"${openKeys.has(key) ? ' open' : ''}>`;
  const ul = lines => `<ul>${lines.map(l => `<li>${esc(l)}</li>`).join('')}</ul>`;
  const n = Math.max(...p.plans.map(x => Math.min(x.rows.length, 10)));
  const top = `<table><thead><tr>${p.plans.map(x => `<th>${esc(x.season)}</th>`).join('')}</tr></thead><tbody>
    ${Array.from({ length: n }, (_, i) => `<tr>${p.plans.map(x => { const r = x.rows[i];
      return `<td>${r ? `<b>${esc(r.name)}</b> <span class="hint">${r.oz_week} oz/wk &rarr; ${esc(r.keg)}</span>` : ''}</td>`; }).join('')}</tr>`).join('')}
    </tbody></table>`;
  const seasonTable = x => `${det('season-' + x.season)}<summary>${esc(x.season)}: every beer you carry (${x.rows.length}), kegs to buy: ${x.rows.reduce((a, r) => a + r.buy, 0)}</summary>
    <table><thead><tr><th>Beer</th><th>Style</th><th>oz / week</th><th>oz for the season</th><th>Keg</th><th>Weeks per keg</th><th>Fresh for</th><th>Kegs</th><th>Buy</th>
      <th>Price $/oz</th><th>Margin $/oz</th><th>Keg cost %</th><th>Gross profit</th><th>Based on</th></tr></thead>
    <tbody>${x.rows.map(r => `<tr><td style="font-weight:600;">${esc(r.name)}</td><td class="hint">${esc(r.style)}</td><td>${r.oz_week}</td><td>${r.oz_season}</td>
      <td>${esc(r.keg)}</td><td>${r.weeks_per_keg}</td><td>${r.fresh_days} d</td><td>${r.kegs}</td><td><b>${r.buy}</b></td>
      <td>${r.price_oz != null ? '$' + r.price_oz.toFixed(3) : ''}</td><td>${r.margin_oz != null ? '$' + r.margin_oz.toFixed(3) : '<span class="hint">no cost</span>'}</td>
      <td>${r.cost_pct != null ? r.cost_pct + '%' : ''}</td><td>${r.profit != null ? usd(r.profit) : ''}</td><td class="hint">${esc(r.basis)}</td></tr>`).join('')}</tbody></table></details>`;
  const maxDay = Math.max(...p.monthly.map(m => m.oz_day));
  const styleOpts = cur => p.style_names.map(s => `<option${s === cur ? ' selected' : ''}>${esc(s)}</option>`).join('');
  const seasOpts = cur => ['', 'Winter', 'Spring', 'Summer', 'Fall'].map(s => `<option value="${s}"${s === (cur || '') ? ' selected' : ''}>${s || 'all year'}</option>`).join('');
  container.innerHTML = `
    <div class="toolbar">
      <b style="color:#fcd34d;">Planning: what to buy for ${esc(p.plans.map(x => x.season).join(', '))}</b>
      <a href="/api/planning.xlsx" class="btn-emerald btn-sm linkbtn">&#x2B07; Excel workbook</a>
      <button class="btn-slate btn-sm" onclick="loadPlanning()">Refresh</button>
      ${sys.backup_dir ? `<button class="btn-slate btn-sm" onclick="rebuildSalesHistory()" title="Read every pour from the newest PourMyBev backup again">Rebuild history from the newest PourMyBev backup</button>` : ''}
      <span class="hint">History ${esc(p.first_day)} to ${esc(p.last_day)} from PourMyBev (kept even when older data is purged).</span>
    </div>
    <div class="plan-card"><h3>What the data says overall</h3>${ul(p.summary.overall)}</div>
    <div class="plan-card"><h3>Top picks per season</h3><p class="hint" style="margin:0 0 0.4rem;">Expected ounces per week &rarr; suggested keg size: the largest keg the beer empties while still fresh (see Freshness).</p>${top}</div>
    <div class="plan-card"><h3>Worth knowing for profit</h3>${ul(p.summary.profit)}</div>
    <div class="plan-card"><h3>Freshness</h3>${ul(p.summary.freshness)}
      ${det('freshdef')}<summary>How long each kind of drink stays fresh once tapped (change these; a beer can also have its own below)</summary>
        <table><thead><tr><th>Planning group</th><th>Fresh for (days)</th></tr></thead><tbody>
        ${Object.entries(p.freshness_defaults).map(([g, d]) => `<tr><td>${esc(g)}</td><td><input type="number" min="1" step="1" style="width:6rem;" data-fresh-group="${esc(g)}" value="${Math.round(d)}"></td></tr>`).join('')}
        </tbody></table><button class="btn-sky btn-sm" style="margin-top:0.4rem;" onclick="saveFreshDefaults()">Save freshness</button></details></div>
    <div class="plan-card"><h3>How much to trust it</h3>${ul(p.summary.trust)}</div>
    ${p.missing_info.length ? `${det('missing')}<summary>Missing information: ${p.missing_info.length} beers on the wall lately (fix these for better plans)</summary>
      <p class="hint">Style and ABV come from PMB (update them in the PMB Portal; they arrive with the next import). Keg cost is entered in PMB Inventory Manager.</p>
      <table><thead><tr><th>Beer</th><th>PLU</th><th>Missing</th><th>Where to fix it</th></tr></thead>
      <tbody>${p.missing_info.map(m => `<tr><td style="font-weight:600;">${esc(m.name)}</td><td>${esc(m.plu)}</td>
        <td class="bad">${esc(m.missing.join(', '))}</td><td class="hint">${m.fix.map(esc).join('<br>')}</td></tr>`).join('')}</tbody></table></details>` : ''}
    <h3 class="sec">Season plans</h3>
    ${p.plans.map(seasonTable).join('')}
    ${det('past')}<summary>Past favorites not on the wall now (${p.past.length})</summary>
      <table><thead><tr><th>Beer</th><th>Style</th><th>Best season</th><th>oz / week then</th><th>Weeks on tap</th><th>Last poured</th><th>Keg if brought back</th></tr></thead>
      <tbody>${p.past.map(x => `<tr><td style="font-weight:600;">${esc(x.name)}</td><td class="hint">${esc(x.style)}</td><td>${esc(x.season)}</td><td>${x.oz_week}</td><td>${x.weeks}</td><td>${esc(x.last)}</td><td>${esc(x.keg)} <span class="hint">(fresh ${x.fresh_days} d)</span></td></tr>`).join('')}</tbody></table></details>
    ${det('mix')}<summary>Style mix by season</summary>
      <table><thead><tr><th>Style</th>${p.seasons.map(s => `<th>${esc(s)}</th>`).join('')}</tr></thead>
      <tbody>${p.style_mix.map(m => `<tr><td>${esc(m.style)}</td>${p.seasons.map(s => `<td>${m[s]}%</td>`).join('')}</tr>`).join('')}</tbody></table></details>
    ${det('monthly')}<summary>Monthly trend</summary>
      <table><thead><tr><th>Month</th><th>Ounces</th><th>Sales</th><th>Days with pours</th><th>Ounces per day</th><th></th><th>Sales per day</th></tr></thead>
      <tbody>${p.monthly.map(m => `<tr><td>${esc(m.month)}</td><td>${m.oz}</td><td>${usd(m.sales)}</td><td>${m.days}</td><td>${m.oz_day}</td>
        <td><span class="bar" style="width:${Math.round(120 * m.oz_day / maxDay)}px"></span></td><td>${usd(m.sales_day)}</td></tr>`).join('')}</tbody></table>
      ${p.missing_months.length ? `<p class="hint">No data at all for ${esc(p.missing_months.join(', '))}.</p>` : ''}</details>
    ${det('styles')}<summary>Beer styles, planning groups and seasonals</summary>
      <p class="hint">The group comes from each product's style in PourMyBev (set in the PMB Portal, usually from untappd); products without a style there are grouped by their name. Pick another group to override it. Mark a beer as a seasonal (for example Oktoberfest = Fall) and it is only planned in that season.</p>
      <table><thead><tr><th>Beer</th><th>PLU</th><th>On the wall lately</th><th>PourMyBev style</th><th>ABV</th><th>IBU</th><th>Planning group</th><th>Group from</th><th>Seasonal</th><th>Fresh for (days)</th></tr></thead>
      <tbody>${p.styles.map(x => `<tr><td style="font-weight:600;">${esc(x.name)}</td><td>${esc(x.plu)}</td><td>${x.carried ? 'yes' : ''}</td>
        <td>${esc(x.pmb_style || '')}</td><td>${x.abv != null ? x.abv.toFixed(1) + '%' : ''}</td><td>${x.ibu != null ? x.ibu : ''}</td>
        <td><select onchange="savePlanStyle('${esc(x.plu)}', 'style', this.value)">${styleOpts(x.style)}</select></td>
        <td class="hint">${esc(x.source)}</td>
        <td><select onchange="savePlanStyle('${esc(x.plu)}', 'seasonal', this.value)">${seasOpts(x.seasonal)}</select></td>
        <td><input type="number" min="1" step="1" style="width:5rem;" value="${x.fresh_own ? x.fresh_days : ''}" placeholder="${x.fresh_days}"
             title="Blank = its group's (${x.fresh_days} days)" onchange="savePlanStyle('${esc(x.plu)}', 'shelf_life_days', this.value)"></td></tr>`).join('')}</tbody></table></details>`;
}

function renderCards(container) {
  if (!cardsRange) {
    const m = String((state.meta || {}).latest_keg_sales_date || '').slice(0, 10);
    const last = /^\d{4}-\d{2}-\d{2}$/.test(m) ? m : new Date().toISOString().slice(0, 10);
    const d = new Date(last + 'T12:00:00'); d.setDate(d.getDate() - 6);
    loadCards(d.toISOString().slice(0, 10), last); return;
  }
  const r = cardsRange;
  const bar = `<div class="toolbar">
      <label style="margin:0;">From</label><input id="cards-start" type="date" value="${r.start}" style="width:auto;">
      <label style="margin:0;">to</label><input id="cards-end" type="date" value="${r.end}" style="width:auto;">
      <button class="btn-slate btn-sm" onclick="loadCards(document.getElementById('cards-start').value, document.getElementById('cards-end').value)">Show</button>
      <span style="flex:1"></span>
      <a href="/api/cards.csv?start=${r.start}&end=${r.end}" class="btn-slate btn-sm linkbtn">&#x2B07; CSV</a>
    </div>`;
  if (cardsLoading || !cardsData || cardsData.start !== r.start || cardsData.end !== r.end) { container.innerHTML = bar + '<div class="empty">Building report…</div>'; return; }
  const c = cardsData;
  const kindCls = k => k === 'Customer' ? 'hint' : (k === 'Cleaning' ? 'warn-text' : '');
  const num = v => Number(v || 0).toLocaleString(undefined, { maximumFractionDigits: 1 });
  const totals = `<div class="panel-title" style="margin-top:0.5rem;">Totals ${esc(c.start)} to ${esc(c.end)}</div>
    <table><thead><tr><th>Card</th><th>Kind</th><th>Days used</th><th>Pours</th><th>Ounces</th><th>Charged</th><th>Beer cost</th></tr></thead>
    <tbody>${c.totals.map(t => `<tr><td style="font-weight:600;">${esc(t.card)}</td><td class="${kindCls(t.kind)}">${esc(t.kind)}</td>
      <td>${t.days}</td><td>${t.pours}</td><td>${num(t.oz)}</td><td>${usd(t.sales)}</td><td>${usd(t.cost)}</td></tr>`).join('')}</tbody></table>`;
  let lastDate = '';
  const daily = `<div class="panel-title" style="margin-top:1rem;">By day</div>
    <table><thead><tr><th>Date</th><th>Card</th><th>Kind</th><th>Pours</th><th>Ounces</th><th>Charged</th><th>Beer cost</th></tr></thead>
    <tbody>${c.rows.map(x => { const first = x.date !== lastDate; lastDate = x.date; return `<tr style="${first ? 'border-top:2px solid var(--border-color);' : ''}">
      <td style="color:#fbbf24;">${first ? esc(x.date) : ''}</td><td style="font-weight:${x.kind === 'Customer' ? 'normal' : 600};">${esc(x.card)}</td>
      <td class="${kindCls(x.kind)}">${esc(x.kind)}</td><td>${x.pours}</td><td>${num(x.oz)}</td><td>${usd(x.sales)}</td><td>${usd(x.cost)}</td></tr>`; }).join('')}</tbody></table>`;
  const notes = [];
  if (!c.named_cards) notes.push('No named cards stored yet: import a PourMyBev backup (v35 or later) to load the card names.');
  if (!c.cleaning_costed && c.totals.some(t => t.kind === 'Cleaning')) notes.push(c.cleaning_loss_oz
      ? `Cleaning cards: beer cost = ${c.cleaning_loss_oz} oz of beer per line per cleaning (Settings); the cleaning pours themselves are water/cleaner.`
      : 'Cleaning cards show $0 beer cost: their pours are treated as water/cleaner and no beer lost per cleaning is set (Settings).');
  if (c.no_cost_oz > 0) notes.push(`${num(c.no_cost_oz)} oz came from kegs with no cost or pours not tied to a keg, so their beer cost shows as $0.`);
  container.innerHTML = bar + `<p class="hint">Named cards (staff/admin and cleaning) get their own line; all customer cards are combined. "Unnamed card" = a staff or cleaning card no longer in PourMyBev's card list. Beer cost = each pour at its keg's cost per ounce. Data through ${esc((c.data_through || '').slice(0, 16))}.</p>`
    + (notes.length ? `<div class="warn">${notes.map(esc).join('<br>')}</div>` : '')
    + (c.rows.length ? totals + daily : '<div class="empty">No pours in this range.</div>');
}

async function loadEom(month) {
  eomMonth = month; eomLoading = true; renderAll();
  try {
    const res = await fetch('/api/eom?month=' + encodeURIComponent(month));
    const out = await res.json();
    if (!res.ok || out.error) throw new Error(out.error || ('HTTP ' + res.status));
    eomData = out;
  } catch (err) { eomData = null; showBanner('Month-end report failed: ' + err.message, true); }
  eomLoading = false; renderAll();
}

// Month-End downloads: warn first when the month's data is incomplete (v41).
let eomPendingKind = null;
const eomUrl = kind => `/api/eom.${kind}?month=${encodeURIComponent(eomMonth)}`;
function eomStartDownload(kind) { window.location.href = eomUrl(kind); }
function eomDownload(kind) {
  if (!eomData || eomData.month !== eomMonth || !eomData.incomplete) { eomStartDownload(kind); return; }
  eomPendingKind = kind;
  eomOpenWarning();
}
function eomOpenWarning(extra) {
  const e = eomData;
  document.getElementById('eomdl-msg').textContent = (extra ? extra + ' ' : '') + e.incomplete_msg;
  document.getElementById('eomdl-hint').textContent = e.incomplete === 'running'
    ? `${e.month} is still running, so the ${eomPendingKind === 'csv' ? 'CSV' : 'workbook'} can only cover the days so far. Import data now to bring it up to date, or export what is there.`
    : `The ${eomPendingKind === 'csv' ? 'CSV' : 'workbook'} would leave out pours after ${(e.data_through || 'no data').slice(0, 16)}. Import a backup taken after the month ended, or export anyway.`;
  document.getElementById('eomdl-import').style.display = 'none';
  document.getElementById('eomdl-status').textContent = '';
  eomBusy(false);
  document.getElementById('eomdl-modal').classList.remove('hidden');
}
function eomBusy(on) {
  ['eomdl-cancel', 'eomdl-import-btn', 'eomdl-anyway'].forEach(id => document.getElementById(id).disabled = on);
  document.querySelectorAll('#eomdl-import button').forEach(b => b.disabled = on);
}
function eomShowImport() {
  const sys = state.system || {}, backups = state.server_backups || [];
  const row = document.getElementById('eomdl-server-row');
  row.style.display = sys.backup_dir ? 'flex' : 'none';
  document.getElementById('eomdl-server-select').innerHTML = backups.length
    ? backups.map(b => `<option value="${esc(b.name)}">${b.folder ? '&#x1F4C1; ' : ''}${esc(b.name === '.' ? (sys.backup_dir || '').split(/[\\/]/).filter(Boolean).pop() : b.name)} — ${esc(b.modified)}</option>`).join('')
    : `<option value="">No backups found in ${esc(sys.backup_dir || '')}</option>`;
  document.getElementById('eomdl-import').style.display = 'flex';
  document.getElementById('eomdl-import-btn').disabled = true;
}
function eomExportAnyway() { const k = eomPendingKind; closeModals(); eomStartDownload(k); }
async function eomAfterImport(run) {
  const status = document.getElementById('eomdl-status');
  eomBusy(true);
  status.textContent = 'Importing… (can take a few seconds)';
  let msg;
  try { msg = await run(); } catch (err) { msg = 'Import failed: ' + err.message; }
  showBanner(msg, importFailed(msg));
  if (importFailed(msg)) { status.textContent = msg; eomBusy(false); document.getElementById('eomdl-import-btn').disabled = true; return; }
  status.textContent = 'Imported. Recalculating the month-end report…';
  await loadState();
  await loadEom(eomMonth);
  if (!eomData || eomData.month !== eomMonth) { status.textContent = 'The report could not be rebuilt; see the message at the top of the page.'; eomBusy(false); return; }
  // v42: any incomplete month (also the current, still running one) comes back to the box, so the person can see
  // how far the imported data now runs (and catch a wrong backup) before anything downloads.
  if (eomData.incomplete) {
    eomOpenWarning(eomData.incomplete === 'running'
      ? 'Imported.'
      : 'Imported, but the data still stops short.');
    return;
  }
  const k = eomPendingKind; closeModals(); eomStartDownload(k);
}
function eomImportServer() {
  const name = document.getElementById('eomdl-server-select').value;
  if (!name) return;
  eomAfterImport(async () => (await api('/api/import_server_backup', { name })).message);
}
function eomImportFile(input) {
  const file = (input.files || [])[0]; input.value = '';
  if (file) eomAfterImport(() => importBackupFile(file));
}
function eomImportFolder(input) {
  const all = Array.from(input.files || []); input.value = '';
  if (!all.length) return;
  let picked;
  try { picked = pickBackupFolder(all); } catch (err) { document.getElementById('eomdl-status').textContent = err.message; return; }
  eomAfterImport(() => importBackupFolder(picked));
}

function renderEom(container) {
  const months = state.eom_months || [];
  if (!eomMonth) { loadEom(defaultEomMonth(months)); return; }
  const opts = months.map(m => `<option value="${m}" ${m === eomMonth ? 'selected' : ''}>${m}</option>`).join('');
  const bar = `<div class="toolbar">
      <label style="margin:0;">Month</label>
      <select onchange="loadEom(this.value)" style="width:auto;">${opts || `<option>${eomMonth}</option>`}</select>
      <button class="btn-slate btn-sm" onclick="loadEom(eomMonth)">Refresh</button>
      <span style="flex:1"></span>
      <button type="button" onclick="eomDownload('xlsx')" class="btn-emerald btn-sm">&#x2B07; Excel workbook</button>
      <button type="button" onclick="eomDownload('csv')" class="btn-slate btn-sm">&#x2B07; CSV</button>
    </div>`;
  if (eomLoading || !eomData || eomData.month !== eomMonth) { container.innerHTML = bar + '<div class="empty">Building report…</div>'; return; }
  const e = eomData, t = e.total;
  const pct = v => v === null || v === undefined ? '–' : v.toFixed(1) + '%';
  const oz = v => Number(v || 0).toLocaleString(undefined, {maximumFractionDigits: 0});
  const sumRow = (s, label, cls='') => `<tr class="${cls}"><td style="font-weight:600;">${esc(label)}</td><td>${s.kegs}</td>
      <td>${usd(s.bom_value)}</td><td>${usd(s.purchased_value)}</td><td>${s.credit_value ? '−' + usd(s.credit_value) : ''}</td><td>${usd(s.eom_value)}</td><td>${usd(s.book_usage)}</td>
      <td>${usd(s.cogs)}</td><td>${usd(s.comp_cost)}</td><td>${usd(s.clean_cost)}</td><td class="${s.unaccounted_value > 0.5 ? 'bad' : ''}">${usd(s.unaccounted_value)}</td>
      <td>${usd(s.sales)}</td><td>${usd(s.hh_sales)}</td><td>${usd(s.gross_profit)}</td><td>${pct(s.pour_cost_pct)}</td><td>${pct(s.actual_pour_cost_pct)}</td></tr>`;
  const cats = e.by_category.map(c => c.category);
  const detail = cats.map(cat => {
    const rs = e.rows.filter(r => r.category === cat);
    const s = e.by_category.find(c => c.category === cat);
    return `<tr class="cat-row"><td colspan="17">${esc(cat)}</td></tr>` + rs.map(r => `<tr class="${r.flags ? 'flagged' : ''}">
        <td>${esc(r.line)}</td><td style="font-weight:600;">${esc(r.beverage_name)}</td><td>${esc(r.distributor) || '<span class="hint">–</span>'}<div class="hint">${esc(r.vendor)}</div></td>
        <td>${r.keg_cost ? usd(r.keg_cost) : '<span class="bad">$0</span>'}</td><td>${r.size_oz}</td><td>$${r.cost_per_oz.toFixed(3)}</td>
        <td>${oz(r.bom_oz)}</td><td>${usd(r.bom_value)}</td><td>${oz(r.sold_oz)}</td><td>${usd(r.cogs)}</td>
        <td class="hint">${(r.comp_oz || r.clean_oz) ? `${oz(r.comp_oz)} / ${oz(r.clean_oz)}` : ''}</td>
        <td>${oz(r.eom_oz)}</td><td>${usd(r.eom_value)}</td><td>${usd(r.sales)}</td>
        <td>${r.markup ? r.markup.toFixed(2) + 'x' : '–'}</td><td>${esc(r.status)}</td>
        <td>${Math.abs(r.unaccounted_oz) >= 1 ? `<span class="${r.unaccounted_oz > 0 ? 'bad' : ''}">${oz(r.unaccounted_oz)} oz</span>` : ''}
            ${r.flags ? `<span class="bad">${esc(r.flags)}</span>` : ''}
            ${r.credit_value ? `<span style="color:#34d399;">credit −${usd(r.credit_value)}</span>` : ''}
            <button onclick="${r.lot_id ? `openLotModal(${r.lot_id})` : `openKegFromEom(${r.keg_id}, '${r.status === 'In cooler' ? 'cooler' : 'ledger'}')`}" class="btn-sky btn-xs">Edit</button></td>
      </tr>`).join('') + `<tr class="sub-row"><td></td><td>${esc(cat)} total</td><td></td><td></td><td></td><td></td>
        <td>${oz(s.bom_oz)}</td><td>${usd(s.bom_value)}</td><td>${oz(s.sold_oz)}</td><td>${usd(s.cogs)}</td>
        <td class="hint">${oz(s.comp_oz)} / ${oz(s.clean_oz)}</td>
        <td>${oz(s.eom_oz)}</td><td>${usd(s.eom_value)}</td><td>${usd(s.sales)}</td><td></td><td></td><td></td></tr>`;
  }).join('');
  container.innerHTML = bar + `
    ${(e.notes || []).length ? `<div class="filter-bar" style="margin-bottom:0.75rem;">${e.notes.map(n => '&#x23F3; ' + esc(n)).join('<br>')}</div>` : ''}
    ${e.warnings.length ? `<div class="warn" style="margin-bottom:0.75rem;">${e.warnings.map(w => '&#x26A0; ' + esc(w)).join('<br>')}</div>` : ''}
    <div class="kpi-grid" style="margin-bottom:1rem;">
      <div class="kpi-card"><div class="kpi-title">EOM inventory value</div><div class="kpi-value" style="color:#34d399;">${usd(t.eom_value)}</div><div class="kpi-sub">BOM ${usd(t.bom_value)} + purchases ${usd(t.purchased_value)}</div></div>
      <div class="kpi-card"><div class="kpi-title">Gross sales (keg-tied)</div><div class="kpi-value" style="color:#fbbf24;">${usd(t.sales)}</div><div class="kpi-sub">${oz(t.sold_oz)} oz poured</div></div>
      <div class="kpi-card"><div class="kpi-title">Pour cost (COGS ÷ sales)</div><div class="kpi-value">${pct(t.pour_cost_pct)}</div><div class="kpi-sub">actual incl. unaccounted: ${pct(t.actual_pour_cost_pct)}</div></div>
      <div class="kpi-card"><div class="kpi-title">Comps + cleaning waste</div><div class="kpi-value" style="color:#fbbf24;">${usd(t.comp_cost + t.clean_cost)}</div><div class="kpi-sub">${oz(t.comp_oz)} oz comp &bull; ${oz(t.clean_oz)} oz cleaning</div></div>
      <div class="kpi-card"><div class="kpi-title">Unaccounted product</div><div class="kpi-value" style="color:${t.unaccounted_value > 0.5 ? '#f87171' : '#34d399'};">${usd(t.unaccounted_value)}</div><div class="kpi-sub">kicked kegs' unpoured oz</div></div>
    </div>
    <h3 class="sec">Summary by category — ${esc(e.start)} to ${esc(e.end)} (last pour in this month ${esc((e.latest_pour || 'none').slice(0,16))}; data imported through ${esc((e.data_through || 'none').slice(0,16))})</h3>
    <table><thead><tr><th>Category</th><th>Kegs</th><th>BOM $</th><th>Purchases $</th><th>Credits $</th><th>EOM $</th><th>Book usage $</th>
      <th>COGS $ (paid)</th><th>Comps $</th><th>Cleaning $</th><th>Unaccounted $</th><th>Sales $</th><th>Happy hr $</th><th>Gross profit $</th><th>Pour cost</th><th>Actual pour cost</th></tr></thead>
      <tbody>${e.by_category.map(s => sumRow(s, s.category)).join('')}${sumRow(t, 'BW EOM Total', 'sub-row')}</tbody></table>
    <p class="hint" style="margin:0.5rem 0 1.25rem;">Book usage = BOM + purchases − EOM. COGS = ounces on paid pours × cost per oz. Comps = $0 pours on staff/admin cards; Cleaning = $0 pours on cleaning cards (only when Settings counts them as waste). Unaccounted = what is left (foam, waste outside the POS, wrong keg size or kick time). Sales already include happy-hour prices as charged. EOM of one month is the next month's BOM.</p>
    <h3 class="sec">Kegs</h3>
    <table><thead><tr><th>Line</th><th>Beverage</th><th>Vendor</th><th>Keg cost</th><th>Oz</th><th>Cost/oz</th>
      <th>BOM oz</th><th>BOM $</th><th>Sold oz (paid)</th><th>Sold $ (COGS)</th><th>Comp / cleaning oz</th><th>EOM oz</th><th>EOM $</th><th>Sales $</th>
      <th>Markup</th><th>At EOM</th><th>Check</th></tr></thead><tbody>${detail}</tbody></table>
    ${e.unassigned.length ? `<h3 class="sec" style="margin-top:1.25rem;">Pours not tied to a keg (no cost, not in the figures above)</h3>
      <table><thead><tr><th>Beverage</th><th>PLU</th><th>oz</th><th>Sales $</th><th>Pours</th></tr></thead><tbody>
      ${e.unassigned.map(u => `<tr><td>${esc(u.beverage_name)}</td><td>${esc(u.plu)}</td><td>${oz(u.sold_oz)}</td><td>${usd(u.sales)}</td><td>${u.pours}</td></tr>`).join('')}
      </tbody></table><p class="hint" style="margin-top:0.5rem;">Fix these on the Unassigned Pours tab, then Refresh.</p>` : ''}`;
}

function openKegFromEom(kegId, where) {
  if (where === 'cooler') openEditModal(kegId); else openKegModal(kegId);
}

const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const usd = v => '$' + Number(v || 0).toFixed(2);
const pad = n => String(n).padStart(2, '0');
const fmtLocal = d => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
const nowLocal = () => fmtLocal(new Date());
const toInput = ts => ts ? String(ts).replace(' ', 'T') : '';
const parseLocal = ts => { const m = String(ts).match(/(\d+)-(\d+)-(\d+)[ T](\d+):(\d+):?(\d+)?/); return m ? new Date(+m[1], m[2]-1, +m[3], +m[4], +m[5], +(m[6]||0)) : null; };
const pluInfo = plu => (state.plus || []).find(p => String(p.plu) === String(plu).trim());
const tapCfg = tap => (state.tapcfg || []).find(t => t.tap_number === Number(tap)) || {};
const tapsOnDevice = dev => (state.tapcfg || []).filter(t => dev != null && t.device_id === dev).map(t => t.tap_number);

function showBanner(msg, isError = false) {
  const el = document.getElementById('status-banner');
  el.textContent = msg;
  el.className = 'banner' + (isError ? ' error' : '');
  clearTimeout(showBanner._t);
  showBanner._t = setTimeout(() => el.classList.add('hidden'), isError ? 20000 : 9000);
}

async function api(path, payload) {
  const res = await fetch(path, { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload || {}) });
  let out = {};
  try { out = await res.json(); } catch (e) {}
  if (!res.ok || out.error) throw new Error(out.error || ('HTTP ' + res.status));
  return out;
}

async function loadState() {
  try {
    const res = await fetch('/api/state');
    if (!res.ok) throw new Error("HTTP error " + res.status);
    state = await res.json();
    if (currentTab === 'eom' && eomMonth && !eomLoading) loadEom(eomMonth);
    if (currentTab === 'cards' && cardsRange && !cardsLoading) loadCards(cardsRange.start, cardsRange.end);
    renderSystem();
    const dists = [...new Set([...allKegs().map(k => (k.distributor || '').trim()).filter(Boolean), ...KNOWN_DISTRIBUTORS])].sort();
    document.getElementById('distributor-list').innerHTML = dists.map(d => `<option value="${esc(d)}"></option>`).join('');
    document.getElementById('plu-list').innerHTML = (state.plus || []).map(p =>
      `<option value="${esc(p.plu)}">${esc(p.name)} — ${esc(p.vendor || '')}</option>`).join('');
    renderAll();
  } catch (err) {
    console.error("Error loading state:", err);
    document.getElementById('tab-content').innerHTML = `<div style="color: #f87171; padding: 1rem;">Error loading PMB Inventory Manager data: ${esc(err.message)}. Check terminal logs.</div>`;
  }
}

function switchTab(tab) {
  currentTab = tab;
  TABS.forEach(t => {
    document.getElementById('tab-btn-' + t).className = (t === tab) ? 'tab-btn active' : 'tab-btn';
  });
  renderAll();
}

const KNOWN_DISTRIBUTORS = [];   // names always offered in the Vendor list, besides those already used on kegs
function allKegs() { return [...(state.ledger || []), ...(state.cooler || [])]; }
function lastDistributor(plu, brewery) {
  const ks = allKegs().filter(k => k.distributor).sort((a, b) => String(b.received_date).localeCompare(String(a.received_date)));
  const byPlu = ks.find(k => plu && String(k.plu) === String(plu));
  if (byPlu) return byPlu.distributor;
  const byBrewery = ks.find(k => brewery && k.vendor === brewery);
  return byBrewery ? byBrewery.distributor : '';
}

function fillFromPlu(form, map) {
  const p = pluInfo(form.elements[map.plu].value);
  if (!p) return;
  if (map.name) form.elements[map.name].value = p.name || '';
  if (map.vendor) form.elements[map.vendor].value = p.vendor || '';
  if (map.category && p.category) form.elements[map.category].value = p.category;
  if (map.retail && p.retail_per_oz) form.elements[map.retail].value = p.retail_per_oz;
  if (map.distributor && !form.elements[map.distributor].value)
    form.elements[map.distributor].value = lastDistributor(p.plu, p.vendor);
}

function renderAll() {
  const box = document.getElementById('tab-content');
  const keep = box ? { tab: currentTab, top: box.scrollTop, left: box.scrollLeft } : null;
  renderAllInner();
  if (!box) return;
  const bar = box.querySelector(':scope > .toolbar');
  box.style.setProperty('--sticky-top', (bar ? bar.offsetHeight : 0) + 'px');
  if (keep && keep.tab === renderAll.lastTab) { box.scrollTop = keep.top; box.scrollLeft = keep.left; }
  else { box.scrollTop = 0; box.scrollLeft = 0; }
  renderAll.lastTab = currentTab;
}
window.addEventListener('resize', () => {
  const box = document.getElementById('tab-content'); if (!box) return;
  const bar = box.querySelector(':scope > .toolbar');
  box.style.setProperty('--sticky-top', (bar ? bar.offsetHeight : 0) + 'px');
});

function renderAllInner() {
  try {
    const cooler = state.cooler || [];
    const taps = state.taps || [];
    const ledger = state.ledger || [];
    const daily = state.daily || [];
    const archive = state.archive || [];
    const unassigned = state.unassigned || [];
    const m = state.meta || {};

    const coolerCount = cooler.filter(k => k.status === 'IN_COOLER').length;
    const activeCount = taps.filter(t => t.keg_id).length;
    const fc = state.forecast || [];
    const fcByKeg = Object.fromEntries(fc.map(f => [f.keg_id, f]));
    // A tap with a beer assigned in PourMyBev but no keg on it in the portal (finished, next keg not on yet) is OUT.
    const outInfo = t => {
      if (t.keg_id || !t.beverage_name) return null;
      const last = ledger.filter(l => l.tap_number === t.tap_number && l.kicked_at)
        .sort((a, b) => String(b.kicked_at).localeCompare(String(a.kicked_at)))[0];
      const plu = String(t.plu || '');
      const spares = cooler.filter(c => c.status === 'IN_COOLER' && plu && String(c.plu) === plu).length;
      return { last, spares, distributor: (last && last.distributor) || '' };
    };
    const outTaps = taps.filter(t => outInfo(t)).length;
    const lowTaps = fc.filter(f => kegAlert(f).pct).length + outTaps;
    const soonList = fc.filter(f => kegAlert(f).days);
    const soonNoSpare = soonList.filter(f => !f.spares_in_cooler && !f.spares_pending).length;
    const totalRev = taps.reduce((s, t) => s + (t.revenue_to_date || 0), 0);
    const noCost = ledger.filter(l => !Number(l.keg_cost)).length;
    const unPours = unassigned.reduce((s, u) => s + u.pour_count, 0);
    const unRev = unassigned.reduce((s, u) => s + u.money, 0);

    document.getElementById('badge-keg-data-date').textContent = m.latest_keg_sales_date || 'No sales yet';
    document.getElementById('badge-backup-source').textContent = m.last_backup_source && m.last_backup_source !== 'None' ? `(${m.last_backup_source})` : '';
    document.getElementById('badge-inventory-date').textContent = m.latest_inventory_date || 'No inventory records';
    document.getElementById('sync-subtext').textContent = `Last Backup Sync: ${m.last_sync_timestamp || 'Never'} | Source: ${m.last_backup_source || 'None'} | Data kept from: ${m.data_start_date || 'all history'}`;
    const st_ = state.settings || {};
    if ((st_.auto_import || []).length)
      document.getElementById('sync-subtext').textContent += ` | Automatic import daily at ${st_.auto_import.join(', ')}` +
        (st_.auto_import_last ? ` (last: ${st_.auto_import_last.slice(0, 120)})` : '');
    if (st_.deliveries_dir)
      document.getElementById('sync-subtext').textContent += ` | Keg delivery CSVs from ${st_.deliveries_dir}` +
        (st_.delivery_last ? ` (last: ${st_.delivery_last.slice(0, 120)})` : '');
    if (st_.backup_to)
      document.getElementById('sync-subtext').textContent += ` | Daily backup copy to ${st_.backup_to}` +
        (st_.backup_last ? ` (last: ${st_.backup_last.slice(0, 160)})` : '');
    const ds = document.getElementById('data-start-input');
    if (ds && document.activeElement !== ds) ds.value = m.data_start_date || '';

    document.getElementById('kpi-cards').innerHTML = `
      <div class="kpi-card"><div class="kpi-title">Active Taps</div><div class="kpi-value">${activeCount} / 30</div></div>
      <div class="kpi-card"><div class="kpi-title">Cooler Backup Kegs</div><div class="kpi-value" style="color: #34d399;">${coolerCount} Kegs</div>
        <div class="kpi-sub">${(() => { const n = (state.bottles || []).reduce((s, b) => s + (b.qty_left > 0 ? b.qty_left : 0), 0); return n ? `+ ${Math.round(n * 100) / 100} bottle(s)` : ''; })()}</div></div>
      <div class="kpi-card clickable" onclick="alertCfg.onlyFlagged=true; saveAlertCfg(); switchTab('taps')"><div class="kpi-title">Low Taps (&lt;${alertCfg.pct ?? '–'}% Left)</div><div class="kpi-value" style="color: #f87171;">${lowTaps} Taps</div><div class="kpi-sub">${outTaps ? `${outTaps} out (no keg) &bull; ` : ''}set % on the tap wall</div></div>
      <div class="kpi-card clickable" onclick="alertCfg.onlyFlagged=true; saveAlertCfg(); switchTab('taps')" style="border-color:${soonList.length ? 'rgba(251,191,36,0.5)' : 'var(--border-color)'};"><div class="kpi-title">Run Out Within ${alertCfg.days ?? '–'} Days</div><div class="kpi-value" style="color: #fbbf24;">${soonList.length} Taps</div><div class="kpi-sub">${soonNoSpare} with no spare in the cooler</div></div>
      <div class="kpi-card"><div class="kpi-title">Active Revenue</div><div class="kpi-value" style="color: #fbbf24;">${usd(totalRev)}</div></div>
      <div class="kpi-card clickable" onclick="switchTab('ledger')" style="border-color: ${noCost ? 'rgba(248,113,113,0.5)' : 'var(--border-color)'};">
        <div class="kpi-title">Kegs Missing Cost</div><div class="kpi-value" style="color: ${noCost ? '#f87171' : '#34d399'};">${noCost}</div>
        <div class="kpi-sub">click to fix in ledger</div></div>
      <div class="kpi-card clickable" onclick="switchTab('unassigned')" style="border-color: ${unPours ? 'rgba(251,191,36,0.5)' : 'var(--border-color)'};">
        <div class="kpi-title">Pours Not Tied to a Keg</div><div class="kpi-value" style="color: ${unPours ? '#fbbf24' : '#34d399'};">${unPours.toLocaleString()}</div>
        <div class="kpi-sub">${usd(unRev)} sales &bull; click to assign</div></div>
      <div class="kpi-card" style="border-color: rgba(251, 191, 36, 0.4);">
        <div class="kpi-title">Latest Sales / Keg Data</div>
        <div style="font-size: 0.9rem; font-weight: bold; color: #fcd34d; margin-top: 0.2rem;">${esc(m.latest_keg_sales_date || '-')}</div>
        <div class="kpi-sub">Tapped: ${esc((m.latest_tapped_date || '-').slice(0,10))}</div>
      </div>
    `;

    const container = document.getElementById('tab-content');
    const movedFrom = id => { const m = (state.moves || []).filter(x => x.keg_id === id); return m.length ? m.map(x => x.from_tap).join(', ') : ''; };
    const tapPath = id => { const m = (state.moves || []).filter(x => x.keg_id === id); return m.length ? [m[0].from_tap].concat(m.map(x => x.to_tap)).join('→') : ''; };
    const editBtn = (id, label='Edit') => `<button onclick="openKegModal(${id})" class="btn-sky btn-xs">${label}</button>`;
    const costCell = (v, digits=2) => Number(v) ? `$${Number(v).toFixed(digits)}` : `<span class="bad">$0 – set cost</span>`;

    if (currentTab === 'taps') {
      const asOf = (fc[0] || {}).data_as_of;
      const shown = taps.filter(t => !alertCfg.onlyFlagged || kegAlert(fcByKeg[t.keg_id]).any || outInfo(t));
      const daysCell = f => {
        if (!f || f.days_left == null) return '<span class="hint">no pours yet</span>';
        const d = f.days_left;
        const txt = d <= 0 ? 'may be empty now' : (d < 1 ? '< 1 day' : `${d.toFixed(d < 10 ? 1 : 0)} days`);
        return `${txt}<div class="hint">${esc(f.runout_date || '')}</div>`;
      };
      const spareCell = f => !f ? '' : ((f.spares_in_cooler || f.spares_pending || f.spare_bottles)
        ? `<span style="color:#34d399;">${(f.spares_in_cooler + f.spares_pending) ? (f.spares_in_cooler + f.spares_pending) + ' in cooler' : ''}${f.spare_bottles ? ((f.spares_in_cooler + f.spares_pending) ? ' + ' : '') + f.spare_bottles + ' bottle(s)' : ''}</span>${f.spares_pending ? '<div class="hint">matched by name</div>' : ''}`
        : (kegAlert(f).any ? `<span class="bad">none – order</span>${f.distributor ? `<div class="hint">from ${esc(f.distributor)}</div>` : ''}` : '<span class="hint">none</span>'));
      container.innerHTML = `
        <div class="toolbar alert-bar">
          <span style="font-weight:600; font-size:0.8rem;">Highlight kegs</span>
          <label class="inl">below <input id="alert-pct" type="text" inputmode="decimal" autocomplete="off" value="${alertCfg.pct ?? ''}" oninput="setAlert('pct', this.value)"> % left</label>
          <span class="legend pct"></span>
          <label class="inl">or running out within <input id="alert-days" type="text" inputmode="decimal" autocomplete="off" value="${alertCfg.days ?? ''}" oninput="setAlert('days', this.value)"> days</label>
          <span class="legend days"></span>
          <label class="inl"><input type="checkbox" ${alertCfg.onlyFlagged ? 'checked' : ''} onchange="setAlert('onlyFlagged', this.checked)" style="width:auto;"> show only highlighted</label>
          <span style="flex:1"></span>
          <a href="/api/pricing.xlsx" class="btn-emerald btn-sm linkbtn" title="Excel what-if workbook: try prices, see predicted sales, profit, keg life and a happy hour">&#x2B07; Pricing planner</a>
          <a href="/api/forecast.csv" class="btn-slate btn-sm linkbtn">&#x2B07; Run-out forecast CSV</a>
        </div>
        ${sizeSuggestionsBox()}
        ${asOf && (Date.now() - parseLocal(asOf).getTime()) > 2 * 86400000
          ? `<div class="warn" style="margin-bottom:0.5rem;">&#x26A0; The latest imported pour is from ${esc(asOf.slice(0,16))}. Kegs have kept pouring since then, so days left are counted down from that date — import a fresh backup for accurate run-out dates.</div>` : ''}
        ${alertCfg.onlyFlagged ? `<div id="flag-filter-bar" class="filter-bar">
            <span>&#x1F50D; Showing <b>${shown.length} of ${taps.length}</b> taps — only highlighted kegs.</span>
            <button type="button" class="btn-sky btn-sm" onclick="setAlert('onlyFlagged', false)">Show all ${taps.length} taps</button>
          </div>` : ''}
        <p class="hint" style="margin:-0.25rem 0 0.75rem;">Days left use each keg's pour rate over the last ${FORECAST_DAYS} days of data (since tapping for newer kegs), counted from the latest imported pour${asOf ? ' (' + esc(asOf.slice(0,16)) + ')' : ''}. Leave a box empty to turn that check off.</p>
        <table>
        <thead><tr>
          <th>Tap</th><th>Keg ID</th><th>PLU</th><th>Beverage</th>
          <th>Brewery / Vendor</th><th>Tapped At</th><th>Size (oz)</th>
          <th>Poured (oz)</th><th>Rem (oz)</th><th>% Left</th>
          <th>Velocity (oz/day)</th><th>Runs out in</th><th>Spare</th><th>Cost/oz</th><th>Profit</th><th>Action</th>
        </tr></thead>
        <tbody>${shown.map(t => { const f = fcByKeg[t.keg_id]; const a = kegAlert(f); const out = outInfo(t);
          if (out) return `
          <tr class="hl-pct">
            <td style="font-weight: bold; color: #fbbf24;">#${t.tap_number}</td>
            <td>-</td>
            <td style="font-family: monospace;">${esc(t.plu)}</td>
            <td style="font-weight: 600;">${esc(t.beverage_name)}</td>
            <td style="color: #94a3b8;">${esc(t.vendor)}${out.distributor ? `<div style="color:#cbd5e1;">${esc(out.distributor)}</div>` : ''}</td>
            <td colspan="5" class="bad" style="font-weight:600;">OUT &ndash; no keg on this tap${out.last ? `<div class="hint" style="font-weight:normal;">keg #${out.last.keg_id} finished ${esc(String(out.last.kicked_at).slice(0, 16))}</div>` : ''}</td>
            <td>-</td>
            <td class="bad">empty now</td>
            <td>${out.spares ? `<span style="color:#34d399;">${out.spares} in cooler</span><div class="hint">put it on</div>`
                 : `<span class="bad">none &ndash; order</span>${out.distributor ? `<div class="hint">from ${esc(out.distributor)}</div>` : ''}`}</td>
            <td>-</td><td>-</td>
            <td style="white-space:nowrap;"><button onclick="openSwapModal(${t.tap_number})" class="btn-slate btn-xs">Swap</button></td>
          </tr>`;
          return `
          <tr class="${a.pct ? 'hl-pct' : (a.days ? 'hl-days' : '')}">
            <td style="font-weight: bold; color: #fbbf24;">#${t.tap_number}${movedFrom(t.keg_id) ? `<div class="hint" style="font-weight:normal;" title="This keg was moved here">from ${movedFrom(t.keg_id)}</div>` : ''}</td>
            <td>${t.keg_id ? '#' + t.keg_id : '-'}</td>
            <td style="font-family: monospace;">${t.keg_id && !String(t.plu || '').trim() ? '<span class="pending" title="Filled in from PourMyBev by the next import">pending</span>' : esc(t.plu)}</td>
            <td style="font-weight: 600;">${t.beverage_name ? esc(t.beverage_name) : '<span class="hint" style="font-weight:normal;">empty</span>'}${t.keg_id ? freshBadge(f) : ''}</td>
            <td style="color: #94a3b8;">${esc(t.vendor)}${t.distributor ? `<div style="color:#cbd5e1;">${esc(t.distributor)}</div>` : ''}</td>
            <td style="color: #94a3b8;">${esc((t.tapped_at || '').slice(0,16))}</td>
            <td>${t.initial_keg_oz || 0}</td>
            <td>${t.poured_to_date_oz || 0}</td>
            <td style="font-weight: 600;">${t.est_remaining_oz ?? 0}</td>
            <td class="${a.pct ? 'bad' : ''}">${t.pct_remaining !== null ? t.pct_remaining + '%' : '-'}</td>
            <td title="${f ? 'since tapped: ' + f.lifetime_velocity + ' oz/day' : ''}">${f ? f.velocity_used : (t.velocity_oz_per_day || 0)}${f ? `<div class="hint">${esc(f.velocity_basis)}</div>` : ''}</td>
            <td class="${a.days ? 'warn-text' : ''}">${t.keg_id ? daysCell(f) : '-'}</td>
            <td>${t.keg_id ? spareCell(f) : ''}</td>
            <td>${t.keg_id ? costCell(t.cost_per_oz, 4) : '-'}</td>
            <td style="color: #34d399; font-weight: 600;">${usd(t.gross_profit_on_pours)}</td>
            <td style="white-space:nowrap;">${t.keg_id ? editBtn(t.keg_id) : ''}
              <button onclick="openSwapModal(${t.tap_number})" class="btn-slate btn-xs">Swap</button>${t.keg_id ? ` <button onclick="openMoveModal(${t.keg_id})" class="btn-slate btn-xs" title="Move this keg to another tap">Move</button> <button onclick="openLevelHelper(${t.tap_number})" class="btn-slate btn-xs" title="Work out the capacity and % full to set on the PMB Wall">PMB level</button>` : ''}</td>
          </tr>`; }).join('')}</tbody></table>
        ${shown.length ? '' : '<div class="empty">No kegs match the highlight settings.</div>'}`;
    } else if (currentTab === 'cooler') {
      const coolerOnly = cooler.filter(k => k.status === 'IN_COOLER');
      const lots = (state.bottles || []).filter(b => b.qty_left > 0);
      const usedLots = (state.bottles || []).filter(b => b.qty_left <= 0);
      const lotRow = b => `<tr class="${b.qty_left > 0 ? '' : 'hint'}">
            <td style="font-weight:bold; color:#34d399;">L${b.lot_id}</td><td style="font-weight:600;">${esc(b.beverage_name)}</td>
            <td style="font-family:monospace;">${b.plu ? esc(b.plu) : '<span class="pending">no PLU</span>'}</td>
            <td>${b.bottle_oz} oz</td><td>${Math.round(b.qty_left * 100) / 100} / ${b.qty_received}</td>
            <td>${usd(b.bottle_cost)}</td><td>${usd(b.value_left)}</td><td>${esc(b.received_date)}</td>
            <td>${esc(b.distributor)}</td><td style="color:#94a3b8;">${esc(b.notes)}</td>
            <td style="white-space:nowrap;">${b.qty_left > 0 ? `<button class="btn-amber btn-xs" onclick="openFillModal('${productKey(b).replace(/'/g, "\\'")}')">Fill keg</button> ` : ''}<button class="btn-sky btn-xs" onclick="openLotModal(${b.lot_id})">Edit</button></td></tr>`;
      const bottlesHtml = `<h3 class="sec" style="margin-top:1.25rem; display:flex; gap:0.75rem; align-items:center;">Bottles on hand
          <button class="btn-emerald btn-xs" onclick="openLotModal(null)">+ Receive Bottles</button>
          <button class="btn-amber btn-xs" onclick="openFillModal()">Fill keg from bottles</button></h3>
        ${(lots.length || usedLots.length) ? `<table><thead><tr><th>Lot</th><th>Product</th><th>PLU</th><th>Bottle</th><th>Left / received</th>
          <th>$/bottle</th><th>Value left</th><th>Received</th><th>Vendor</th><th>Notes</th><th>Action</th></tr></thead>
          <tbody>${lots.map(lotRow).join('')}${usedLots.slice(0, 10).map(lotRow).join('')}</tbody></table>`
          : '<div class="empty">No bottles in stock.</div>'}`;
      container.innerHTML = (coolerOnly.length ? `<table>
        <thead><tr>
          <th>Keg ID</th><th>Status</th><th>PLU</th><th>Beverage</th>
          <th>Category</th><th>Brewery</th><th>Vendor</th><th>Size (oz)</th>
          <th>Keg Cost</th><th>Cost / oz</th><th>Received Date</th><th>Notes</th><th>Action</th>
        </tr></thead>
        <tbody>${coolerOnly.map(k => `
          <tr>
            <td style="font-weight: bold; color: #34d399;">#${k.keg_id}</td>
            <td><span class="pill">${esc(k.status)}</span></td>
            <td style="font-family: monospace;">${!String(k.plu || '').trim() ? '<span class="pending" title="Filled in from PourMyBev by the import after this keg is tapped">pending</span>' : esc(k.plu) + (pluInfo(k.plu) ? '' : ' <span class="bad" title="PLU not in POS catalog – pours will never match this keg">?</span>')}</td>
            <td style="font-weight: 600;">${esc(k.beverage_name)}</td>
            <td>${esc(k.category)}</td>
            <td style="color:#94a3b8;">${esc(k.vendor)}</td>
            <td>${esc(k.distributor)}</td>
            <td>${k.size_oz}</td>
            <td>${costCell(k.keg_cost)}</td>
            <td>$${Number(k.cost_per_oz || 0).toFixed(4)}</td>
            <td>${esc(k.received_date)}</td>
            <td style="color:#94a3b8;">${esc(k.notes)}</td>
            <td><button onclick="openEditModal(${k.keg_id})" class="btn-sky btn-xs">Edit / Delete</button></td>
          </tr>`).join('')}</tbody></table>`
        : `<div class="empty">No kegs in the cooler. Use "+ Receive Keg Delivery" to add some.</div>`) + bottlesHtml;
    } else if (currentTab === 'ledger') {
      const f = ledgerFilter;
      const txt = f.text.toLowerCase();
      const rows = ledger.filter(l => (!f.tap || l.tap_number === Number(f.tap)) &&
        (!txt || `${l.keg_id} ${l.plu} ${l.beverage_name} ${l.vendor} ${l.distributor || ''} ${l.notes || ''}`.toLowerCase().includes(txt)));
      container.innerHTML = `
        <div class="toolbar">
          <select onchange="ledgerFilter.tap=this.value; renderAll();" style="width:auto;">
            <option value="">All taps</option>${Array.from({length:30},(_,i)=>`<option value="${i+1}" ${f.tap==i+1?'selected':''}>Tap ${i+1}</option>`).join('')}
          </select>
          <input id="ledger-search" placeholder="Search keg #, PLU, beverage, brewery, vendor…" value="${esc(f.text)}" oninput="ledgerFilter.text=this.value; renderAll(); const el=document.getElementById('ledger-search'); el.focus(); el.setSelectionRange(el.value.length, el.value.length);" style="max-width:20rem;">
          <span class="hint">${rows.length} of ${ledger.length} kegs</span>
          <span style="flex:1"></span>
          <button onclick="openKegModal(null)" class="btn-emerald btn-sm">+ Add Historical Keg</button>
        </div>
        <table>
        <thead><tr>
          <th>Keg</th><th>Tap</th><th>PLU</th><th>Beverage</th><th>Brewery / Vendor</th><th>Size</th><th>Keg Cost</th><th>Cost/oz</th>
          <th>Tapped At</th><th>Kicked At</th><th>Pours</th><th>Poured oz</th><th>Yield</th><th>Revenue</th><th></th>
        </tr></thead>
        <tbody>${rows.map(l => {
          const y = l.size_oz ? (l.poured_oz / l.size_oz * 100) : 0;
          return `<tr>
            <td style="font-weight: bold;">#${l.keg_id}</td>
            <td style="color: #fbbf24;">Tap ${tapPath(l.keg_id) || l.tap_number}</td>
            <td style="font-family: monospace;">${!String(l.plu || '').trim() ? '<span class="pending">pending</span>' : esc(l.plu)}</td>
            <td style="font-weight: 600;">${esc(l.beverage_name)}${l.notes ? ` <span title="${esc(l.notes)}" style="color:#64748b;">&#x1F4DD;</span>` : ''}</td>
            <td style="color:#94a3b8;">${esc(l.vendor)}${l.distributor ? `<div style="color:#cbd5e1;">${esc(l.distributor)}</div>` : ''}</td>
            <td>${l.size_oz}</td>
            <td>${costCell(l.keg_cost)}</td>
            <td>$${Number(l.cost_per_oz || 0).toFixed(4)}</td>
            <td>${esc(l.tapped_at)}</td>
            <td>${l.kicked_at ? esc(l.kicked_at) : '<span style="color: #34d399; font-weight: 600;">ON TAP</span>'}</td>
            <td>${l.pours || 0}</td>
            <td>${Number(l.poured_oz || 0).toFixed(0)}</td>
            <td class="${l.kicked_at && (y < 70 || y > 115) ? 'bad' : ''}">${y.toFixed(0)}%</td>
            <td>${usd(l.revenue)}</td>
            <td>${editBtn(l.keg_id)}</td>
          </tr>`; }).join('')}</tbody></table>`;
    } else if (currentTab === 'unassigned') {
      container.innerHTML = `
        <p class="hint" style="margin-bottom:0.75rem;">These pours could not be tied to any keg in the ledger — usually products that were on the wall
        before your first import, or rotated off since. The POS only remembers today's line assignments, so tell the portal which tap they were on:
        click <b>Create Keg</b>, pick the tap, and set the real keg size/cost and dates. A long run usually spans several kegs — create the first one
        with an earlier kicked time and the rest of the run will reappear here.</p>
        ${unassigned.length ? `<table>
        <thead><tr><th>Controller feeds taps</th><th>PLU</th><th>Beverage</th><th>First Pour</th><th>Last Pour</th>
          <th>Pours</th><th>Volume (oz)</th><th>Sales</th><th></th></tr></thead>
        <tbody>${unassigned.map(u => {
          const tl = tapsOnDevice(u.device_id);
          return `<tr>
            <td>${tl.length ? tl.join(', ') : '<span class="bad">unknown</span>'}${u.current_tap ? ` <span class="hint">(now tap ${u.current_tap})</span>` : ''}</td>
            <td style="font-family: monospace;">${esc(u.plu)}</td>
            <td style="font-weight:600;">${esc(u.name || ('PLU ' + u.plu))}</td>
            <td>${esc(u.first_ts)}</td><td>${esc(u.last_ts)}</td>
            <td>${u.pour_count}</td><td>${Number(u.volume_oz).toFixed(0)}</td><td>${usd(u.money)}</td>
            <td><button onclick="createKegFromRun(${u.run_id})" class="btn-emerald btn-xs">Create Keg</button></td>
          </tr>`; }).join('')}</tbody></table>` : '<div class="empty">Every pour is tied to a keg. &#x1F389;</div>'}`;
    } else if (currentTab === 'daily') {
      container.innerHTML = `<table>
        <thead><tr>
          <th>Date</th><th>Tap</th><th>Keg ID</th><th>PLU</th>
          <th>Beverage</th><th>Paid pours</th><th>Paid oz</th><th>Comp oz</th><th>Cleaning oz</th>
          <th>Cost/oz</th><th>COGS (all oz)</th><th>Gross Sales</th><th>Happy hr</th><th>Profit</th>
        </tr></thead>
        <tbody>${daily.map(d => `
          <tr>
            <td>${esc(d.sale_date)}</td>
            <td style="color: #fbbf24;">${d.tap_number ? 'Tap ' + d.tap_number : '<span class="hint">off-wall</span>'}</td>
            <td>${d.keg_id ? '#' + d.keg_id : '<span class="bad">none</span>'}</td>
            <td style="font-family: monospace;">${esc(d.plu)}</td>
            <td style="font-weight: 600;">${esc(d.beverage_name)}</td>
            <td>${d.paid_pours}</td>
            <td>${d.paid_oz}</td>
            <td>${d.comp_oz ? d.comp_oz : ''}</td>
            <td class="hint">${d.clean_oz ? d.clean_oz + (d.cleaning_cost ? '' : ' (not counted)') : ''}</td>
            <td>$${Number(d.cost_per_oz).toFixed(4)}</td>
            <td>${usd(d.daily_cogs)}</td>
            <td>${usd(d.gross_sales)}</td>
            <td>${d.hh_sales ? usd(d.hh_sales) : ''}</td>
            <td style="color: #34d399; font-weight: 600;">${usd(d.daily_gross_profit)}</td>
          </tr>`).join('')}</tbody></table>`;
    } else if (currentTab === 'archive') {
      container.innerHTML = `<table>
        <thead><tr>
          <th>Keg ID</th><th>Tap</th><th>Beverage</th><th>Tapped</th><th>Kicked</th><th>Days</th>
          <th>Size (oz)</th><th>Poured (oz)</th><th>Yield %</th>
          <th>Velocity</th><th>Keg Cost</th><th>Revenue</th><th>Net Profit</th><th></th>
        </tr></thead>
        <tbody>${archive.map(a => `
          <tr>
            <td style="font-weight: bold;">#${a.keg_id}</td>
            <td>Tap ${a.tap_number}</td>
            <td style="font-weight: 600;">${esc(a.beverage_name)}</td>
            <td>${esc((a.tapped_at || '').slice(0,10))}</td>
            <td>${esc((a.kicked_at || '').slice(0,10))}</td>
            <td>${a.days_on_tap}d</td>
            <td>${a.size_oz}</td>
            <td>${a.poured_oz}</td>
            <td class="${a.yield_pct < 70 || a.yield_pct > 115 ? 'bad' : ''}">${a.yield_pct}%</td>
            <td>${a.oz_per_day_velocity} oz/d</td>
            <td>${costCell(a.keg_cost)}</td>
            <td>${usd(a.gross_revenue)}</td>
            <td style="font-weight: bold; color: #34d399;">${usd(a.net_profit_actual)}</td>
            <td>${editBtn(a.keg_id)}</td>
          </tr>`).join('')}</tbody></table>`;
    } else if (currentTab === 'eom') {
      renderEom(container);
    } else if (currentTab === 'cards') {
      renderCards(container);
    } else if (currentTab === 'planning') {
      renderPlanning(container);
    } else {
      const log = state.editlog || [];
      const summarize = (b, a) => {
        try {
          b = b ? JSON.parse(b) : {}; a = a ? JSON.parse(a) : {};
          const keys = Object.keys(a).filter(k => String(a[k] ?? '') !== String(b[k] ?? ''));
          return keys.map(k => `<b>${esc(k)}</b>: ${esc(b[k] ?? '–')} &rarr; ${esc(a[k] ?? '–')}`).join('<br>') || '';
        } catch (e) { return ''; }
      };
      container.innerHTML = log.length ? `<table>
        <thead><tr><th>When</th><th>Keg</th><th>Action</th><th>Changes</th></tr></thead>
        <tbody>${log.map(r => `<tr><td style="white-space:nowrap;">${esc(r.logged_at)}</td><td>#${r.keg_id ?? ''}</td>
          <td>${esc(r.action)}</td><td style="font-size:0.75rem;">${summarize(r.before_json, r.after_json)}</td></tr>`).join('')}</tbody></table>`
        : '<div class="empty">No corrections recorded yet.</div>';
    }
  } catch (renderErr) {
    console.error("Render error:", renderErr);
    document.getElementById('tab-content').innerHTML = `<div style="color: #f87171; padding: 1rem;">Render Error: ${esc(renderErr.message)}</div>`;
  }
}

function openReceiveModal() {
  const f = document.getElementById('receive-form');
  f.reset();
  f.elements.received_date.value = nowLocal().slice(0,10);
  const dd = ((state.settings || {}).deliveries_dir);
  document.getElementById('delivery-folder-hint').textContent = dd
    ? `Or put the CSV in ${dd}: it is imported within a few minutes and moved to Imported (or Problems, with a note saying what to fix).` : '';
  document.getElementById('receive-modal').classList.remove('hidden');
}

function openEditModal(kegId) {
  const keg = (state.cooler || []).find(k => k.keg_id === kegId);
  if (!keg) return;
  document.getElementById('edit-title-id').textContent = '#' + keg.keg_id;
  document.getElementById('edit-keg-id').value = keg.keg_id;
  document.getElementById('edit-plu').value = keg.plu;
  document.getElementById('edit-name').value = keg.beverage_name;
  document.getElementById('edit-category').value = keg.category || 'Beer';
  document.getElementById('edit-vendor').value = keg.vendor || '';
  document.getElementById('edit-distributor').value = keg.distributor || '';
  document.getElementById('edit-size-oz').value = keg.size_oz;
  document.getElementById('edit-cost').value = keg.keg_cost;
  document.getElementById('edit-retail').value = keg.retail_per_oz || 0;
  document.getElementById('edit-received-date').value = keg.received_date;
  document.getElementById('edit-notes').value = keg.notes || '';
  document.getElementById('edit-modal').classList.remove('hidden');
}

// ---------- Ledger keg editor (kegs on tap or kicked) ----------
let kegModalOriginal = null;

function openKegModal(kegId, prefill = null) {
  const f = document.getElementById('keg-form');
  f.reset();
  f.elements.tap_number.innerHTML = Array.from({length: 30}, (_, i) => {
    const c = tapCfg(i + 1);
    return `<option value="${i+1}">Tap ${i+1}${c.beverage_name ? ' — now ' + esc(c.beverage_name) : ''}</option>`;
  }).join('');
  const k = kegId ? (state.ledger || []).find(l => l.keg_id === kegId) : prefill;
  kegModalOriginal = kegId ? k : null;
  if (kegId && !k) { showBanner(`Keg #${kegId} not found in ledger.`, true); return; }
  const v = k || { tap_number: 1, category: 'Beer', size_oz: 1984, tapped_at: nowLocal(), kicked_at: '' };
  coolerPrefillBackup = null;
  f.elements.split_by_size.disabled = false;
  f.elements.keg_id.value = kegId || '';
  ['tap_number','plu','beverage_name','category','vendor','distributor','size_oz','keg_cost','retail_per_oz','notes']
    .forEach(n => { if (v[n] !== undefined && v[n] !== null) f.elements[n].value = v[n]; });
  f.elements.received_date.value = (v.received_date || '').slice(0, 10);
  f.elements.tapped_at.value = toInput(v.tapped_at);
  f.elements.kicked_at.value = toInput(v.kicked_at);
  document.getElementById('keg-modal-title').textContent = kegId ? `Edit Keg #${kegId}` : 'Add Historical Keg';
  document.getElementById('keg-modal-hint').innerHTML = kegId
    ? 'Fix any detail of this keg. Daily sales, yields and the archive are recalculated when you save.'
    : (v.hint || 'Record a keg that was on a tap in the past. Pours of this PLU from that tap\'s controller between the tapped and kicked times will be assigned to it.');
  document.getElementById('keg-shift-row').style.display = kegId ? 'flex' : 'none';
  document.getElementById('keg-split-row').style.display = kegId ? 'none' : 'flex';
  // "Use a keg from the cooler" (only when adding a keg)
  const crow = document.getElementById('keg-cooler-row');
  const cooler = (state.cooler || []).filter(c => c.status === 'IN_COOLER');
  if (!kegId && cooler.length) {
    const plu = String(v.plu || ''), name = v.beverage_name || '';
    const words = x => new Set(String(x || '').toLowerCase().match(/[a-z0-9]{3,}/g) || []);
    const nameMatch = (a, b) => {
      const na = String(a || '').toLowerCase().replace(/[^a-z0-9]/g, ''), nb = String(b || '').toLowerCase().replace(/[^a-z0-9]/g, '');
      if (!na || !nb) return false;
      if (na.includes(nb) || nb.includes(na)) return true;
      const wa = words(a); let n = 0; words(b).forEach(w => { if (wa.has(w)) n++; }); return n >= 2;
    };
    const rank = c => (plu && String(c.plu) === plu) ? 0 : ((!String(c.plu || '').trim() && nameMatch(c.beverage_name, name)) ? 1 : 2);
    const sorted = cooler.slice().sort((a, b) => rank(a) - rank(b) || String(a.received_date).localeCompare(String(b.received_date)) || a.keg_id - b.keg_id);
    const tag = r => r === 0 ? ' — same PLU' : (r === 1 ? ' — name matches' : '');
    document.getElementById('keg-cooler-select').innerHTML = '<option value="">— none: enter the details below —</option>' +
      sorted.map(c => `<option value="${c.keg_id}">#${c.keg_id} ${esc(c.beverage_name)} (${c.plu ? 'PLU ' + esc(c.plu) : 'PLU pending'}, ${c.size_oz} oz, ${usd(c.keg_cost)}, rec'd ${esc(c.received_date)})${tag(rank(c))}</option>`).join('');
    crow.style.display = '';
  } else {
    document.getElementById('keg-cooler-select').innerHTML = '';
    crow.style.display = 'none';
  }
  document.getElementById('keg-delete-btn').style.display = kegId ? '' : 'none';
  const kegMoves = kegId ? (state.moves || []).filter(m => m.keg_id === kegId) : [];
  document.getElementById('keg-untap-btn').style.display = (kegId && !k.kicked_at && !kegMoves.length) ? '' : 'none';
  document.getElementById('keg-off-row').style.display = (kegId && k.kicked_at) ? '' : 'none';
  if (kegId && k.kicked_at) {
    document.getElementById('keg-off-reason').value = k.kick_reason || 'empty';
    document.getElementById('keg-off-note').value = k.kick_note || '';
  }
  document.getElementById('keg-dry-btn').style.display =
    (kegId && k.kicked_at && (k.poured_oz || 0) > 0 && (k.poured_oz || 0) < (k.size_oz || 0) - 0.5) ? '' : 'none';
  document.getElementById('keg-move-btn').style.display = (kegId && !k.kicked_at) ? '' : 'none';
  const mvr = document.getElementById('keg-move-row');
  if (kegMoves.length) {
    document.getElementById('keg-move-list').innerHTML = `Tapped on tap <b>${kegMoves[0].from_tap}</b> at ${esc(String(k.tapped_at).slice(0,16))}; ` +
      kegMoves.map(m => `moved to tap <b>${m.to_tap}</b> at ${esc(String(m.moved_at).slice(0,16))}${m.source === 'import' ? ' (found by import)' : ''}`).join('; ') + '.';
    document.getElementById('keg-undo-move-btn').style.display = k.kicked_at ? 'none' : '';
    mvr.style.display = '';
  } else mvr.style.display = 'none';
  const coolerKegs = (state.cooler || []).filter(c => c.status === 'IN_COOLER');
  const tr = document.getElementById('keg-topup-row');
  if (kegId && !k.kicked_at) {
    const st = bottlesFor(k.plu, k.beverage_name);
    document.getElementById('topup-bottles').value = '';
    document.getElementById('topup-stock').textContent = st.left ? `${st.left} bottle(s) in stock` : 'no bottles of this product in stock';
    tr.style.display = st.left ? '' : 'none';
  } else tr.style.display = 'none';
  const cr = document.getElementById('keg-credit-row');
  if (kegId) {
    document.getElementById('credit-amount').value = k.credit_amount ? k.credit_amount : '';
    document.getElementById('credit-date').value = (k.credit_date || '').slice(0, 10);
    document.getElementById('credit-note').value = k.credit_note || '';
    cr.style.display = '';
  } else cr.style.display = 'none';
  const mr = document.getElementById('keg-merge-row');
  if (kegId && coolerKegs.length) {
    const score = c => (String(c.plu || '') === String(k.plu || '') ? 0 : (!String(c.plu || '').trim() ? 1 : 2));
    const sorted = coolerKegs.slice().sort((a, b) => score(a) - score(b) || String(a.received_date).localeCompare(String(b.received_date)));
    document.getElementById('keg-merge-select').innerHTML = sorted.map(c =>
      `<option value="${c.keg_id}">#${c.keg_id} ${esc(c.beverage_name)} — ${c.plu ? 'PLU ' + esc(c.plu) : 'PLU pending'}, ${c.size_oz} oz, ${usd(c.keg_cost)}, rec'd ${esc(c.received_date)}</option>`).join('');
    mr.style.display = '';
  } else mr.style.display = 'none';
  document.getElementById('keg-save-btn').textContent = kegId ? 'Save Changes' : 'Add Keg';
  updateKegWarnings();
  document.getElementById('keg-modal').classList.remove('hidden');
}

let coolerPrefillBackup = null;
function fillFromCoolerKeg() {
  const f = document.getElementById('keg-form');
  const id = document.getElementById('keg-cooler-select').value;
  const fields = ['size_oz', 'keg_cost', 'vendor', 'distributor', 'category', 'received_date', 'retail_per_oz', 'notes', 'plu', 'beverage_name'];
  if (!coolerPrefillBackup) coolerPrefillBackup = Object.fromEntries(fields.map(n => [n, f.elements[n].value]));
  const split = f.elements.split_by_size;
  if (!id) {                                   // back to "none": restore what was there before
    fields.forEach(n => { f.elements[n].value = coolerPrefillBackup[n]; });
    coolerPrefillBackup = null;
    split.disabled = false;
    updateKegWarnings();
    return;
  }
  const c = (state.cooler || []).find(k => String(k.keg_id) === id);
  if (!c) return;
  const b = coolerPrefillBackup;
  f.elements.size_oz.value = c.size_oz;
  f.elements.keg_cost.value = c.keg_cost;
  f.elements.vendor.value = c.vendor || b.vendor;
  f.elements.distributor.value = c.distributor || b.distributor;
  if (c.category) f.elements.category.value = c.category;
  f.elements.received_date.value = (c.received_date || b.received_date || '').slice(0, 10);
  f.elements.retail_per_oz.value = Number(b.retail_per_oz) ? b.retail_per_oz : (c.retail_per_oz || '');
  f.elements.plu.value = b.plu || c.plu || '';
  f.elements.beverage_name.value = b.beverage_name || c.beverage_name;
  f.elements.notes.value = [c.notes, `Received keg #${c.keg_id}`].filter(Boolean).join(' | ');
  split.checked = false; split.disabled = true;   // one cooler keg = one keg
  updateKegWarnings();
}

function clearKicked(e) {
  e.preventDefault();
  document.getElementById('keg-form').elements.kicked_at.value = '';
  updateKegWarnings();
}

function updateKegWarnings() {
  const f = document.getElementById('keg-form');
  const size = Number(f.elements.size_oz.value), cost = Number(f.elements.keg_cost.value);
  const t0 = parseLocal(f.elements.tapped_at.value), t1 = f.elements.kicked_at.value ? parseLocal(f.elements.kicked_at.value) : null;
  const days = t0 ? (((t1 || new Date()) - t0) / 86400000) : 0;
  document.getElementById('keg-calc').textContent =
    `Cost/oz: $${size > 0 ? (cost / size).toFixed(4) : '–'}  •  ${t1 ? 'On tap' : 'On tap so far'}: ${days.toFixed(1)} days`;
  const warn = [];
  const plu = f.elements.plu.value.trim(), tap = Number(f.elements.tap_number.value);
  if (!plu) warn.push(t1 ? 'A finished keg needs its PLU, or none of its pours can be counted.'
                        : 'PLU pending: the next import fills it in from PourMyBev once this keg is set up on the tap. Until then its pours are not counted against it.');
  if (plu && !pluInfo(plu)) warn.push(`PLU ${esc(plu)} is not in the POS catalog — no pours will match this keg.`);
  if (!cost) warn.push('Keg cost is $0 — COGS and profit for this keg will be wrong until you enter it.');
  if (t0 && t1 && t1 <= t0) warn.push('Kicked time must be after tapped time.');
  const rec = f.elements.received_date.value;
  if (rec && t0 && rec > f.elements.tapped_at.value.slice(0, 10))
    warn.push(`Received ${esc(rec)} is after the tapped time — check the dates. If this keg was tapped earlier, it is probably a different keg; if it arrived earlier, fix the received date.`);
  if (!t1 && plu && tapCfg(tap).current_plu && String(tapCfg(tap).current_plu) !== plu)
    warn.push(`The POS says tap ${tap} is pouring PLU ${esc(tapCfg(tap).current_plu)}. An on-tap keg with a different PLU will be swapped out on the next import.`);
  const el = document.getElementById('keg-warnings');
  el.innerHTML = warn.map(w => '&#x26A0; ' + w).join('<br>');
  el.classList.toggle('hidden', !warn.length);
}

async function submitKegForm(e) {
  e.preventDefault();
  const f = e.target;
  const payload = Object.fromEntries(new FormData(f).entries());
  payload.shift_neighbors = f.elements.shift_neighbors.checked;
  payload.split_by_size = !payload.keg_id && f.elements.split_by_size.checked;
  payload.kicked_at = f.elements.kicked_at.value;
  try {
    if (payload.keg_id) {
      await api('/api/update_ledger_keg', payload);
      showBanner(`Keg #${payload.keg_id} updated — sales & archive recalculated.`);
    } else {
      const out = await api('/api/add_ledger_keg', payload);
      showBanner(out.keg_ids
        ? `Created ${out.keg_ids.length} kegs (#${out.keg_ids[0]}–#${out.keg_ids[out.keg_ids.length-1]}) on tap ${payload.tap_number} — pours re-assigned.`
        : (out.from_cooler
            ? `Cooler keg #${out.keg_id} is now in the ledger on tap ${payload.tap_number} and has left the cooler — pours re-assigned.`
            : `Added keg #${out.keg_id} to tap ${payload.tap_number} — pours re-assigned.`));
    }
    closeModals();
    loadState();
  } catch (err) { showBanner('Not saved: ' + err.message, true); }
}

async function mergeCoolerKeg() {
  const id = document.getElementById('keg-form').elements.keg_id.value;
  const cid = document.getElementById('keg-merge-select').value;
  if (!cid) return;
  if (!confirm(`Copy cooler keg #${cid}'s cost, size and details onto keg #${id} and remove #${cid} from the cooler?`)) return;
  try {
    const out = await api('/api/merge_cooler_keg', { keg_id: id, cooler_keg_id: cid });
    closeModals(); showBanner(out.message); loadState();
  } catch (err) { showBanner('Not merged: ' + err.message, true); }
}

async function deleteLedgerKeg() {
  const id = document.getElementById('keg-form').elements.keg_id.value;
  if (!confirm(`Permanently delete keg #${id} from the ledger? Its pours will show as unassigned.`)) return;
  try {
    await api('/api/delete_ledger_keg', { keg_id: id });
    closeModals(); showBanner(`Deleted keg #${id}.`); loadState();
  } catch (err) { showBanner('Delete failed: ' + err.message, true); }
}

async function untapLedgerKeg() {
  const id = document.getElementById('keg-form').elements.keg_id.value;
  if (!confirm(`Undo tapping keg #${id}? It goes back to the cooler and the keg it replaced (if any) goes back on the tap.`)) return;
  try {
    await api('/api/untap_keg', { keg_id: id });
    closeModals(); showBanner(`Keg #${id} returned to the cooler.`); loadState();
  } catch (err) { showBanner('Undo failed: ' + err.message, true); }
}

function createKegFromRun(runId) {
  const u = (state.unassigned || []).find(r => r.run_id === runId);
  if (!u) return;
  const taps = tapsOnDevice(u.device_id);
  const tap = u.current_tap || taps[0] || 1;
  const last = parseLocal(u.last_ts);
  const kicked = last ? fmtLocal(new Date(last.getTime() + 1000)) : '';
  openKegModal(null, {
    tap_number: tap, plu: u.plu, beverage_name: u.name || ('PLU ' + u.plu), category: u.category || 'Beer',
    vendor: u.vendor || '', distributor: lastDistributor(u.plu, u.vendor), retail_per_oz: u.retail_per_oz || 0, size_oz: tapCfg(tap).default_keg_size_oz || 1984,
    keg_cost: '', received_date: u.first_ts.slice(0, 10), tapped_at: u.first_ts, kicked_at: kicked,
    notes: 'Historical keg entered from unassigned pours',
    hint: `${u.pour_count} pours / ${Number(u.volume_oz).toFixed(0)} oz of <b>${esc(u.name || u.plu)}</b> ` +
          `from ${esc(u.first_ts)} to ${esc(u.last_ts)}. ` +
          (taps.length > 1 ? `This controller feeds taps <b>${taps.join(', ')}</b> — pick the one it was on. ` : '') +
          `That is about <b>${(u.volume_oz / (tapCfg(tap).default_keg_size_oz || 1984)).toFixed(1)}</b> kegs at the size below — ` +
          `tick "split it automatically", or shorten the kicked time to when the first keg ran out.`
  });
}

function openMoveModal(kegId) {
  const t = (state.taps || []).find(x => x.keg_id === kegId);
  if (!t) { showBanner(`Keg #${kegId} is not on a tap.`, true); return; }
  closeModals();
  const f = document.getElementById('move-form');
  f.elements.keg_id.value = kegId;
  document.getElementById('move-keg-desc').innerHTML = `Keg <b>#${kegId}</b> ${esc(t.beverage_name)} on tap <b>${t.tap_number}</b> — ` +
    `${t.est_remaining_oz ?? '?'} of ${t.initial_keg_oz} oz left (${t.pct_remaining ?? '?'}%).`;
  document.getElementById('move-to').innerHTML = (state.taps || []).filter(x => x.tap_number !== t.tap_number).map(x =>
    `<option value="${x.tap_number}">Tap ${x.tap_number} — ${x.keg_id ? esc(x.beverage_name) + ' (keg #' + x.keg_id + ', ' + (x.pct_remaining ?? '?') + '% left)' : 'empty'}</option>`).join('');
  f.elements.moved_at.value = toInput(nowLocal());
  f.dataset.fromTap = t.tap_number;
  syncMoveOther();
  document.getElementById('move-modal').classList.remove('hidden');
}

function syncMoveOther() {
  const f = document.getElementById('move-form');
  const dest = (state.taps || []).find(x => x.tap_number === Number(f.elements.to_tap.value));
  const row = document.getElementById('move-other-row');
  if (dest && dest.keg_id) {
    document.getElementById('move-other-label').innerHTML = `Tap ${dest.tap_number} has keg #${dest.keg_id} ${esc(dest.beverage_name)} on it. What happens to it?`;
    document.getElementById('move-other').innerHTML =
      `<option value="swap">Swap places: it moves to tap ${f.dataset.fromTap}</option>` +
      `<option value="kick">It is finished (kicked) at the move time</option>`;
    row.style.display = '';
  } else { row.style.display = 'none'; document.getElementById('move-other').innerHTML = '<option value="kick"></option>'; }
}

async function submitMove(e) {
  e.preventDefault();
  const payload = Object.fromEntries(new FormData(e.target).entries());
  try {
    const out = await api('/api/move_keg', payload);
    closeModals(); showBanner(out.message); loadState();
  } catch (err) { showBanner('Not moved: ' + err.message, true); }
}

async function undoMoveKeg() {
  const id = document.getElementById('keg-form').elements.keg_id.value;
  if (!confirm(`Undo the last move of keg #${id}? It goes back to the tap it came from (a keg it swapped with goes back too, and a keg the move finished goes back on tap).`)) return;
  try {
    const out = await api('/api/undo_move', { keg_id: id });
    closeModals(); showBanner(out.message); loadState();
  } catch (err) { showBanner('Undo failed: ' + err.message, true); }
}

function openSwapModal(defaultTap = 1) {
  const taps = state.taps || [];
  const tapSel = document.getElementById('swap-tap-select');
  tapSel.innerHTML = taps.map(t => `<option value="${t.tap_number}" ${t.tap_number===defaultTap?'selected':''}>Tap ${t.tap_number} — Currently: ${esc(t.beverage_name || 'empty')}${t.keg_id ? ' (Keg #' + t.keg_id + ')' : ''}</option>`).join('');
  const coolerKegs = (state.cooler || []).filter(k => k.status === 'IN_COOLER');
  const kegSel = document.getElementById('swap-keg-select');
  kegSel.innerHTML = coolerKegs.length
    ? coolerKegs.map(k => `<option value="${k.keg_id}">Keg #${k.keg_id}: ${esc(k.beverage_name)} (${k.plu ? 'PLU ' + esc(k.plu) : 'PLU pending'} | ${k.size_oz} oz | ${usd(k.keg_cost)})</option>`).join('')
    : `<option value="">No kegs in cooler — receive a keg first!</option>`;
  document.getElementById('swap-timestamp').value = toInput(nowLocal());
  document.getElementById('swap-plu').value = '';
  const syncPluRow = () => {
    const k = coolerKegs.find(c => String(c.keg_id) === kegSel.value);
    document.getElementById('swap-plu-row').style.display = (k && !String(k.plu || '').trim()) ? '' : 'none';
  };
  kegSel.onchange = syncPluRow; syncPluRow();
  const reasonSel = document.getElementById('swap-reason');
  const syncReasonHint = () => {                 // v48: what each reason does to the keg coming off
    const t = taps.find(x => String(x.tap_number) === tapSel.value);
    if (!t || !t.keg_id) return;
    const poured = Math.round(t.poured_to_date_oz || 0), size = Math.round(t.initial_keg_oz || 0), left = Math.max(size - poured, 0);
    const f = ((state.forecast || []).find(x => x.keg_id === t.keg_id)) || {};
    const hint = {
      empty: `Normal: it poured ${poured} of ${size} oz; anything left (${left} oz) shows as unaccounted on Month-End.`,
      ran_dry: `It poured ${poured} of ${size} oz and is really empty: its size becomes ${poured} oz, so Month-End shows no waste. Its cost stays the same, so its cost per ounce goes up.` +
        (poured < size / 2 ? ` <b class="bad">More than half of this keg is unpoured: if it was pulled because it was bad or stale, choose that instead (the beer left is waste).</b>` : ''),
      bad: `The ${left} oz left show as waste on Month-End. Enter the distributor credit on the keg when it comes (Keg Ledger → Edit → Credit from the distributor).`,
      stale: `The ${left} oz left show as waste (spoiled) on Month-End.` + (f.days_on_tap ? ` It was on tap ${f.days_on_tap} days (fresh for ${Math.round(f.fresh_days)}); Planning learns from this.` : ''),
      other: `The ${left} oz left show as waste on Month-End; say why in the note.`,
    }[reasonSel.value];
    document.getElementById('swap-reason-hint').innerHTML = hint;
  };
  const syncOffRow = () => {
    const t = taps.find(x => String(x.tap_number) === tapSel.value);
    const row = document.getElementById('swap-off-row');
    document.getElementById('swap-note').value = '';
    if (t && t.keg_id) {
      document.getElementById('swap-off-label').textContent = `Why is keg #${t.keg_id} (${t.beverage_name}) coming off?`;
      reasonSel.value = 'empty';
      row.style.display = 'flex';
      syncReasonHint();
    } else row.style.display = 'none';
  };
  reasonSel.onchange = syncReasonHint;
  tapSel.onchange = syncOffRow; syncOffRow();
  document.getElementById('swap-modal').classList.remove('hidden');
}

// ---------- v50: updates ----------
function renderUpdatePanel() {
  const u = ((state.settings || {}).update) || {};
  document.getElementById('upd-info').innerHTML = `This is <b>${esc(u.current || '')}</b>. ` + (u.channel ? `New versions come from <code>${esc(u.channel)}</code>.` : 'Updates are off: no update channel is set (start it with <code>--update-channel URL</code>).') +
    (u.git ? ' This copy is a Git checkout: update it with <code>git pull</code>.' : '') +
    (u.last ? `<br>Last: ${esc(u.last)}` : '') +
    (u.tasks ? `<br>Task Scheduler: <span class="${/MISSING|missing|could not/.test(u.tasks) ? 'bad' : ''}">${esc(u.tasks)}</span>` : '');
  document.getElementById('upd-auto-row').style.display = u.live ? 'flex' : 'none';
  document.getElementById('upd-auto').checked = !!u.auto;
  document.getElementById('upd-at').textContent = u.at || '';
  document.getElementById('upd-install').style.display = 'none';
  document.getElementById('upd-result').textContent = '';
}
async function saveUpdateAuto(on) {
  try { await api('/api/update_settings', { auto: on }); showBanner(on ? 'Automatic updates on.' : 'Automatic updates off.'); loadState(); }
  catch (err) { showBanner('Not saved: ' + err.message, true); }
}
async function checkUpdate() {
  const out = document.getElementById('upd-result');
  out.textContent = 'Checking...';
  try {
    const r = await api('/api/check_update', {});
    out.textContent = r.available ? `${r.version} is available (${r.date || ''}).\n${r.notes || ''}` : `Up to date: ${r.current} is the newest version.`;
    document.getElementById('upd-install').style.display = r.available ? '' : 'none';
  } catch (err) { out.textContent = 'Could not check: ' + err.message; }
}
async function installUpdate() {
  if (!confirm('Install the new version now? PMB Inventory Manager restarts (about 10 seconds); a copy of the database is saved first.')) return;
  const out = document.getElementById('upd-result');
  out.textContent = 'Installing...';
  try {
    const r = await api('/api/install_update', {});
    out.textContent = r.message;
    setTimeout(() => location.reload(), 12000);
  } catch (err) { out.textContent = 'Not installed: ' + err.message; }
}

function openSettingsModal() {
  const st = state.settings || {};
  renderUpdatePanel();
  const cts = state.card_types || [];
  document.getElementById('set-cleaning-waste').checked = !!st.cleaning_as_waste;
  document.getElementById('set-cleaning-loss').value = st.cleaning_loss_oz || 0;
  const cleanOz = cts.filter(c => c.class === 'cleaning').reduce((a, c) => a + (c.zero_oz || 0), 0);
  document.getElementById('set-cleaning-note').textContent = cleanOz
    ? `${Math.round(cleanOz).toLocaleString()} oz of cleaning-card pours in the database.` : '';
  document.getElementById('set-card-types').innerHTML = cts.length ? `<table>
    <thead><tr><th>Card type</th><th>Staff cards named</th><th>Pours</th><th>$0 pours</th><th>$0 oz</th><th>A $0 pour is</th></tr></thead>
    <tbody>${cts.map(c => `<tr><td>${c.card_type}</td><td class="hint" style="max-width:16rem;">${esc(c.staff_names || '(customer cards)')}</td>
      <td>${(c.pours || 0).toLocaleString()}</td><td>${(c.zero_pours || 0).toLocaleString()}</td><td>${Math.round(c.zero_oz || 0).toLocaleString()}</td>
      <td>${(!c.staff_names && !c.zero_pours) ? '<span class="hint">customer cards – always charged</span>' : `<select data-ctype="${c.card_type}" style="width:auto;">
        <option value="comp" ${c.class === 'comp' ? 'selected' : ''}>comp</option>
        <option value="cleaning" ${c.class === 'cleaning' ? 'selected' : ''}>cleaning</option></select>
        ${c.user_set ? '<span class="hint">set by you</span>' : ''}`}</td></tr>`).join('')}</tbody></table>`
    : '<p class="hint">No card types yet — import a backup first.</p>';
  const hh = state.happy_hours || [];
  document.getElementById('set-happy-hours').innerHTML = hh.length ? `<table>
    <thead><tr><th>Event</th><th>From</th><th>To</th><th>Products</th></tr></thead>
    <tbody>${hh.map(h => `<tr><td>${esc(h.name)}${h.price_level > 0 ? '' : ' <span class="hint">(no price change – ignored)</span>'}</td><td>${esc(h.start_ts.slice(0,16))}</td><td>${esc(h.end_ts.slice(0,16))}</td>
      <td class="hint">${h.affected_plus ? 'PLUs ' + esc(h.affected_plus) : 'all'}</td></tr>`).join('')}</tbody></table>`
    : '<p class="hint">No happy hours found in the last imported backup.</p>';
  document.getElementById('settings-modal').classList.remove('hidden');
}

async function saveSettings() {
  const classes = {};
  document.querySelectorAll('#set-card-types select[data-ctype]').forEach(sel => { classes[sel.dataset.ctype] = sel.value; });
  try {
    const out = await api('/api/settings', { cleaning_as_waste: document.getElementById('set-cleaning-waste').checked,
      cleaning_loss_oz: document.getElementById('set-cleaning-loss').value || 0, card_classes: classes });
    closeModals(); showBanner(out.message); loadState();
  } catch (err) { showBanner('Settings not saved: ' + err.message, true); }
}

// ---------- Bottles ----------
const productKey = b => (String(b.plu || '').trim() ? 'plu:' + String(b.plu).trim() : 'name:' + String(b.beverage_name || '').trim().toLowerCase());
function bottlesFor(plu, name) {
  const key = productKey({plu, beverage_name: name});
  const lots = (state.bottles || []).filter(b => productKey(b) === key && b.qty_left > 0)
    .sort((a, b) => String(a.received_date).localeCompare(String(b.received_date)) || a.lot_id - b.lot_id);
  return { lots, left: Math.round(lots.reduce((s, b) => s + b.qty_left, 0) * 100) / 100 };
}

function openLotModal(lotId) {
  const f = document.getElementById('bottle-form');
  f.reset();
  const lot = lotId ? (state.bottles || []).find(b => b.lot_id === lotId) : null;
  document.getElementById('bottle-modal-title').textContent = lot ? `Bottle lot #${lot.lot_id}` : 'Receive Bottles';
  f.elements.lot_id.value = lot ? lot.lot_id : '';
  if (lot) {
    ['plu', 'beverage_name', 'category', 'vendor', 'distributor', 'bottle_oz', 'qty_received', 'bottle_cost', 'notes']
      .forEach(n => { f.elements[n].value = lot[n] ?? ''; });
    f.elements.received_date.value = lot.received_date;
    const opt = [...f.elements.bottle_size.options].find(o => o.value && Math.abs(Number(o.value) - lot.bottle_oz) < 0.05);
    f.elements.bottle_size.value = opt ? opt.value : '';
    document.getElementById('lot-left').value = lot.qty_left;
    document.getElementById('lot-reason').value = '';
  } else {
    f.elements.category.value = 'Liquor';
    f.elements.bottle_size.value = '59.2';
    f.elements.bottle_oz.value = 59.2;
    f.elements.received_date.value = nowLocal().slice(0, 10);
  }
  document.getElementById('lot-adjust-row').style.display = lot ? '' : 'none';
  document.getElementById('lot-delete-btn').style.display = lot ? '' : 'none';
  document.getElementById('lot-save-btn').textContent = lot ? 'Save changes' : 'Save bottles';
  lotCalc();
  document.getElementById('bottle-modal').classList.remove('hidden');
}
function lotSizeChanged() {
  const f = document.getElementById('bottle-form');
  if (f.elements.bottle_size.value) f.elements.bottle_oz.value = f.elements.bottle_size.value;
  lotCalc();
}
function lotCalc() {
  const f = document.getElementById('bottle-form');
  const n = Number(f.elements.qty_received.value), oz = Number(f.elements.bottle_oz.value), c = Number(f.elements.bottle_cost.value);
  document.getElementById('lot-calc').textContent = (n && oz) ? `${n} bottle(s) = ${(n * oz).toFixed(1)} oz, ${usd(n * c)} total, $${oz ? (c / oz).toFixed(4) : '–'}/oz` : '';
}
async function submitLot(e) {
  e.preventDefault();
  const payload = Object.fromEntries(new FormData(e.target).entries());
  try { const out = await api('/api/bottles/save', payload); closeModals(); showBanner(out.message); loadState(); }
  catch (err) { showBanner('Not saved: ' + err.message, true); }
}
async function adjustLot() {
  const f = document.getElementById('bottle-form');
  try {
    const out = await api('/api/bottles/adjust', { lot_id: f.elements.lot_id.value, bottles_left: document.getElementById('lot-left').value,
                                                   reason: document.getElementById('lot-reason').value });
    closeModals(); showBanner(out.message); loadState();
  } catch (err) { showBanner('Not saved: ' + err.message, true); }
}
async function deleteLot() {
  const id = document.getElementById('bottle-form').elements.lot_id.value;
  if (!confirm(`Delete bottle lot #${id}?`)) return;
  try { const out = await api('/api/bottles/delete', { lot_id: id }); closeModals(); showBanner(out.message); loadState(); }
  catch (err) { showBanner('Not deleted: ' + err.message, true); }
}

function openFillModal(preKey) {
  const f = document.getElementById('fill-form');
  f.reset();
  const groups = {};
  (state.bottles || []).filter(b => b.qty_left > 0).forEach(b => {
    const k = productKey(b);
    groups[k] = groups[k] || { key: k, plu: b.plu || '', name: b.beverage_name, left: 0 };
    groups[k].left += b.qty_left;
  });
  const list = Object.values(groups);
  if (!list.length) { showBanner('No bottles in stock — use "+ Receive Bottles" first.', true); return; }
  f.elements.product.innerHTML = list.map(g => `<option value="${esc(g.key)}">${esc(g.name)}${g.plu ? ' (PLU ' + esc(g.plu) + ')' : ''} — ${Math.round(g.left * 100) / 100} bottle(s) in stock</option>`).join('');
  if (preKey) f.elements.product.value = preKey;
  f.elements.filled_at.value = toInput(nowLocal());
  f.elements.tap_number.innerHTML = Array.from({length: 30}, (_, i) => `<option value="${i + 1}">Tap ${i + 1}${tapCfg(i + 1).beverage_name ? ' — now ' + esc(tapCfg(i + 1).beverage_name) : ''}</option>`).join('');
  const g = list.find(x => x.key === f.elements.product.value) || list[0];
  const t = (state.tapcfg || []).find(c => g.plu && String(c.current_plu) === String(g.plu));
  if (t) f.elements.tap_number.value = t.tap_number;
  document.getElementById('fill-tap-row').style.display = 'none';
  fillCalc();
  document.getElementById('fill-modal').classList.remove('hidden');
}
function fillCalc() {
  const f = document.getElementById('fill-form');
  const key = f.elements.product.value, want = Number(f.elements.bottles.value);
  const lots = (state.bottles || []).filter(b => productKey(b) === key && b.qty_left > 0)
    .sort((a, b) => String(a.received_date).localeCompare(String(b.received_date)) || a.lot_id - b.lot_id);
  let need = want, oz = 0, cost = 0;
  for (const l of lots) { if (need <= 0) break; const t = Math.min(l.qty_left, need); oz += t * l.bottle_oz; cost += t * l.bottle_cost; need -= t; }
  const el = document.getElementById('fill-calc');
  el.innerHTML = !want ? '' : (need > 1e-9 ? `<span class="bad">Only ${lots.reduce((s, l) => s + l.qty_left, 0)} bottle(s) in stock.</span>`
    : `Keg will be <b>${oz.toFixed(1)} oz</b> costing <b>${usd(cost)}</b> ($${(cost / oz).toFixed(4)}/oz).`);
}
async function submitFill(e) {
  e.preventDefault();
  const f = e.target;
  const key = f.elements.product.value;
  const lot = (state.bottles || []).find(b => productKey(b) === key);
  const payload = { plu: lot.plu || '', beverage_name: lot.beverage_name, bottles: f.elements.bottles.value,
                    filled_at: f.elements.filled_at.value, notes: f.elements.notes.value };
  if (f.elements.tap_now.checked) { payload.tap_number = f.elements.tap_number.value; payload.tapped_at = f.elements.filled_at.value; }
  try { const out = await api('/api/bottles/fill', payload); closeModals(); showBanner(out.message); loadState(); }
  catch (err) { showBanner('Not filled: ' + err.message, true); }
}
async function saveKegCredit() {
  const id = document.getElementById('keg-form').elements.keg_id.value;
  const body = { keg_id: id, credit_amount: document.getElementById('credit-amount').value || 0,
                 credit_date: document.getElementById('credit-date').value, credit_note: document.getElementById('credit-note').value };
  try {
    const out = await api('/api/keg_credit', body);
    closeModals(); showBanner(out.message); loadState();
  } catch (err) { showBanner('Credit not saved: ' + err.message, true); }
}

async function topUpKeg() {
  const f = document.getElementById('keg-form');
  const id = f.elements.keg_id.value, n = document.getElementById('topup-bottles').value;
  if (!n) return;
  const k = (state.ledger || []).find(l => String(l.keg_id) === String(id)) || {};
  try {
    const out = await api('/api/bottles/top_up', { keg_id: id, bottles: n, plu: k.plu || '', beverage_name: k.beverage_name });
    closeModals(); showBanner(out.message); loadState();
  } catch (err) { showBanner('Not topped up: ' + err.message, true); }
}

function openPowerModal() {
  const sys = state.system || {};
  document.getElementById('power-where').innerHTML =
    `Running on <b>${esc(sys.host || '?')}</b> since ${esc(sys.started_at || '?')}.`;
  const rb = document.getElementById('restart-btn'), sb = document.getElementById('stop-btn');
  rb.disabled = !sys.can_restart;
  document.getElementById('restart-note').textContent = sys.can_restart ? '' :
    'Not available: the portal was started with --no-supervisor.';
  sb.disabled = !sys.can_stop;
  document.getElementById('stop-note').innerHTML = sys.can_stop ? '' :
    `Only available on the computer running the portal (${esc(sys.host || '')}), because it cannot be started again from a browser.`;
  document.getElementById('power-modal').classList.remove('hidden');
}

async function powerAction(action) {
  const sys = state.system || {};
  const q = action === 'stop'
    ? `Stop the PMB Inventory Manager on ${sys.host}? Nobody will be able to use the page until it is started again on that computer with:\n\n${sys.start_command}`
    : 'Restart the PMB Inventory Manager now? Anyone using it will see it reconnect in a few seconds.';
  if (!confirm(q)) return;
  try {
    await api('/api/stop_restart', { action });
  } catch (err) { showBanner(err.message, true); return; }
  closeModals();
  if (action === 'stop') {
    document.body.innerHTML = `<div style="max-width:36rem;margin:15vh auto;padding:2rem;background:#1e293b;border:1px solid #334155;border-radius:0.75rem;font-family:system-ui;color:#e2e8f0;">
      <h1 style="color:#fbbf24;font-size:1.3rem;margin-bottom:0.75rem;">PMB Inventory Manager stopped</h1>
      <p style="color:#94a3b8;font-size:0.9rem;line-height:1.5;">All data is saved. To start it again, on <b>${esc(sys.host)}</b> open a terminal in the portal's folder and run:</p>
      <pre style="background:#0b1220;color:#fcd34d;padding:0.75rem;border-radius:0.5rem;margin-top:0.75rem;white-space:pre-wrap;">${esc(sys.start_command)}</pre></div>`;
    return;
  }
  showBanner('Restarting the PMB Inventory Manager… this page will reconnect automatically.');
  const started = Date.now();
  await new Promise(r => setTimeout(r, 2500));
  while (Date.now() - started < 90000) {
    try {
      const res = await fetch('/api/state', { cache: 'no-store' });
      if (res.ok) {
        const st = await res.json();
        if (st.system && st.system.started_at !== sys.started_at) { location.reload(); return; }
      }
    } catch (e) {}
    await new Promise(r => setTimeout(r, 1500));
  }
  showBanner('The PMB Inventory Manager has not come back after 90 seconds. Check the window on ' + sys.host + '.', true);
}

function openBackupModal() {
  const sys = state.system || {};
  document.getElementById('backup-where').innerHTML =
    `The PMB Inventory Manager is running on <b>${esc(sys.host || '?')}</b>, database <code>${esc(sys.db_path || '')}</code>.`;
  const prog = sys.program || 'beer_manager.py';
  document.getElementById('download-app-link').innerHTML = `&#x2B07; Download the program (${esc(prog)})`;
  document.getElementById('offline-cmd').textContent = `python3 ${prog} --db master_beer-<name>.sqlite3`;
  document.getElementById('offline-url').textContent = `http://localhost:${location.port || '8586'}`;
  document.getElementById('backup-modal').classList.remove('hidden');
}

async function submitRestore(e, force = false) {
  if (e) e.preventDefault();
  const input = document.getElementById('restore-file-input');
  if (!input.files.length) return;
  const file = input.files[0];
  if (!force && !confirm(`Replace this machine's database with ${file.name}?`)) return;
  const btn = document.getElementById('restore-btn');
  btn.disabled = true; btn.textContent = 'Restoring…';
  const reader = new FileReader();
  reader.onload = async () => {
    try {
      const out = await api('/api/restore_db', { data_b64: reader.result.split(',')[1], force });
      if (out.status === 'needs_confirm') {
        btn.disabled = false; btn.textContent = 'Restore';
        if (confirm(out.message + '\n\nRestore anyway?')) return submitRestore(null, true);
        return;
      }
      closeModals(); input.value = ''; showBanner(out.message); loadState();
    } catch (err) { showBanner('Restore failed: ' + err.message, true); }
    btn.disabled = false; btn.textContent = 'Restore';
  };
  reader.readAsDataURL(file);
}

async function submitServerImport(e) {
  e.preventDefault();
  const name = document.getElementById('server-backup-select').value;
  if (!name) return;
  const btn = document.getElementById('server-import-btn');
  btn.disabled = true; btn.textContent = 'Importing…';
  try {
    const out = await api('/api/import_server_backup', { name });
    showBanner(out.message, /error|not found|not a valid/i.test(out.message));
  } catch (err) { showBanner('Import failed: ' + err.message, true); }
  btn.disabled = false; btn.textContent = 'Import from POS folder';
  loadState();
}

function renderSystem() {
  const sys = state.system || {};
  const pill = document.getElementById('mode-pill');
  const ci = sys.copy_info;
  if (sys.mode === 'live') {
    pill.className = 'mode-pill mode-live';
    pill.innerHTML = `&#x25CF; LIVE &middot; ${esc(sys.host || '')}`;
    pill.title = `Live system: the master database on ${sys.host || 'this computer'}, updated by the nightly import. Changes made here are saved for everyone.`;
    document.title = 'PMB Inventory Manager';
  } else {
    pill.className = 'mode-pill mode-copy';
    pill.innerHTML = ci ? `&#x1F4BB; LOCAL COPY &middot; ${esc(ci.source_host)}, ${esc((ci.copied_at || '').slice(0, 16))}`
                        : '&#x1F4BB; LOCAL COPY &middot; not the live system';
    pill.title = (ci ? `A copy of the database on ${ci.source_host}, taken ${ci.copied_at}, opened on ${sys.host || 'this computer'}. `
                     : `This database (${sys.db_path || ''}) is not the live system. `) +
      'Changes made here stay on this computer and are not sent to the live system. Make real changes on the live system.';
    document.title = 'PMB Inventory Manager (LOCAL COPY)';
  }
  const ob = document.getElementById('offline-banner');
  if (sys.copy_info && sys.mode !== 'live') {
    ob.innerHTML = `&#x1F4BB; <b>Offline copy</b> of the database on <b>${esc(sys.copy_info.source_host)}</b>, taken ${esc(sys.copy_info.copied_at)}. ` +
      `Changes made here stay on this computer. To keep them, use Backup / Offline Copy → Download here, then Restore on the server.`;
    ob.classList.remove('hidden');
  } else ob.classList.add('hidden');
  const backups = state.server_backups || [];
  const form = document.getElementById('server-import-form');
  form.style.display = (sys.backup_dir) ? 'flex' : 'none';
  const sel = document.getElementById('server-backup-select');
  const lastSrc = (state.meta || {}).last_backup_source;
  if (document.activeElement !== sel) {
    sel.innerHTML = backups.length
      ? backups.map(b => { const base = b.name === '.' ? (sys.backup_dir || '').split(/[\\/]/).filter(Boolean).pop() : b.name.split(/[\\/]/).pop();
          const last = lastSrc === base || lastSrc === base + ' (folder)';
          return `<option value="${esc(b.name)}">${b.folder ? '&#x1F4C1; ' : ''}${esc(b.name === '.' ? base : b.name)} — ${esc(b.modified)}${last ? ' (last imported)' : ''}</option>`; }).join('')
      : `<option value="">No backups (.zip or folders) found in ${esc(sys.backup_dir || '')}</option>`;
  }
}

function closeModals() {
  ['receive-modal','edit-modal','keg-modal','move-modal','swap-modal','export-modal','backup-modal','power-modal','settings-modal','bottle-modal','fill-modal','eomdl-modal','level-modal'].forEach(id =>
    document.getElementById(id).classList.add('hidden'));
}

// v45: suggestion lists (Size, PLU, Vendor) always show every choice; typing moves the highlight to the first match
// instead of hiding the others (the browser's own <datalist> filters by what is already typed).
const combo = { input: null, box: null, items: [], active: -1, picking: false };
function comboOptions(input) {
  const dl = document.getElementById(input.dataset.combo);
  return dl ? [...dl.querySelectorAll('option')].map(o => ({ value: o.value, label: o.textContent.trim() })) : [];
}
function comboMatch(items, typed) {
  const t = String(typed || '').trim().toLowerCase();
  if (!t) return -1;
  let i = items.findIndex(o => o.value.toLowerCase().startsWith(t));
  if (i < 0) i = items.findIndex(o => o.label.toLowerCase().startsWith(t));
  if (i < 0) i = items.findIndex(o => (o.value + ' ' + o.label).toLowerCase().includes(t));
  return i;
}
function comboPlace() {
  if (!combo.box || !combo.input) return;
  const r = combo.input.getBoundingClientRect();
  combo.box.style.left = r.left + 'px';
  combo.box.style.minWidth = r.width + 'px';
  const below = window.innerHeight - r.bottom;
  if (below < 180 && r.top > below) { combo.box.style.top = ''; combo.box.style.bottom = (window.innerHeight - r.top + 2) + 'px'; }
  else { combo.box.style.bottom = ''; combo.box.style.top = (r.bottom + 2) + 'px'; }
}
function comboHighlight(i, scroll = true) {
  combo.active = i;
  [...combo.box.children].forEach((d, j) => d.classList.toggle('active', j === i));
  if (scroll && i >= 0) combo.box.children[i].scrollIntoView({ block: 'nearest' });
}
function comboOpen(input) {
  comboClose();
  combo.items = comboOptions(input);
  if (!combo.items.length) return;
  combo.input = input;
  combo.box = document.createElement('div');
  combo.box.className = 'combo-list';
  combo.box.innerHTML = combo.items.map(o => `<div>${esc(o.value)}${o.label && o.label !== o.value ? `<small>${esc(o.label)}</small>` : ''}</div>`).join('');
  [...combo.box.children].forEach((d, j) => d.addEventListener('mousedown', ev => { ev.preventDefault(); comboPick(j); }));
  document.body.appendChild(combo.box);
  comboPlace();
  comboHighlight(comboMatch(combo.items, input.value));
}
function comboClose() {
  if (combo.box) combo.box.remove();
  combo.box = null; combo.input = null; combo.active = -1;
}
function comboPick(i) {
  const input = combo.input;
  if (!input || i < 0) return;
  input.value = combo.items[i].value;
  comboClose();
  combo.picking = true;
  try {
    input.dispatchEvent(new Event('input', { bubbles: true }));
    input.dispatchEvent(new Event('change', { bubbles: true }));
  } finally { combo.picking = false; }
}
function comboSetup(root = document) {
  root.querySelectorAll('input[list]').forEach(input => {
    input.dataset.combo = input.getAttribute('list');
    input.removeAttribute('list');
    input.setAttribute('autocomplete', 'off');
    input.addEventListener('focus', () => comboOpen(input));
    input.addEventListener('click', () => { if (combo.input !== input) comboOpen(input); });
    input.addEventListener('input', () => {
      if (combo.picking) return;
      if (combo.input !== input) comboOpen(input); else comboHighlight(comboMatch(combo.items, input.value));
    });
    input.addEventListener('blur', () => setTimeout(() => { if (combo.input === input) comboClose(); }, 120));
    input.addEventListener('keydown', ev => {
      if (combo.input !== input) {
        if (ev.key === 'ArrowDown') { comboOpen(input); ev.preventDefault(); }
        return;
      }
      const n = combo.items.length;
      if (ev.key === 'ArrowDown') { comboHighlight(Math.min(n - 1, combo.active + 1)); ev.preventDefault(); }
      else if (ev.key === 'ArrowUp') { comboHighlight(Math.max(0, combo.active - 1)); ev.preventDefault(); }
      else if (ev.key === 'Enter' && combo.active >= 0 && combo.items[combo.active].value !== input.value) { comboPick(combo.active); ev.preventDefault(); }
      else if (ev.key === 'Escape') { comboClose(); ev.preventDefault(); ev.stopPropagation(); }
      else if (ev.key === 'Tab') comboClose();
    });
  });
}
window.addEventListener('resize', comboPlace);
document.addEventListener('scroll', comboPlace, true);
document.addEventListener('DOMContentLoaded', () => comboSetup());
if (document.readyState !== 'loading') comboSetup();

async function importDeliveryCsv(input) {
  const file = input.files[0];
  input.value = '';
  if (!file) return;
  try {
    const out = await api('/api/import_delivery_csv', { filename: file.name, data_b64: await readB64(file) });
    if (out.ok) { closeModals(); showBanner(out.message); loadState(); }
    else alert(out.message);
  } catch (err) { showBanner('Delivery CSV not imported: ' + err.message, true); }
}

async function submitReceive(e) {
  e.preventDefault();
  const payload = Object.fromEntries(new FormData(e.target).entries());
  try {
    await api('/api/receive', payload);
    closeModals();
    showBanner(`Added ${payload.qty} x ${payload.name} to the cooler.`);
    loadState();
  } catch (err) { showBanner('Not saved: ' + err.message, true); }
}

async function submitEdit(e) {
  e.preventDefault();
  const payload = Object.fromEntries(new FormData(e.target).entries());
  try {
    await api('/api/update_keg', payload);
    closeModals();
    showBanner(`Updated cooler keg #${payload.keg_id}.`);
    loadState();
  } catch (err) { showBanner('Not saved: ' + err.message, true); }
}

async function deleteCurrentCoolerKeg() {
  const kegId = document.getElementById('edit-keg-id').value;
  if (!confirm(`Are you sure you want to delete/void cooler keg #${kegId}?`)) return;
  try {
    await api('/api/delete_keg', { keg_id: kegId });
    closeModals();
    showBanner(`Deleted cooler keg #${kegId}.`);
    loadState();
  } catch (err) { showBanner('Delete failed: ' + err.message, true); }
}

// ---------- v48: wrong keg sizes ----------
async function kegRanDry(kegId) {
  const k = (state.ledger || []).find(l => l.keg_id === kegId);
  if (!k) return;
  if (!confirm(`Keg #${kegId} ${k.beverage_name}: it poured ${Math.round(k.poured_oz)} of its recorded ${Math.round(k.size_oz)} oz.\n\n` +
               `Set its size to ${Math.round(k.poured_oz)} oz because it really held that much (no waste)?\n` +
               `Its cost stays $${Number(k.keg_cost).toFixed(2)}, so its cost per ounce goes up slightly.`)) return;
  try {
    const out = await api('/api/keg_ran_dry', { keg_id: kegId });
    closeModals(); showBanner(out.message); loadState();
  } catch (err) { showBanner('Not changed: ' + err.message, true); }
}
async function applySizeSuggestion(id) {
  const sg = (state.size_suggestions || []).find(x => x.sugg_id === id);
  if (!sg) return;
  try {
    const out = await api('/api/keg_size', { keg_id: sg.keg_id, size_oz: sg.pmb_size, action: 'pmb_capacity_applied',
      why: `PourMyBev capacity re-set from ${sg.pmb_old_size} to ${sg.pmb_size} oz` });
    showBanner(out.message); loadState();
  } catch (err) { showBanner('Not changed: ' + err.message, true); }
}
async function dismissSizeSuggestion(id) {
  try { await api('/api/dismiss_size_suggestion', { sugg_id: id }); loadState(); }
  catch (err) { showBanner(err.message, true); }
}
function sizeSuggestionsBox() {
  const ss = (state.size_suggestions || []);
  if (!ss.length) return '';
  return `<div class="size-box">&#x1F4CF; <b>PourMyBev's capacity was re-set on ${ss.length === 1 ? 'a line' : ss.length + ' lines'}</b> &mdash; the keg probably holds a different amount than recorded. Apply the new size to the keg (its cost stays the same, so its cost per ounce changes), or dismiss if PMB Inventory Manager's size is right.
    <table><thead><tr><th>Tap</th><th>Keg</th><th>Size here</th><th>PourMyBev was &rarr; now</th><th></th></tr></thead><tbody>
    ${ss.map(sg => `<tr><td>${sg.tap_number}</td><td>#${sg.keg_id} ${esc(sg.beverage_name)}${sg.kicked_at ? ' <span class="hint">(finished)</span>' : ''}</td>
      <td>${Math.round(sg.size_now)} oz</td><td>${Math.round(sg.pmb_old_size || 0)} &rarr; <b>${Math.round(sg.pmb_size)} oz</b></td>
      <td style="white-space:nowrap;"><button class="btn-sky btn-xs" onclick="applySizeSuggestion(${sg.sugg_id})">Apply ${Math.round(sg.pmb_size)} oz</button>
        <button class="btn-slate btn-xs" onclick="dismissSizeSuggestion(${sg.sugg_id})">Dismiss</button></td></tr>`).join('')}
    </tbody></table></div>`;
}
// PMB level helper: the % full to set on the PMB Wall (Set Keg Levels) for a new capacity
function openLevelHelper(tapNo) {
  const t = (state.taps || []).find(x => x.tap_number === tapNo);
  if (!t || !t.keg_id) return;
  const c = tapCfg(tapNo) || {};
  const f = document.getElementById('level-form');
  f.reset();
  f.dataset.keg = t.keg_id;
  document.getElementById('level-title').textContent = `Tap ${tapNo}: keg #${t.keg_id} ${t.beverage_name}`;
  document.getElementById('level-facts').innerHTML =
    `PMB Inventory Manager: size <b>${Math.round(t.initial_keg_oz)} oz</b>, poured <b>${Math.round(t.poured_to_date_oz)} oz</b> (paid + comps, without cleaning water).` +
    (c.pmb_level_size ? `<br>PourMyBev at the last import: capacity <b>${Math.round(c.pmb_level_size)} oz</b>, level <b>${c.pmb_level != null ? Number(c.pmb_level).toFixed(1) + '%' : '?'}</b>${c.pmb_level_asof ? ' (' + esc(c.pmb_level_asof.slice(0, 16)) + ')' : ''}.` : '');
  f.elements.used_kim.value = Math.round(t.poured_to_date_oz);
  f.elements.old_cap.value = c.pmb_level_size ? Math.round(c.pmb_level_size) : Math.round(t.initial_keg_oz);
  f.elements.old_pct.value = c.pmb_level != null ? Number(c.pmb_level).toFixed(1) : '';
  f.elements.new_cap.value = Math.round(t.initial_keg_oz);
  levelCalc();
  document.getElementById('level-modal').classList.remove('hidden');
}
function levelCalc() {
  const f = document.getElementById('level-form');
  const n = x => parseFloat(String(x).replace(',', '.'));
  const fromPmb = f.elements.used_from.value === 'pmb';
  const used = fromPmb ? n(f.elements.old_cap.value) * (1 - n(f.elements.old_pct.value) / 100) : n(f.elements.used_kim.value);
  const cap = n(f.elements.new_cap.value);
  const out = document.getElementById('level-result');
  if (!(cap > 0) || !(used >= 0)) { out.innerHTML = 'Enter the new capacity.'; return; }
  const pct = (cap - used) / cap * 100;
  out.innerHTML = pct < 0
    ? `<span class="bad">The keg has already poured ${Math.round(used)} oz, more than ${Math.round(cap)} oz: the capacity must be larger.</span>`
    : `Used so far: <b>${Math.round(used)} oz</b>${fromPmb ? ' (from the PMB screen)' : ''}.<br>
       <b>PMB Wall &rarr; admin card &rarr; Set Keg Levels</b> on tap ${document.getElementById('level-title').textContent.match(/Tap (\d+)/)[1]}:
       capacity <b style="font-size:1.1em;">${Math.round(cap)} oz</b>, level <b style="font-size:1.1em;">${pct.toFixed(1)} %</b> (${Math.round(cap - used)} oz left).`;
}
async function levelApply(e) {
  e.preventDefault();
  const f = e.target;
  const cap = parseFloat(f.elements.new_cap.value);
  if (f.elements.also_size.checked && cap > 0) {
    try {
      const out = await api('/api/keg_size', { keg_id: Number(f.dataset.keg), size_oz: cap, action: 'pmb_capacity_applied',
        why: 'set with the PMB level helper' });
      showBanner(out.message); loadState();
    } catch (err) { showBanner('Not changed: ' + err.message, true); return; }
  }
  closeModals();
}

async function submitSwap(e) {
  e.preventDefault();
  const payload = Object.fromEntries(new FormData(e.target).entries());
  try {
    const out = await api('/api/swap', payload);
    closeModals();
    showBanner('Swapped keg — outgoing keg closed and archived.' + ((out && out.message) || ''));
    loadState();
  } catch (err) { showBanner('Swap failed: ' + err.message, true); }
}

async function submitPurge(e) {
  e.preventDefault();
  const d = document.getElementById('data-start-input').value;
  if (!d) return;
  if (!confirm(`Purge everything before ${d}?\n\n` +
      `• Kegs kicked before ${d} are deleted from the ledger and archive.\n` +
      `• Pours before ${d} are deleted, except pours of kegs that were still on tap on ${d}.\n` +
      `• Future imports skip pours before ${d}.\n\n` +
      `A copy of the database is saved first. Moving the date earlier later and re-importing a backup brings the old pours back.`)) return;
  try {
    const out = await api('/api/purge_before', { start_date: d });
    showBanner(out.message);
    loadState();
  } catch (err) { showBanner('Purge failed: ' + err.message, true); }
}

async function submitFileUpload(e) {
  e.preventDefault();
  const fileInput = document.getElementById('backup-file-input');
  if (!fileInput.files.length) return;
  const file = fileInput.files[0];
  const btn = document.getElementById('upload-btn');
  const reset = () => { btn.textContent = 'Import Selected File'; btn.disabled = false; };
  btn.textContent = 'Importing... (can take a few seconds)';
  btn.disabled = true;

  try {
    const msg = await importBackupFile(file);
    showBanner(msg, importFailed(msg));
    fileInput.value = '';
  } catch (err) {
    showBanner('Upload error: ' + err.message, true);
  } finally {
    reset();
    loadState();
  }
}

// Shared by the import bar and the Month-End "Import data now" box.
const importFailed = msg => /error|not found|not a valid|failed/i.test(msg || '');
const readB64 = f => new Promise((ok, bad) => { const r = new FileReader(); r.onload = () => ok(r.result.split(',')[1]); r.onerror = () => bad(new Error('Could not read ' + f.name)); r.readAsDataURL(f); });
async function importBackupFile(file) {
  const out = await api('/api/upload_backup', { filename: file.name, data_b64: await readB64(file) });
  return out.message || 'Import finished.';
}
// Returns {label, files} for the one backup in a picked folder, or throws with a message for the user.
function pickBackupFolder(all) {
  const dirOf = f => { const p = (f.webkitRelativePath || f.name).split('/'); p.pop(); return p.join('/'); };
  const homes = [...new Set(all.filter(f => f.name.toLowerCase() === 'data_raw.sqlite3').map(dirOf))];
  if (!homes.length) throw new Error('That folder has no data_raw.sqlite3 - pick the folder of one PourMyBev backup.');
  if (homes.length > 1) throw new Error(`That folder holds ${homes.length} backups (${homes.slice(0, 4).join(', ')}${homes.length > 4 ? ', ...' : ''}). Pick the folder of one backup.`);
  const home = homes[0];
  return { label: home.split('/').pop() || home, files: all.filter(f => dirOf(f) === home && /^(data_raw|config)\.sqlite3$/i.test(f.name)) };
}
async function importBackupFolder(picked) {
  const files = [];
  for (const f of picked.files) files.push({ filename: f.name, data_b64: await readB64(f) });
  const out = await api('/api/upload_backup_folder', { folder: picked.label, files });
  return out.message || 'Import finished.';
}

// Import an unzipped PourMyBev backup folder: send only its .sqlite3 files (data_raw + config are what's used).
async function submitFolderUpload(input) {
  const all = Array.from(input.files || []);
  input.value = '';
  if (!all.length) return;
  let picked;
  try { picked = pickBackupFolder(all); } catch (err) { showBanner(err.message, true); return; }
  if (!confirm(`Import the PourMyBev backup in folder "${picked.label}"?`)) return;
  const btn = document.getElementById('folder-btn');
  btn.textContent = 'Importing... (can take a few seconds)'; btn.disabled = true;
  try {
    const msg = await importBackupFolder(picked);
    showBanner(msg, importFailed(msg));
  } catch (err) {
    showBanner('Folder import failed: ' + err.message, true);
  } finally {
    btn.innerHTML = '&#x1F4C1; Import Folder&hellip;'; btn.disabled = false;
    loadState();
  }
}

async function openExportModal() {
  document.getElementById('export-modal').classList.remove('hidden');
  await browseDirectory(currentBrowsePath || '');
}

async function browseDirectory(dirPath) {
  const res = await fetch('/api/list_dirs?path=' + encodeURIComponent(dirPath));
  const data = await res.json();
  currentBrowsePath = data.current_path;
  parentBrowsePath = data.parent_path;
  document.getElementById('browser-current-path').textContent = currentBrowsePath;

  const listEl = document.getElementById('browser-folder-list');
  const subdirs = data.subdirs || [];
  if (!subdirs.length) {
    listEl.innerHTML = `<div style="padding: 0.75rem; font-size: 0.75rem; color: #64748b; font-style: italic;">No subfolders here. You can export directly to this folder or create one below.</div>`;
  } else {
    listEl.innerHTML = subdirs.map((d, i) => `
      <div onclick="browseDirectory(window._dirs[${i}])" class="folder-row">
        <span>&#x1F4C1; ${esc(d.name)}</span>
        <span style="color: #64748b; font-size: 0.7rem;">Open &rarr;</span>
      </div>
    `).join('');
    window._dirs = subdirs.map(d => d.path);
  }
}

function navigateParentFolder() {
  if (parentBrowsePath) browseDirectory(parentBrowsePath);
}

async function createNewFolder() {
  const input = document.getElementById('new-folder-name');
  const folderName = input.value.trim();
  if (!folderName) return;
  try {
    const out = await api('/api/mkdir', { parent_path: currentBrowsePath, folder_name: folderName });
    input.value = '';
    await browseDirectory(out.new_path);
  } catch (err) { alert(err.message); }
}

async function confirmExportToFolder() {
  try {
    const out = await api('/api/export', { export_dir: currentBrowsePath });
    closeModals();
    showBanner(out.message);
  } catch (err) { showBanner('Export failed: ' + err.message, true); }
}

document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModals(); });
loadState();

// v49: the page updates itself when anything is saved on another computer or in another window (a swap, a keg
// edit, a delivery, last night's import). Waits on /api/changes; while someone is typing in the page or a window
// (modal) is open, the refresh waits until they finish, so nothing being typed is lost.
const LIVE = { rev: null, engine: null, pending: false, kinds: new Set() };
function liveBusy() {
  const open = [...document.querySelectorAll('.modal-overlay')].some(m => !m.classList.contains('hidden'));
  const a = document.activeElement;
  const typing = a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) && document.getElementById('tab-content').contains(a);
  return open || typing;
}
async function liveRefresh() {
  if (!LIVE.pending) return;
  if (liveBusy()) { setTimeout(liveRefresh, 2000); return; }
  const kinds = LIVE.kinds; LIVE.pending = false; LIVE.kinds = new Set();
  await loadState();
  if (currentTab === 'planning' && (kinds.has('products') || kinds.has('import') || kinds.has('database') || kinds.has('all'))) loadPlanning();
}
async function liveLoop() {
  while (true) {
    try {
      const q = LIVE.rev === null ? '' : `since=${LIVE.rev}&engine_id=${encodeURIComponent(LIVE.engine)}&wait=25`;
      const res = await fetch('/api/changes?' + q, { cache: 'no-store' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const c = await res.json();
      const first = LIVE.rev === null;
      LIVE.rev = c.rev; LIVE.engine = c.engine_id;
      if (!first && (c.reload_all || c.changes.length)) {
        (c.reload_all ? ['all'] : c.kinds).forEach(k => LIVE.kinds.add(k));
        LIVE.pending = true;
        setTimeout(liveRefresh, 300);   // a save from this page already reloads; this catches everyone else's
      }
    } catch (err) {
      await new Promise(r => setTimeout(r, 10000));   // engine stopped or restarting: try again shortly
    }
  }
}
liveLoop();
</script>
</body>
</html>
"""


def query_dicts(conn, sql):
    cur = conn.cursor()
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


CLIENT_GONE = (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)


class InventoryPortalHandler(BaseHTTPRequestHandler):
    QUIET_PATHS = ("/api/changes", "/api/version")     # v51: asked every few seconds by every open page

    def handle(self):
        """v52: a browser that closes the connection before the answer is sent is normal - no error print-out."""
        try:
            super().handle()
        except CLIENT_GONE:
            pass

    def log_request(self, code="-", size="-"):
        """v51: don't print a line for the routine 'anything changed?' requests; errors still show."""
        if str(code).startswith(("2", "3")) and urlparse(self.path).path in self.QUIET_PATHS:
            return
        super().log_request(code, size)

    def _authorized(self):
        if not PORTAL_PASSWORD:
            return True
        hdr = self.headers.get("Authorization", "")
        if hdr.startswith("Basic "):
            try:
                _, _, pw = base64.b64decode(hdr[6:]).decode("utf-8").partition(":")
                if hmac.compare_digest(pw.encode("utf-8"), PORTAL_PASSWORD.encode("utf-8")):
                    return True
            except Exception:
                pass
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="PMB Inventory Manager (any user name)"')
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Password required.")
        return False

    def _send_file(self, data, name, ctype):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self._authorized():
            return
        try:
            parsed = urlparse(self.path)
            if parsed.path == "/" or parsed.path.startswith("/index"):
                print("[HTTP] Serving web portal index page.")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(HTML_PAGE.encode("utf-8"))

            elif parsed.path == "/api/version":
                conn = sqlite3.connect(DB_PATH)
                try:
                    db_schema = database_schema_version(conn)
                    info = copy_info(conn)
                finally:
                    conn.close()
                self._send_json({
                    "app": "PMB Inventory Manager", "engine_version": APP_VERSION, "api_version": API_VERSION,
                    "schema_version": SCHEMA_VERSION, "database_schema_version": db_schema,
                    "engine_id": ENGINE_ID, "started_at": STARTED_AT, "host": socket.gethostname(),
                    "mode": data_mode(info), "copy_info": info, "change_rev": CHANGES["rev"]})

            elif parsed.path == "/api/changes":
                q = parse_qs(parsed.query)
                since = q.get("since", [None])[0]
                since = int(since) if since not in (None, "") else None
                self._send_json(changes_since(since, q.get("engine_id", [None])[0] or None,
                                              q.get("wait", ["0"])[0] or 0))

            elif parsed.path == "/api/state":
                print("[HTTP] Fetching /api/state database records...")
                conn = sqlite3.connect(DB_PATH)
                data = {
                    "taps": query_dicts(conn, "SELECT * FROM v_live_tap_status;"),
                    "cooler": query_dicts(conn, "SELECT * FROM keg_inventory_active ORDER BY keg_id DESC;"),
                    "ledger": query_dicts(conn, """
                        SELECT l.*, COALESCE(s.pours, 0) AS pours, ROUND(COALESCE(s.poured, 0), 1) AS poured_oz,
                               ROUND(COALESCE(s.rev, 0), 2) AS revenue
                        FROM tap_keg_ledger l
                        LEFT JOIN (SELECT keg_id, SUM(pour_count) AS pours, SUM(total_volume_oz) AS poured,
                                          SUM(gross_sales) AS rev FROM daily_tap_sales GROUP BY keg_id) s
                          ON s.keg_id = l.keg_id
                        ORDER BY l.tapped_at DESC, l.tap_number;"""),
                    "daily": query_dicts(conn, "SELECT * FROM v_daily_profitability LIMIT 500;"),
                    "archive": query_dicts(conn, "SELECT * FROM keg_performance_archive ORDER BY kicked_at DESC;"),
                    "unassigned": query_dicts(conn, """
                        SELECT u.*, pc.name, pc.vendor, pc.category, pc.retail_per_oz
                        FROM unassigned_pour_runs u LEFT JOIN plu_catalog pc ON pc.plu = u.plu
                        ORDER BY u.volume_oz DESC;"""),
                    "plus": query_dicts(conn, "SELECT * FROM plu_catalog ORDER BY name;"),
                    "tapcfg": query_dicts(conn, "SELECT tap_number, device_id, line_num, current_plu, beverage_name, default_keg_size_oz, pmb_level, pmb_level_size, pmb_level_asof FROM tap_line_config ORDER BY tap_number;"),
                    "size_suggestions": query_dicts(conn, """SELECT s.*, l.beverage_name, l.size_oz AS size_now, l.kicked_at
                        FROM size_suggestions s JOIN tap_keg_ledger l USING (keg_id) WHERE s.status='open' ORDER BY s.found_at DESC"""),
                    "editlog": query_dicts(conn, "SELECT * FROM keg_edit_log ORDER BY log_id DESC LIMIT 300;"),
                    "eom_months": eom_months(conn),
                    "forecast": runout_forecast(conn),
                    "bottles": bottle_stock(conn),
                    "moves": query_dicts(conn, "SELECT * FROM keg_moves ORDER BY moved_at, move_id"),
                    "settings": {"cleaning_as_waste": cleaning_counts_as_waste(conn), "cleaning_loss_oz": cleaning_loss_oz(conn),
                                 "opening_hours": list(opening_hours(conn)), **alert_levels(conn),
                                 "auto_import": AUTO_IMPORT_TIMES, "auto_import_last": AUTO_IMPORT_LAST[0],
                                 "backup_to": BACKUP_TO, "backup_at": AUTO_IMPORT_TIMES and ["after import"] or BACKUP_AT,
                                 "backup_last": BACKUP_LAST[0],
                                 "deliveries_dir": DELIVERY_WATCHED[0], "delivery_last": DELIVERY_LAST[0],
                                 "update": {"current": APP_VERSION, "auto": auto_update_enabled(conn) and not NO_AUTO_UPDATE,
                                            "channel": update_channel(conn), "last": UPDATE_LAST[0], "live": bool(AUTO_IMPORT_TIMES),
                                            "at": UPDATE_AT, "git": os.path.isdir(os.path.join(_program_dir(), ".git")),
                                            "tasks": TASKS_LAST[0]}},
                    "card_types": query_dicts(conn, "SELECT * FROM card_types ORDER BY card_type"),
                    "happy_hours": query_dicts(conn, "SELECT * FROM happy_hours ORDER BY start_ts DESC"),
                    "system": {
                        "version": APP_VERSION, "host": socket.gethostname(), "db_path": os.path.abspath(DB_PATH),
                        "copy_info": copy_info(conn), "backup_dir": BACKUP_DIR,
                        "mode": data_mode(copy_info(conn)),
                        "password": bool(PORTAL_PASSWORD), "program": os.path.basename(__file__),
                        "can_stop": self._is_local_client() or ALLOW_REMOTE_STOP, "can_restart": SUPERVISED,
                        "started_at": STARTED_AT,
                        "start_command": "python " + " ".join([os.path.basename(__file__)] + [
                            (f'"{a}"' if " " in a else a) for a in _strip_options(sys.argv[1:], ("--sync", "--purge-before", "--password"))]),
                    },
                    "server_backups": list_server_backups(),
                    "meta": get_freshness_metadata(conn),
                }
                conn.close()
                print("[HTTP] Successfully compiled state payload.")
                self._send_json(data)

            elif parsed.path in ("/api/supplier_costs", "/api/waste_watch"):    # v54 (Phase 5, feature 2)
                conn = sqlite3.connect(DB_PATH)
                try:
                    self._send_json(supplier_costs_report(conn) if parsed.path == "/api/supplier_costs" else waste_watch_report(conn))
                finally:
                    conn.close()

            elif parsed.path == "/api/trends":                # v54 (Phase 5): sales trends and busy times
                q = parse_qs(parsed.query)
                conn = sqlite3.connect(DB_PATH)
                try:
                    rep = trends_report(conn, q.get("start", [None])[0], q.get("end", [None])[0], q.get("by", ["day"])[0])
                finally:
                    conn.close()
                self._send_json(rep)

            elif parsed.path in ("/api/planning", "/api/planning.xlsx"):
                conn = sqlite3.connect(DB_PATH)
                try:
                    if parsed.path == "/api/planning":
                        return self._send_json(planning_report(conn))
                    data = planning_workbook_bytes(conn)
                finally:
                    conn.close()
                self._send_file(data, f"Keg_Planning_{datetime.now():%Y-%m-%d}.xlsx",
                                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

            elif parsed.path in ("/api/cards", "/api/cards.csv"):
                qs = parse_qs(parsed.query)
                conn = sqlite3.connect(DB_PATH)
                try:
                    rep = cards_by_day(conn, qs.get("start", [""])[0], qs.get("end", [""])[0])
                finally:
                    conn.close()
                if parsed.path == "/api/cards":
                    self._send_json(rep)
                else:
                    self._send_file(cards_csv_bytes(rep), f"Cards_by_Day_{rep['start']}_to_{rep['end']}.csv", "text/csv; charset=utf-8")

            elif parsed.path == "/api/forecast.csv":
                conn = sqlite3.connect(DB_PATH)
                try:
                    data = forecast_csv_bytes(runout_forecast(conn))
                finally:
                    conn.close()
                self._send_file(data, f"Keg_Runout_Forecast_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv; charset=utf-8")

            elif parsed.path == "/api/pricing.xlsx":
                conn = sqlite3.connect(DB_PATH)
                try:
                    data = pricing_planner_bytes(conn)
                finally:
                    conn.close()
                self._send_file(data, f"Pricing_Planner_{datetime.now().strftime('%Y-%m-%d')}.xlsx",
                                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

            elif parsed.path == "/api/backup_db":
                data, name = snapshot_db(DB_PATH)
                self._send_file(data, name, "application/vnd.sqlite3")

            elif parsed.path == "/api/delivery_template.csv":
                self._send_file(("\ufeff" + DELIVERY_TEMPLATE).encode("utf-8"), "keg_delivery_template.csv", "text/csv")

            elif parsed.path in ("/guide.pdf", "/PMB_Inventory_Manager_Guide.pdf"):
                # v44: the Help button opens the user guide that the installers put next to the program
                guide = find_guide_pdf()
                if guide:
                    with open(guide, "rb") as f:
                        data = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/pdf")
                    self.send_header("Content-Disposition", 'inline; filename="PMB_Inventory_Manager_Guide.pdf"')
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                else:
                    msg = ("<html><body style='font-family:sans-serif;padding:2rem'><h2>User guide not found</h2>"
                           "<p>The guide (PMB_Inventory_Manager_Guide.pdf) should be in the <b>docs</b> folder next to the program:</p>"
                           f"<p><code>{_html_escape(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs'))}</code></p>"
                           "<p>Run the installer again, or download it from the project's GitHub page &rarr; docs.</p>"
                           "</body></html>").encode("utf-8")
                    self.send_response(404)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(msg)

            elif parsed.path == "/api/download_app":
                with open(os.path.abspath(__file__), "rb") as f:
                    self._send_file(f.read(), os.path.basename(__file__), "text/x-python")

            elif parsed.path in ("/api/eom", "/api/eom.xlsx", "/api/eom.csv"):
                month = parse_qs(parsed.query).get("month", [""])[0]
                conn = sqlite3.connect(DB_PATH)
                try:
                    rep = eom_report(conn, month)
                finally:
                    conn.close()
                if parsed.path == "/api/eom":
                    self._send_json(rep)
                else:
                    tag = datetime.strptime(month, "%Y-%m").strftime("%b_%Y")
                    if parsed.path.endswith(".xlsx"):
                        data, ctype, name = eom_xlsx_bytes(rep), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", f"EOM_{tag}.xlsx"
                    else:
                        data, ctype, name = eom_csv_bytes(rep), "text/csv; charset=utf-8", f"EOM_{tag}.csv"
                    self.send_response(200)
                    self.send_header("Content-Type", ctype)
                    self.send_header("Content-Disposition", f'attachment; filename="{name}"')
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)

            elif parsed.path == "/api/list_dirs":
                qs = parse_qs(parsed.query)
                req_path = qs.get("path", [""])[0].strip()
                target = os.path.abspath(os.path.expanduser(req_path)) if req_path else os.getcwd()
                if not os.path.isdir(target):
                    target = os.getcwd()

                subdirs = []
                try:
                    for entry in sorted(os.scandir(target), key=lambda e: e.name.lower()):
                        if entry.is_dir() and not entry.name.startswith("."):
                            subdirs.append({"name": entry.name, "path": entry.path})
                except PermissionError:
                    pass

                parent = os.path.dirname(target) if target != os.path.dirname(target) else target
                self._send_json({"current_path": target, "parent_path": parent, "subdirs": subdirs})

            else:
                self.send_error(404)
        except ValueError as e:
            print(f"[HTTP] Rejected {self.path}: {e}")
            self._send_json({"error": str(e)}, status=400)
        except CLIENT_GONE:                 # v52: the browser closed the connection first (tab closed, laptop asleep)
            return
        except Exception as e:
            traceback.print_exc()
            self._send_json({"error": str(e)}, status=500)

    def _is_local_client(self):
        """True when the browser runs on the same computer as the portal."""
        try:
            client = self.client_address[0]
            return client in ("127.0.0.1", "::1") or client.startswith("::ffff:127.") or \
                client == self.connection.getsockname()[0]
        except Exception:
            return False

    def _handle_stop_restart(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        action = body.get("action")
        who = self.client_address[0]
        if action == "restart":
            if not SUPERVISED:
                return self._send_json({"error": "Restart is not available because the portal was started with "
                                                 "--no-supervisor. Stop it and start it again on its computer."}, status=400)
            self._send_json({"status": "ok", "message": "Restarting - the page will reconnect in a few seconds."})
            request_exit(RESTART_EXIT_CODE, f"Restart requested from the web page ({who})")
        elif action == "stop":
            if not (self._is_local_client() or ALLOW_REMOTE_STOP):
                return self._send_json({"error": "Stop only works from the computer running the portal, because it "
                                                 "cannot be started again from a browser. Use Restart instead, or "
                                                 "start the portal with --allow-remote-stop."}, status=400)
            self._send_json({"status": "ok", "message": "Portal stopping."})
            request_exit(0, f"Stop requested from the web page ({who})")
        else:
            self._send_json({"error": "Unknown action."}, status=400)

    def send_response(self, code, message=None):
        self._status = code                 # v49: lets do_POST tell whether a save worked
        super().send_response(code, message)

    def do_POST(self):
        if not self._authorized():
            return
        if self.path == "/api/stop_restart":
            try:
                return self._handle_stop_restart()
            except Exception as e:
                traceback.print_exc()
                return self._send_json({"error": str(e)}, status=500)
        with ACTIVE_WRITES_LOCK:
            ACTIVE_WRITES[0] += 1
        self._status = None
        try:
            self._do_post()
        finally:
            with ACTIVE_WRITES_LOCK:
                ACTIVE_WRITES[0] -= 1
            kind = CHANGE_KINDS.get(self.path)
            # backup imports note their own change (ingest_backup_locked), also when they fail half-way
            if kind and kind != "import" and self._status is not None and 200 <= self._status < 300:
                note_change(kind, self.path[len("/api/"):])

    def _do_post(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}

            if self.path == "/api/product_style":
                plu = str(body.get("plu") or "").strip()
                if not plu:
                    raise ValueError("No product given.")
                conn = sqlite3.connect(DB_PATH)
                try:
                    cur_ = conn.execute("SELECT style, seasonal FROM product_styles WHERE plu=?", (plu,)).fetchone()
                    name, cat, pst = (conn.execute("SELECT name, category, pmb_style FROM plu_catalog WHERE plu=?", (plu,)).fetchone() or ("", "", ""))
                    style_ = body["style"] if "style" in body else (cur_[0] if cur_ else product_style(name, cat, None, pst))
                    seas_ = body["seasonal"] if "seasonal" in body else (cur_[1] if cur_ else product_seasonal(name, None, pst))
                    if style_ not in PLAN_STYLES or seas_ not in ("", "Winter", "Spring", "Summer", "Fall"):
                        raise ValueError("Unknown style or season.")
                    old_life = conn.execute("SELECT shelf_life_days FROM product_styles WHERE plu=?", (plu,)).fetchone()
                    life_ = (float(body["shelf_life_days"]) if body.get("shelf_life_days") not in (None, "") else None) \
                        if "shelf_life_days" in body else (old_life[0] if old_life else None)
                    if life_ is not None and life_ <= 0:
                        raise ValueError("Freshness must be more than 0 days.")
                    conn.execute("INSERT OR REPLACE INTO product_styles (plu, style, seasonal, shelf_life_days) VALUES (?,?,?,?)",
                                 (plu, style_, seas_, life_))
                    log_edit(conn, None, "product_style", {"plu": plu, "style": cur_[0] if cur_ else None, "seasonal": cur_[1] if cur_ else None},
                             {"plu": plu, "name": name, "style": style_, "seasonal": seas_})
                    conn.commit()
                finally:
                    conn.close()
                self._send_json({"status": "ok"})

            elif self.path == "/api/dismiss_alert":          # v54 (Phase 5): waste watch
                self._send_json({"status": "ok", "message": dismiss_alert(DB_PATH, body.get("key"), body.get("level"))})

            elif self.path == "/api/rebuild_sales_history":
                path, label = newest_server_backup()
                if not path:
                    raise ValueError("No PourMyBev backup found in the backup folder.")
                n = rebuild_sales_history_from(DB_PATH, path)
                self._send_json({"message": f"Sales history rebuilt from {label} ({n:,} day-and-product rows)."})

            elif self.path == "/api/import_delivery_csv":
                raw = base64.b64decode(body.get("data_b64", ""))
                with IMPORT_LOCK:
                    ok, msg, ids = import_delivery_csv(DB_PATH, raw, body.get("filename") or "upload.csv", source="upload")
                self._send_json({"ok": ok, "message": msg, "keg_ids": ids})

            elif self.path == "/api/receive":
                receive_keg(
                    db_path=DB_PATH,
                    plu=body["plu"],
                    beverage_name=body["name"],
                    size_oz=float(body["size_oz"]),
                    keg_cost=float(body["cost"]),
                    vendor=body.get("vendor", ""),
                    distributor=(body.get("distributor") or "").strip(),
                    category=body.get("category", "Beer"),
                    retail_per_oz=float(body.get("retail_oz") or 0.0),
                    received_date=body.get("received_date"),
                    quantity=int(body.get("qty") or 1),
                    notes=body.get("notes", ""),
                )
                self._send_json({"status": "ok"})

            elif self.path == "/api/update_keg":
                update_keg(
                    db_path=DB_PATH,
                    keg_id=int(body["keg_id"]),
                    plu=body["plu"],
                    beverage_name=body["name"],
                    size_oz=float(body["size_oz"]),
                    keg_cost=float(body["cost"]),
                    vendor=body.get("vendor", ""),
                    category=body.get("category", "Beer"),
                    retail_per_oz=float(body.get("retail_oz") or 0.0),
                    received_date=body.get("received_date"),
                    notes=body.get("notes"),
                    distributor=(body.get("distributor") or "").strip() if "distributor" in body else None,
                )
                self._send_json({"status": "ok"})

            elif self.path == "/api/move_keg":
                self._send_json({"status": "ok", "message": move_keg(
                    DB_PATH, int(body["keg_id"]), int(body["to_tap"]), body.get("moved_at"), body.get("other", "kick"))})

            elif self.path == "/api/undo_move":
                self._send_json({"status": "ok", "message": undo_move(DB_PATH, int(body["keg_id"]))})

            elif self.path == "/api/update_ledger_keg":
                update_ledger_keg(DB_PATH, int(body["keg_id"]), body,
                                  shift_neighbors=bool(body.get("shift_neighbors", True)))
                self._send_json({"status": "ok"})

            elif self.path == "/api/add_ledger_keg":
                if body.get("split_by_size") and str(body.get("cooler_keg_id") or "").strip():
                    raise ValueError("Choose either a keg from the cooler or 'split it automatically', not both. "
                                     "Create the cooler keg first with an earlier kicked time; the rest of the run "
                                     "will reappear for the next keg.")
                if body.get("split_by_size"):
                    ids = split_run_into_kegs(DB_PATH, body)
                    self._send_json({"status": "ok", "keg_ids": ids, "keg_id": ids[0]})
                else:
                    keg_id = add_historical_keg(DB_PATH, body)
                    self._send_json({"status": "ok", "keg_id": keg_id,
                                     "from_cooler": bool(str(body.get("cooler_keg_id") or "").strip())})

            elif self.path == "/api/bottles/save":
                lot_id = save_bottle_lot(DB_PATH, body)
                self._send_json({"status": "ok", "lot_id": lot_id,
                                 "message": f"Bottles saved (lot #{lot_id})."})

            elif self.path == "/api/bottles/adjust":
                self._send_json({"status": "ok", "message": adjust_bottle_lot(
                    DB_PATH, body["lot_id"], body.get("bottles_left"), body.get("reason", ""))})

            elif self.path == "/api/bottles/delete":
                self._send_json({"status": "ok", "message": delete_bottle_lot(DB_PATH, body["lot_id"])})

            elif self.path == "/api/bottles/fill":
                keg_id, msg = fill_keg_from_bottles(DB_PATH, body)
                self._send_json({"status": "ok", "keg_id": keg_id, "message": msg})

            elif self.path == "/api/keg_credit":
                self._send_json({"status": "ok", "message": set_keg_credit(DB_PATH, body["keg_id"], body)})

            elif self.path == "/api/bottles/top_up":
                self._send_json({"status": "ok", "message": top_up_keg_from_bottles(DB_PATH, body["keg_id"], body)})

            elif self.path == "/api/settings":
                self._send_json({"status": "ok", "message": save_settings(DB_PATH, body)})

            elif self.path == "/api/merge_cooler_keg":
                msg = merge_cooler_into_ledger(DB_PATH, int(body["keg_id"]), int(body["cooler_keg_id"]))
                self._send_json({"status": "ok", "message": msg})

            elif self.path == "/api/delete_ledger_keg":
                delete_ledger_keg(DB_PATH, int(body["keg_id"]))
                self._send_json({"status": "ok"})

            elif self.path == "/api/restore_db":
                raw = base64.b64decode(body.get("data_b64", ""))
                try:
                    msg = restore_db(DB_PATH, raw, force=bool(body.get("force")))
                    self._send_json({"status": "ok", "message": msg})
                except RestoreNeedsConfirm as e:
                    self._send_json({"status": "needs_confirm", "message": str(e)})

            elif self.path == "/api/import_server_backup":
                msg = ingest_backup_locked(lambda: import_server_backup(DB_PATH, body.get("name", "")))
                self._send_json({"status": "ok", "message": msg})

            elif self.path == "/api/purge_before":
                msg = purge_before(DB_PATH, body.get("start_date", ""))
                self._send_json({"status": "ok", "message": msg})

            elif self.path == "/api/untap_keg":
                untap_keg(DB_PATH, int(body["keg_id"]))
                self._send_json({"status": "ok"})

            elif self.path == "/api/delete_keg":
                delete_cooler_keg(db_path=DB_PATH, keg_id=int(body["keg_id"]))
                self._send_json({"status": "ok"})

            elif self.path == "/api/swap":
                old = None
                reason = body.get("kick_reason") or ("ran_dry" if body.get("ran_dry_early") else "")
                if reason:
                    c_ = sqlite3.connect(DB_PATH)
                    try:
                        old = c_.execute("SELECT keg_id FROM tap_keg_ledger WHERE tap_number=? AND kicked_at IS NULL",
                                         (int(body["tap_number"]),)).fetchone()
                    finally:
                        c_.close()
                tap_keg(
                    db_path=DB_PATH,
                    tap_number=int(body["tap_number"]),
                    new_keg_id=int(body["keg_id"]),
                    tapped_at=body.get("tapped_at"),
                    plu=body.get("plu"),
                )
                msg = ""
                if old:                                      # v48: why the keg coming off came off
                    set_kick_reason(DB_PATH, old[0], reason, body.get("kick_note") or "")
                    if reason == "ran_dry":
                        res = keg_ran_dry(DB_PATH, old[0])
                        msg = (f" Keg #{old[0]} ran dry early: its size is now {res[1]:g} oz (was {res[0]:g})." if res
                               else f" Keg #{old[0]} had poured its full size, so its size was left as is.")
                    elif reason in ("bad", "stale", "other"):
                        msg = (f" Keg #{old[0]}: recorded as '{KICK_REASONS[reason]}'; the beer left in it shows as waste on Month-End"
                               + (" - enter the distributor credit on the keg when it comes." if reason == "bad" else "."))
                self._send_json({"status": "ok", "message": msg})

            elif self.path == "/api/update_settings":
                c_ = sqlite3.connect(DB_PATH)
                try:
                    if "auto" in body:
                        set_setting(c_, "auto_update", "1" if body["auto"] else "0")
                    if "channel" in body:
                        ch = (body.get("channel") or "").strip().rstrip("/")
                        if ch and not ch.startswith("https://"):
                            raise ValueError("The releases address must start with https://")
                        set_setting(c_, "update_channel", ch)
                    c_.commit()
                finally:
                    c_.close()
                self._send_json({"status": "ok"})

            elif self.path == "/api/check_update":
                c_ = sqlite3.connect(DB_PATH)
                try:
                    ch = update_channel(c_)
                finally:
                    c_.close()
                info = check_for_update(ch)
                info.pop("manifest", None)
                UPDATE_LAST[0] = f"{datetime.now():%Y-%m-%d %H:%M}: " + (f"{info['version']} is available." if info["available"] else f"up to date ({APP_VERSION}).")
                self._send_json(info)

            elif self.path == "/api/install_update":
                c_ = sqlite3.connect(DB_PATH)
                try:
                    ch = update_channel(c_)
                finally:
                    c_.close()
                info = check_for_update(ch)
                if not info["available"]:
                    return self._send_json({"message": f"Already up to date ({APP_VERSION})."})
                with IMPORT_LOCK:
                    msg = install_update(info, DB_PATH)
                UPDATE_LAST[0] = f"{datetime.now():%Y-%m-%d %H:%M}: {msg}"
                if SUPERVISED:
                    self._send_json({"message": msg + " Restarting - the page reconnects in a few seconds."})
                    request_exit(RESTART_EXIT_CODE, f"Restarting into {info['version']}")
                else:
                    self._send_json({"message": msg + " Stop and start PMB Inventory Manager to use it."})

            elif self.path == "/api/keg_reason":
                set_kick_reason(DB_PATH, int(body["keg_id"]), body.get("reason") or "empty", body.get("note") or "")
                self._send_json({"status": "ok"})

            elif self.path == "/api/freshness":
                c_ = sqlite3.connect(DB_PATH)
                try:
                    days = {k: float(v) for k, v in (body.get("group_days") or {}).items()
                            if k in FRESHNESS_DEFAULTS and v not in (None, "") and float(v) > 0}
                    set_setting(c_, "freshness_days", json.dumps(days))
                    log_edit(c_, None, "freshness_defaults", None, days)
                    c_.commit()
                finally:
                    c_.close()
                self._send_json({"status": "ok"})

            elif self.path == "/api/keg_ran_dry":
                res = keg_ran_dry(DB_PATH, int(body["keg_id"]))
                self._send_json({"message": (f"Keg #{body['keg_id']}: size set to {res[1]:g} oz (was {res[0]:g}), what it really held."
                                             if res else "That keg poured its full size; nothing to change.")})

            elif self.path == "/api/keg_size":
                res = set_keg_size(DB_PATH, int(body["keg_id"]), float(body["size_oz"]),
                                   body.get("action") or "set_size", body.get("why") or "")
                self._send_json({"message": f"Keg #{body['keg_id']}: size {res[0]:g} oz -> {res[1]:g} oz."})

            elif self.path == "/api/dismiss_size_suggestion":
                c_ = sqlite3.connect(DB_PATH)
                try:
                    c_.execute("UPDATE size_suggestions SET status='dismissed' WHERE sugg_id=?", (int(body["sugg_id"]),))
                    c_.commit()
                finally:
                    c_.close()
                self._send_json({"status": "ok"})

            elif self.path == "/api/upload_backup":
                filename = os.path.basename(body.get("filename", "uploaded_backup.zip"))
                data_b64 = body.get("data_b64", "")
                raw_bytes = base64.b64decode(data_b64)
                print(f"[HTTP] Received backup upload: '{filename}' ({len(raw_bytes)} bytes)")
                tmp_dir = tempfile.mkdtemp(prefix="uploaded_beer_backup_")
                tmp_file = os.path.join(tmp_dir, filename)
                try:
                    with open(tmp_file, "wb") as f:
                        f.write(raw_bytes)
                    msg = ingest_backup_locked(lambda: ingest_backup(DB_PATH, tmp_file, display_name=filename))
                    self._send_json({"status": "ok", "message": msg})
                finally:
                    shutil.rmtree(tmp_dir, ignore_errors=True)

            elif self.path == "/api/upload_backup_folder":
                folder = os.path.basename(str(body.get("folder") or "backup folder").strip("/\\")) or "backup folder"
                files = body.get("files") or []
                names = {os.path.basename(str(f.get("filename", ""))).lower() for f in files}
                if "data_raw.sqlite3" not in names:
                    raise ValueError("That folder has no data_raw.sqlite3 - pick the folder of one PourMyBev backup.")
                tmp_dir = tempfile.mkdtemp(prefix="uploaded_beer_folder_")
                try:
                    total = 0
                    for f in files:
                        name = os.path.basename(str(f.get("filename", "")))
                        if not name.lower().endswith((".sqlite3", ".sqlite", ".db")):
                            continue
                        raw_bytes = base64.b64decode(f.get("data_b64", ""))
                        total += len(raw_bytes)
                        with open(os.path.join(tmp_dir, name), "wb") as out:
                            out.write(raw_bytes)
                    print(f"[HTTP] Received backup folder '{folder}': {sorted(names)} ({total} bytes)")
                    msg = ingest_backup_locked(lambda: ingest_backup(DB_PATH, tmp_dir, display_name=f"{folder} (folder)"))
                    self._send_json({"status": "ok", "message": msg})
                finally:
                    shutil.rmtree(tmp_dir, ignore_errors=True)

            elif self.path == "/api/mkdir":
                parent_path = body.get("parent_path") or os.getcwd()
                folder_name = re.sub(r'[<>:"/\\|?*]', "_", body.get("folder_name", "").strip())
                if not folder_name:
                    self._send_json({"error": "Invalid folder name."})
                    return
                new_path = os.path.abspath(os.path.join(parent_path, folder_name))
                try:
                    os.makedirs(new_path, exist_ok=True)
                    self._send_json({"status": "ok", "new_path": new_path})
                except Exception as e:
                    self._send_json({"error": str(e)})

            elif self.path == "/api/export":
                export_dir = body.get("export_dir") or "csv_exports"
                msg = export_csv_and_sync_sheets(DB_PATH, out_dir=export_dir)
                self._send_json({"status": "ok", "message": msg})

            else:
                self.send_error(404)
        except (ValueError, KeyError) as e:
            print(f"[HTTP] Rejected {self.path}: {e}")
            msg = f"Missing field {e}" if isinstance(e, KeyError) else str(e)
            self._send_json({"error": msg}, status=400)
        except CLIENT_GONE:                 # v52
            return
        except Exception as e:
            traceback.print_exc()
            self._send_json({"error": str(e)}, status=500)

    def _send_json(self, obj, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode("utf-8"))


RESTART_EXIT_CODE = 3
SUPERVISED = os.environ.get("BEER_PORTAL_CHILD") == "1"   # running under the built-in supervisor
ALLOW_REMOTE_STOP = False
SERVER = None
EXIT_REQUEST = {"code": 0, "reason": None}
STARTED_AT = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _wait_for_writes():
    if ACTIVE_WRITES[0] > 0:
        what = "An import is" if IMPORT_LOCK.locked() else "A save or upload is"
        print(f"[SHUTDOWN] {what} still in progress; waiting for it to finish "
              f"(press Ctrl+C again to stop now)...")
        try:
            while ACTIVE_WRITES[0] > 0:
                time.sleep(0.2)
            print("[SHUTDOWN] Finished.")
        except KeyboardInterrupt:
            print("[SHUTDOWN] Stopping without waiting. The database is safe: an unfinished import is "
                  "rolled back automatically. Import that backup again next time.")


def request_exit(code, reason):
    """Called from the web page (Stop / Restart). serve_forever() returns and serve() finishes up."""
    EXIT_REQUEST["code"], EXIT_REQUEST["reason"] = code, reason
    threading.Thread(target=SERVER.shutdown, daemon=True).start()


def serve(port):
    """Run the web server until Ctrl+C or the page's Stop/Restart, then shut down cleanly.
    Returns the process exit code (RESTART_EXIT_CODE asks the supervisor to start a fresh copy)."""
    global SERVER
    try:
        server = ThreadingHTTPServer(("0.0.0.0", port), InventoryPortalHandler)
    except OSError as e:
        print(f"\n[ERROR] Cannot start the web page on port {port}: {e}")
        print(f"        The portal may already be running in another window, or another program uses port {port}.")
        print(f"        Close the other window, or start with a different port, e.g.  --port {port + 1}")
        return 1
    server.daemon_threads = True
    SERVER = server
    if AUTO_IMPORT_TIMES or (BACKUP_TO and BACKUP_AT):
        threading.Thread(target=auto_import_loop, args=(DB_PATH,), daemon=True).start()
    if AUTO_IMPORT_TIMES and not NO_AUTO_UPDATE:                 # v50: only the live system updates itself overnight
        threading.Thread(target=update_loop, args=(DB_PATH,), daemon=True).start()
    confirm_update_started()
    if os.name == "nt" and AUTO_IMPORT_TIMES and not NO_TASK_REPAIR:   # v53: live system on Windows only
        threading.Thread(target=task_check_loop, args=(DB_PATH,), daemon=True).start()
    if DELIVERIES_DIR or (AUTO_IMPORT_TIMES and BACKUP_TO):      # v45: only the live system watches the folder
        try:
            prepare_deliveries_dir(deliveries_dir())
            DELIVERY_WATCHED[0] = deliveries_dir()
            threading.Thread(target=deliveries_loop, args=(DB_PATH,), daemon=True).start()
        except OSError as e:
            print(f"[DELIVERY] Cannot use the folder {deliveries_dir()}: {e}")
    print(f"Starting PMB Inventory Manager ({APP_VERSION}) at http://localhost:{port}")
    try:
        print(f"  From other computers on this network: http://{socket.gethostname()}:{port}")
    except Exception:
        pass
    print("  Password protection: " + ("ON" if PORTAL_PASSWORD else "OFF (anyone on the network can open the page; use --password)"))
    if AUTO_IMPORT_TIMES:
        print(f"  Scheduled imports: every day at {', '.join(AUTO_IMPORT_TIMES)} from {BACKUP_DIR} (newest backup)")
    if DELIVERY_WATCHED[0]:
        print(f"  Keg delivery CSVs: put them in {DELIVERY_WATCHED[0]} (checked every {DELIVERY_POLL_SECONDS // 60} minutes)")
    if BACKUP_TO:
        print(f"  Daily backup copy to {BACKUP_TO} " + ("after each scheduled import" if AUTO_IMPORT_TIMES else f"at {', '.join(BACKUP_AT)}")
              + (f", keeping the last {BACKUP_KEEP}" if BACKUP_KEEP else ", keeping all"))
    print("  To stop: press Ctrl+C here, or use Stop / Restart on the page"
          + (" (Stop only from this computer)." if not ALLOW_REMOTE_STOP else "."))
    try:
        server.serve_forever()
        print(f"\n[SHUTDOWN] {EXIT_REQUEST['reason'] or 'Stop requested'} - stopping the portal...")
    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Ctrl+C received - stopping the portal...")
        EXIT_REQUEST["code"] = 0
    _wait_for_writes()
    server.server_close()
    if EXIT_REQUEST["code"] == RESTART_EXIT_CODE:
        print("[SHUTDOWN] PMB Inventory Manager stopped for restart.")
    else:
        print(f"[SHUTDOWN] PMB Inventory Manager stopped. All data is saved in {os.path.abspath(DB_PATH)}")
    return EXIT_REQUEST["code"]


def run_supervisor(argv):
    """Keep the portal running: start it as a child process and start a fresh copy whenever the page's
    Restart button asks for one. Ctrl+C reaches both; the child shuts down cleanly and the supervisor ends."""
    env = dict(os.environ, BEER_PORTAL_CHILD="1")
    args = list(argv)
    while True:
        child = subprocess.Popen([sys.executable, os.path.abspath(__file__)] + args, env=env)
        code = None
        while code is None:
            try:
                code = child.wait()
            except KeyboardInterrupt:
                continue                      # the child got the same Ctrl+C and is shutting down
        if code != RESTART_EXIT_CODE:
            if code != 0 and rollback_failed_update():      # v50: a new version that would not start
                time.sleep(1)
                continue
            return code
        print("[RESTART] Starting a fresh copy of the portal...")
        # One-time startup actions are not repeated on a restart.
        args = _strip_options(args, ("--sync", "--purge-before"))
        time.sleep(1)


def _strip_options(args, names):
    out, skip = [], False
    for a in args:
        if skip:
            skip = False
            continue
        if a in names:
            skip = True
            continue
        if any(a.startswith(n + "=") for n in names):
            continue
        out.append(a)
    return out


if __name__ == "__main__":
    # Never crash on an unusual character in a beverage name when the console can't display it (Windows).
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(errors="replace", line_buffering=True)   # log lines appear immediately
        except Exception:
            pass
    parser = argparse.ArgumentParser(description=f"PMB Inventory Manager: web page & PourMyBev backup import ({APP_VERSION})")
    parser.add_argument("--db", default=DB_PATH, help="Path to master_beer.sqlite3")
    parser.add_argument("--port", type=int, default=PORT, help="Web server port (default 8586)")
    parser.add_argument("--sync", default=None,
                        help="Import a backup .zip/folder before starting the server ('latest' = newest in --backup-dir)")
    parser.add_argument("--import-only", action="store_true",
                        help="With --sync: import, then exit without starting the web page (for a scheduled task)")
    parser.add_argument("--deliveries-dir", default=None, metavar="FOLDER",
                        help="Folder watched for keg-delivery CSV files (the template), imported into the cooler every "
                             "2 minutes; default: 'Keg Deliveries' inside --backup-to when --auto-import is on")
    parser.add_argument("--backup-to", default=None, metavar="FOLDER",
                        help="Save a dated, checked copy of the database to this folder (e.g. a cloud-drive folder) after each "
                             "scheduled import, after --import-only, or daily at --backup-at")
    parser.add_argument("--keep-backups", type=int, default=30, metavar="N",
                        help="How many daily copies to keep in --backup-to (default 30; 0 = keep all)")
    parser.add_argument("--backup-at", default=None, metavar="HH:MM[,HH:MM]",
                        help="When to make the copy if there is no --auto-import (default 01:00)")
    parser.add_argument("--auto-import", default=None, metavar="HH:MM[,HH:MM]",
                        help="While the portal runs, import the newest backup in --backup-dir every day at these times (e.g. 00:30)")
    parser.add_argument("--tz", default=LOCAL_TZ_NAME, help="Venue time zone (POS stores UTC epochs)")
    parser.add_argument("--purge-before", default=None, metavar="YYYY-MM-DD",
                        help="Set the data start date: drop older pours/kicked kegs and skip them on future imports")
    parser.add_argument("--eom", default=None, metavar="YYYY-MM",
                        help="Write the month-end workbook (EOM_Mon_YYYY.xlsx + .csv) to --out and exit")
    parser.add_argument("--out", default="csv_exports", help="Folder for --eom files (default csv_exports)")
    parser.add_argument("--backup-dir", default=None, metavar="FOLDER",
                        help="Folder where PourMyBev saves its backups (zips or backup folders); adds 'Import from POS folder' to the page")
    parser.add_argument("--cleaning-as-waste", choices=["yes", "no"], default=None,
                        help="Count line-cleaning pours as beer taken from the keg (saved; same as the Settings switch)")
    parser.add_argument("--allow-remote-stop", action="store_true",
                        help="Let the page's Stop button work from other computers (normally only from this one)")
    parser.add_argument("--version", action="store_true", help="Print the version and exit")
    parser.add_argument("--check-update", action="store_true", help="Say whether a newer version is in the releases repository")
    parser.add_argument("--update-now", action="store_true",
                        help="Install a newer version from the releases repository if there is one, then exit (laptop launchers run this)")
    parser.add_argument("--no-auto-update", action="store_true", help="The live system does not install new versions overnight")
    parser.add_argument("--no-task-repair", action="store_true",
                        help="The live system on Windows does not re-create its start-up task in Task Scheduler when it is missing")
    parser.add_argument("--update-channel", default=None, metavar="URL",
                        help="Where releases are published: the folder URL that holds latest.json (default: none, updates off)")
    parser.add_argument("--no-supervisor", action="store_true",
                        help="Run without the built-in supervisor (the page's Restart button is then unavailable)")
    parser.add_argument("--password", default=None,
                        help="Require this password to open the page (or set BEER_PORTAL_PASSWORD)")
    args = parser.parse_args()

    # v50: version and updates (before anything else starts)
    if args.update_channel:
        UPDATE_CHANNEL = args.update_channel.rstrip("/")
    NO_AUTO_UPDATE = bool(args.no_auto_update)
    NO_TASK_REPAIR = bool(args.no_task_repair)
    if args.version:
        print(f"PMB Inventory Manager {APP_VERSION}")
        sys.exit(0)
    if args.check_update or args.update_now:
        try:
            info = check_for_update(UPDATE_CHANNEL)
        except Exception as e:
            print(f"[UPDATE] Could not check for a new version ({e}).")
            sys.exit(0)                                 # offline: carry on with the version we have
        if not info["available"]:
            print(f"[UPDATE] PMB Inventory Manager {APP_VERSION} is up to date.")
            sys.exit(0)
        if args.update_now and info["version"] in skipped_versions():
            print(f"[UPDATE] {info['version']} did not start on this computer before - skipped.")
            sys.exit(0)
        print(f"[UPDATE] {info['version']} is available (this is {APP_VERSION}).")
        if args.update_now:
            try:
                install_update(info, None)              # the launcher starts the new version next; it confirms once serving
            except Exception as e:
                print(f"[UPDATE] Not installed: {e}")
        sys.exit(0)

    if args.auto_import:
        for t in args.auto_import.split(","):
            try:
                AUTO_IMPORT_TIMES.append(datetime.strptime(t.strip(), "%H:%M").strftime("%H:%M"))
            except ValueError:
                parser.error(f"--auto-import: '{t}' is not a time like 00:30")
        if not args.backup_dir:
            parser.error("--auto-import needs --backup-dir (the folder PourMyBev saves its backups in)")
    if args.deliveries_dir:
        DELIVERIES_DIR = os.path.abspath(os.path.expanduser(args.deliveries_dir))
    if args.backup_to:
        BACKUP_TO = os.path.abspath(os.path.expanduser(args.backup_to))
        BACKUP_KEEP = max(args.keep_backups, 0)
        for t in (args.backup_at or "01:00").split(","):
            try:
                BACKUP_AT.append(datetime.strptime(t.strip(), "%H:%M").strftime("%H:%M"))
            except ValueError:
                parser.error(f"--backup-at: '{t}' is not a time like 01:00")
    elif args.backup_at:
        parser.error("--backup-at needs --backup-to <folder>")
    if args.import_only and not args.sync:
        parser.error("--import-only needs --sync <backup | latest>")
    if args.sync == "latest" and not args.backup_dir:
        parser.error("--sync latest needs --backup-dir")

    if not SUPERVISED and not args.no_supervisor and not args.eom and not args.import_only:
        try:
            sys.exit(run_supervisor(sys.argv[1:]))
        except KeyboardInterrupt:
            sys.exit(130)

    ALLOW_REMOTE_STOP = args.allow_remote_stop
    LOCAL_TZ = _safe_tz(args.tz)
    DB_PATH = args.db
    BACKUP_DIR = os.path.abspath(os.path.expanduser(args.backup_dir)) if args.backup_dir else None
    PORTAL_PASSWORD = args.password or os.environ.get("BEER_PORTAL_PASSWORD") or None
    if BACKUP_DIR and not os.path.isdir(BACKUP_DIR):
        print(f"[WARNING] --backup-dir {BACKUP_DIR} does not exist; the 'Import from POS folder' list will be empty.")
    try:
        ensure_database_ready(DB_PATH)

        if args.cleaning_as_waste:
            print(save_settings(DB_PATH, {"cleaning_as_waste": args.cleaning_as_waste == "yes"}))

        if args.purge_before:
            purge_before(DB_PATH, args.purge_before)   # set first so an import in the same run skips old pours

        if args.sync:
            if args.sync == "latest":
                print(run_scheduled_import(DB_PATH))
            else:
                print(ingest_backup(DB_PATH, args.sync))
            if args.import_only:
                if BACKUP_TO and run_backup_copy(DB_PATH).startswith("Backup copy FAILED"):
                    raise SystemExit(1)              # lets a scheduled task show the failure
                raise SystemExit(0)
            print(export_csv_and_sync_sheets(DB_PATH))

        if args.eom:
            print(write_eom_files(DB_PATH, args.eom, args.out))
            raise SystemExit(0)
    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Stopped by Ctrl+C before the web page started. The database is safe; "
              "anything unfinished was rolled back - run the command again.")
        sys.exit(130)

    sys.exit(serve(args.port))
