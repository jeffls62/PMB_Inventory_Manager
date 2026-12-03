#!/usr/bin/env python3
"""Step 2 of the demo: build a PMB Inventory Manager database from the fake PourMyBev data of step 1.

    python3 demo/make_pmb_backups.py                 (step 1: writes demo-data/)
    python3 demo/build_demo_db.py [--data demo-data] [--every 7]

Everything goes through PMB Inventory Manager's own code, exactly as at a venue:
  1. the delivery invoices (demo-data/Keg Deliveries/*.csv) are imported as they arrive, so every keg is in the
     cooler with its cost before it goes on;
  2. a PourMyBev backup is imported every `--every` nights (and on any night needed so no keg goes on and comes off
     between two imports); the older nightly backups are recreated one at a time in a temporary folder and deleted;
     the last nights are the ones in demo-data/PMB Backups/;
  3. the kegs that came off early get their reason (ran dry early, bad keg with a distributor credit, stale).

Writes demo-data/master_beer.sqlite3. Open it with:
    python3 beer_manager.py --db demo-data/master_beer.sqlite3 --backup-dir "demo-data/PMB Backups"
"""
import argparse
import contextlib
import json
import os
import shutil
import sys
import tempfile
import time
from datetime import date, datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import make_pmb_backups as fake              # noqa: E402
import beer_manager as bm                    # noqa: E402  (the real program)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default="demo-data", help="the folder step 1 wrote (default demo-data)")
    ap.add_argument("--every", type=int, default=7, help="import a backup every N nights (default 7)")
    a = ap.parse_args()
    data = os.path.abspath(a.data)
    with open(os.path.join(data, "demo.json")) as f:
        conf = json.load(f)
    end = date.fromisoformat(conf["end"])
    sim = fake.Sim(conf["years"], end).run()
    backups = os.path.join(data, "PMB Backups")
    on_disk = {datetime.strptime(n[:10], "%Y-%m-%d").date(): os.path.join(backups, n)
               for n in sorted(os.listdir(backups)) if os.path.isdir(os.path.join(backups, n))}
    nights = sorted(set(fake.snapshot_days(sim, a.every)) | set(on_disk))
    deliveries = sorted(os.listdir(os.path.join(data, "Keg Deliveries")))

    db = os.path.join(data, "master_beer.sqlite3")
    for suffix in ("", "-wal", "-shm"):
        if os.path.exists(db + suffix):
            os.remove(db + suffix)
    log = open(os.path.join(data, "build.log"), "w")
    with contextlib.redirect_stdout(log):
        bm.init_database(db)
    tmp = tempfile.mkdtemp(prefix="pim-demo-")
    raw_master = os.path.join(tmp, "data_raw.growing.sqlite3")
    t0, di = time.time(), 0
    try:
        for n, night in enumerate(nights, start=1):
            # deliveries that arrived before this night's backup
            while di < len(deliveries) and deliveries[di][:10] < night.isoformat():
                name = deliveries[di]
                with open(os.path.join(data, "Keg Deliveries", name), "rb") as f, contextlib.redirect_stdout(log):
                    ok, msg, _ = bm.import_delivery_csv(db, f.read(), name, source="demo")
                if not ok:
                    sys.exit(f"Delivery {name} was not imported: {msg}")
                di += 1
            folder = on_disk.get(night)
            if not folder:
                folder = os.path.join(tmp, f"{night.isoformat()}_00-44")
                sim.write_backup(folder, sim.snapshot_time(night), raw_master)
            with contextlib.redirect_stdout(log):
                res = bm.ingest_backup(db, folder, os.path.basename(folder))
            if "error" in str(res).lower() and "0 error" not in str(res).lower():
                sys.exit(f"Import of {folder} failed: {res}")
            if folder.startswith(tmp):
                shutil.rmtree(folder)
            if n % 20 == 0 or n == len(nights):
                print(f"  {n}/{len(nights)} imports ({night}), {time.time() - t0:.0f} s", flush=True)
        apply_events(db, data, log)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        log.close()
    summary(db)


def apply_events(db, data, log):
    """Why some kegs came off early: what staff would pick in Swap, and the credit memo for a bad keg."""
    with open(os.path.join(data, "events.json")) as f:
        events = json.load(f)
    con = bm.sqlite3.connect(db)
    done = 0
    for e in events:
        tapped = bm.local_ts(e["tapped_epoch"])
        row = con.execute("SELECT keg_id FROM tap_keg_ledger WHERE tap_number=? AND plu=? AND kicked_at IS NOT NULL "
                          "ORDER BY ABS(JULIANDAY(tapped_at) - JULIANDAY(?)) LIMIT 1",
                          (e["tap"], str(e["plu"]), tapped)).fetchone()
        if not row:
            continue
        with contextlib.redirect_stdout(log):
            if e["reason"] == "ran_dry":
                bm.keg_ran_dry(db, row[0])
            else:
                bm.set_kick_reason(db, row[0], e["reason"], e.get("note", ""))
                if e.get("credit"):
                    bm.set_keg_credit(db, row[0], {"credit_amount": e["credit"], "credit_date": e["credit_date"],
                                                   "credit_note": "credit memo (demo)"})
        done += 1
    con.close()
    print(f"  reasons recorded on {done} of {len(events)} kegs that came off early")


def summary(db):
    con = bm.sqlite3.connect(db)
    q = lambda sql: con.execute(sql).fetchone()[0]
    cooler = q("SELECT COUNT(*) FROM keg_inventory_active WHERE status='IN_COOLER'")
    print(f"Demo database: {db}\n"
          f"  {q('SELECT COUNT(*) FROM pour_log'):,} pours from {q('SELECT MIN(local_ts) FROM pour_log')[:10]} "
          f"to {q('SELECT MAX(local_ts) FROM pour_log')[:10]}\n"
          f"  {q('SELECT COUNT(*) FROM tap_keg_ledger WHERE kicked_at IS NOT NULL'):,} finished kegs, "
          f"{q('SELECT COUNT(*) FROM tap_keg_ledger WHERE kicked_at IS NULL')} on tap, "
          f"{cooler} in the cooler, "
          f"{q('SELECT COUNT(*) FROM tap_keg_ledger WHERE COALESCE(keg_cost,0)=0')} with no cost\n"
          f"  sales ${q('SELECT SUM(money) FROM pour_log'):,.0f}")
    con.close()


if __name__ == "__main__":
    main()
