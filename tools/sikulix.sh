#!/usr/bin/env bash
# Run the bundled collection example in SikuliX 2.0.5 on a Linux desktop.
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
source tools/linux-runtime.sh
export OBJECT_STUDIO_CHECKOUT="$PWD"
runtime=$(studio_runtime "$PWD")
java="$runtime/java/bin/java"
if [[ ! -x "$java" ]]; then
    java=${JAVA_HOME:+"${JAVA_HOME}/bin/"}java
fi

# Use the existing Linux release, or the split dependencies in older checkouts.
if [[ -n "${OBJECT_STUDIO_SIKULIX_JAR:-}" ]]; then
    if [[ ! -r "$OBJECT_STUDIO_SIKULIX_JAR" ]]; then
        printf 'Cannot read the configured SikuliX JAR: %s\n' "$OBJECT_STUDIO_SIKULIX_JAR" >&2
        exit 1
    fi
    sikulix_classpath="$OBJECT_STUDIO_SIKULIX_JAR"
else
    ide="$PWD/.tools/sikulixide-2.0.5-win.jar"
    opencv="$PWD/.tools/opencv-4.3.0-3.jar"
    for jar in "$ide" "$opencv"; do
        if [[ ! -r "$jar" ]]; then
            printf 'Set OBJECT_STUDIO_SIKULIX_JAR to the absolute path of the installed Linux IDE JAR.\n' >&2
            exit 1
        fi
    done
    sikulix_classpath="$ide:$opencv"
fi
sikulix_cache="${XDG_CACHE_HOME:-$HOME/.cache}/object-studio/sikulix-2.0.5"
mkdir -p -- "$sikulix_cache/.Sikulix/SikulixStore"
bundle=collections_demo
case "${1:-}" in
    --independent) bundle=independent_lab ;;
    --drafts) bundle=draft_checks; export OBJECT_STUDIO_DRAFT_LAB=1 ;;
    --catalog-drafts) bundle=draft_checks; export OBJECT_STUDIO_DRAFT_LAB=1 OBJECT_STUDIO_CATALOG_CHECKS=1 ;;
    --contract) bundle=automation_contract; export OBJECT_STUDIO_CONTRACT_PRELOADER=1 ;;
    --functions) bundle=function_drafts; export OBJECT_STUDIO_CONTRACT_PRELOADER=1 ;;
    "") ;;
    *) echo 'Usage: bash tools/sikulix.sh [--independent|--drafts|--catalog-drafts|--contract|--functions]' >&2; exit 2 ;;
esac
exec "$java" --add-opens=java.desktop/javax.swing.plaf.basic=ALL-UNNAMED \
    --add-opens=java.base/sun.nio.ch=ALL-UNNAMED --add-opens=java.base/java.io=ALL-UNNAMED \
    -Duser.home="$sikulix_cache" -Duser.language=en -Duser.country=US -Dfile.encoding=UTF-8 \
    -Dpython.cachedir.skip=true -Dsikuli.IDE_should_run -cp "$sikulix_classpath" \
    org.sikuli.ide.SikulixIDE -r "$PWD/examples/$bundle.sikuli"
