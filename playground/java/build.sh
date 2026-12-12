#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
bin=""
if [ -n "${JAVA_HOME:-}" ]; then bin="$JAVA_HOME/bin/"; fi
mkdir -p build/classes
"${bin}javac" --release 11 -encoding UTF-8 -d build/classes src/Playground.java src/AwtPlayground.java
"${bin}jar" --create --file build/playground.jar --main-class Playground -C build/classes .
