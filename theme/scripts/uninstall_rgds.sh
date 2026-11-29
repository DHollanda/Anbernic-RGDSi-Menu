#!/bin/bash
# Anbernic RGDSi Menu - removes the system changes and goes back to the ROCKNIX menu.
#   uninstall_rgds.sh [--purge]    --purge also deletes the theme folder and the backups
set -uo pipefail

THEME_PATH="/storage/.config/emulationstation/themes/dii-ess-aye"
ES_DIR="/storage/.config/emulationstation"
SYSTEMD_DIR="/storage/.config/system.d"
STATE_DIR="/storage/.config/rgdsi-menu"
ORIGINAL_DIR="$STATE_DIR/original"
TOOL="$THEME_PATH/tools/rgdsi_config.py"
PURGE=0
[ "${1:-}" = "--purge" ] && PURGE=1
say() { printf '[RGDSi] %s\n' "$*"; }

# systemd drop-ins (launcher, fast volume, LED)
for unit in essway input batteryledstatus; do
    rm -f "$SYSTEMD_DIR/$unit.service.d/rgdsi-menu.conf"
    rmdir "$SYSTEMD_DIR/$unit.service.d" 2>/dev/null || true
done
for _ in $(seq 1 2000); do
    grep -q "start_es" /proc/mounts || break
    umount -l /usr/bin/start_es.sh 2>/dev/null || true
    umount -l "$THEME_PATH/scripts/start_es_rgds.sh" 2>/dev/null || true
done
say "launcher, volume and LED back to ROCKNIX defaults"

# ES settings: theme, volume popup, hidden systems, 3DS tab
if [ -f "$TOOL" ]; then
    python3 "$TOOL" es-settings --undo
    python3 "$TOOL" visibility --undo
    python3 "$TOOL" systems --undo --original "$ORIGINAL_DIR/es_systems.cfg"
    say "ES: system-theme selected, volume popup on, hidden systems restored"
fi

# sway layout and notifications
[ -f "$ORIGINAL_DIR/sway-config" ] && cp -p "$ORIGINAL_DIR/sway-config" /storage/.config/sway/config
if [ -f "$ORIGINAL_DIR/mako-config" ]; then
    cp -p "$ORIGINAL_DIR/mako-config" /storage/.config/mako/config
elif [ -e "$ORIGINAL_DIR/no-mako-config" ]; then
    rm -f /storage/.config/mako/config
fi
rm -f /storage/.local/share/fonts/FOT-RodinNTLG-Pro-DB.otf
say "sway and notifications restored"

if [ "$PURGE" = 1 ]; then
    rm -rf "$THEME_PATH" "$STATE_DIR"
    say "theme folder and backups deleted"
fi

systemctl daemon-reload
systemctl restart input.service batteryledstatus.service 2>/dev/null || true
command -v makoctl >/dev/null 2>&1 && { makoctl reload >/dev/null 2>&1 || true; }
systemctl restart sway 2>/dev/null || systemctl restart essway
say "done"
