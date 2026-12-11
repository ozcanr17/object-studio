#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if [ -n "${OBJECT_STUDIO_PYTHON:-}" ]; then
    exec "$OBJECT_STUDIO_PYTHON" main.py "$@"
fi
if [ -x .venv/bin/python ]; then
    exec .venv/bin/python main.py "$@"
fi
exec python3 main.py "$@"
