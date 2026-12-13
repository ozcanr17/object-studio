#!/usr/bin/env bash
set -eu
case "${1:-}" in
    --preloader) export OBJECT_STUDIO_JAVAFX_PRELOADER=1 OBJECT_STUDIO_JAVAFX_NATIVE=0 ;;
    "") ;;
    *) echo "Usage: bash open-javafx.sh [--preloader]" >&2; exit 2 ;;
esac
exec bash "$(dirname "$0")/start.sh" --fixture javafx
