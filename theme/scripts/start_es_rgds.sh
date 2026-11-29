#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2024 ROCKNIX (https://github.com/ROCKNIX)

### Same setup as ROCKNIX's start_es.sh. This file replaces it through
### /storage/.config/system.d/essway.service.d/rgdsi-menu.conf (installed by install.sh).
. /usr/bin/es_settings

DSI_STARTUP_SOUND=/storage/.config/emulationstation/themes/dii-ess-aye/assets/sounds/originals/startup.wav

# ROCKNIX's runemu.sh points RetroArch at /tmp/cores, but on this installation
# that directory is empty. Populate it with links to the shipped cores before
# EmulationStation can launch a game; no ROM or core files are moved/copied.
mkdir -p /tmp/cores
for core in /usr/lib/libretro/*_libretro.so; do
    [ -e "$core" ] || continue
    ln -sfn "$core" "/tmp/cores/${core##*/}"
done

# ROCKNIX rewrites /storage/.config/sway/config at every boot (autostart/common/111-sway-init),
# dropping the dual-screen rules. Put them back and reload sway before ES opens its window.
SWAY_CONFIG=/storage/.config/sway/config
SWAY_SUM=$(md5sum "$SWAY_CONFIG" 2>/dev/null)
python3 /storage/.config/emulationstation/themes/dii-ess-aye/tools/rgdsi_config.py sway "$SWAY_CONFIG" >/dev/null 2>&1
[ "$SWAY_SUM" = "$(md5sum "$SWAY_CONFIG" 2>/dev/null)" ] || swaymsg reload >/dev/null 2>&1 || true

# ES renders one 1920px-wide canvas across the two adjacent 640px outputs.
# Keep its launcher on workspace 1 (DSI-2) so the canvas spans both panels.
swaymsg workspace 1 >/dev/null 2>&1 || true

THEME_XML=/storage/.config/emulationstation/themes/dii-ess-aye/theme-rgds.xml
THEME_DIR=/storage/.config/emulationstation/themes/dii-ess-aye
python3 /storage/.config/emulationstation/themes/dii-ess-aye/scripts/update_rgds_date.py "$THEME_XML"
# Hide systems without games (the 3DS tab stays visible even when empty); systems hidden by hand stay hidden.
# Runs during the boot animation; ES only starts after it finishes (max 10 s).
alive() {  # running and not a zombie
    local state
    state=$(awk '{print $3}' "/proc/$1/stat" 2>/dev/null)
    [ -n "$state" ] && [ "$state" != "Z" ]
}
python3 "$THEME_DIR/tools/rgdsi_config.py" visibility >/dev/null 2>&1 &
VISIBILITY_PID=$!

# sem animacao (ES reiniciado depois do boot): som normal; no boot ele toca junto da animacao
if [ -e /tmp/rgds-startup-shown ] && [ -f "${DSI_STARTUP_SOUND}" ] && command -v paplay >/dev/null 2>&1; then
    paplay "${DSI_STARTUP_SOUND}" >/dev/null 2>&1 &
fi

# Boot animation (Claude): both panels fade in from black, hold 2 s and fade out
# (startup_*_anim.png = APNG 0.5 s + 2 s + 0.5 s). Both mpv start paused and are
# un-paused together once both windows exist, so the two screens stay in sync.
STARTUP_SHOWN=/tmp/rgds-startup-shown
SPLASH="$THEME_DIR/assets/images/splash"
if [ ! -e "$STARTUP_SHOWN" ] && command -v mpv >/dev/null 2>&1 \
    && [ -f "$SPLASH/startup_top_anim.png" ] && [ -f "$SPLASH/startup_bottom_anim.png" ]; then
    touch "$STARTUP_SHOWN"
    splash_window() {  # wait (max ~3 s) until a window with app_id $1 exists
        for _ in $(seq 1 60); do
            swaymsg -t get_tree 2>/dev/null | grep -q "\"app_id\": \"$1\"" && return 0
            sleep 0.05
        done
        return 1
    }
    MPV_OPTS="--no-terminal --no-audio --vo=wlshm --fullscreen --pause --keep-open=no --loop-file=no --cursor-autohide=always --no-osc --osd-level=0"
    swaymsg workspace 1 >/dev/null 2>&1
    mpv $MPV_OPTS --wayland-app-id=rgds-splash-top --input-ipc-server=/tmp/rgds-splash-top.sock \
        "$SPLASH/startup_top_anim.png" >/dev/null 2>&1 &
    STARTUP_TOP_PID=$!
    splash_window rgds-splash-top
    swaymsg workspace 2 >/dev/null 2>&1
    mpv $MPV_OPTS --wayland-app-id=rgds-splash-bottom --input-ipc-server=/tmp/rgds-splash-bottom.sock \
        "$SPLASH/startup_bottom_anim.png" >/dev/null 2>&1 &
    STARTUP_BOTTOM_PID=$!
    splash_window rgds-splash-bottom
    splash_unpause() {  # retry: the IPC socket can appear a little after the window
        for _ in $(seq 1 20); do
            echo '{"command":["set_property","pause",false]}' \
                | timeout 1 socat - "UNIX-CONNECT:/tmp/rgds-splash-$1.sock" 2>/dev/null | grep -q success && return 0
            sleep 0.05
        done
        return 1
    }
    splash_unpause top & splash_unpause bottom &
    if [ -f "${DSI_STARTUP_SOUND}" ] && command -v paplay >/dev/null 2>&1; then
        paplay "${DSI_STARTUP_SOUND}" >/dev/null 2>&1 &
    fi
    STARTUP_SOUND_DONE=1
    # The animation lasts 3 s. Never block the menu on it: after 6 s the players are killed,
    # and they are not wait()ed for (a stuck mpv once left a zombie that held the boot forever).
    for _ in $(seq 1 60); do
        alive "$STARTUP_TOP_PID" || alive "$STARTUP_BOTTOM_PID" || break
        sleep 0.1
    done
    kill -9 "$STARTUP_TOP_PID" "$STARTUP_BOTTOM_PID" 2>/dev/null || true
    rm -f /tmp/rgds-splash-top.sock /tmp/rgds-splash-bottom.sock
    swaymsg workspace 1 >/dev/null 2>&1
fi

for _ in $(seq 1 100); do alive "$VISIBILITY_PID" || break; sleep 0.1; done

# Claude: botoes do controle chegam ao ES mesmo sem foco do sway (nao remover).
export SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1

# Claude: fade-in do menu (o sway abre a janela do ES com opacity 0; aqui sobe ate 1).
(
    for _ in $(seq 1 2400); do  # up to 2 min: ES can take long to start on a slow card
        swaymsg -t get_tree 2>/dev/null | grep -q "\"app_id\": \"emulationstation\"" && break
        sleep 0.05
    done
    sleep 0.25
    for o in 0.06 0.12 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.88 0.95; do
        swaymsg "[app_id=\"emulationstation\"] opacity $o" >/dev/null 2>&1
        sleep 0.035
    done
    swaymsg "[app_id=\"emulationstation\"] opacity 1" >/dev/null 2>&1
) &

emulationstation --log-path /var/log --no-splash --resolution 1920 480
