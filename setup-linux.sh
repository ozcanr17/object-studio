#!/usr/bin/env bash
# Run from the target Linux desktop. Prefer local sources for missing RPMs.
set -euo pipefail
caller=$PWD
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root=$(pwd -P)

blue= green= yellow= red= reset=
if [[ -t 1 && "${TERM:-dumb}" != dumb && -z "${NO_COLOR+x}" ]]; then
    blue=$'\e[1;34m' green=$'\e[32m' yellow=$'\e[33m' red=$'\e[31m' reset=$'\e[0m'
fi
section() { printf '\n%s=== %s ===%s\n' "$blue" "$1" "$reset"; }
status() {
    local tone=$1 label=$2
    shift 2
    printf '%s%-12s%s %s\n' "$tone" "$label" "$reset" "$*"
}

usage() {
    cat <<'EOF'
Object Studio · Linux hazırlık

  bash setup-linux.sh                        Yerel kaynakları dene, gerekirse çevrimiçi arama için sor
  bash setup-linux.sh --check                Ağ ve kurulum kullanmadan teşhis al
  bash setup-linux.sh --verify               Açılan Linux paketindeki dosyaları doğrula
  bash setup-linux.sh --launch               Uygun Python ile Object Studio'yu aç
  bash setup-linux.sh --rpm-dir /yol/rpmler   Onaylı yerel RPM'leri kur ve tekrar denetle
  bash setup-linux.sh --online              Eksik EL8 RPM'lerini etkin DNF depolarından kur
  bash setup-linux.sh --centos-vault        CentOS Linux 8 için resmî 8.5.2111 arşivini kullan

Yerel RPM ve bağımlılıkları rpm-offline/ altına koyabilir veya --rpm-dir
ile seçebilirsiniz. Yum/DNF işlem özeti gösterip onay ister. Paketler
RPM'nin tanımladığı sistem konumlarına kurulur.
GTK ve Java erişilebilirlik köprüsü için docs/offline_setup.md dosyasına bakın.
EOF
}

launch=0
check_only=0
rpm_dir=
online=
case "${1:-}" in
    '') ;;
    --help|-h) usage; exit 0 ;;
    --verify)
        [[ $# == 1 ]] || { usage; exit 64; }
        if [[ ! -s SHA256SUMS.linux ]]; then
            status "$red" 'EKSİK' 'SHA256SUMS.linux bulunamadı. Komutu açılmış dağıtım klasöründe çalıştırın.'
            exit 1
        fi
        if ! sha256sum --check --strict --quiet SHA256SUMS.linux; then
            status "$red" 'UYUŞMAZLIK' 'Yerel değişiklikleri saklayın. Paketi yeni ve boş bir klasöre açın.'
            exit 1
        fi
        for exe in .runtime/{java,java25}/bin/java .runtime/python/bin/python3; do
            if [[ ! -x "$exe" ]]; then
                status "$red" 'İZİN' "$exe çalıştırılamıyor. Çalıştırmaya izin verilen bir dizin kullanın."
                exit 1
            fi
        done
        status "$green" 'DOĞRULANDI' "$(wc -l < SHA256SUMS.linux) dosya eşleşti. Oturum için bash setup-linux.sh --check çalıştırın."
        exit 0 ;;
    --check) [[ $# == 1 ]] || { usage; exit 64; }; check_only=1 ;;
    --launch) [[ $# == 1 ]] || { usage; exit 64; }; launch=1 ;;
    --rpm-dir) [[ $# == 2 && -n "$2" ]] || { usage; exit 64; }; rpm_dir=$2 ;;
    --online|--centos-vault) [[ $# == 1 ]] || { usage; exit 64; }; online=$1 ;;
    *) usage >&2; exit 64 ;;
esac

source "$root/tools/linux-runtime.sh"
runtime=$(studio_runtime "$root")
export OBJECT_STUDIO_RUNTIME_DIR="$runtime"

if [[ $(uname -s) != Linux ]]; then
    printf '%s\n' 'Bu betiği Linux VM içinde çalıştırın.' >&2
    exit 1
fi
section '1 · Sistem'
ID= VERSION_ID= NAME= PRETTY_NAME=
if [[ -r /etc/os-release ]]; then
    . /etc/os-release
fi
printf '%s\n' "${PRETTY_NAME:-Linux}"
printf 'Mimari: %s | Oturum: %s | DISPLAY: %s | WAYLAND_DISPLAY: %s\n' \
    "$(uname -m)" "${XDG_SESSION_TYPE:-bilinmiyor}" "${DISPLAY:-yok}" "${WAYLAND_DISPLAY:-yok}"
printf 'Çalıştıran kullanıcı: %s (UID %s)\n' "$(id -un)" "$EUID"

missing=()
if [[ "${VERSION_ID%%.*}" == 8 ]] && command -v rpm >/dev/null; then
    section '2 · EL8 paketleri ve görevleri'
    while IFS='|' read -r package purpose; do
        if version=$(rpm -q --qf '%{VERSION}-%{RELEASE}.%{ARCH}\n' "$package" 2>/dev/null); then
            status "$green" 'KURULU' "$package · $purpose · $version"
        else
            status "$yellow" 'EKSİK' "$package · $purpose"
            missing+=("$package")
        fi
    done <<'EOF'
python36|Sistem Python 3.6
python3-pyqt5-sip|Python ve Qt arasındaki SIP bağı
python3-qt5|Object Studio ve Qt örneğinin arayüzü
python3-gobject-base|Python gi ve AT-SPI bağları
python3-pyatspi|Python erişilebilirlik istemcisi
at-spi2-core|Masaüstünün AT-SPI veri yolu ve kayıt servisi
dbus-daemon|D-Bus ve farklı kullanıcı için dbus-run-session
glib2|Oturum ve AT-SPI tanısı için gdbus
gtk3|Linux JavaFX grafik sistemi
EOF
fi

privilege=()
if (( EUID != 0 )); then privilege=(sudo); fi
manager=
if command -v yum >/dev/null; then
    manager=yum
elif command -v dnf >/dev/null; then
    manager=dnf
fi

install_local() {
    local directory=$1
    shift
    [[ "$directory" == /* ]] || directory="$caller/$directory"
    directory=$(cd -- "$directory" && pwd -P) || return 1
    local -a rpms
    shopt -s nullglob
    rpms=("$directory"/*.rpm)
    shopt -u nullglob
    if (( ${#rpms[@]} == 0 )); then
        status "$yellow" 'RPM YOK' "$directory"
        return 1
    fi
    if (( $# )); then
        section "Yerel RPM ön kontrolü · ${#rpms[@]} RPM"
    else
        section "Yerel kurulum · ${#rpms[@]} RPM"
    fi
    "${privilege[@]}" "$manager" --cacheonly --noplugins --disablerepo='*' \
        --setopt=localpkg_gpgcheck=1 --setopt=assumeyes=False "$@" install "${rpms[@]}"
}

if [[ -n "$rpm_dir" ]]; then
    [[ -n "$manager" && -t 0 ]] || { status "$red" 'DURDU' 'Yum/DNF ve etkileşimli terminal gerekli.'; exit 1; }
    if ! install_local "$rpm_dir"; then
        status "$red" 'DURDU' 'Yerel işlem tamamlanmadı. Yum/DNF çıktısını kontrol edin.'
        exit 1
    fi
elif (( ! check_only && ! launch && ${#missing[@]} > 0 )) && [[ -z "$online" && -n "$manager" ]]; then
    section '3 · Yerel kaynaklar'
    if [[ ! -t 0 ]]; then
        status "$yellow" 'ATLANDI' 'Kurulum onayları için grafik masaüstünde bir terminal kullanın.'
    elif compgen -G 'rpm-offline/*.rpm' >/dev/null &&
        install_local "$root/rpm-offline" --downloadonly --assumeyes; then
        if ! install_local "$root/rpm-offline"; then
            status "$red" 'DURDU' 'Yerel işlem tamamlanmadı. RPM setini ve Yum/DNF çıktısını kontrol edin.'
            exit 1
        fi
    else
        status "$blue" 'DENETİM' 'Yum/DNF sistem önbelleğinden paketler ve bağımlılıklar aranıyor.'
        if "${privilege[@]}" "$manager" --cacheonly --noplugins --downloadonly --assumeyes \
            install "${missing[@]}" >/dev/null 2>&1; then
            status "$green" 'YEREL HAZIR' 'Kurulum özeti ve onay için paket yöneticisi açılıyor.'
            if ! "${privilege[@]}" "$manager" --cacheonly --noplugins --setopt=assumeyes=False install "${missing[@]}"; then
                status "$red" 'DURDU' 'Yerel işlem iptal edildi veya tamamlanamadı.'
                exit 1
            fi
        else
            status "$yellow" 'YEREL EKSİK' 'Yerel RPM klasörü ve önbellek kurulum için yeterli değil.'
            probe=https://cdn.redhat.com/
            if [[ "$ID" == centos && "$NAME" == 'CentOS Linux' ]]; then
                probe=https://vault.centos.org/
            fi
            if command -v curl >/dev/null &&
                curl --silent --head --connect-timeout 3 --max-time 5 --output /dev/null "$probe"; then
                status "$green" 'AĞ VAR' "HTTPS yanıtı alındı · $probe"
                read -r -p 'Eksik paketler çevrimiçi depolarda aransın ve kurulum onaya sunulsun mu? [e/H] ' consent || consent=
                if [[ "$consent" == [eE] || "$consent" == [eE][vV][eE][tT] ]]; then online=--online; fi
            else
                status "$yellow" 'BELİRSİZ' 'İnternet erişimi doğrulanamadı. Yerel RPM kullanın veya erişilebilir kurum deposu için --online seçin.'
            fi
        fi
    fi
fi

if [[ -n "$online" ]]; then
    if [[ "${VERSION_ID%%.*}" != 8 || $(uname -m) != x86_64 || -z "$manager" ]] || ! command -v rpm >/dev/null; then
        status "$red" 'DURDU' 'Çevrimiçi kurulum için x86_64 EL8, Yum/DNF ve RPM gerekli.'
        exit 1
    fi
    dnf_args=(--setopt=timeout=15 --setopt=retries=1)
    if [[ "$online" == --centos-vault ]]; then
        key=/etc/pki/rpm-gpg/RPM-GPG-KEY-centosofficial
        if [[ "$ID" != centos || "$NAME" != 'CentOS Linux' || ! -r "$key" ]]; then
            status "$red" 'DURDU' 'Vault modu CentOS Linux 8 ve dağıtımla gelen resmî imza anahtarını gerektirir.'
            exit 1
        fi
        dnf_args+=(--noplugins '--disablerepo=*')
        for repo in BaseOS AppStream; do
            alias="object-studio-vault-${repo,,}"
            dnf_args+=(--repofrompath="$alias,https://vault.centos.org/8.5.2111/$repo/x86_64/os/"
                --enablerepo="$alias" --setopt="$alias.gpgcheck=1" --setopt="$alias.gpgkey=file://$key")
        done
    fi
    section '3 · Depo kontrolü ve kurulum'
    if (( ${#missing[@]} == 0 )); then
        status "$green" 'HAZIR' 'Gerekli RPM’ler kurulu. Python ve oturum doğrulamasına geçiliyor.'
    else
        status "$blue" 'ARANIYOR' "${missing[*]}"
        if ! available=$("$manager" "${dnf_args[@]}" --refresh -q repoquery --available --qf '%{name}' "${missing[@]}"); then
            status "$red" 'DEPO HATASI' 'Depo metaverisi okunamadı. Yukarıdaki DNF çıktısını kontrol edin.'
            if [[ "$ID" == centos && "$NAME" == 'CentOS Linux' && "$online" == --online ]]; then
                printf '%s\n' 'CentOS Linux 8 için bash setup-linux.sh --centos-vault seçeneğini deneyin.'
            fi
            exit 1
        fi
        unavailable=0
        for package in "${missing[@]}"; do
            if grep -Fxq -- "$package" <<< "$available"; then
                status "$green" 'BULUNDU' "$package"
            else
                status "$red" 'DEPODA YOK' "$package"
                unavailable=1
            fi
        done
        if (( unavailable )); then
            if [[ "$ID" == centos && "$NAME" == 'CentOS Linux' && "$online" == --online ]]; then
                printf '%s\n' 'CentOS Linux 8 için bash setup-linux.sh --centos-vault seçeneğini deneyin.'
            fi
            exit 1
        fi
        [[ -t 0 ]] || { status "$red" 'DURDU' 'DNF onayı için etkileşimli terminal gerekli.'; exit 1; }
        status "$blue" 'KURULUM' 'DNF önce işlem özetini gösterir ve onay ister. Kurulum sırasını bağımlılıklar belirler.'
        if ! "${privilege[@]}" "$manager" "${dnf_args[@]}" --setopt=assumeyes=False install "${missing[@]}"; then
            status "$red" 'DURDU' 'İşlem iptal edildi veya DNF kurulumu tamamlayamadı.'
            exit 1
        fi
        status "$green" 'TAMAMLANDI' 'Python içe aktarımları ve grafik oturumu şimdi doğrulanıyor.'
    fi
fi

section 'Python ve bağımlılıklar'
check_python() {
    local candidate=$1
    shift
    printf '\n%s\n' "$candidate"
    PYTHONIOENCODING=utf-8 "$@" - "$green" "$red" "$reset" <<'PY'
import sys

print("  Python {}".format(sys.version.split()[0]))
green, red, reset = sys.argv[1:]
ok = sys.version_info >= (3, 6)
for name in ("PyQt5.QtWidgets", "gi", "pyatspi"):
    try:
        module = __import__(name, fromlist=["__file__"])
        print("  {}OK{}  {} ({})".format(green, reset, name, getattr(module, "__file__", "?")))
    except Exception as error:
        print("  {}EKSİK / YÜKLENEMEDİ{}  {}: {}".format(red, reset, name, error))
        ok = False
sys.exit(0 if ok else 1)
PY
}

selected=
bundled=0
if [[ -x "$runtime/python/bin/python3" ]]; then
    if check_python 'Paketteki Python' env \
        PYTHONPATH="$runtime/qt${PYTHONPATH:+:$PYTHONPATH}" \
        LD_LIBRARY_PATH="$runtime/x11${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
        "$runtime/python/bin/python3"; then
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

section 'Sentetik örneklerin çalışma ortamı'
printf 'Çalışma ortamı dizini: %s\n' "$runtime"
java=
if [[ -n "${OBJECT_STUDIO_JAVA_HOME:-}" ]]; then
    java="$OBJECT_STUDIO_JAVA_HOME/bin/java"
elif [[ -x "$runtime/java/bin/java" ]]; then
    java="$runtime/java/bin/java"
elif [[ -n "${JAVA_HOME:-}" ]]; then
    java="$JAVA_HOME/bin/java"
elif command -v java >/dev/null; then
    java=$(command -v java)
fi
java_atk="${OBJECT_STUDIO_JAVA_ATK_DIR:-$root/.tools/java-atk/lib}"
if [[ -r "$java_atk/java-atk-wrapper.jar" && -r "$java_atk/libatk-wrapper.so" ]]; then
    status "$green" 'JAVA ATK' "Köprü dosyaları bulundu · $java_atk"
    printf '%s\n' 'Sentetik örneklerin AT-SPI testi: bash start.sh --check-atspi'
else
    status "$yellow" 'JAVA ATK' 'İsteğe bağlı AWT/Swing köprüsü için docs/offline_setup.md belgesine bakın.'
fi
if [[ -n "$java" && -x "$java" ]]; then
    status "$green" 'JAVA' "$java"
    "$java" -version 2>&1 || true
else
    status "$yellow" 'JAVA EKSİK' 'Platform paketindeki Java 11 çalışma ortamını kullanın.'
fi
if command -v rpm >/dev/null; then
    if rpm -q gtk3 >/dev/null 2>&1; then
        status "$green" 'GTK3' 'JavaFX için GTK 3 RPM kurulu.'
    else
        status "$yellow" 'GTK3 EKSİK' 'Linux JavaFX örneği GTK 3 sistem kütüphanesini kullanır.'
    fi
fi
javafx_lib="${OBJECT_STUDIO_JAVAFX_LIB:-$runtime/javafx/lib}"
if [[ -z "${OBJECT_STUDIO_JAVAFX_LIB:-}" && ! -f "$javafx_lib/javafx.controls.jar" &&
      -f "$root/.tools/javafx/linux/lib/javafx.controls.jar" ]]; then
    javafx_lib="$root/.tools/javafx/linux/lib"
fi
if [[ -f "$javafx_lib/javafx.controls.jar" && -f "$javafx_lib/libglass.so" ]]; then
    if [[ -n "$java" && -x "$java" ]] &&
        "$java" --module-path "$javafx_lib" --describe-module javafx.controls >/dev/null 2>&1; then
        status "$green" 'JAVAFX' "JavaFX modülü açılabiliyor · $javafx_lib"
    else
        status "$yellow" 'JAVAFX' "Kitaplık bulundu, Java modülü yükleyemedi · $javafx_lib"
    fi
    if [[ ! -f "$runtime/javafx/playground.jar" && ! -f playground/java/build/fx-playground.jar ]]; then
        status "$yellow" 'JAR EKSİK' 'JavaFX örneğinin hazır JAR dosyası güncel platform arşivinde bulunur.'
    fi
else
    status "$yellow" 'JAVAFX EKSİK' "Linux JavaFX kitaplıkları bulunamadı · $javafx_lib"
    printf 'Yerel Linux arşivini açma örneği:\n  mkdir -p %q\n  tar -xzf /yol/Object-Studio-Linux-x64.tar.gz -C %q\n' \
        "${XDG_DATA_HOME:-$HOME/.local/share}/object-studio" "${XDG_DATA_HOME:-$HOME/.local/share}/object-studio"
    printf '%s\n' 'Ardından paylaşılan kaynakta bash start.sh veya bash setup-linux.sh --check çalıştırın.'
fi

section 'Grafik oturumu ve AT-SPI'
session_ok=1
if [[ -z "${DISPLAY:-}" && -z "${WAYLAND_DISPLAY:-}" ]]; then
    printf '%s\n' 'EKSİK · Linux grafik masaüstünden bir Terminal açın.'
    session_ok=0
fi
if studio_needs_private_session; then
    if result=$(studio_run_private_session "$root" true 2>&1); then
        status "$green" 'AT-SPI' 'Bu kullanıcıyla ayrı D-Bus ve AT-SPI oturumu başlatılabiliyor.'
    else
        status "$red" 'OTURUM' "$result"
        session_ok=0
    fi
elif command -v gdbus >/dev/null; then
    if result=$(gdbus call --session --timeout 10 --dest org.a11y.Bus \
        --object-path /org/a11y/bus --method org.a11y.Bus.GetAddress 2>&1) && [[ "$result" == *unix:* ]]; then
        status "$green" 'OK' 'Oturum D-Bus üzerinden AT-SPI veri yolu yanıt verdi.'
    else
        status "$red" 'YANIT YOK' "$result"
        printf '%s\n' 'Grafik oturumunu açan kullanıcıyla, sudo veya su kullanmadan, masaüstündeki terminalde tekrar deneyin.'
        printf '%s\n' 'Gerekirse masaüstünden çıkıp tekrar giriş yapın.'
        printf '%s\n' 'Sürerse oturum günlüğünü inceleyin: journalctl --user -b | grep -Ei "at-spi|a11y|dbus"'
        session_ok=0
    fi
else
    printf '%s\n' 'BELİRSİZ · gdbus bulunamadı. AT-SPI veri yolu sorgulanamadı.'
    session_ok=0
fi

section 'Sonuç'
if [[ -n "${OBJECT_STUDIO_PYTHON:-}" ]] && ! studio_python_ready "$OBJECT_STUDIO_PYTHON"; then
    status "$red" 'PYTHON' 'Seçilen ortam erişilebilirlik için uygun değil. unset OBJECT_STUDIO_PYTHON ile otomatik seçime dönün.'
    exit 1
fi
if [[ -z "$selected" && "$bundled" == 0 ]]; then
    printf '%s\n' 'PyQt5, PyGObject (gi) ve PyAT-SPI aynı Python ortamında yüklenemedi.' \
        'EL8 için hedef depoda python36, python3-qt5, python3-pyqt5-sip, python3-gobject-base,' \
        'python3-pyatspi ve at-spi2-core paketlerini ve bağımlılıklarını kontrol edin.' \
        'Ayrıntılar: requirements/linux-rhel8-rpm.txt ve docs/offline_setup.md'
fi
if (( ! session_ok )) || [[ -z "$selected" && "$bundled" == 0 ]]; then
    if (( launch )) && [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]]; then
        status "$yellow" 'SINIRLI' 'Qt erişilebilirlik denetimi tamamlanmadı. JavaFX sentetik örneğini deneyebilirsiniz.'
        exec bash start.sh
    fi
    exit 1
fi

if (( bundled )) && [[ -z "${OBJECT_STUDIO_PYTHON:-}" ]]; then
    selected="$runtime/python/bin/python3"
fi
status "$green" 'HAZIR' "Qt taraması için seçilen Python · $selected"
printf '%s\n' 'Inspector: bash start.sh' \
    'Ayrı terminalde Qt için bash open-qt.sh, JavaFX için bash open-javafx.sh çalıştırın.' \
    'Canlı Tarama’ya, ardından hedef pencerenin görünen iç kısmına tıklayın.' \
    'Menü, root ve ortak AT-SPI oturumu için docs/linux_sessions.md dosyasına bakın.'
if (( launch )); then
    exec bash start.sh
fi
