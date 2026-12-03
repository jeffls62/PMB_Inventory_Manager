#!/bin/bash
# PMB Inventory Manager - Mac laptop / second computer.
# Copies the newest daily database backup from Google Drive and opens it.
# Changes made here are NOT sent back to the PMB computer; the next run replaces this copy.
# Edit DRIVE_BACKUPS to where the "PMB Backups" folder appears in Finder (see INSTALL.md, part B).

DRIVE_BACKUPS="$HOME/Library/CloudStorage/GoogleDrive-<your Google account>/Other computers/PMB-PC/PMB Backups"
WORK_DIR="$HOME/PMBInventoryManager"
PORT=8586
HERE="$(cd "$(dirname "$0")" && pwd)"

newest=$(ls -1 "$DRIVE_BACKUPS"/master_beer-backup-*.sqlite3 2>/dev/null | sort | tail -1)
if [ -z "$newest" ]; then
  echo "No master_beer-backup-*.sqlite3 in: $DRIVE_BACKUPS"
  echo "Edit DRIVE_BACKUPS at the top of this file."
  exit 1
fi
mkdir -p "$WORK_DIR"
echo "Copying $(basename "$newest") from Google Drive ..."
cp "$newest" "$WORK_DIR/laptop_copy.sqlite3" || { echo "The copy failed."; exit 1; }
echo "Opening a COPY. Changes made here stay on this computer only. Press Ctrl+C to stop."
cd "$WORK_DIR"
# v50: install a newer version from the releases repository first (skipped quietly when offline)
python3 "$HERE/../beer_manager.py" --update-now || true
(sleep 4; open "http://localhost:$PORT") &
python3 "$HERE/../beer_manager.py" --db laptop_copy.sqlite3 --port "$PORT"
