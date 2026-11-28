#!/bin/bash
set -euo pipefail

THEME_PATH="/storage/.config/emulationstation/themes/dii-ess-aye"
ES_SETTINGS="/storage/.config/emulationstation/es_settings.cfg"
SWAY_CONFIG="/storage/.config/sway/config"
INPUT_OVERRIDE_DIR="/storage/.config/system.d/input.service.d"
MAKO_CONFIG="/storage/.config/mako/config"
FONT_DIR="/storage/.local/share/fonts"

[[ -f "$THEME_PATH/theme.xml" ]] || { echo "Theme not installed at $THEME_PATH" >&2; exit 1; }
[[ -f "$THEME_PATH/scripts/start_es_rgds.sh" ]] || { echo "RG DS launcher is missing" >&2; exit 1; }
[[ -f "$THEME_PATH/scripts/input_sense_rgds.sh" && -f "$THEME_PATH/scripts/dsi_volume_notify.sh" ]] || { echo "RG DS input helpers are missing" >&2; exit 1; }
[[ -f "$THEME_PATH/assets/mako/config" ]] || { echo "DSi notification style is missing" >&2; exit 1; }
[[ -f "$ES_SETTINGS" && -f "$SWAY_CONFIG" ]] || { echo "Rocknix settings or Sway config not found" >&2; exit 1; }

BACKUP_DIR="/storage/.config/dii-ess-aye-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -m 700 "$BACKUP_DIR"
cp -p "$ES_SETTINGS" "$BACKUP_DIR/es_settings.cfg"
cp -p "$SWAY_CONFIG" "$BACKUP_DIR/sway-config"
cp -p /usr/bin/start_es.sh "$BACKUP_DIR/start_es.sh"
[[ ! -f "$MAKO_CONFIG" ]] || cp -p "$MAKO_CONFIG" "$BACKUP_DIR/mako-config"
[[ ! -f "$INPUT_OVERRIDE_DIR/override.conf" ]] || cp -p "$INPUT_OVERRIDE_DIR/override.conf" "$BACKUP_DIR/input-override.conf"

chmod +x "$THEME_PATH/scripts/start_es_rgds.sh"
if ! mountpoint -q /usr/bin/start_es.sh >/dev/null 2>&1; then
    mount --bind "$THEME_PATH/scripts/start_es_rgds.sh" /usr/bin/start_es.sh
fi

chmod +x "$THEME_PATH/scripts/start_es_rgds.sh" "$THEME_PATH/scripts/input_sense_rgds.sh" "$THEME_PATH/scripts/dsi_volume_notify.sh"
mkdir -p "$INPUT_OVERRIDE_DIR" "$FONT_DIR" /storage/.config/mako
cat > "$INPUT_OVERRIDE_DIR/override.conf" <<EOF
[Service]
ExecStart=
ExecStart=$THEME_PATH/scripts/input_sense_rgds.sh
EOF
cp -p "$THEME_PATH/assets/fonts/dsi_font.otf" "$FONT_DIR/FOT-RodinNTLG-Pro-DB.otf"
cp -p "$THEME_PATH/assets/mako/config" "$MAKO_CONFIG"

python3 - "$SWAY_CONFIG" <<'PY'
import sys
from pathlib import Path

path = Path(sys.argv[1])
lines = path.read_text(encoding="utf-8").splitlines()
result = []
window_rule = 'for_window [app_id="emulationstation"] floating enable, fullscreen disable, resize set width 1920 px height 480 px, move absolute position 0 0, focus, opacity 0'
old_poweroff = 'focus output DSI-2, output DSI-1 power off'
for line in lines:
    stripped = line.strip()
    if stripped == "workspace 1 output DP-1 DSI-2":
        result.append("workspace 1 output DSI-2")
    elif stripped == 'for_window [app_id="emulationstation"] move output DP-1':
        continue
    elif old_poweroff in line:
        continue
    elif stripped.startswith('for_window [app_id="emulationstation"] floating enable'):
        result.append(window_rule)
    else:
        result.append(line)
if "output DSI-1 power on" not in result:
    result.append("output DSI-1 power on")
if window_rule not in result:
    result.append(window_rule)
path.write_text("\n".join(result) + "\n", encoding="utf-8")
PY

python3 - "$ES_SETTINGS" <<'PY'
import re
import sys
from pathlib import Path

path = Path(sys.argv[1])
data = path.read_text(encoding="utf-8")
for name, value in (("ThemeSet", "dii-ess-aye"), ("FullScreenMenu", "false"), ("GameTransitionStyle", "fade"), ("PowerSaverMode", "disabled")):
    pattern = re.compile(r'(<string name="' + re.escape(name) + r'" value=")[^"]*("\s*/>)')
    replacement = r'\g<1>' + value + r'\g<2>'
    if pattern.search(data):
        data = pattern.sub(replacement, data, count=1)
    else:
        data = data.replace("</config>", f'    <string name="{name}" value="{value}" />\n</config>', 1)
path.write_text(data, encoding="utf-8")
PY

systemctl daemon-reload
systemctl restart input.service
if command -v makoctl >/dev/null 2>&1; then
    makoctl reload || true
fi
systemctl restart essway
printf 'Activated Dii-ess-aye with both displays on. Backup: %s\n' "$BACKUP_DIR"
