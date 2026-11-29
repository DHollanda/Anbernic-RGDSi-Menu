#!/bin/bash
# Anbernic RGDSi Menu - applies the theme and its system changes on ROCKNIX (Anbernic RG DS).
# Idempotent: run it again after a ROCKNIX update. install.sh calls it after copying the theme.
#
#   enable_theme_rgds.sh [--name NAME] [--keep-3ds-extensions] [--no-restart] [--force]
set -euo pipefail

THEME_PATH="/storage/.config/emulationstation/themes/dii-ess-aye"
ES_DIR="/storage/.config/emulationstation"
SWAY_CONFIG="/storage/.config/sway/config"
MAKO_CONFIG="/storage/.config/mako/config"
FONT_DIR="/storage/.local/share/fonts"
SYSTEMD_DIR="/storage/.config/system.d"
STATE_DIR="/storage/.config/rgdsi-menu"
ORIGINAL_DIR="$STATE_DIR/original"            # first state seen, used by the uninstaller
BACKUP_DIR="$STATE_DIR/backup-$(date +%Y%m%d-%H%M%S)"
TOOL="$THEME_PATH/tools/rgdsi_config.py"
DROPIN="rgdsi-menu.conf"

NAME="" KEEP_3DS=0 RESTART=1 FORCE=0
while [ $# -gt 0 ]; do
    case "$1" in
        --name) NAME="${2:-}"; shift ;;
        --keep-3ds-extensions) KEEP_3DS=1 ;;
        --no-restart) RESTART=0 ;;
        --force) FORCE=1 ;;
        *) echo "Unknown option: $1" >&2; exit 1 ;;
    esac
    shift
done

say() { printf '[RGDSi] %s\n' "$*"; }
die() { printf '[RGDSi] ERROR: %s\n' "$*" >&2; exit 1; }

# ------------------------------------------------------------------ checks
MODEL="$(tr -d '\0' < /sys/firmware/devicetree/base/model 2>/dev/null || true)"
grep -q '^OS_NAME="ROCKNIX"' /etc/os-release 2>/dev/null || [ "$FORCE" = 1 ] || die "this is not ROCKNIX (use --force to try anyway)"
case "$MODEL" in *"RG DS"*) ;; *) [ "$FORCE" = 1 ] || die "this is not an Anbernic RG DS ($MODEL); use --force to try anyway" ;; esac
[ -f "$THEME_PATH/theme.xml" ] || die "theme not found in $THEME_PATH (run install.sh)"
[ -f "$ES_DIR/es_settings.cfg" ] && [ -f "$SWAY_CONFIG" ] || die "ROCKNIX ES settings or sway config not found; start the device once first"
for tool in python3 swaymsg mpv socat paplay pactl jq; do
    command -v "$tool" >/dev/null 2>&1 || say "warning: '$tool' not found; part of the theme may not work"
done

# ------------------------------------------------------------------ backups
mkdir -p "$STATE_DIR" "$ORIGINAL_DIR" "$BACKUP_DIR"
# Devices that ran an earlier build of this theme: its first backups hold the real ROCKNIX files.
if [ ! -e "$ORIGINAL_DIR/sway-config" ]; then
    for legacy in /storage/.config/dii-ess-aye-backup-[0-9]*-[0-9]*; do
        [ -d "$legacy" ] || continue
        for f in sway-config mako-config; do
            if [ ! -e "$ORIGINAL_DIR/$f" ] && [ -f "$legacy/$f" ]; then cp -p "$legacy/$f" "$ORIGINAL_DIR/$f"; fi
        done
    done
    if [ -f "$ES_DIR/es_systems.cfg.rgds-backup" ] && [ ! -e "$ORIGINAL_DIR/es_systems.cfg" ]; then
        cp -p "$ES_DIR/es_systems.cfg.rgds-backup" "$ORIGINAL_DIR/es_systems.cfg"
    fi
fi
backup() {  # backup <file> <name>
    [ -f "$1" ] || return 0
    [ -e "$ORIGINAL_DIR/$2" ] || cp -p "$1" "$ORIGINAL_DIR/$2"
    cp -p "$1" "$BACKUP_DIR/$2"
}
backup "$ES_DIR/es_settings.cfg" es_settings.cfg
backup "$ES_DIR/es_systems.cfg"  es_systems.cfg
backup "$SWAY_CONFIG"            sway-config
backup "$MAKO_CONFIG"            mako-config
[ -e "$ORIGINAL_DIR/mako-config" ] || [ -f "$MAKO_CONFIG" ] || touch "$ORIGINAL_DIR/no-mako-config"
for unit in essway input batteryledstatus; do
    for f in "$SYSTEMD_DIR/$unit.service.d"/*.conf; do
        [ -f "$f" ] && backup "$f" "$unit.service.d-$(basename "$f")"
    done
done
say "backup: $BACKUP_DIR"

# ------------------------------------------------------------------ old versions of this theme
# Earlier builds bind-mounted the launcher over /usr/bin/start_es.sh (lost on reboot, and stacked
# up every time the script ran). The launcher is now set through a systemd drop-in instead.
for _ in $(seq 1 2000); do
    grep -q "start_es" /proc/mounts || break
    umount -l /usr/bin/start_es.sh 2>/dev/null || true
    umount -l "$THEME_PATH/scripts/start_es_rgds.sh" 2>/dev/null || true
done
# Drop-ins written as override.conf by earlier builds are replaced by rgdsi-menu.conf.
grep -qs "dii-ess-aye" "$SYSTEMD_DIR/input.service.d/override.conf" && rm -f "$SYSTEMD_DIR/input.service.d/override.conf"
grep -qs "THRESHOLD_CRITICAL=15" "$SYSTEMD_DIR/batteryledstatus.service.d/override.conf" \
    && [ "$(grep -c . "$SYSTEMD_DIR/batteryledstatus.service.d/override.conf")" -le 4 ] \
    && rm -f "$SYSTEMD_DIR/batteryledstatus.service.d/override.conf"

chmod +x "$THEME_PATH"/scripts/*.sh "$THEME_PATH"/scripts/*.py "$TOOL" 2>/dev/null || true

# ------------------------------------------------------------------ launcher (boot animation, sounds, fade, cores)
mkdir -p "$SYSTEMD_DIR/essway.service.d"
cat > "$SYSTEMD_DIR/essway.service.d/$DROPIN" <<EOF
# Anbernic RGDSi Menu: DSi launcher instead of /usr/bin/start_es.sh
[Service]
ExecStart=
ExecStart=$THEME_PATH/scripts/start_es_rgds.sh
EOF
say "launcher: essway uses the RGDSi launcher"

# ------------------------------------------------------------------ fast volume + DSi volume card
mkdir -p "$SYSTEMD_DIR/input.service.d"
if python3 "$TOOL" input-sense /usr/bin/input_sense "$THEME_PATH/scripts/input_sense_rgds.sh" "$THEME_PATH/scripts/dsi_volume_notify.sh"; then
    cat > "$SYSTEMD_DIR/input.service.d/$DROPIN" <<EOF
# Anbernic RGDSi Menu: fast volume buttons and DSi volume card
[Service]
ExecStart=
ExecStart=$THEME_PATH/scripts/input_sense_rgds.sh
EOF
    say "volume: fast repeat + DSi volume card"
else
    rm -f "$SYSTEMD_DIR/input.service.d/$DROPIN"
fi

# ------------------------------------------------------------------ battery LED
# Based on ROCKNIX's battery_led_status (charging still on the amber LED). The upper LED turns red
# at 20%, blinks at 15%, faster at 10%, faster still at 5% and stays red at 2%; checked every 0.25 s.
mkdir -p "$SYSTEMD_DIR/batteryledstatus.service.d"
cat > "$SYSTEMD_DIR/batteryledstatus.service.d/$DROPIN" <<EOF
# Anbernic RGDSi Menu: battery LED (red 20%, blinking 15% / 10% / 5%, steady red 2%)
[Service]
ExecStart=
ExecStart=$THEME_PATH/scripts/battery_led_rgds.sh
EOF
say "LED: red at 20%, blinking from 15% (faster at 10% and 5%), steady red at 2%"

# ------------------------------------------------------------------ notifications and font
mkdir -p "$FONT_DIR" "$(dirname "$MAKO_CONFIG")"
cp -p "$THEME_PATH/assets/fonts/dsi_font.otf" "$FONT_DIR/FOT-RodinNTLG-Pro-DB.otf"
cp -p "$THEME_PATH/assets/mako/config" "$MAKO_CONFIG"

# ------------------------------------------------------------------ both screens, ES settings, 3DS tab
python3 "$TOOL" sway "$SWAY_CONFIG"
python3 "$TOOL" es-settings
if [ "$KEEP_3DS" = 0 ]; then python3 "$TOOL" systems; fi
python3 "$TOOL" visibility
say "ES: theme selected, ES volume popup and full-screen menu off, empty systems hidden (3DS kept)"

# ------------------------------------------------------------------ profile name
[ -n "$NAME" ] && printf '%s\n' "$NAME" > "$STATE_DIR/name"
if [ -f "$STATE_DIR/name" ]; then
    python3 "$TOOL" name "$THEME_PATH/theme-rgds.xml" "$(head -n1 "$STATE_DIR/name")"
    say "name: $(head -n1 "$STATE_DIR/name")"
fi

# ------------------------------------------------------------------ apply
systemctl daemon-reload
systemctl restart input.service batteryledstatus.service 2>/dev/null || true
command -v makoctl >/dev/null 2>&1 && { makoctl reload >/dev/null 2>&1 || true; }
if [ "$RESTART" = 1 ]; then
    rm -f /tmp/rgds-startup-shown   # show the boot animation now
    systemctl restart essway
    say "done - the menu is restarting"
else
    say "done - restart the device (or: systemctl restart essway) to see it"
fi
