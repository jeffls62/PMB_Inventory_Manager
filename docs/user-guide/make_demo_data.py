#!/usr/bin/env python3
"""Make a DEMO database for the user guide screenshots: made-up beers and pours, no business data.

It writes two fake PourMyBev backups (same layout as the real ones: data_raw.sqlite3 + config.sqlite3), one from
about four weeks ago and one from last night, imports both with the real engine (beer_manager.py), then receives a
few kegs into the cooler so Swap has something to put on. The result behaves like a small version of the bar.

    python3 docs/user-guide/make_demo_data.py [OUT_FOLDER]      (default: docs/user-guide/out)

Writes OUT_FOLDER/demo.sqlite3 (open it with the engine or the app's "Last night's copy") and OUT_FOLDER/backups/.
Same seed, same data every time.
"""
import os
import random
import shutil
import sqlite3
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.abspath(os.path.join(HERE, "..", "..", "beer_manager.py"))

# Made-up breweries and beers: (name, brewery, product_type, cents per oz, style, abv x100)
PRODUCTS = [
    ("Hollow Oak Pale Ale", "Hollow Oak Brewing", 1, 75, "Pale Ale - American", 560),
    ("Hollow Oak Night Shift Stout", "Hollow Oak Brewing", 1, 80, "Stout - Oatmeal", 640),
    ("Riverbend Hazy Days", "Riverbend Beer Co.", 1, 85, "IPA - New England / Hazy", 680),
    ("Riverbend Lazy Lager", "Riverbend Beer Co.", 1, 60, "Lager - American Light", 420),
    ("Copper Kettle Amber", "Copper Kettle Ales", 1, 70, "Red Ale - American Amber / Red", 550),
    ("Copper Kettle Pils", "Copper Kettle Ales", 1, 65, "Pilsner - German", 490),
    ("Fieldstone Wheat", "Fieldstone Brewery", 1, 65, "Wheat Beer - American Pale Wheat", 500),
    ("Fieldstone Peach Sour", "Fieldstone Brewery", 1, 90, "Sour - Fruited", 520),
    ("Lantern Light Mexican Lager", "Lantern Brewing", 1, 60, "Lager - Mexican", 450),
    ("Lantern West Coast IPA", "Lantern Brewing", 1, 80, "IPA - American", 700),
    ("Prairie Gold Blonde", "Prairie Gold Beer", 1, 65, "Blonde Ale", 480),
    ("Prairie Gold Porter", "Prairie Gold Beer", 1, 75, "Porter - American", 600),
    ("Bluebird Hard Cider", "Bluebird Cidery", 1, 80, "Cider - Traditional", 550),
    ("Summit Seltzer Lime", "Summit Seltzer", 1, 70, "Hard Seltzer", 500),
    ("Ironworks Double IPA", "Ironworks Brewing", 1, 95, "IPA - Imperial / Double", 830),
    ("Ironworks Kolsch", "Ironworks Brewing", 1, 65, "Kölsch", 480),
    ("Maple Hollow Brown", "Maple Hollow Brewing", 1, 70, "Brown Ale - American", 560),
    ("Maple Hollow Pumpkin", "Maple Hollow Brewing", 1, 80, "Pumpkin / Yam Beer", 620),
    ("Old Mill Oktoberfest", "Old Mill Brewery", 1, 75, "Märzen", 580),
    ("Old Mill Session IPA", "Old Mill Brewery", 1, 70, "IPA - Session", 450),
    ("Sunday Porch Cream Ale", "Sunday Porch Ales", 1, 60, "Cream Ale", 500),
    ("Sunday Porch Raspberry Wheat", "Sunday Porch Ales", 1, 75, "Fruit Beer", 490),
    ("Granite Peak Hefeweizen", "Granite Peak Beer", 1, 70, "Hefeweizen", 520),
    ("Granite Peak Black Lager", "Granite Peak Beer", 1, 70, "Schwarzbier", 480),
    ("Clearwater Light", "Clearwater Brewing Co.", 1, 55, "Lager - American Light", 410),
    ("Clearwater Amber Lager", "Clearwater Brewing Co.", 1, 60, "Lager - Vienna", 490),
    ("House Red Blend", "Vineyard Lane", 2, 110, "", -1),
    ("House Chardonnay", "Vineyard Lane", 2, 110, "", -1),
    ("Frozen Margarita Mix", "Bar Basics", 3, 120, "", -1),
    ("Craft Root Beer", "Bar Basics", 4, 40, "", -1),
    # beers that replace others between the two backups, or wait in the cooler
    ("Riverbend Winter Warmer", "Riverbend Beer Co.", 1, 85, "Winter Warmer", 750),
    ("Copper Kettle Coffee Stout", "Copper Kettle Ales", 1, 90, "Stout - Coffee", 650),
    ("Lantern Cranberry Gose", "Lantern Brewing", 1, 85, "Sour - Gose", 470),
    ("Ironworks Hazy Pale", "Ironworks Brewing", 1, 80, "Pale Ale - New England / Hazy", 550),
    ("Old Mill Winter Lager", "Old Mill Brewery", 1, 70, "Lager - Winter", 560),
    # poured in the summer, before the first keg on record: shows on the Unassigned Pours tab
    ("Riverbend Summer Ale", "Riverbend Beer Co.", 1, 70, "Blonde Ale", 480),
]
PLU0 = 501
SIZES = {1: 1984.0, 2: 661.0, 3: 661.0, 4: 661.0}       # half barrel for beer, 1/6 bbl otherwise (oz)
CUSTOMER, STAFF, CLEANING = 11, 3, 10


def epoch(dt):
    return int(dt.timestamp())


def write_backup(folder, when, lines, pours):
    """lines: {tap: (plu, tapped_epoch, size_oz)}; pours: list of (card_id, tst, plu, device, oz, cents, card_type)."""
    os.makedirs(folder, exist_ok=True)
    cfg = sqlite3.connect(os.path.join(folder, "config.sqlite3"))
    cfg.executescript("""
        CREATE TABLE products (plu INTEGER PRIMARY KEY, name TEXT, brewery TEXT, product_type INTEGER,
                               price_per_unit INTEGER, style TEXT, abv INTEGER, ibu INTEGER);
        CREATE TABLE config_client_device_lines (device_id INTEGER, line_num INTEGER, line_name TEXT);
        CREATE TABLE client_device_lines2plus (device_id INTEGER, line_num INTEGER, plu INTEGER,
                               fill_level_keg_size REAL, fill_level_perc INTEGER, tapping_date INTEGER);
        CREATE TABLE staff_cards (card_id INTEGER, card_type INTEGER, card_name TEXT, card_creator TEXT,
                               tst_created INTEGER, tst_lastused INTEGER);
        CREATE TABLE happyhours (happy_id INTEGER, happy_name TEXT, start_date TEXT, start_time INTEGER,
                               end_date TEXT, end_time INTEGER, price_level INTEGER, affected_plus TEXT);
    """)
    cfg.executemany("INSERT INTO products VALUES (?,?,?,?,?,?,?,?)",
                    [(PLU0 + i, n, b, t, c, s, a, -1) for i, (n, b, t, c, s, a) in enumerate(PRODUCTS)])
    for tap in range(1, 31):
        dev, ln = 100 + (tap - 1) // 3, (tap - 1) % 3 + 1
        cfg.execute("INSERT INTO config_client_device_lines VALUES (?,?,?)", (dev, ln, str(tap)))
        plu, tapped, size = lines[tap]
        poured = sum(p[4] for p in pours if p[3] == dev and p[2] == plu and p[1] >= tapped)
        pct = max(0, int(round((1 - poured / size) * 10000)))
        cfg.execute("INSERT INTO client_device_lines2plus VALUES (?,?,?,?,?,?)", (dev, ln, plu, size, pct, tapped))
    cfg.executemany("INSERT INTO staff_cards VALUES (?,?,?,?,?,?)", [
        (900001, STAFF, "Demo Admin", "demo", epoch(when) - 9e6, epoch(when)),
        (900002, CLEANING, "Demo Cleaning", "demo", epoch(when) - 9e6, epoch(when)),
    ])
    cfg.commit()
    cfg.close()
    raw = sqlite3.connect(os.path.join(folder, "data_raw.sqlite3"))
    raw.execute("""CREATE TABLE taptransactions (card_id INTEGER, tst_start INTEGER, plu INTEGER, device_id INTEGER,
                   volume_amount INTEGER, volume_amount_dp INTEGER, money_amount INTEGER, card_type INTEGER,
                   PRIMARY KEY (card_id, tst_start, plu))""")
    raw.executemany("INSERT OR IGNORE INTO taptransactions VALUES (?,?,?,?,?,3,?,?)",
                    [(c, t, plu, d, int(round(oz * 1000)), cents, ct) for c, t, plu, d, oz, cents, ct in pours])
    raw.commit()
    raw.close()


def make(out):
    rnd = random.Random(49)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    tz = timezone(timedelta(hours=-5))                     # America/New_York in November
    today = datetime.now(tz).replace(hour=0, minute=44, second=0, microsecond=0)
    earlier = today - timedelta(days=28)
    start = today - timedelta(days=70)

    # Tap n starts with product n-1 (taps 1-30 = the first 30 products). At the earlier backup the first keg is on;
    # between the two backups five taps get a new beer (new PLU), and two more get a fresh keg of the same beer.
    first = {tap: (PLU0 + tap - 1, epoch(start + timedelta(days=rnd.randint(0, 20), hours=15))) for tap in range(1, 31)}
    changed = {3: PLU0 + 30, 5: PLU0 + 31, 10: PLU0 + 32, 16: PLU0 + 33, 25: PLU0 + 34}
    refilled = (9, 21)
    second = dict(first)
    for tap, plu in changed.items():
        second[tap] = (plu, epoch(earlier + timedelta(days=rnd.randint(2, 20), hours=16)))
    for tap in refilled:
        second[tap] = (first[tap][0], epoch(earlier + timedelta(days=rnd.randint(2, 20), hours=16)))

    def size(plu):
        return SIZES[PRODUCTS[plu - PLU0][2]]

    def price(plu):
        return PRODUCTS[plu - PLU0][3]

    pours = []
    for tap in range(1, 31):
        dev = 100 + (tap - 1) // 3
        segments = [(first[tap][0], first[tap][1], second[tap][1] if second[tap] != first[tap] else epoch(today))]
        if second[tap] != first[tap]:
            segments.append((second[tap][0], second[tap][1], epoch(today)))
        for i, (plu, t0, t1) in enumerate(segments):
            finished = i < len(segments) - 1
            target = size(plu) * (rnd.uniform(0.93, 0.99) if finished else rnd.uniform(0.15, 0.85))
            n = max(1, int(target / 14))
            for k in range(n):
                t = t0 + int((t1 - t0 - 3600) * (k + 1) / (n + 1)) + rnd.randint(-1800, 1800)
                oz = round(target / n * rnd.uniform(0.8, 1.2), 2)
                staff = rnd.random() < 0.04
                card = 900001 if staff else rnd.randint(1000, 1600)
                pours.append((card, t, plu, dev, oz, 0 if staff else int(round(oz * price(plu))),
                              STAFF if staff else CUSTOMER))
    # an earlier keg nobody entered: pours on taps 1-3's controller before the first keg on record
    old_plu = PLU0 + 35
    for k in range(70):
        t = epoch(start - timedelta(days=24)) + k * int(20 * 86400 / 70) + rnd.randint(-1800, 1800)
        oz = round(14 * rnd.uniform(0.8, 1.2), 2)
        pours.append((rnd.randint(1000, 1600), t, old_plu, 100, oz, int(round(oz * price(old_plu))), CUSTOMER))
    # a cleaning session on every line, a week ago (mostly water; $0)
    clean_t = epoch(today - timedelta(days=7, hours=-9))
    for tap in range(1, 31):
        dev = 100 + (tap - 1) // 3
        pours.append((900002, clean_t + tap * 30, second[tap][0], dev, 20.0, 0, CLEANING))

    b1 = os.path.join(out, "backups", earlier.strftime("%Y-%m-%d_%H-%M"))
    b2 = os.path.join(out, "backups", today.strftime("%Y-%m-%d_%H-%M"))
    write_backup(b1, earlier, {t: (p, e, size(p)) for t, (p, e) in first.items()},
                 [p for p in pours if p[1] < epoch(earlier)])
    write_backup(b2, today, {t: (p, e, size(p)) for t, (p, e) in second.items()}, pours)

    db = os.path.join(out, "demo.sqlite3")
    for b in (b1, b2):
        r = subprocess.run([sys.executable, ENGINE, "--db", db, "--sync", b, "--import-only", "--no-supervisor"],
                           capture_output=True, text=True)
        if r.returncode != 0 or "error" in (r.stdout + r.stderr).lower():
            print(r.stdout[-3000:], r.stderr[-3000:])
            raise SystemExit(f"Import of {b} failed")

    # Kegs in the cooler for Swap, and a cost on every keg the import had to guess
    sys.path.insert(0, os.path.dirname(ENGINE))
    import beer_manager as bm                                   # noqa: E402  (the real engine)
    bm.DB_PATH = db
    for i, (plu, cost) in enumerate([(PLU0 + 2, 210.0), (PLU0 + 8, 150.0), (PLU0 + 9, 189.0), (PLU0 + 12, 175.0)]):
        n, b, t, *_ = PRODUCTS[plu - PLU0]
        bm.receive_keg(db_path=db, plu=str(plu), beverage_name=n, size_oz=size(plu), keg_cost=cost, vendor=b,
                       distributor="Demo Distributing", category=bm.PRODUCT_TYPE_CATEGORY[t],
                       retail_per_oz=price(plu) / 100, received_date=(today - timedelta(days=2)).strftime("%Y-%m-%d"),
                       quantity=1, notes="demo keg")
    # Margarita mix comes in bottles that are poured into a custom keg
    bm.save_bottle_lot(db, {"plu": str(PLU0 + 28), "beverage_name": "Frozen Margarita Mix", "category": "Liquor",
                            "vendor": "Bar Basics", "distributor": "Demo Spirits", "bottle_oz": 59.2, "qty_received": 8,
                            "bottle_cost": 28.50, "received_date": (today - timedelta(days=3)).strftime("%Y-%m-%d"),
                            "notes": "invoice 1001"})
    # A believable cost on every keg the import had to guess: about a third of the selling price per ounce
    con = sqlite3.connect(db)
    for table, key in (("tap_keg_ledger", "ledger_id"), ("keg_inventory_active", "keg_id")):
        cols = [r[1] for r in con.execute(f"PRAGMA table_info({table})")]
        key = key if key in cols else "rowid"
        for row_id, plu, size_oz in con.execute(f"SELECT {key}, plu, size_oz FROM {table} WHERE COALESCE(keg_cost, 0) = 0").fetchall():
            try:
                cents = PRODUCTS[int(plu) - PLU0][3]
            except (ValueError, TypeError, IndexError):
                cents = 70
            per_oz = round(cents / 100 * rnd.uniform(0.27, 0.36), 4)
            sets = "keg_cost = ?" + (", cost_per_oz = ?" if "cost_per_oz" in cols else "")
            args = [round(size_oz * per_oz, 2)] + ([per_oz] if "cost_per_oz" in cols else [])
            con.execute(f"UPDATE {table} SET {sets} WHERE {key} = ?", args + [row_id])
        con.execute(f"UPDATE {table} SET distributor = 'Demo Distributing' WHERE COALESCE(distributor, '') = ''") \
            if "distributor" in cols else None
    con.commit()
    bm.recompute_all(con)                                      # daily sales, archive and runs with the new costs
    con.commit()
    taps = con.execute("SELECT COUNT(*) FROM tap_keg_ledger WHERE kicked_at IS NULL").fetchone()[0]
    done = con.execute("SELECT COUNT(*) FROM tap_keg_ledger WHERE kicked_at IS NOT NULL").fetchone()[0]
    cooler = con.execute("SELECT COUNT(*) FROM keg_inventory_active WHERE status = 'IN_COOLER'").fetchone()[0]
    n_pours = con.execute("SELECT COUNT(*) FROM pour_log").fetchone()[0]
    con.close()
    print(f"Demo database: {db}\n  {n_pours} pours, {taps} kegs on tap, {done} finished kegs, {cooler} in the cooler")
    return db


if __name__ == "__main__":
    make(os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "out"))
