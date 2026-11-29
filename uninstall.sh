#!/bin/bash
# Anbernic RGDSi Menu - uninstaller.   bash uninstall.sh [--purge]
# Removes the system changes and selects the ROCKNIX theme again. --purge also deletes the
# theme folder and the backups in /storage/.config/rgdsi-menu.
set -uo pipefail
SRC_DIR="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
INSTALLED=/storage/.config/emulationstation/themes/dii-ess-aye/scripts/uninstall_rgds.sh
SCRIPT="$INSTALLED"
[ -f "$SCRIPT" ] || SCRIPT="$SRC_DIR/theme/scripts/uninstall_rgds.sh"

if [ ! -t 1 ] && [ -z "${RGDSI_DETACHED:-}" ] && command -v systemd-run >/dev/null 2>&1; then
    # Started from EmulationStation: copy the script first, --purge may delete it while running.
    cp "$SCRIPT" /tmp/rgdsi-uninstall.sh
    systemd-run --unit="rgdsi-uninstall-$(date +%s)" --collect --setenv=RGDSI_DETACHED=1 \
        /bin/bash /tmp/rgdsi-uninstall.sh "$@" >/dev/null 2>&1 && exit 0
fi
cp "$SCRIPT" /tmp/rgdsi-uninstall.sh
exec bash /tmp/rgdsi-uninstall.sh "$@"
