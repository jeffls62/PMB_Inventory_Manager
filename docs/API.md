# PMB Inventory Manager — engine API (v1.0.0, API version 3)

Everything the browser page shows or changes goes through these requests, and so will everything the desktop app
does ([ARCHITECTURE.md](ARCHITECTURE.md)). The engine is `beer_manager.py`, by default at `http://<computer>:8586`.

## Rules for everyone using or changing the API

- **Password.** When the engine runs with `--password` (as on the PMB computer), every request needs HTTP Basic
  authentication. Any user name is accepted; the password is the page password. Without it the answer is
  `401`.
- **Answers.** JSON (`Content-Type: application/json`) unless marked *file* (Excel, CSV or a database copy, sent
  as a download). A save answers `{"status": "ok", ...}`, often with a `message` to show the person. A refused
  request answers `400 {"error": "..."}` (bad or missing field, in plain words); a failure answers
  `500 {"error": "..."}`.
- **Never break (ARCHITECTURE §5).** Requests and answer fields may be **added**. A field is never removed or
  renamed and never changes meaning, and a request never starts requiring a new field. `API_VERSION` goes up by
  one when something is added, and this file is updated in the same commit.
- **Numbers come from the engine.** Clients show what the engine answers and don't recalculate money, ounces or
  keg figures themselves.

## Version and change notifications (new in v49)

### `GET /api/version`

Check this first when connecting.

| Field | Meaning |
| --- | --- |
| `app` | `"PMB Inventory Manager"` |
| `engine_version` | `"v49"`, … (the program version) |
| `api_version` | `1`, … (goes up when requests or fields are added) |
| `schema_version` | the database layout this engine knows |
| `database_schema_version` | the number stored in the database (`app_settings.schema_version`); higher than `schema_version` means a newer engine has used this database, which is fine (§5 of ARCHITECTURE.md) |
| `engine_id` | changes every time the engine starts |
| `started_at`, `host` | when and where the engine started |
| `mode` | `"live"` (the PMB computer) or `"copy"` (a laptop or other computer opening a copy; changes stay there) |
| `copy_info` | for a copy: `[source computer, taken at]`, else `null` |
| `change_rev` | the current change number (below) |

### `GET /api/changes?since=N&engine_id=ID&wait=S`

Lets a window update itself when anything is saved, by anyone, on any computer. The browser page uses it
since v49 (`liveLoop` in the page: `wait=25`, and it holds a refresh while someone is typing or has a window open).

- Every saved change gets the next number: a request from a page or app, a PourMyBev backup import (nightly or by
  hand), or a delivery file from the watched folder.
- `since` is the last number this window has seen, and `engine_id` is the one it got it from. With `wait` (seconds,
  up to 30) the answer waits until something changes or the time runs out, so a window can simply ask again
  straight away and is updated within moments.
- Answer: `{"engine_id", "rev", "reload_all", "kinds": [...], "changes": [{"rev", "kind", "what", "at"}, ...]}`.
- `reload_all: true` means: reload everything and start again from `rev`. This happens when there's no `since` yet,
  the engine restarted (different `engine_id`), or more than 500 changes happened since.
- `kinds` says what to reload:

| Kind | Changed by | Reload |
| --- | --- | --- |
| `kegs` | receive, edit, delete, swap, untap, move / undo move, ledger edits, merge, why it came off, ran dry, keg size, size suggestion dismissed, credit, top-up from bottles | `/api/state` (tap wall, cooler, ledger, keg figures) |
| `bottles` | bottle lots saved, adjusted, deleted, filled into a keg | `/api/state` |
| `products` | style / season / freshness of a product, freshness per group, history rebuilt | `/api/planning`, `/api/state` |
| `settings` | Settings saved | `/api/state` |
| `deliveries` | a delivery CSV (upload or folder) | `/api/state` |
| `import` | a PourMyBev backup import (nightly, upload, server list) | everything |
| `database` | restore from a copy, purge older data | everything |

Limit (PourMyBev): levels set on the PMB Wall and new pours arrive only with the next backup import, as an
`import` change.

## Reading

| Request | Answer |
| --- | --- |
| `GET /api/state` | Everything the main tabs show: `taps` (live tap wall), `cooler`, `ledger` (every keg with pours, oz, revenue), `daily` (daily sales), `archive` (finished-keg performance), `unassigned` (unassigned pours), `plus` (products), `tapcfg`, `size_suggestions`, `editlog`, `eom_months`, `forecast` (run-out), `bottles`, `moves`, `settings`, `card_types`, `happy_hours`, `system` (version, host, mode, copy info, password on/off, stop/restart), `server_backups`, `meta`. |
| `GET /api/eom?month=YYYY-MM` | Month-End report for the month. *File* versions: `/api/eom.xlsx?month=…` (workbook like the old EOM sheet), `/api/eom.csv?month=…`. |
| `GET /api/planning` | Planning: seasons, plans, summary, freshness. *File:* `/api/planning.xlsx`. |
| `GET /api/cards?start=YYYY-MM-DD&end=YYYY-MM-DD` | Cards by Day (comps, cleaning). *File:* `/api/cards.csv?start=…&end=…`. |
| `GET /api/forecast.csv` | *File:* keg run-out forecast. |
| `GET /api/pricing.xlsx` | *File:* pricing planner. |
| `GET /api/backup_db` | *File:* a consistent copy of the database, tagged as a copy (for laptops). |
| `GET /api/delivery_template.csv` | *File:* the keg-delivery CSV template. |
| `GET /api/download_app` | *File:* the program itself. |
| `GET /api/list_dirs?path=…` | Folders on the engine's computer (for choosing an export folder, and the server's backup list). |

### `GET /api/trends?start=YYYY-MM-DD&end=YYYY-MM-DD&by=day|week|month` (API version 3)

Sales trends and busy times (DOMAIN_RULES §11a). Defaults: the last 90 days of sales history, by day. Answer:
`series`, `previous_series`, `last_year_series` (`period`, `pours`, `oz`, `sales`, `days`); `totals`, `previous_totals`,
`last_year_totals`; `previous` / `last_year` (their date ranges); `by_beer` (`plu`, `name`, `style`, `category`, `oz`,
`sales`, `pours`, `share_oz`, `share_sales`, `prev_oz`, `prev_sales`, `change_oz_pct`), `by_style`, `by_category` (the
same with `style` / `category`); `heat` (7 weekdays, each `weekday`, `days_open`, `hours[24]` with `pours`, `oz`, `sales`,
`avg_oz`, `avg_sales`); `opening_hours` `[first, closing]`; `busiest`, `quietest` (`label`, `avg_oz`); `outside_hours`;
`heat_from`; `happy_hours` (`name`, `start`, `end`, `hours`, `products`, `oz_per_hour`, `sales_per_hour`,
`usual_oz_per_hour`, `usual_sales_per_hour`, `compare_days`, `lift_oz_pct`, `lift_sales_pct`); `history_first_day`.

### `GET /api/supplier_costs` (v54)

DOMAIN_RULES §11b. `cost_alert_pct`; `beers` (`key`, `plu`, `name`, `kegs`, `latest_date`, `latest_distributor`,
`latest_cost_per_oz`, `previous_cost_per_oz`, `change_pct`, `avg_year_before`, `change_vs_avg_pct`, `history`: each keg's
`keg_id`, `received_date`, `distributor`, `size_oz`, `keg_cost`, `cost_per_oz`, `credit`, `source`); `increases` (beers above
the cost level); `sources` (`name`, `cheapest`, `saving_pct`, `options`: `distributor`, `kegs`, `avg_cost_per_oz`);
`missing` (kegs on tap or in the cooler with no cost); `since`.

### `GET /api/waste_watch` (v54)

DOMAIN_RULES §11b. `levels`; `as_of`; `comps` (`last_7_days_oz`, `weekly_average_oz`, `window`, `compared_with`);
`alerts` (`key`, `kind`: low_yield / comps_up / cleaning_up / missing_cost, `level`, `title`, `detail`, `dismissed`,
`dismissed_at`, `keg_id`, `tap_number`); `open` (alerts not dismissed).

## Saving (each one is a change, see kinds above)

Body: JSON. Field names are as the browser page sends them. Where a body is passed whole to a function, the function
named is the reference for its fields.

| Request | Fields | Kind |
| --- | --- | --- |
| `POST /api/receive` | `plu`, `name`, `size_oz`, `cost`; optional `qty`, `vendor`, `distributor`, `category`, `retail_oz`, `received_date`, `notes` | kegs |
| `POST /api/update_keg` (cooler keg) | `keg_id` + the receive fields | kegs |
| `POST /api/delete_keg` (cooler keg) | `keg_id` | kegs |
| `POST /api/swap` | `tap_number`, `keg_id` (the cooler keg going on); optional `tapped_at`; for the keg coming off, `kick_reason`, `kick_note`, `ran_dry_early` | kegs |
| `POST /api/untap_keg` | `keg_id` | kegs |
| `POST /api/move_keg` | `keg_id`, `to_tap`, `moved_at`, `other` | kegs |
| `POST /api/undo_move` | `keg_id` | kegs |
| `POST /api/update_ledger_keg` | `keg_id`, `shift_neighbors` + fields of `update_ledger_keg()` | kegs |
| `POST /api/add_ledger_keg` | fields of the ledger keg; `cooler_keg_id`, `split_by_size` | kegs |
| `POST /api/merge_cooler_keg` | `keg_id`, `cooler_keg_id` | kegs |
| `POST /api/delete_ledger_keg` | `keg_id` | kegs |
| `POST /api/keg_reason` | `keg_id`, `reason`, `note` | kegs |
| `POST /api/keg_ran_dry` | `keg_id` | kegs |
| `POST /api/keg_size` | `keg_id`, `size_oz`, `action`, `why` | kegs |
| `POST /api/dismiss_size_suggestion` | `sugg_id` | kegs |
| `POST /api/keg_credit` | `keg_id` + fields of `set_keg_credit()` (amount, date, note) | kegs |
| `POST /api/bottles/top_up` | `keg_id` + fields of `top_up_keg_from_bottles()` | kegs |
| `POST /api/bottles/save` | fields of `save_bottle_lot()` | bottles |
| `POST /api/bottles/adjust` | `lot_id`, `bottles_left`, `reason` | bottles |
| `POST /api/bottles/delete` | `lot_id` | bottles |
| `POST /api/bottles/fill` | fields of `fill_keg_from_bottles()` | bottles |
| `POST /api/product_style` | `plu`; any of `style`, `seasonal`, `shelf_life_days` | products |
| `POST /api/freshness` | `group_days` | products |
| `POST /api/rebuild_sales_history` | — | products |
| `POST /api/settings` | fields of `save_settings()`: `cleaning_as_waste`, `cleaning_loss_oz`, `card_classes`, `opening_hours` `[first, closing]` (API 3), `yield_alert_pct`, `comp_alert_pct`, `cost_alert_pct` | settings |
| `POST /api/dismiss_alert` | `key`, `level` (the alert's level now) | settings |
| `POST /api/update_settings` (v50) | `auto` (overnight updates on/off), `channel` (https address of the releases; blank = default) | settings |
| `POST /api/import_delivery_csv` | `filename`, `data_b64` | deliveries |
| `POST /api/import_server_backup` | `name` (from the server's backup list) | import |
| `POST /api/upload_backup` | `filename`, `data_b64` | import |
| `POST /api/upload_backup_folder` | `folder`, `files` | import |
| `POST /api/restore_db` | `data_b64`, `force` (answer `needs_confirm` asks first) | database |
| `POST /api/purge_before` | `start_date` | database |

## Other requests (no data change)

| Request | What |
| --- | --- |
| `POST /api/export` | `export_dir`: write the CSV exports (and Google Sheets if set up). |
| `POST /api/mkdir` | `parent_path`, `folder_name`: make a folder on the engine's computer. |
| (v53) `GET /api/state` → `settings.update.tasks` | The last Task Scheduler check on the PMB computer (text), or `null` |
| `POST /api/check_update` (v50) | Ask the releases repository whether a newer version exists: `available`, `version`, `current`, `notes`. |
| `POST /api/install_update` (v50) | Install the newer version now (database copy first; the engine restarts into it when run under its supervisor). |
| `POST /api/stop_restart` | `action`: stop or restart the engine (only from the engine's own computer unless allowed). |
| `GET /`, `GET /guide.pdf` | The browser page and the user guide. |
