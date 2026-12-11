#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if [ -n "${OBJECT_STUDIO_PYTHON:-}" ]; then
    exec "$OBJECT_STUDIO_PYTHON" main.py "$@"
fi
if [ -x .venv/bin/python ]; then
    exec .venv/bin/python main.py "$@"
fi
if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 bulunamadı. Kurulum için docs/offline_setup.md dosyasına bakın." >&2
    exit 1
fi
exec python3 main.py "$@"
