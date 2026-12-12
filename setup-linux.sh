#!/usr/bin/env bash
# Run from the target Linux desktop. The default mode only diagnoses.
set -euo pipefail
caller=$PWD
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root=$(pwd -P)

usage() {
    cat <<'EOF'
Object Studio · Linux çevrimdışı hazırlık

  bash setup-linux.sh                        Sistem ve erişilebilirlik teşhisi
  bash setup-linux.sh --launch               Uygun Python ile Object Studio'yu aç
  bash setup-linux.sh --rpm-dir /yol/rpmler   Onaylı yerel RPM'leri kur ve tekrar denetle

Kurulum için yalnızca hedef dağıtım ve mimariye uygun RPM'leri ve
bağımlılıklarını içeren bir klasör verin. DNF işlem özeti gösterip onay ister.
GTK ve Java erişilebilirlik köprüsü için docs/offline_setup.md dosyasına bakın.
EOF
}

launch=0
rpm_dir=
case "${1:-}" in
    '') ;;
    --help|-h) usage; exit 0 ;;
    --launch) [[ $# == 1 ]] || { usage; exit 64; }; launch=1 ;;
    --rpm-dir) [[ $# == 2 && -n "$2" ]] || { usage; exit 64; }; rpm_dir=$2 ;;
    *) usage >&2; exit 64 ;;
esac

if [[ $(uname -s) != Linux ]]; then
    printf '%s\n' 'Bu betiği Linux VM içinde çalıştırın.' >&2
    exit 1
fi
printf '\n=== Sistem ===\n'
if [[ -r /etc/os-release ]]; then
    ( . /etc/os-release; printf '%s\n' "${PRETTY_NAME:-Linux}" )
fi
printf 'Mimari: %s | Oturum: %s | DISPLAY: %s | WAYLAND_DISPLAY: %s\n' \
    "$(uname -m)" "${XDG_SESSION_TYPE:-bilinmiyor}" "${DISPLAY:-yok}" "${WAYLAND_DISPLAY:-yok}"

if [[ -n "$rpm_dir" ]]; then
    command -v dnf >/dev/null || { printf '%s\n' 'Yerel kurulum için DNF gerekli.' >&2; exit 1; }
    [[ "$rpm_dir" == /* ]] || rpm_dir="$caller/$rpm_dir"
    rpm_dir=$(cd -- "$rpm_dir" && pwd -P) || exit 1
    shopt -s nullglob
    rpms=("$rpm_dir"/*.rpm)
    shopt -u nullglob
    if (( ${#rpms[@]} == 0 )); then
        printf 'Bu klasörde RPM yok: %s\n' "$rpm_dir" >&2
        exit 1
    fi
    if [[ ! -t 0 ]]; then
        printf '%s\n' 'DNF onayı için kurulumu etkileşimli bir terminalden başlatın.' >&2
        exit 1
    fi
    privilege=()
    if (( EUID != 0 )); then privilege=(sudo); fi
    printf '\n=== Yerel kurulum · %s RPM ===\n' "${#rpms[@]}"
    if ! "${privilege[@]}" dnf --noplugins --disablerepo='*' \
        --setopt=localpkg_gpgcheck=1 install "${rpms[@]}"; then
        printf '%s\n' 'Kurulum tamamlanmadı. DNF çıktısındaki bağımlılık, imza veya dağıtım uyumu hatasını kontrol edin.' >&2
        exit 1
    fi
fi

printf '\n=== Python ve bağımlılıklar ===\n'
check_python() {
    local candidate=$1
    shift
    printf '\n%s\n' "$candidate"
    PYTHONIOENCODING=utf-8 "$@" - <<'PY'
import sys

print("  Python {}".format(sys.version.split()[0]))
ok = sys.version_info >= (3, 6)
for name in ("PyQt5.QtWidgets", "gi", "pyatspi"):
    try:
        module = __import__(name, fromlist=["__file__"])
        print("  OK  {} ({})".format(name, getattr(module, "__file__", "?")))
    except Exception as error:
        print("  EKSİK / YÜKLENEMEDİ  {}: {}".format(name, error))
        ok = False
sys.exit(0 if ok else 1)
PY
}

selected=
bundled=0
if [[ -x .runtime/python/bin/python3 ]]; then
    if check_python 'Paketteki Python' env \
        PYTHONPATH="$root/.runtime/qt${PYTHONPATH:+:$PYTHONPATH}" \
        LD_LIBRARY_PATH="$root/.runtime/x11${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
        .runtime/python/bin/python3; then
        bundled=1
    fi
fi
for candidate in "${OBJECT_STUDIO_PYTHON:-}" "$root/.venv/bin/python" python3.6 python3 python3.11 /usr/libexec/platform-python; do
    [[ -n "$candidate" ]] || continue
    candidate=$(command -v -- "$candidate") || continue
    if check_python "$candidate" "$candidate" && [[ -z "$selected" ]]; then
        selected=$candidate
    fi
done

printf '\n=== Grafik oturumu ve AT-SPI ===\n'
session_ok=1
if [[ -z "${DISPLAY:-}" && -z "${WAYLAND_DISPLAY:-}" ]]; then
    printf '%s\n' 'EKSİK · Linux grafik masaüstünden bir Terminal açın.'
    session_ok=0
fi
if command -v gdbus >/dev/null; then
    if result=$(gdbus call --session --timeout 5 --dest org.a11y.Bus \
        --object-path /org/a11y/bus --method org.a11y.Bus.GetAddress 2>&1) && [[ "$result" == *unix:* ]]; then
        printf '%s\n' 'OK · Oturum D-Bus üzerinden AT-SPI veri yolu yanıt verdi.'
    else
        printf 'EKSİK · AT-SPI veri yolu yanıtı: %s\n' "$result"
        session_ok=0
    fi
else
    printf '%s\n' 'BELİRSİZ · gdbus bulunamadı. AT-SPI veri yolu sorgulanamadı.'
fi

printf '\n=== Sonuç ===\n'
if [[ -z "$selected" && "$bundled" == 0 ]]; then
    printf '%s\n' 'PyQt5, PyGObject (gi) ve PyAT-SPI aynı Python ortamında yüklenemedi.' \
        'RHEL 8 için hedef depoda python36, python3-qt5, python3-pyqt5-sip, python3-gobject,' \
        'python3-pyatspi ve at-spi2-core paketlerini ve bağımlılıklarını kontrol edin.' \
        'Ayrıntılar: requirements/linux-rhel8-rpm.txt ve docs/offline_setup.md'
fi
if (( ! session_ok )) || [[ -z "$selected" && "$bundled" == 0 ]]; then exit 1; fi

if [[ -n "$selected" ]]; then
    printf 'Başlatma: OBJECT_STUDIO_PYTHON=%q bash start.sh\n' "$selected"
else
    printf '%s\n' 'Başlatma: env -u OBJECT_STUDIO_PYTHON bash start.sh'
fi
printf '%s\n' 'Canlı keşfi doğrulamak için Örneği Aç → Canlı Tarama ile Qt örneğini deneyin.'
if (( launch )); then
    if [[ -n "$selected" ]]; then
        OBJECT_STUDIO_PYTHON="$selected" exec bash start.sh
    else
        exec env -u OBJECT_STUDIO_PYTHON bash start.sh
    fi
fi
