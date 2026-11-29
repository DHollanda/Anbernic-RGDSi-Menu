#!/bin/bash
# Anbernic RGDSi Menu - installer for ROCKNIX on the Anbernic RG DS.
#
#   bash install.sh [--name NAME] [--keep-3ds-extensions] [--no-restart] [--force]
#
# Copies theme/ to /storage/.config/emulationstation/themes/dii-ess-aye and runs
# scripts/enable_theme_rgds.sh (system changes + backups). Log: /storage/.config/rgdsi-menu/install.log
set -uo pipefail

SRC_DIR="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
THEME_PATH="/storage/.config/emulationstation/themes/dii-ess-aye"
STATE_DIR="/storage/.config/rgdsi-menu"
LOG="$STATE_DIR/install.log"
mkdir -p "$STATE_DIR"

# Started from EmulationStation (no terminal): run detached, because the installer restarts ES.
if [ ! -t 1 ] && [ -z "${RGDSI_DETACHED:-}" ] && command -v systemd-run >/dev/null 2>&1; then
    systemd-run --unit="rgdsi-install-$(date +%s)" --collect --setenv=RGDSI_DETACHED=1 \
        /bin/bash "$SRC_DIR/install.sh" "$@" >/dev/null 2>&1 && exit 0
fi

{
    echo "== RGDSi Menu install $(date '+%Y-%m-%d %H:%M:%S') from $SRC_DIR"
    [ -f "$SRC_DIR/theme/theme.xml" ] || { echo "[RGDSi] ERROR: theme/ not found next to install.sh"; exit 1; }

    if [ "$(readlink -f "$SRC_DIR/theme")" != "$(readlink -f "$THEME_PATH")" ]; then
        if [ -d "$THEME_PATH" ] && [ ! -d "$STATE_DIR/theme-previous" ]; then
            # kept once (the theme as it was before the first install), not on every update
            cp -a "$THEME_PATH" "$STATE_DIR/theme-previous"
            echo "[RGDSi] previous theme saved in $STATE_DIR/theme-previous"
        fi
        # Earlier builds bind-mounted the launcher; those mounts block replacing the file.
        for _ in $(seq 1 2000); do
            grep -q "start_es" /proc/mounts || break
            umount -l /usr/bin/start_es.sh 2>/dev/null || true
            umount -l "$THEME_PATH/scripts/start_es_rgds.sh" 2>/dev/null || true
        done
        mkdir -p "$THEME_PATH"
        if command -v rsync >/dev/null 2>&1; then
            rsync -a --delete "$SRC_DIR/theme/" "$THEME_PATH/" || { echo "[RGDSi] ERROR: copying the theme failed"; exit 1; }
        else
            rm -rf "$THEME_PATH" && cp -a "$SRC_DIR/theme" "$THEME_PATH"
        fi
        echo "[RGDSi] theme copied to $THEME_PATH"
    fi

    bash "$THEME_PATH/scripts/enable_theme_rgds.sh" "$@"
} 2>&1 | tee -a "$LOG"
exit "${PIPESTATUS[0]}"
