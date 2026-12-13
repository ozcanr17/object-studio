#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
studio_root="$(pwd -P)"
source "$studio_root/tools/linux-runtime.sh"
if studio_needs_private_session; then
    studio_run_private_session "$studio_root" bash "$studio_root/start.sh" "$@"
    exit $?
fi
runtime=$(studio_runtime "$studio_root")
export OBJECT_STUDIO_RUNTIME_DIR="$runtime"
case "${1:-}" in
    --fixture-rpc) shift; set -- -u -m object_studio.fixture_rpc "$@" ;;
    --check-atspi) shift; set -- -u -m tests.linux_atspi "$@" ;;
    *) set -- main.py "$@" ;;
esac
if [ -n "${OBJECT_STUDIO_PYTHON:-}" ]; then
    exec "$OBJECT_STUDIO_PYTHON" "$@"
fi
bundled="$runtime/python/bin/python3"
if [ -x "$bundled" ] && studio_python_ready studio_bundled_python "$runtime" "$bundled"; then
    studio_bundled_python "$runtime" "$bundled" "$@"
    exit $?
fi
fallback=
selected=
while IFS= read -r candidate; do
    if studio_python_ready "$candidate"; then
        selected=$candidate
        break
    fi
    if [ -z "$fallback" ] && "$candidate" -c 'import PyQt5.QtWidgets' >/dev/null 2>&1; then
        fallback=$candidate
    fi
done < <(studio_python_candidates "$studio_root")
if [ -n "$selected" ]; then
    exec "$selected" "$@"
fi
if [ -x "$bundled" ] && studio_bundled_python "$runtime" "$bundled" -c 'import PyQt5.QtWidgets' >/dev/null 2>&1; then
    fallback=$bundled
fi
if [ -z "$fallback" ]; then
    echo "PyQt5 bulunan bir Python ortamı bulunamadı. Tanı: bash setup-linux.sh --check" >&2
    exit 1
fi
echo "Qt canlı taraması için aynı Python ortamında gi ve pyatspi gerekli. Tanı: bash setup-linux.sh --check" >&2
if [ "$fallback" = "$bundled" ]; then
    studio_bundled_python "$runtime" "$bundled" "$@"
    exit $?
fi
exec "$fallback" "$@"
