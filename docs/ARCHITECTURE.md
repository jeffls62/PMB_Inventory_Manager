# PMB Inventory Manager — architecture: one repository, two apps

> **Note for this public copy:** the desktop app this plan describes (`desktop/`) was moved to a separate project and is not included here. The engine side (the API, its versioning and compatibility rules) is in `beer_manager.py` v54.

**Status: agreed Nov 26, 2026 (written against program v48; your answers are in §11). Phase 1 is in program v49. Phase 2 done: **Tauri chosen** (Nov 29, §8). Phases 3 and 4 done (`desktop/`): the desktop app does everything the browser page does except stop/update the engine.** Sections
marked *proposed* need your OK before any code changes; anything that would change how numbers are counted is asked
about first, as always.

---

## 1. The decision

PMB Inventory Manager gets a second, **non-browser desktop app** next to the current browser app. Both live in **this
repository** and share **one engine**: the code that imports PourMyBev backups, applies the business rules in
[DOMAIN_RULES.md](DOMAIN_RULES.md) and owns the database.

Why one repository instead of a fork, a long-lived branch or a second repository (decided Nov 26, 2026):

- A rule, table or bug fix is changed **once, in one commit**, and both apps get it. Nothing has to be copied across.
- The browser app keeps working for as long as you want it. It can pick up new features later by adding screens
  only, because the numbers behind those features already come from the shared engine.
- Each app still gets its own version numbers, its own releases and its own installers (§9).

## 2. What the new app is for

These are your answers from Nov 26, 2026, and the measuring stick for every technology and design choice below.

| Goal | What it means in practice |
| --- | --- |
| **More responsive** | Screens open and update without a full page reload; large lists (pours, ledger) scroll smoothly. |
| **Modern look and feel** | A designed desktop application, not a web form. |
| **Several windows at once** | e.g. the Live Tap Wall in one window while another window does a **Swap** or a keg size/level change; the tap wall **updates by itself** straight away (§7). |
| **New kinds of features** | Things a web page is poorly suited for. These may need **new tables and fields**. |
| **Several people at the same time** | Desktops at the bar connect to the live system over the network (a port, as browsers do today). |
| **Laptops: two ways to work** | **At the bar:** connected to the live system, like a desktop. **Away:** a **light**, read-only copy of last night's data, used to make **reports**. No VPN or other remote connection, and no database server on the laptop (so no PostgreSQL there). |
| **Computers** | PMB computer and bar desktops: Windows. Laptops: **Windows and Linux** (Fedora, Arch/CachyOS and others). **No Mac for now** (Nov 26); nothing chosen should rule it out later. |
| **Both interfaces, for now** | The browser app stays available and may be updated to use new features. It may be **retired eventually** (not decided), or kept as a pared-down page with the engine running separately (§10, phase 6). |
| **No live data over the internet** | Last night's copy is enough away from the bar: the data doesn't change much during a day, and the remote work is reports. No hosted setup. |

## 3. The pieces

```
                 PMB computer — the LIVE system      
   ┌───────────────────────────────────────────────────────────────┐
   │  ENGINE  (today: beer_manager.py)                             │
   │   • nightly PourMyBev import 01:30, delivery CSV folder       │
   │   • business rules (DOMAIN_RULES.md)                          │
   │   • the only code that creates / changes database tables      │
   │   • JSON API  /api/...  (password-protected)                  │
   │            │                                                  │
   │     master_beer.sqlite3  ──► daily copy to Google Drive        │
   └────────────┼──────────────────────────────────────────────────┘
                │ bar network (JSON API)
      ┌─────────┴───────────┐
      ▼                     ▼
  BROWSER APP          DESKTOP APP (new)            Laptop away (no VPN)
  (page served by      installed on each            ┌────────────────────────────┐
   the engine)         computer, several windows    │ engine on a read-only copy │
                                                     │ of last night's database   │
                                                     │   ▲            ▲           │
                                                     │ browser     desktop app    │
                                                     └────────────────────────────┘
```

- **Engine.** Today it lives inside `beer_manager.py`, which already does two jobs: it is the engine, and it serves
  the browser page. It already answers about 45 JSON requests (`/api/state`, `/api/eom`, `/api/swap`,
  `/api/receive`, …), and the browser page uses only those. The desktop app will use the same ones, so the
  business rules stay in one place.
- **Browser app.** The page `beer_manager.py` serves today. It stays as it is.
- **Desktop app (new).** Lives in `desktop/`. It shows and edits data **only through the engine's API** and never
  writes to the database itself. It keeps its own preferences (window layout, theme) on the computer it runs on,
  not in the shared database.
- **Laptops.** The desktop app has a simple **"Connect to"** choice:
  - **Live system (at the bar):** the PMB computer's address and port, the same as a bar desktop.
  - **Last night's copy (away):** this works as it does today. The laptop starts the engine on a copy of last
    night's database (the "LOCAL COPY" label; anything changed there stays on that laptop and never reaches
    the live system), and the desktop app connects to that local
    engine. That keeps the laptop light: one SQLite file and no database server. Reports, Excel downloads and
    printing all work offline.

  The app remembers the last choice. It could also pick on its own: if the PMB computer answers, use it; if not, offer
  last night's copy. Either way it always shows which one it is on (LIVE / LOCAL COPY, as the browser app does).
  *Open point:* the engine is Python, so a laptop needs Python for the offline copy, as laptop installs do today.
  The desktop installer could include a private copy of Python and the engine instead, so a laptop needs nothing
  else. That gets decided with the technology (§8).

## 4. What is shared, and where it lives

| Shared thing | Lives in | Rule |
| --- | --- | --- |
| Business rules (plain English) | `docs/DOMAIN_RULES.md` | Updated in the same commit as any rule change, saying which version introduced it. |
| Business rules (code) | the engine | Only the engine counts ounces, money, kegs and Month-End. Neither app recalculates them on its own. |
| Database tables and fields | the engine (`migrate_schema` and the `CREATE TABLE` list) | Only the engine adds or changes them (§5). |
| The API (requests and their answers) | the engine; listed in [`docs/API.md`](API.md) (v49) | Changes only by adding things (§5). |
| Test checks | `DOMAIN_RULES.md` §12 (your real data, kept outside the repository) | Any change to the engine has to give the same answers. |
| Look of the screens, window layouts | each app separately | Not shared. Each app is free to differ. |

## 5. Staying backward compatible

These rules keep the browser app, older laptop copies and the desktop app all working with the same data while
each moves at its own pace.

**Database — only add, never break.**
1. New features may add **new tables** and **new columns** (with a default value). The engine adds them
   automatically on start, as it does today.
2. A table or column is never renamed, deleted or given a new meaning. When something has to change, a new one is
   added next to it and the old one is kept filled in for older versions.
3. An older engine (for example a laptop still on v48) opening a newer database simply ignores tables and columns
   it doesn't know. This already works today.
4. **Schema version** (v49): the database records the layout number in `app_settings.schema_version`, and an engine
   only ever raises it. Each engine knows its own `SCHEMA_VERSION`, raised by one whenever a version adds tables or columns.

**API — only add, never break.**
1. New requests and new fields in answers are fine. An existing field is never removed or given a new meaning, and
   a request never starts requiring something new.
2. **`/api/version`** (v49): a small request that returns the engine version (`v49`…), the schema version and the
   API version. The desktop app checks it on connecting and says plainly when the engine is too old for a feature
   (for example "Planning needs engine v47 or newer"), instead of failing.

**Numbers — one source.** Anything that changes how sales, cost, waste or Month-End are counted is built in the
engine. Both apps get it at the same time and can never disagree. A new table that affects the numbers (for
example a new kind of keg adjustment) is therefore safe, because the browser app's numbers come from the same
engine and include it, even before the browser app has a screen for it.

## 6. How a new feature moves between the apps

1. **Rule first.** If the feature involves a business rule, write it in `DOMAIN_RULES.md` (and ask you about anything
   that changes how numbers are counted).
2. **Engine next.** Add the tables, the calculations and the API requests in the engine, so the feature exists for
   both apps, and give the engine a new version (v49, v50…).
3. **Screens last.** Build the feature's screens in whichever app it was meant for. The other app can add its
   screens later. That is only screen work, because the numbers are already there.
4. **Record it** in the feature table below so any later conversation, in either app, can see what is still
   missing where.

### Feature table

| Feature | Engine | Browser app | Desktop app | Notes |
| --- | --- | --- | --- | --- |
| Everything up to program v48 (tap wall, cooler, ledger, EOM, Planning, freshness, deliveries…) | v48 | v48 | — | Desktop builds these up in phases (§10). |
| `/api/version` (versions and schema) | v49 | n/a | needs it | §5 |
| Change notifications across windows and users (`/api/changes`) | v49 | v49 (the page updates itself) | needs it | §7 |
| Automatic updates from the public releases repository (`latest.json`) | v50 | v50 (Settings → Updates) | later: its own channel / manifest | §9 |
| Connect to: live system / last night's copy | already there (LOCAL COPY) | already there | phase 3 | §3 |
| Tap wall, cooler, keg ledger, unassigned pours, Month-End, Planning | v49 | v49 | phase 3 (read-only) | §10 |
| Swap | v49 | v49 | phase 3 | §10 |
| Receive kegs (form, delivery CSV), edit / delete cooler keg, keg editor (details, why it came off, ran dry early, credit, move, undo move) | v49 | v49 | phase 4 (Nov 29) | §10 |
| Warning before every save on last night's copy or demo data (your rule, Nov 29) | n/a | no | phase 4 (Nov 29) | §3 |
| Daily sales, kicked kegs, Cards by Day, edit log | v49 | v49 | phase 4 (Nov 29) | §10 |
| Legend: colours, badges and terms explained (your request, Nov 29) | n/a | partly (hover hints) | phase 4 (Nov 29) | — |
| Keg size suggestions (Apply / Dismiss), PMB level helper | v48 | v48 | phase 4 (Nov 29; refuses a capacity below what the keg poured) | DOMAIN_RULES §6 |
| Bottles: receive, correct, count, delete, fill a keg, top up a keg on tap | v49 | v49 | phase 4 (Nov 29) | §10 |
| Settings (cleaning, card types), Planning settings (freshness, beer style/season), downloads, CSV export, backup import, restore, purge, restart | v49 | v49 | phase 4 (Nov 29) | §10 |
| Stop the engine, install a new version | v50 | v50 | no (done on the PMB computer) | — |
| Sales trends and busy times (phase 5, feature 1) | v54 (`/api/trends`, opening hours) | no | yes (Nov 29) | DOMAIN_RULES §11a |
| Supplier costs and waste watch (phase 5, feature 2) | v54 (`/api/supplier_costs`, `/api/waste_watch`, `/api/dismiss_alert`, alert levels, table `alert_dismissals`) | no | yes (Nov 29) | DOMAIN_RULES §11b |
| What-if changes on a scratch copy | parked | — | — | §7; only if you decide you want it |

## 7. Several people, several windows

- **Several people.** The engine already handles several browsers at once. Desktop apps connect the same way, with
  the same password. SQLite lets one change be written at a time, which is plenty for a bar's handful of users.
- **Several windows that stay in step** (your example, Nov 26). The Live Tap Wall is open in one window and
  another window, on the same computer or another one, does a **Swap**, applies a new keg size or uses the level
  helper. The tap wall updates by itself within a couple of seconds, with no reload button. The same goes for a
  delivery, a keg edit, a credit or last night's import.
  - **Done in engine v49** (`/api/changes`, see API.md): the engine keeps a **change counter** that goes up with every saved change, and a small
    request answers "has anything changed since number N, and what kind of thing?". A window can let that request
    wait up to 30 seconds for the next change, so it updates within moments, and reloads only what changed. This is additive, cheap, and the browser app can use it too.
  - **Limit, from PourMyBev (DOMAIN_RULES §2):** a level set **on the PMB Wall** (*Set Keg Levels*) and pours reach
    PMB Inventory Manager only when a PMB backup is imported (nightly at 01:30, or **Import** by hand). Changes made
    **in PMB Inventory Manager** show up straight away. Changes made on the PMB Wall show up after the next import.
- **Laptops.** Copies of last night's data are read-only, so nothing changes and nothing needs updating there. When
  a laptop is connected to the live system at the bar, it updates like any other computer.
- **What-if changes** (e.g. "what if this keg cost $20 more", "what if IPAs were $0.75/oz") are **not planned for
  now**. You weren't sure you need them (Nov 26). If they come back, they would be a new feature built in the engine
  on a scratch copy of the data, so real numbers are never touched.

## 8. Choosing the desktop technology (not decided yet)

You said you want to judge options against your own ideas, so this section sets out the choice instead of making it.

**Decision (Nov 29, 2026): Tauri.** All three trials worked on CachyOS and on Windows (WinBoat), and you found them
the same in speed, look and handling the tap wall. The deciding points: by far the smallest download (2.5 MB on
Windows), a modern look with the least effort, the widest choice of charts and ready-made parts for new features, and
screens that a pared-down browser page could share later. Its one gap, needing the computer's Python for last
night's copy, is to be closed in phase 6 by shipping the engine with its own Python. The Qt and Electron trials were
removed (they stay in Git's history). Trial results that changed the app: an AppImage's own Python settings must be
cleared before starting the engine; each running app needs its own working copy of the database.

**How we'll judge:** responsiveness, look, several windows, printing (Month-End, keg lists), installer size and
updates, how easily the screens can be built and changed with Claude, and charts for Planning. **It has to run well
on Windows and on several Linux distributions** (Fedora, Arch/CachyOS…). Mac is left out for now (Nov 26): all
the candidates can add it later, but that would need a Mac to test on and Apple's signing (a paid developer account)
so macOS lets the app open.

**Windows version.** All the candidates need Windows 10 or 11 in practice (WebView2, Qt 6 and current Electron no
longer support Windows 7 or 8). The PMB computer's version is still to be checked (Start → type `winver`). It
already runs Python 3.9 or newer, which doesn't run on Windows 7, so it is at least Windows 8.1 and very likely
10 or 11. On Windows, Tauri draws with Microsoft's WebView2 (the Edge/Chrome engine, kept up to date by Windows),
which makes Windows its most predictable system; Qt and Electron carry their own drawing everywhere. Linux packaging differs between distributions: an AppImage (one file that runs
on most of them) is the likely common format, with Fedora/Arch packages only if wanted.

| Candidate | What it is | Strong points | Weak points |
| --- | --- | --- | --- |
| **Tauri** | Desktop app whose screens are built with web technology (e.g. TypeScript/React), running in the computer's built-in web view, not a browser | Small installers (megabytes), fast, real separate windows, modern look easy to get, lots of chart libraries | Screens are still web technology inside; two languages (TypeScript plus a little Rust); **on Linux it uses each distribution's own web view (WebKitGTK)**, so look and speed can differ between Fedora and CachyOS and must be tested on both |
| **Electron** | The same idea with its own bundled browser engine (used by VS Code, Slack) | Very mature, looks the same on every computer, lots of examples | Large installers (100 MB+), heavier on memory |
| **Qt / PySide6** | Native desktop toolkit used from **Python** | Same language as the engine, so engine code could later be reused directly; excellent printing and multi-window; works offline by nature | Modern look takes more design work (QML); large installers; fewer ready-made chart options |
| **Avalonia (.NET / C#)** | Modern cross-platform native toolkit | Fast, polished native look, strong on Windows | A new language and tooling in the repository; smaller community |
| **Flutter** | Google's toolkit, its own rendering | Very modern look and animation | Multi-window support on desktop is newer and less proven; new language (Dart) |

**Trial lineup: all three** (your choice, Nov 26). Flutter is left out because several windows is a core goal.
- **Qt / PySide6.** The same language as the engine, which makes phase 6 (the engine as its own service, possibly
  installed together with the desktop app) simplest. Strong multi-window and printing support.
- **Tauri.** TypeScript screens; the lightest and quickest way to a modern look, as long as it passes the Linux test
  above.
- **Electron.** The same TypeScript screens as Tauri, with its own bundled browser engine: larger, but the same on
  every computer. Tauri and Electron trials share most of their screen code, so the third trial costs little.

**Matching each Linux desktop's own look** (you'd like it if the hurdles are small, Nov 26). Only Qt really offers
it. Qt can follow the desktop's style, which is native on KDE Plasma (CachyOS's usual desktop) and close but not
exact on GNOME (Fedora's usual desktop), or use one style of its own everywhere. Switching between the two is a
setting, not extra work. Tauri and Electron draw their screens like a web page, so their content has the app's own
look on every computer (only the window frame and title bar follow the desktop). So it costs nothing extra with
Qt, while with the other two it isn't practical. The Qt trial will show both ways on Fedora and CachyOS.

**How we'll decide (phase 2):** build the **same small trial** in all three:

1. the Live Tap Wall in one window and a keg's history in a second window;
2. do a Swap in the second window and watch the tap wall update by itself;
3. switch between the live system and last night's copy (offline);
4. print one Month-End page and download its Excel file.

You then try all three on the PMB computer (once its Windows version is confirmed), a Windows laptop and a Linux laptop
(Fedora or CachyOS), and choose. The trials stay in `desktop/trials/`, and the one not
chosen is deleted.

## 9. Repository layout and releases

```
pmb_inventory_manager/
  beer_manager.py              engine + browser app (unchanged name)
  desktop/                     the desktop app (added in phase 2/3)
  docs/DOMAIN_RULES.md         business rules, both apps
  docs/ARCHITECTURE.md         this file
  docs/API.md                  engine requests and answers (v49)
  installers/, windows/, mac/, tools/, assets/, templates/   as today (browser app + engine)
  tools/publish_release.py     publishes a version to the public releases repository (v50)
  .github/workflows/build-kits.yml          builds the installers (by hand only)
  .github/workflows/build-desktop.yml       (later) builds the desktop app (tags desktop-v*)
```

- **Versions.** The engine and browser app keep `v49`, `v50`… as today, because they are the same file. The desktop
  app gets its own numbers: `desktop-v1`, `desktop-v2`… Those tags don't start with `v`, so they never start the
  current installer build by mistake.
- **Which engine a desktop version needs.** Each desktop version states the oldest engine it works with (for example
  "desktop-v3 needs engine v51+"), and checks it through `/api/version`.
- **Releases** (v50): a version reaches installed computers through a releases repository
  (the update channel; `latest.json` with each file's sha256, plus the files), published with
  `tools/publish_release.py`; the live engine installs it at 03:30 with roll-back, laptops at start. The desktop app can
  later publish to the same repository under its own manifest name. Between releases, changes collect under Unreleased in CHANGELOG.md. The installer build (GitHub Actions) runs by hand only: for new computers, or when
  the launchers, tasks, installers, Python packages or icon change (the updater does not replace those).
- **CHANGELOG.md** gets separate sections for the engine/browser and the desktop app.
- **Hand-off prompt.** `docs/NEW_CONVERSATION_PROMPT.md` gets a short "Two apps" section once the desktop work
  starts, so either kind of conversation knows about the other.

## 10. Phases

| Phase | What | Touches the live system? |
| --- | --- | --- |
| **0 ✓** | This document | No |
| **1 ✓** | Engine readiness, program v49 (done Nov 26): `/api/version`, schema version, change counter, `docs/API.md` listing every request | Yes, small and additive; the browser app looks the same |
| **2 ✓** | Technology trials (§8); **Tauri chosen** Nov 29 | No |
| **3 ✓** | Desktop v1 in `desktop/` (Tauri): **read-only** views (tap wall, cooler, ledger, unassigned pours, Month-End, Planning) in several windows, live system or laptop copy; Swap kept from the trial | No changes to data, except Swap |
| **4 ✓** | Desktop editing and the rest of the browser page's features (Nov 29): receive, swap, move, edit keg, credits, bottles, keg sizes, settings, Planning settings, downloads, data tools; a warning before every save on a copy; the legend | Yes, through the engine |
| **5 (rules drafted)** | New features (new tables and fields), engine first (§6). Chosen Nov 29: sales trends and busy times, supplier costs and waste watch, ordering assistant, what-if planner. Proposed rules and questions: [PHASE5_FEATURES.md](PHASE5_FEATURES.md) | Yes |
| **6** | **The engine as its own service** (when you're ready, not decided yet): the new platform becomes the database server on the PMB computer, and the browser page becomes a pared-down add-on or is retired | Yes, a planned switch-over |

**Phase 6 in more detail.** You said that eventually the new platform may become the database server, with the
browser part pared down or retired (Nov 26). The recommended way to do that:

- The engine moves out of `beer_manager.py` into its own folder of Python files (`engine/`), keeping the same API
  and the same database. It runs **on its own, without a window**, as a background service on the PMB computer, so
  the 01:30 import and the delivery folder keep working when nobody is logged in and no app is open. This is the
  job Task Scheduler does for `beer_manager.py` today.
- The **desktop app on the PMB computer is just another client** of that service, like the bar desktops. Closing it
  never stops the live system.
- The **browser page** becomes an optional add-on to the engine (on/off), with only the screens you still want, or
  is removed when you retire it.
- Laptops run the same engine on last night's copy (§3), so one engine serves every case.

This ends today's "one file" rule, so it needs your OK at the time. Until then, everything in phases 1–5 works with
`beer_manager.py` as it is, and nothing in them has to be undone later: the API and database rules (§5) are the
same before and after the move.

## 11. Your answers (Nov 26, 2026) and what's still open

| Question | Your answer | Where it went |
| --- | --- | --- |
| "See the effects of changes": live updates across windows, what-if, or both? | Live updates: with the tap wall open, a Swap or level change in another window should update it by itself. What-if: not sure. | §7: change counter in engine v49; what-if parked |
| Which computers? | PMB computer (live). Bar desktops connect over the network as browsers do. Laptops connect live at the bar and use last night's copy away (no VPN). Windows and Linux (Fedora, Arch/CachyOS…). **No Mac for now.** The PMB computer's Windows version is to be checked; it runs the current Python program. | §2, §3 (Connect to), §8 (Windows version, Linux test) |
| Keep the browser app? | Probably retire it eventually, not definite. The new platform may become the database server, with the browser part pared down. | §10, phase 6 |
| Live data over the internet? | No. Last night's copy is enough; remote work is reports. | §2, §3 |

**Still open (no answer needed yet):**
1. The PMB computer's Windows version (Start → `winver`), needed before the trials (§8).
2. Whether the desktop installer includes its own Python and engine for laptops (§3), decided with the technology.
3. If and when phase 6 happens.
4. Moving the live system off the PMB computer (asked Nov 28, "keep in mind for the future"): possible with settings only - any always-on computer **at the bar** can import the PourMyBev zips that the 2:00 am task puts in Google Drive (`--backup-dir` = its synced "PMB Backups" folder, `--auto-import` about 04:00 after the zip has synced). Conditions: one live database only (copy master_beer.sqlite3 over once, then disable the PMB computer's task); staff must reach it on the bar network; the PMB computer keeps the 2:00 am zip task and Google Drive. A Linux host would need a start-at-boot service and the task self-repair has no Linux equivalent yet.
