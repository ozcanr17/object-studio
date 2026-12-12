#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
studio_root="$(pwd -P)"
if [ -z "${JAVA_HOME:-}" ] && ! command -v java >/dev/null 2>&1 && [ -x .runtime/java/bin/java ]; then
    export JAVA_HOME="$studio_root/.runtime/java"
fi
if [ -n "${OBJECT_STUDIO_PYTHON:-}" ]; then
    exec "$OBJECT_STUDIO_PYTHON" main.py "$@"
fi
if [ -x .runtime/python/bin/python3 ]; then
    export PYTHONPATH="$studio_root/.runtime/qt${PYTHONPATH:+:$PYTHONPATH}"
    if [ -d .runtime/x11 ]; then
        export LD_LIBRARY_PATH="$studio_root/.runtime/x11${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    fi
    exec .runtime/python/bin/python3 main.py "$@"
fi
if [ -x .venv/bin/python ]; then
    exec .venv/bin/python main.py "$@"
fi
if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 bulunamadı. Kurulum için docs/offline_setup.md dosyasına bakın." >&2
    exit 1
fi
exec python3 main.py "$@"
