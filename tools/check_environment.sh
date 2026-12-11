#!/usr/bin/env bash
# General home VM environment inventory. No installation or process inspection.
printf '\n=== OS ===\n'
cat /etc/redhat-release 2>/dev/null || cat /etc/os-release 2>/dev/null
uname -m
getconf GNU_LIBC_VERSION 2>/dev/null || true
printf '\n=== PYTHON ===\n'
for py in python3 python3.6 python3.11; do
  if command -v "$py" >/dev/null 2>&1; then
    "$py" --version 2>&1
    for mod in PyQt5 PySide2 PySide6 gi pyatspi sqlite3; do
      if "$py" -c "import $mod" >/dev/null 2>&1; then
        printf '%s %s: OK\n' "$py" "$mod"
      else
        printf '%s %s: NOT AVAILABLE\n' "$py" "$mod"
      fi
    done
    "$py" -c "from PyQt5.QtCore import PYQT_VERSION_STR, QT_VERSION_STR; print('PyQt:', PYQT_VERSION_STR, 'Qt:', QT_VERSION_STR)" 2>/dev/null || true
    "$py" -c "import gi; gi.require_version('Gtk','3.0'); from gi.repository import Gtk; print('GTK:', Gtk.get_major_version(), Gtk.get_minor_version(), Gtk.get_micro_version())" 2>/dev/null || true
  fi
done
printf '\n=== JAVA ===\n'
java -version 2>&1 || true
javac -version 2>&1 || true
printf '\n=== GUI SESSION ===\nDISPLAY=%s\nSESSION=%s\n' "${DISPLAY:-unset}" "${XDG_SESSION_TYPE:-unset}"
printf '\n=== GENERAL PACKAGES ===\n'
if command -v rpm >/dev/null 2>&1; then
  rpm -qa | grep -Ei '^(python[0-9.-]*-(qt5|pyqt|pyside|gobject|pyatspi)|at-spi|gtk3|java-atk-wrapper|java-[0-9.]+-openjdk-accessibility)' | sort || true
fi
printf '\n=== DEVELOPMENT TOOLS ===\n'
for cmd in git java javac jar xdotool; do
  command -v "$cmd" || printf '%s: NOT AVAILABLE\n' "$cmd"
done
printf '\nInventory finished. No packages installed or configuration changed.\n'
