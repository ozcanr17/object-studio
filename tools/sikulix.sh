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

# The Windows IDE JAR already includes Jython. Restore its matching Linux
# native OpenCV resource on the classpath without changing the IDE archive.
ide="$PWD/.tools/sikulixide-2.0.5-win.jar"
opencv="$PWD/.tools/opencv-4.3.0-3.jar"
for jar in "$ide" "$opencv"; do
    if [[ ! -r "$jar" ]]; then
        printf 'Missing local SikuliX dependency: %s\n' "$jar" >&2
        exit 1
    fi
done
home="${XDG_CACHE_HOME:-$HOME/.cache}/object-studio/sikulix-2.0.5"
mkdir -p -- "$home/.Sikulix/SikulixStore"
bundle=collections_demo
case "${1:-}" in
    --independent) bundle=independent_lab ;;
    "") ;;
    *) echo 'Usage: bash tools/sikulix.sh [--independent]' >&2; exit 2 ;;
esac
exec "$java" --add-opens=java.desktop/javax.swing.plaf.basic=ALL-UNNAMED \
    --add-opens=java.base/sun.nio.ch=ALL-UNNAMED --add-opens=java.base/java.io=ALL-UNNAMED \
    -Duser.home="$home" -Duser.language=en -Duser.country=US -Dfile.encoding=UTF-8 \
    -Dpython.cachedir.skip=true -Dsikuli.IDE_should_run -cp "$ide:$opencv" \
    org.sikuli.ide.SikulixIDE -r "$PWD/examples/$bundle.sikuli"
