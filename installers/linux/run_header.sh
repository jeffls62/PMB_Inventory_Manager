#!/usr/bin/env bash
# PMB Inventory Manager - self-installing file for Linux (no sudo needed).
# Run it:  double-click it (after allowing it to run as a program), or in a Terminal:
#          bash PMBInventoryManager-VERSION-Linux.run
# It unpacks itself into a temporary folder and runs install.sh. Running a newer .run updates.
set -euo pipefail
SELF="$(readlink -f "$0")"

# Double-clicked from a file manager: no terminal to answer the questions, so open one.
if [ ! -t 0 ] && { [ -n "${DISPLAY:-}" ] || [ -n "${WAYLAND_DISPLAY:-}" ]; } && [ -z "${PIM_IN_TERMINAL:-}" ] && [ -z "${PIM_NONINTERACTIVE:-}" ]; then
  export PIM_IN_TERMINAL=1
  cmd="bash \"$SELF\"; echo; read -r -p 'Press Enter to close ' _"
  for t in konsole gnome-terminal kgx ptyxis xfce4-terminal mate-terminal lxterminal tilix alacritty kitty foot wezterm x-terminal-emulator xterm; do
    command -v "$t" >/dev/null 2>&1 || continue
    case "$t" in
      gnome-terminal|kgx|ptyxis|tilix) exec "$t" -- bash -c "$cmd" ;;
      wezterm) exec "$t" start -- bash -c "$cmd" ;;
      kitty|foot|alacritty) exec "$t" bash -c "$cmd" ;;
      *) exec "$t" -e bash -c "$cmd" ;;
    esac
  done
  command -v notify-send >/dev/null 2>&1 && notify-send "PMB Inventory Manager" "Open a Terminal and run: bash \"$SELF\""
  exit 1
fi

TMP="$(mktemp -d "${TMPDIR:-/tmp}/pim-install.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
line=$(awk '/^__PIM_ARCHIVE_BELOW__$/ { print NR + 1; exit 0; }' "$SELF")
tail -n +"$line" "$SELF" | tar xz -C "$TMP"
bash "$TMP"/*/install.sh "$@"
exit $?
__PIM_ARCHIVE_BELOW__
