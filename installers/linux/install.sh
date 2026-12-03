#!/usr/bin/env bash
# PMB Inventory Manager - install or update on Linux (laptop / desktop copy of the data).
# Run:  bash install.sh        (no sudo; everything goes in your home folder)
# Safe to run again: running a newer kit is how you upgrade. Your settings are kept.
#
# What it does:
#   1. Checks Python 3.9+ and makes a private Python environment with openpyxl + tzdata.
#   2. Copies the program to ~/.local/share/pmb-inventory-manager/app.
#   3. Asks where the daily database backups are: a local/synced folder, or an rclone
#      remote such as "gdrive:PMB Backups" (Google Drive has no official Linux client).
#   4. Adds the command "pmb-inventory-manager" and a menu entry.
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SHARE="${XDG_DATA_HOME:-$HOME/.local/share}/pmb-inventory-manager"
CONF_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/pmb-inventory-manager"
CONF="$CONF_DIR/config"
BIN="$HOME/.local/bin"
LAUNCHER="$BIN/pmb-inventory-manager"
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
NONINTERACTIVE="${PIM_NONINTERACTIVE:-}"

c_ok=$'\e[32m'; c_warn=$'\e[33m'; c_step=$'\e[36m'; c_err=$'\e[31m'; c_off=$'\e[0m'
step() { printf '\n%s== %s%s\n' "$c_step" "$1" "$c_off"; }
ok()   { printf '   %s%s%s\n' "$c_ok" "$1" "$c_off"; }
info() { printf '   %s\n' "$1"; }
warn() { printf '   %s%s%s\n' "$c_warn" "$1" "$c_off"; }
fail() { printf '\n%sSTOPPED: %s%s\n' "$c_err" "$1" "$c_off"; exit 1; }
ask() {  # ask "question" "default" -> echoes answer
  local a=""
  if [ -z "$NONINTERACTIVE" ]; then read -r -p "   $1 [$2] " a || true; fi
  a="${a%\"}"; a="${a#\"}"
  printf '%s' "${a:-$2}"
}

echo
echo "PMB Inventory Manager - install or update on Linux"
echo "(Press Enter to accept the value in [brackets].)"

# ------------------------------------------------------------------ kit
step "Kit"
SRC=""
for c in "$KIT_DIR/app" "$KIT_DIR/../.."; do
  if [ -f "$c/beer_manager.py" ]; then SRC="$(cd "$c" && pwd)"; break; fi
done
[ -n "$SRC" ] || fail "beer_manager.py not found next to this installer. Unpack the whole kit and run it from there."
VERSION="$(sed -n 's/^APP_VERSION *= *"\([^"]*\)".*/\1/p' "$SRC/beer_manager.py" | head -1)"
ok "Installing PMB Inventory Manager ${VERSION:-?}"

# ------------------------------------------------------------------ python
step "Python"
PY=""
for p in python3 python; do
  if command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
    PY="$(command -v "$p")"; break
  fi
done
if [ -z "$PY" ]; then
  info "Python 3.9 or newer is needed. Install it, then run this again:"
  info "  Arch/CachyOS/Manjaro:  sudo pacman -S python"
  info "  Debian/Ubuntu/Mint:    sudo apt install python3 python3-venv"
  info "  Fedora:                sudo dnf install python3"
  fail "Python 3.9+ not found."
fi
ok "Python: $PY ($("$PY" -c 'import platform; print(platform.python_version())'))"

mkdir -p "$SHARE" "$CONF_DIR" "$BIN" "$APPS"
# Before v1.0.2 it was called Keg Inventory Manager: keep that install's settings (the old copy is removed at the end)
OLD_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}/keg-inventory-manager"
OLD_CONF_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/keg-inventory-manager"
if [ ! -f "$CONF" ] && [ -f "$OLD_CONF_DIR/config" ]; then
  cp "$OLD_CONF_DIR/config" "$CONF" && ok "Kept the settings from the old Keg Inventory Manager install."
fi
VENV="$SHARE/venv"
RUN_PY="$PY"
if [ -x "$VENV/bin/python" ] || "$PY" -m venv "$VENV" >/dev/null 2>&1; then
  RUN_PY="$VENV/bin/python"
  info "Installing/updating openpyxl and tzdata ..."
  if "$RUN_PY" -m pip install --upgrade --disable-pip-version-check --quiet openpyxl tzdata >/dev/null 2>&1; then
    ok "openpyxl and tzdata are installed (in $VENV)."
  else
    warn "pip could not download openpyxl. Excel downloads need it; everything else works."
    warn "Run this installer again when online, or install your distribution's package (python-openpyxl / python3-openpyxl)."
  fi
else
  rm -rf "$VENV"
  warn "Could not make a Python environment (Debian/Ubuntu: sudo apt install python3-venv)."
  if "$PY" -c 'import openpyxl' 2>/dev/null; then ok "Using the system Python, which has openpyxl."
  else warn "Using the system Python without openpyxl: Excel downloads won't work until it is installed (python-openpyxl / python3-openpyxl)."; fi
fi

# ------------------------------------------------------------------ copy the program
step "Copying the program to $SHARE/app"
if pgrep -f "$SHARE/app/beer_manager.py" >/dev/null 2>&1; then
  warn "PMB Inventory Manager is running; it keeps the old version until you stop it (Ctrl+C) and start it again."
fi
mkdir -p "$SHARE/app/docs"
install -m 644 "$SRC/beer_manager.py" "$SHARE/app/beer_manager.py"
[ -f "$SRC/CHANGELOG.md" ] && install -m 644 "$SRC/CHANGELOG.md" "$SHARE/app/CHANGELOG.md"
ICON="accessories-calculator"
if [ -f "$SRC/assets/keg-256.png" ]; then install -m 644 "$SRC/assets/keg-256.png" "$SHARE/app/keg.png"; ICON="$SHARE/app/keg.png"; fi
[ -f "$SRC/docs/PMB_Inventory_Manager_Guide.pdf" ] && install -m 644 "$SRC/docs/PMB_Inventory_Manager_Guide.pdf" "$SHARE/app/docs/"
ok "Copied beer_manager.py (${VERSION:-?})."

# ------------------------------------------------------------------ settings
step "Where the daily database backups are"
SOURCE=""; PORT="8586"
if [ -f "$CONF" ]; then
  SOURCE="$(sed -n 's/^SOURCE=//p' "$CONF" | tail -1)"; SOURCE="${SOURCE%\"}"; SOURCE="${SOURCE#\"}"
  PORT="$(sed -n 's/^PORT=//p' "$CONF" | tail -1)"; PORT="${PORT:-8586}"
  ok "Using the settings from your last install ($CONF)."
fi
if [ -z "$SOURCE" ]; then
  # look for a synced "PMB Backups" folder (insync, rclone mount, Google Drive via GNOME/KDE, ...)
  while IFS= read -r d; do
    if ls "$d"/master_beer-backup-*.sqlite3 >/dev/null 2>&1; then SOURCE="$d"; break; fi
  done < <(find "$HOME" -maxdepth 5 -type d -name 'PMB Backups' 2>/dev/null)
  if [ -z "$SOURCE" ] && command -v rclone >/dev/null 2>&1; then
    for r in $(rclone listremotes 2>/dev/null); do
      for p in "PMB Backups" "Other computers/PMB-PC/PMB Backups"; do
        if rclone lsf --include 'master_beer-backup-*.sqlite3' "$r$p" 2>/dev/null | grep -q .; then SOURCE="$r$p"; break 2; fi
      done
    done
  fi
  [ -n "$SOURCE" ] && ok "Found: $SOURCE"
fi
info "Either a folder on this computer that Google Drive syncs (for example ~/GoogleDrive/PMB Backups),"
info "or an rclone remote and path (for example gdrive:PMB Backups). See INSTALL.md part B4."
SOURCE="$(ask 'Backups folder or rclone remote:path' "$SOURCE")"
SOURCE="${SOURCE/#\~/$HOME}"
PORT="$(ask 'Web page port' "$PORT")"
case "$PORT" in ''|*[!0-9]*) PORT=8586;; esac
{
  echo "# PMB Inventory Manager (Linux copy) - written by install.sh; updates keep this file."
  echo "# SOURCE: a folder holding master_beer-backup-*.sqlite3, or an rclone remote:path"
  printf 'SOURCE="%s"\n' "$SOURCE"
  printf 'PORT=%s\n' "$PORT"
  printf 'PYTHON="%s"\n' "$RUN_PY"
} > "$CONF"
ok "Settings saved in $CONF"

# ------------------------------------------------------------------ launcher
step "Launcher"
cat > "$LAUNCHER" <<'LAUNCH'
#!/usr/bin/env bash
# PMB Inventory Manager (Linux copy): copies the newest daily database backup and opens it.
# Changes made here stay on this computer; the next start replaces the copy.
# Settings: ~/.config/pmb-inventory-manager/config (run the installer again to change them).
set -uo pipefail
SHARE="${XDG_DATA_HOME:-$HOME/.local/share}/pmb-inventory-manager"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}/pmb-inventory-manager/config"
SOURCE=""; PORT=8586; PYTHON=python3
# shellcheck disable=SC1090
[ -f "$CONF" ] && . "$CONF"
WORK="$SHARE/data"; mkdir -p "$WORK"
die() { echo "$1"; [ -t 0 ] || sleep 15; exit 1; }
[ -n "$SOURCE" ] || die "No backups folder set. Run the installer again."
if [ -d "$SOURCE" ]; then
  newest="$(ls -1 "$SOURCE"/master_beer-backup-*.sqlite3 2>/dev/null | sort | tail -1)"
  [ -n "$newest" ] || die "No master_beer-backup-*.sqlite3 files in: $SOURCE"
  echo "Copying $(basename "$newest") ..."
  cp -f "$newest" "$WORK/laptop_copy.sqlite3" || die "The copy failed."
elif [[ "$SOURCE" == *:* ]] && command -v rclone >/dev/null 2>&1; then
  name="$(rclone lsf --files-only --include 'master_beer-backup-*.sqlite3' "$SOURCE" 2>/dev/null | sort | tail -1)"
  [ -n "$name" ] || die "No master_beer-backup-*.sqlite3 files in rclone remote: $SOURCE"
  echo "Downloading $name with rclone ..."
  rclone copyto "$SOURCE/$name" "$WORK/laptop_copy.sqlite3" || die "rclone could not download it."
else
  die "Can't find the backups: $SOURCE (folder missing, or rclone not installed)."
fi
echo
echo "Opening a COPY. Changes made here stay on this computer only. Press Ctrl+C to stop."
echo
cd "$WORK"
# v50: install a newer version from the releases repository first (skipped quietly when offline)
[ -n "${PIM_NO_UPDATE:-}" ] || "$PYTHON" "$SHARE/app/beer_manager.py" --update-now || true
if [ -z "${PIM_NO_BROWSER:-}" ] && command -v xdg-open >/dev/null 2>&1; then
  (sleep 4; xdg-open "http://localhost:$PORT" >/dev/null 2>&1) &
fi
exec "$PYTHON" "$SHARE/app/beer_manager.py" --db laptop_copy.sqlite3 --port "$PORT"
LAUNCH
chmod 755 "$LAUNCHER"
ok "Command: $LAUNCHER"

cat > "$APPS/pmb-inventory-manager.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=PMB Inventory Manager (copy)
Comment=A copy of last night's keg data from the PMB computer
Exec=$LAUNCHER
Icon=$ICON
Terminal=true
Categories=Office;Finance;
DESK
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS" >/dev/null 2>&1 || true
ok "Menu entry: PMB Inventory Manager (copy)"
case ":$PATH:" in *":$BIN:"*) ;; *) warn "$BIN is not on your PATH; use the menu entry or the full path above.";; esac

if [ -d "$OLD_SHARE" ] || [ -d "$OLD_CONF_DIR" ] || [ -e "$BIN/keg-inventory-manager" ]; then
  step "Removing the old Keg Inventory Manager copy"
  rm -rf "$OLD_SHARE" "$OLD_CONF_DIR"
  rm -f "$BIN/keg-inventory-manager" "$APPS/keg-inventory-manager.desktop"
  ok "Removed (it held only the program and last night's copy)."
fi

step "Finished"
ok "PMB Inventory Manager ${VERSION:-?} is installed. Start it from the menu or with: pmb-inventory-manager"
info "It opens http://localhost:$PORT with the newest backup. It installs new versions itself each time it starts."
