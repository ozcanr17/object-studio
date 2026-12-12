#!/usr/bin/env bash
# Activate the private accessibility bus before restoring the authorized X11 display.
set -eu
display=$1
shift
if reply=$(gdbus call --session --timeout 5 --dest org.a11y.Bus \
    --object-path /org/a11y/bus --method org.a11y.Bus.GetAddress 2>&1) &&
    [[ "$reply" == "('"unix:*"',)" ]]; then
    export AT_SPI_BUS_ADDRESS="${reply:2:${#reply}-5}"
    export OBJECT_STUDIO_PRIVATE_ATSPI="$AT_SPI_BUS_ADDRESS"
else
    printf '%s\n' "Ayrı AT-SPI oturumu başlatılamadı · $reply" \
        'at-spi2-core paketini bash setup-linux.sh --check ile denetleyin.' >&2
    exit 1
fi
export DISPLAY="$display"
# D-Bus services inherit stderr while the fixture runner receives a clean JSON stream.
exec "$@" 1>&3 3>&-
