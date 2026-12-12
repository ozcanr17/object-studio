#!/usr/bin/env bash
# Shared by start.sh and setup-linux.sh. Paths are local to the Linux desktop.

studio_runtime() {
    local project=$1 candidate data_dir
    data_dir="${XDG_DATA_HOME:-$HOME/.local/share}"
    if [[ -n "${OBJECT_STUDIO_RUNTIME_DIR:-}" ]]; then
        printf '%s\n' "$OBJECT_STUDIO_RUNTIME_DIR"
        return
    fi
    for candidate in "$project/.runtime" "$data_dir/object-studio/Object-Studio/.runtime" \
        "$HOME/object-studio-test/Object-Studio/.runtime" "$project/../Object-Studio/.runtime"; do
        if [[ -x "$candidate/java/bin/java" || -x "$candidate/python/bin/python3" ]]; then
            (cd -- "$candidate" && pwd -P)
            return
        fi
    done
    printf '%s\n' "$project/.runtime"
}

studio_python_candidates() {
    local project=$1 candidate executable
    for candidate in "$project/.venv/bin/python" python3.6 python3 python3.11 /usr/libexec/platform-python; do
        executable=$(command -v -- "$candidate") || continue
        [[ -x "$executable" ]] && printf '%s\n' "$executable"
    done
    return 0
}

studio_python_ready() {
    "$@" -c 'import sys; assert sys.version_info >= (3, 6); import PyQt5.QtWidgets, gi, pyatspi' >/dev/null 2>&1
}

studio_bundled_python() {
    env PYTHONPATH="$1/qt${PYTHONPATH:+:$PYTHONPATH}" \
        LD_LIBRARY_PATH="$1/x11${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" "${@:2}"
}

studio_needs_private_session() {
    local bus_path owner
    if [[ -d "${XDG_RUNTIME_DIR:-}" ]]; then
        owner=$(stat -c '%u' -- "$XDG_RUNTIME_DIR") || return 0
        [[ "$owner" == "$EUID" ]] || return 0
    fi
    if [[ "${DBUS_SESSION_BUS_ADDRESS:-}" == unix:path=* ]]; then
        bus_path=${DBUS_SESSION_BUS_ADDRESS#unix:path=}
        bus_path=${bus_path%%,*}
        if [[ -S "$bus_path" ]]; then
            owner=$(stat -c '%u' -- "$bus_path") || return 0
            [[ "$owner" == "$EUID" ]] || return 0
        elif [[ -n "${DISPLAY:-}" ]]; then
            return 0
        fi
    fi
    [[ -n "${DISPLAY:-}" && -z "${DBUS_SESSION_BUS_ADDRESS:-}" && ! -S "${XDG_RUNTIME_DIR:-/run/user/$EUID}/bus" ]]
}

studio_run_private_session() (
    local project=$1 session_dir
    shift
    if [[ -z "${DISPLAY:-}" ]]; then
        printf '%s\n' 'Bu kullanıcı için kendi grafik oturumunu açın veya yetkili bir X11 ekranından başlatın.' >&2
        return 1
    fi
    if ! command -v dbus-run-session >/dev/null || ! command -v gdbus >/dev/null; then
        printf '%s\n' 'Ayrı grafik oturumu için dbus-run-session ve gdbus gerekiyor. Tanı: bash setup-linux.sh --check' >&2
        return 1
    fi
    session_dir=$(mktemp -d /tmp/object-studio-session.XXXXXXXX) || return 1
    trap 'rmdir -- "$session_dir" 2>/dev/null || true' EXIT
    env -u DISPLAY -u WAYLAND_DISPLAY -u SESSION_MANAGER -u AT_SPI_BUS_ADDRESS \
        -u DBUS_SESSION_BUS_ADDRESS XDG_RUNTIME_DIR="$session_dir" \
        dbus-run-session -- bash "$project/tools/linux-private-session.sh" "$DISPLAY" "$@" 3>&1 1>&2
)
