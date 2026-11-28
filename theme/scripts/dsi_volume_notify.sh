#!/bin/sh
# Show the DSi-like volume card only while EmulationStation is focused.
set -eu

ACTIVE_APP="$(swaymsg -t get_tree 2>/dev/null | jq -r '.. | objects | select(.focused? == true) | .app_id // empty' | head -n 1)"
[ "${ACTIVE_APP}" = "emulationstation" ] || exit 0

VOLUME="${1:-0}"
case "${VOLUME}" in
    ''|*[!0-9]*) VOLUME=0 ;;
esac
[ "${VOLUME}" -gt 100 ] && VOLUME=100
FILLED=$(( (VOLUME + 6) / 13 ))
[ "${FILLED}" -gt 8 ] && FILLED=8
BAR=""
INDEX=0
while [ "${INDEX}" -lt 8 ]; do
    INDEX=$((INDEX + 1))
    if [ "${INDEX}" -le "${FILLED}" ]; then
        BAR="${BAR}■"
    else
        BAR="${BAR}□"
    fi
done

/usr/bin/mako-notify "VOL  [${BAR}]  ${VOLUME}%"
