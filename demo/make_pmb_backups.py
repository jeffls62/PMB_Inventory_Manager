#!/usr/bin/env python3
"""Step 1 of the demo: fake PourMyBev backups with a year of made-up pours (no real business data).

    python3 demo/make_pmb_backups.py [--years 1] [--nights 3] [--out demo-data]

Simulates a 30-tap self-pour wall day by day: invented breweries and beers, busy evenings and weekends, seasons and
seasonal beers, yearly price rises, growth, staff comps, weekly line cleaning, monthly happy-hour events, and kegs
going on and coming off (a few bad, stale or short kegs too). Writes, in the same layout as the real thing:

  OUT/PMB Backups/YYYY-MM-DD_00-44/   the last N nightly PourMyBev backups (data_raw.sqlite3 + config.sqlite3);
                                      each holds every pour since the wall opened, like PourMyBev's own backups
  OUT/Keg Deliveries/*.csv            one invoice per delivery and distributor, in PMB Inventory Manager's
                                      delivery CSV format (Receive Keg Delivery -> Import a delivery CSV)
  OUT/events.json                     why some kegs came off early, and the credits for bad kegs

Step 2, demo/build_demo_db.py, replays all of it through PMB Inventory Manager's own imports to build a demo
database with the whole history. Same seed, same data every time (for the same end date).
"""
import argparse
import csv
import json
import math
import os
import random
import shutil
import sqlite3
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/New_York")          # PMB Inventory Manager's default --tz
SNAP_HOUR, SNAP_MIN = 0, 44                # PourMyBev writes its nightly backup just after midnight
CUSTOMER, STAFF, CLEANING = 11, 3, 10      # PourMyBev card types
CLEANING_CARD = 900002
STAFF_CARDS = [  # (card_id, name, share of the period gone before the card exists)
    (900001, "Demo Manager", 0), (900003, "Demo Bartender A", 0), (900004, "Demo Bartender B", 0.3),
    (900005, "Demo Bartender C", 0.7), (900002, "Demo Cleaning", 0),
]
DISTRIBUTORS = {"beer1": "North Star Beverage", "beer2": "Valley Craft Distributing", "wine": "Lakeside Wine & Spirits"}

# Made-up products: name, brewery, product type (1 beer, 2 wine, 3 liquor, 4 non-alcoholic), price cents/oz
# (the oldest price; +4 cents each January), style, ABV x100, group, base oz/day, season (months) or None
G_LIGHT, G_IPA, G_WHEAT, G_DARK, G_CIDER, G_WINE, G_MARG, G_NA = (
    "light", "ipa", "wheat", "dark", "cider", "wine", "marg", "na")
PRODUCTS = [
    # core lineup (taps 1-20)
    ("Clearwater Light", "Clearwater Brewing Co.", 1, 50, "Lager - American Light", 410, G_LIGHT, 85, None),
    ("Riverbend Lazy Lager", "Riverbend Beer Co.", 1, 55, "Lager - American Light", 420, G_LIGHT, 70, None),
    ("Lantern Light Mexican Lager", "Lantern Brewing", 1, 55, "Lager - Mexican", 450, G_LIGHT, 65, None),
    ("Hollow Oak Pale Ale", "Hollow Oak Brewing", 1, 65, "Pale Ale - American", 560, G_IPA, 45, None),
    ("Riverbend Hazy Days", "Riverbend Beer Co.", 1, 75, "IPA - New England / Hazy", 680, G_IPA, 55, None),
    ("Lantern West Coast IPA", "Lantern Brewing", 1, 70, "IPA - American", 700, G_IPA, 45, None),
    ("Ironworks Double IPA", "Ironworks Brewing", 1, 85, "IPA - Imperial / Double", 830, G_IPA, 25, None),
    ("Old Mill Session IPA", "Old Mill Brewery", 1, 62, "IPA - Session", 450, G_IPA, 35, None),
    ("Copper Kettle Amber", "Copper Kettle Ales", 1, 62, "Red Ale - American Amber / Red", 550, G_LIGHT, 30, None),
    ("Copper Kettle Pils", "Copper Kettle Ales", 1, 58, "Pilsner - German", 490, G_LIGHT, 30, None),
    ("Fieldstone Wheat", "Fieldstone Brewery", 1, 58, "Wheat Beer - American Pale Wheat", 500, G_WHEAT, 35, None),
    ("Fieldstone Peach Sour", "Fieldstone Brewery", 1, 80, "Sour - Fruited", 520, G_WHEAT, 22, None),
    ("Prairie Gold Blonde", "Prairie Gold Beer", 1, 58, "Blonde Ale", 480, G_LIGHT, 35, None),
    ("Hollow Oak Night Shift Stout", "Hollow Oak Brewing", 1, 72, "Stout - Oatmeal", 640, G_DARK, 22, None),
    ("Bluebird Hard Cider", "Bluebird Cidery", 1, 72, "Cider - Traditional", 550, G_CIDER, 28, None),
    ("Summit Seltzer Lime", "Summit Seltzer", 1, 62, "Hard Seltzer", 500, G_CIDER, 35, None),
    ("Ironworks Kolsch", "Ironworks Brewing", 1, 58, "Kölsch", 480, G_LIGHT, 28, None),
    ("Sunday Porch Cream Ale", "Sunday Porch Ales", 1, 55, "Cream Ale", 500, G_LIGHT, 30, None),
    ("Granite Peak Hefeweizen", "Granite Peak Beer", 1, 62, "Hefeweizen", 520, G_WHEAT, 25, None),
    ("Clearwater Amber Lager", "Clearwater Brewing Co.", 1, 55, "Lager - Vienna", 490, G_LIGHT, 30, None),
    # rotating taps (21-26): year-round beers that come and go, and seasonals
    ("Prairie Gold Porter", "Prairie Gold Beer", 1, 68, "Porter - American", 600, G_DARK, 18, None),
    ("Maple Hollow Brown", "Maple Hollow Brewing", 1, 62, "Brown Ale - American", 560, G_DARK, 18, None),
    ("Sunday Porch Raspberry Wheat", "Sunday Porch Ales", 1, 68, "Fruit Beer", 490, G_WHEAT, 22, None),
    ("Granite Peak Black Lager", "Granite Peak Beer", 1, 62, "Schwarzbier", 480, G_DARK, 16, None),
    ("Ironworks Hazy Pale", "Ironworks Brewing", 1, 70, "Pale Ale - New England / Hazy", 550, G_IPA, 30, None),
    ("Fieldstone Farmhouse Saison", "Fieldstone Brewery", 1, 72, "Farmhouse Ale - Saison", 650, G_WHEAT, 15, None),
    ("Prairie Gold Red IPA", "Prairie Gold Beer", 1, 72, "IPA - Red", 650, G_IPA, 20, None),
    ("Bluebird Pear Cider", "Bluebird Cidery", 1, 72, "Cider - Perry", 520, G_CIDER, 18, None),
    ("Summit Seltzer Black Cherry", "Summit Seltzer", 1, 62, "Hard Seltzer", 500, G_CIDER, 25, None),
    ("Maple Hollow Pumpkin", "Maple Hollow Brewing", 1, 72, "Pumpkin / Yam Beer", 620, G_DARK, 28, (9, 10, 11)),
    ("Old Mill Oktoberfest", "Old Mill Brewery", 1, 68, "Märzen", 580, G_DARK, 35, (9, 10)),
    ("Riverbend Winter Warmer", "Riverbend Beer Co.", 1, 78, "Winter Warmer", 750, G_DARK, 22, (12, 1, 2)),
    ("Old Mill Winter Lager", "Old Mill Brewery", 1, 62, "Lager - Winter", 560, G_LIGHT, 25, (12, 1, 2)),
    ("Copper Kettle Coffee Stout", "Copper Kettle Ales", 1, 80, "Stout - Coffee", 650, G_DARK, 20, (10, 11, 12, 1, 2, 3)),
    ("Lantern Cranberry Gose", "Lantern Brewing", 1, 78, "Sour - Gose", 470, G_WHEAT, 18, (11, 12)),
    ("Riverbend Summer Ale", "Riverbend Beer Co.", 1, 62, "Blonde Ale", 480, G_LIGHT, 40, (6, 7, 8)),
    ("Lantern Watermelon Wheat", "Lantern Brewing", 1, 68, "Fruit Beer", 490, G_WHEAT, 32, (6, 7, 8)),
    ("Granite Peak Maibock", "Granite Peak Beer", 1, 70, "Bock - Hell / Maibock", 680, G_DARK, 22, (3, 4, 5)),
    # wine, margaritas, root beer (taps 27-30)
    ("House Red Blend", "Vineyard Lane", 2, 100, "", -1, G_WINE, 24, None),
    ("House Chardonnay", "Vineyard Lane", 2, 100, "", -1, G_WINE, 26, None),
    ("Frozen Margarita Mix", "Bar Basics", 3, 110, "", -1, G_MARG, 38, None),
    ("Craft Root Beer", "Bar Basics", 4, 35, "", -1, G_NA, 14, None),
]
PLU0 = 501
CORE = list(range(20))                              # product index on taps 1-20 at the start
RETIRE = (19, 0.5, 24)                              # tap 20 changes beer for good halfway through (index 24)
ROTATING_TAPS = range(21, 27)
ROTATION_POOL = list(range(20, 38))
FIXED = {27: 38, 28: 39, 29: 40, 30: 41}
FRESH = {G_LIGHT: 90, G_IPA: 45, G_WHEAT: 60, G_DARK: 90, G_CIDER: 90, G_WINE: 60, G_MARG: 180, G_NA: 120}
SEASON = {  # demand factor by month (Jan..Dec)
    G_LIGHT: [.80, .80, .90, 1.0, 1.15, 1.30, 1.35, 1.30, 1.10, 1.0, .85, .90],
    G_IPA: [.95, .95, 1.0, 1.0, 1.05, 1.05, 1.05, 1.05, 1.0, 1.0, .95, 1.0],
    G_WHEAT: [.70, .75, .90, 1.05, 1.25, 1.40, 1.45, 1.40, 1.10, .90, .75, .75],
    G_DARK: [1.35, 1.30, 1.10, .90, .75, .60, .55, .60, .85, 1.15, 1.30, 1.40],
    G_CIDER: [.85, .85, .95, 1.05, 1.15, 1.25, 1.25, 1.20, 1.10, 1.05, .95, .95],
    G_WINE: [1.05, 1.10, 1.0, 1.0, 1.0, .95, .95, .95, 1.0, 1.0, 1.05, 1.15],
    G_MARG: [.60, .65, .80, 1.0, 1.35, 1.60, 1.70, 1.60, 1.20, .90, .70, .65],
    G_NA: [.85, .85, .95, 1.0, 1.10, 1.20, 1.25, 1.20, 1.0, .95, .90, .95],
}
WEEKDAY = [.60, .70, .85, 1.05, 1.45, 1.70, 1.0]   # Monday..Sunday (relative)
WEEKDAY = [w / (sum(WEEKDAY) / 7) for w in WEEKDAY]
HOUR_W = {11: 2, 12: 4, 13: 3, 14: 2, 15: 3, 16: 5, 17: 8, 18: 10, 19: 11, 20: 10, 21: 8, 22: 5, 23: 3}
SIZES = [1984.0, 992.0, 660.0]
POUR_MEAN = {G_WINE: 5.0, G_MARG: 8.0, G_NA: 10.0}


def keg_size(p):
    """The largest keg that empties within ~70% of its freshness and in no less than 10 days at the busiest times."""
    grp, oz_day = p[6], p[7]
    if p[2] == 2 or p[2] == 4:
        return 640.0                                   # 5-gallon kegs for wine and root beer
    peak = oz_day * max(SEASON[grp]) * max(WEEKDAY) * 1.25
    for s in SIZES:
        if s / oz_day <= FRESH[grp] * 0.7 and s / peak >= 10:
            return s
    return SIZES[-1]


def tap_device(tap):
    return 100 + (tap - 1) // 3, (tap - 1) % 3 + 1


class Sim:
    def __init__(self, years, end_day, seed=2026):
        self.rnd = random.Random(seed)
        self.end_day = end_day                                     # last full day of trading (yesterday)
        self.days = int(round(years * 365.25))
        self.start_day = end_day - timedelta(days=self.days - 1)
        self.pours = []           # (card, epoch, plu, device, milli-oz, cents, card_type)
        self.kegs = []            # dicts: tap, plu, size, tapped, kicked, reason, cost, delivered, skip_delivery
        self.happy = []           # (id, name, start date, start min, end date, end min, level, plus)
        self.cust_cards = list(range(10000, 10000 + 9000))

    # --- helpers -------------------------------------------------------------------------------------------
    def at(self, day, hour, minute=0):
        return int(datetime(day.year, day.month, day.day, hour, minute, tzinfo=TZ).timestamp())

    def years_in(self, day):
        return day.year - self.start_day.year

    def price(self, idx, day):
        return PRODUCTS[idx][3] + 4 * self.years_in(day)

    def cost_per_oz(self, idx, day):
        p = PRODUCTS[idx]
        base = p[3] / 100 * (0.30 if p[2] != 3 else 0.24)
        return base * (1.035 ** self.years_in(day))

    def in_season(self, idx, day):
        s = PRODUCTS[idx][8]
        return s is None or day.month in s

    def closed(self, day):
        return (day.month, day.day) in ((12, 25), (1, 1)) or (day.month == 11 and day.weekday() == 3 and 22 <= day.day <= 28)

    # --- kegs -----------------------------------------------------------------------------------------------
    def new_keg(self, tap, idx, t):
        p = PRODUCTS[idx]
        size = keg_size(p)
        r = self.rnd.random()
        k = {"tap": tap, "idx": idx, "plu": PLU0 + idx, "size": size, "tapped": t, "kicked": None, "reason": "empty",
             "poured": 0.0, "pmb_used": 0.0, "fresh_until": t + FRESH[p[6]] * 86400}
        if r < 0.012 and p[2] == 1:
            k["reason"], k["content"] = "bad", size * self.rnd.uniform(0.08, 0.30)
        elif r < 0.035:
            k["reason"], k["content"] = "ran_dry", size * self.rnd.uniform(0.82, 0.90)
        else:
            k["content"] = size * self.rnd.uniform(0.94, 0.995)       # foam and meter loss: shows as Unaccounted
        cpo = self.cost_per_oz(idx, datetime.fromtimestamp(t, TZ).date()) * self.rnd.uniform(0.97, 1.03)
        k["cost"] = round(size * cpo, 2)
        self.kegs.append(k)
        return k

    def next_beer(self, tap, day, on_wall):
        if tap in FIXED:
            return FIXED[tap]
        if tap <= 20:
            idx = CORE[tap - 1]
            if tap - 1 == RETIRE[0] and (day - self.start_day).days >= RETIRE[1] * self.days:
                idx = RETIRE[2]
            return idx
        # not a beer that just came off another tap (that would look like a keg moved between taps)
        recent = self.__dict__.setdefault("recent_off", {})
        free = [i for i in ROTATION_POOL if i not in on_wall and (i not in recent or (day - recent[i]).days >= 14)]
        if any(PRODUCTS[i][8] is None for i in free):
            on_wall = set(ROTATION_POOL) - set(free)
        seasonal = [i for i in ROTATION_POOL if PRODUCTS[i][8] and self.in_season(i, day) and i not in on_wall]
        if seasonal and self.rnd.random() < 0.7:
            return self.rnd.choice(seasonal)
        pool = [i for i in ROTATION_POOL if PRODUCTS[i][8] is None and i not in on_wall]
        return self.rnd.choice(pool)

    # --- the simulation -------------------------------------------------------------------------------------
    def run(self):
        rnd = self.rnd
        day = self.start_day
        current = {}
        first_t = self.at(day, 10)
        for tap in range(1, 31):
            on_wall = {k["idx"] for k in current.values()}
            idx = self.next_beer(tap, day, on_wall)
            current[tap] = self.new_keg(tap, idx, first_t - rnd.randint(0, 3600))
        growth_per_day = 0.06 / 365
        n_day = 0
        while day <= self.end_day:
            n_day += 1
            if day.day <= 7 and day.weekday() == 3:          # first Thursday: a dated happy-hour event, 20% off
                hid = len(self.happy) + 1
                self.happy.append((hid, f"Trivia Night Happy Hour {day:%b %Y}", day.isoformat(), 17 * 60,
                                   day.isoformat(), 19 * 60, 1, ""))
            if day.weekday() == 0:                            # Monday morning: line cleaning, mostly water, $0
                t0 = self.at(day, 10)
                for tap in range(1, 31):
                    k = current[tap]
                    dev, _ = tap_device(tap)
                    self.pours.append((CLEANING_CARD, t0 + tap * 40, k["plu"], dev, 24000, 0, CLEANING))
                    k["pmb_used"] += 24.0
            if not self.closed(day):
                growth = 1 + growth_per_day * n_day
                hh = [(self.at(day, 17), self.at(day, 19))] if day.day <= 7 and day.weekday() == 3 else []
                close = 24 if day.weekday() in (4, 5) else 23
                for tap in range(1, 31):
                    k = current[tap]
                    # stale: a slow keg past its freshness is dumped at opening (half the time)
                    if self.at(day, 11) > k["fresh_until"] and k["reason"] == "empty" and rnd.random() < 0.5:
                        k["reason"] = "stale"
                        on_wall = {c["idx"] for c in current.values()}
                        k["kicked"] = self.at(day, 11, rnd.randint(0, 20))
                        self.__dict__.setdefault("recent_off", {})[k["idx"]] = day
                        current[tap] = k = self.new_keg(tap, self.next_beer(tap, day, on_wall), k["kicked"] + 600)
                    p = PRODUCTS[k["idx"]]
                    want = p[7] * SEASON[p[6]][day.month - 1] * WEEKDAY[day.weekday()] * growth
                    want *= math.exp(rnd.gauss(0, 0.25))
                    mean = POUR_MEAN.get(p[6], 9.0)
                    n = max(0, int(round(want / mean)))
                    hours = [h for h in HOUR_W if h < close]
                    times = sorted(self.at(day, rnd.choices(hours, [HOUR_W[h] for h in hours])[0], rnd.randint(0, 59))
                                   + rnd.randint(0, 59) for _ in range(n))
                    dev, _ = tap_device(tap)
                    last = 0
                    for t in times:
                        t = max(t, last + 20)
                        last = t
                        k = current[tap]
                        if t <= k["tapped"]:
                            continue
                        mean = POUR_MEAN.get(PRODUCTS[k["idx"]][6], 9.0)
                        oz = max(1.5, min(20.0, rnd.gammavariate(4, mean / 4)))
                        staff = rnd.random() < 0.025
                        if staff:
                            card = rnd.choice([c for c, _, d in STAFF_CARDS if c != CLEANING_CARD
                                               and (day - self.start_day).days >= d * self.days])
                            cents, ctype = 0, STAFF
                        else:
                            card = rnd.choice(self.cust_cards)
                            per = self.price(k["idx"], day) * (0.8 if any(a <= t < b for a, b in hh) else 1.0)
                            cents, ctype = int(round(oz * per)), CUSTOMER
                        self.pours.append((card, t, k["plu"], dev, int(round(oz * 1000)), cents, ctype))
                        k["poured"] += oz
                        k["pmb_used"] += oz
                        if k["pmb_used"] >= k["content"]:            # the keg kicks (cleaning water counts too)
                            k["kicked"] = t + 60
                            self.__dict__.setdefault("recent_off", {})[k["idx"]] = day
                            on_wall = {c["idx"] for c in current.values() if c is not k}
                            current[tap] = self.new_keg(tap, self.next_beer(tap, day, on_wall),
                                                        t + rnd.randint(600, 2400))
            day += timedelta(days=1)
        self.pours.sort(key=lambda r: r[1])
        self.current = current
        self.plan_deliveries()
        return self

    def plan_deliveries(self):
        """Every keg is delivered on a Tuesday at least two days before it goes on (the first ones the day before
        opening). One invoice per distributor and day. One recent keg is 'forgotten' (never received), so the demo
        shows how PMB Inventory Manager handles a keg that goes on without being received."""
        def dist(k):
            p = PRODUCTS[k["idx"]]
            if p[2] in (2, 3):
                return DISTRIBUTORS["wine"]
            return DISTRIBUTORS["beer1"] if p[1] < "L" else DISTRIBUTORS["beer2"]
        opening = self.at(self.start_day, 10)
        for k in self.kegs:
            tday = datetime.fromtimestamp(k["tapped"], TZ).date()
            d = tday - timedelta(days=2)
            while d.weekday() != 1:
                d -= timedelta(days=1)
            k["delivered"] = max(d, self.start_day - timedelta(days=1)) if k["tapped"] > opening else \
                self.start_day - timedelta(days=1)
            k["distributor"] = dist(k)
        # spares in the cooler at the end: the next keg for every tap whose keg is over 60% gone
        for tap, k in self.current.items():
            if k["poured"] / k["size"] > 0.6:
                spare = dict(k, tapped=None, kicked=None, poured=0.0, spare=True,
                             delivered=self.end_day - timedelta(days=(self.end_day.weekday() - 1) % 7))
                self.kegs.append(spare)
        # the forgotten keg: a rotating-tap keg tapped in the last three weeks, the only keg of its beer then
        recent = [k for k in self.kegs if k.get("tapped") and k["tap"] in ROTATING_TAPS
                  and self.end_day - timedelta(days=21) <= datetime.fromtimestamp(k["tapped"], TZ).date()]
        for k in recent:
            same = [o for o in self.kegs if o["plu"] == k["plu"] and o is not k and o.get("delivered")
                    and abs((o["delivered"] - k["delivered"]).days) < 60]
            if not same:
                k["skip_delivery"] = True
                break

    # --- writing ----------------------------------------------------------------------------------------------
    def snapshot_time(self, day):
        """The nightly backup written early on `day` (covers trading up to the night before)."""
        return self.at(day, SNAP_HOUR, SNAP_MIN)

    def lines_at(self, t):
        """What PourMyBev shows on each line at time t: the keg on tap, its size, % full and tapping date."""
        out = {}
        for k in self.kegs:
            if k.get("tapped") is None or k["tapped"] > t or (k["kicked"] is not None and k["kicked"] <= t):
                continue
            out[k["tap"]] = k
        return out

    def write_config(self, folder, t):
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
        day = datetime.fromtimestamp(t, TZ).date()
        cfg.executemany("INSERT INTO products VALUES (?,?,?,?,?,?,?,?)",
                        [(PLU0 + i, p[0], p[1], p[2], self.price(i, day), p[4], p[5], -1) for i, p in enumerate(PRODUCTS)])
        lines = self.lines_at(t)
        for tap in range(1, 31):
            dev, ln = tap_device(tap)
            cfg.execute("INSERT INTO config_client_device_lines VALUES (?,?,?)", (dev, ln, str(tap)))
            k = lines.get(tap)
            if not k:
                continue
            pct = max(0, int(round((1 - self.used_by(k, t) / k["size"]) * 10000)))
            cfg.execute("INSERT INTO client_device_lines2plus VALUES (?,?,?,?,?,?)",
                        (dev, ln, k["plu"], k["size"], pct, k["tapped"]))
        start = self.at(self.start_day, 9)
        cfg.executemany("INSERT INTO staff_cards VALUES (?,?,?,?,?,?)",
                        [(c, CLEANING if c == CLEANING_CARD else STAFF, n, "demo", start + int(d * self.days) * 86400, t)
                         for c, n, d in STAFF_CARDS if start + int(d * self.days) * 86400 <= t])
        cfg.executemany("INSERT INTO happyhours VALUES (?,?,?,?,?,?,?,?)",
                        [h for h in self.happy if h[2] <= day.isoformat()])
        cfg.commit()
        cfg.close()

    def used_by(self, k, t):
        """Ounces PourMyBev counted from keg k up to time t (every pour of its PLU on its line, cleaning included)."""
        key = id(k)
        cache = self.__dict__.setdefault("_used", {})
        dev, _ = tap_device(k["tap"])
        lo = k["tapped"]
        if key in cache and cache[key][0] <= t:
            i, total = cache[key][1], cache[key][2]
        else:
            i, total = self._index_at(lo), 0.0
        pours = self.pours
        while i < len(pours) and pours[i][1] < t:
            r = pours[i]
            if r[3] == dev and r[2] == k["plu"] and r[1] >= lo:
                total += r[4] / 1000
            i += 1
        cache[key] = (t, i, total)
        return total

    def _index_at(self, t):
        import bisect
        times = self.__dict__.get("_times")
        if times is None:
            times = self._times = [r[1] for r in self.pours]
        return bisect.bisect_left(times, t)

    def write_backup(self, folder, t, raw_master):
        """A PourMyBev backup as of time t. raw_master is a growing data_raw.sqlite3 that is appended to and copied."""
        os.makedirs(folder, exist_ok=True)
        self.write_config(folder, t)
        con = sqlite3.connect(raw_master)
        con.execute("""CREATE TABLE IF NOT EXISTS taptransactions (card_id INTEGER, tst_start INTEGER, plu INTEGER,
                       device_id INTEGER, volume_amount INTEGER, volume_amount_dp INTEGER, money_amount INTEGER,
                       card_type INTEGER, PRIMARY KEY (card_id, tst_start, plu))""")
        have = con.execute("SELECT COALESCE(MAX(tst_start), 0) FROM taptransactions").fetchone()[0]
        i, j = self._index_at(have + 1), self._index_at(t)
        con.executemany("INSERT OR IGNORE INTO taptransactions VALUES (?,?,?,?,?,3,?,?)", self.pours[i:j])
        con.commit()
        con.close()
        shutil.copyfile(raw_master, os.path.join(folder, "data_raw.sqlite3"))

    def write_deliveries(self, folder):
        os.makedirs(folder, exist_ok=True)
        invoices = {}
        for k in self.kegs:
            if k.get("skip_delivery"):
                continue
            invoices.setdefault((k["delivered"], k["distributor"]), []).append(k)
        files = []
        for n, ((d, dist), kegs) in enumerate(sorted(invoices.items()), start=1):
            rows = {}
            for k in kegs:
                p = PRODUCTS[k["idx"]]
                key = (k["plu"], k["size"])
                if key in rows:
                    rows[key]["quantity"] += 1
                    rows[key]["cost"].append(k["cost"])
                else:
                    rows[key] = {"p": p, "quantity": 1, "cost": [k["cost"]], "plu": k["plu"], "size": k["size"]}
            name = f"{d.isoformat()}_{dist.split()[0]}.csv"
            with open(os.path.join(folder, name), "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["beverage_name", "quantity", "size", "keg_cost_each", "plu", "brewery", "distributor",
                            "category", "retail_per_oz", "received_date", "notes"])
                for r in rows.values():
                    p = r["p"]
                    w.writerow([p[0], r["quantity"], f"{r['size']:g}", f"{sum(r['cost']) / len(r['cost']):.2f}", r["plu"],
                                p[1], dist, {1: "Beer", 2: "Wine", 3: "Liquor", 4: "Non-Alcoholic"}[p[2]],
                                f"{self.price(PRODUCTS.index(p), d) / 100:.2f}", d.isoformat(), f"invoice {20000 + n}"])
            files.append((d, name))
        return files

    def events(self):
        out = []
        for k in self.kegs:
            if k.get("tapped") is None or k["kicked"] is None or k["reason"] == "empty":
                continue
            e = {"tap": k["tap"], "plu": k["plu"], "tapped_epoch": k["tapped"], "kicked_epoch": k["kicked"],
                 "reason": k["reason"]}
            if k["reason"] == "bad":
                e["credit"] = round(k["cost"] * 0.9, 2)
                e["credit_date"] = (datetime.fromtimestamp(k["kicked"], TZ).date() + timedelta(days=9)).isoformat()
                e["note"] = "off-flavour, returned to the distributor"
            elif k["reason"] == "stale":
                e["note"] = "past its freshness, dumped"
            out.append(e)
        return out


def snapshot_days(sim, every):
    """The nights to import when replaying: every `every` days, plus a night inside every keg's time on tap, so no
    keg goes on and off between two imports (PMB Inventory Manager needs to see each keg change)."""
    days = set()
    d = sim.start_day + timedelta(days=1)
    while d <= sim.end_day + timedelta(days=1):
        days.add(d)
        d += timedelta(days=every)
    days.add(sim.end_day + timedelta(days=1))
    times = sorted(sim.snapshot_time(x) for x in days)
    import bisect
    for k in sim.kegs:
        if k.get("tapped") is None or k["kicked"] is None:
            continue
        i = bisect.bisect_right(times, k["tapped"])
        if i < len(times) and times[i] < k["kicked"]:
            continue
        nd = datetime.fromtimestamp(k["tapped"], TZ).date() + timedelta(days=1)
        if sim.snapshot_time(nd) >= k["kicked"]:
            nd = None
        if nd:
            days.add(nd)
            times = sorted(sim.snapshot_time(x) for x in days)
    return sorted(days)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--years", type=float, default=1.0, help="years of history (default 1; more is slower to build)")
    ap.add_argument("--nights", type=int, default=3, help="nightly backups to keep at the end (default 3)")
    ap.add_argument("--out", default="demo-data", help="output folder (default demo-data)")
    ap.add_argument("--end", help="last trading day, YYYY-MM-DD (default yesterday)")
    a = ap.parse_args()
    end = date.fromisoformat(a.end) if a.end else datetime.now(TZ).date() - timedelta(days=1)
    sim = Sim(a.years, end).run()
    out = os.path.abspath(a.out)
    shutil.rmtree(out, ignore_errors=True)
    backups = os.path.join(out, "PMB Backups")
    raw_master = os.path.join(out, ".data_raw.growing.sqlite3")
    for n in range(a.nights - 1, -1, -1):
        d = end + timedelta(days=1 - n)
        t = sim.snapshot_time(d)
        sim.write_backup(os.path.join(backups, f"{d.isoformat()}_00-44"), t, raw_master)
    os.remove(raw_master)
    files = sim.write_deliveries(os.path.join(out, "Keg Deliveries"))
    with open(os.path.join(out, "demo.json"), "w") as f:       # lets build_demo_db.py recreate the same history
        json.dump({"years": a.years, "end": end.isoformat(), "nights": a.nights}, f)
    with open(os.path.join(out, "events.json"), "w") as f:
        json.dump(sim.events(), f, indent=1)
    kicked = [k for k in sim.kegs if k.get("kicked")]
    print(f"Fake PourMyBev data, {sim.start_day} to {sim.end_day}: {len(sim.pours):,} pours, {len(kicked):,} kegs "
          f"finished, {len(files):,} delivery invoices.\n  Backups:    {backups}\n  Deliveries: "
          f"{os.path.join(out, 'Keg Deliveries')}")


if __name__ == "__main__":
    main()
