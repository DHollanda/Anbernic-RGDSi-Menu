#!/bin/bash
# Anbernic RGDSi Menu - installs from the EmulationStation "Ports" list (no SSH needed).
# Copy the whole repository folder to the "roms" share (e.g. /storage/roms/Anbernic-RGDSi-Menu)
# and only this file to /storage/roms/ports. The menu restarts by itself when it finishes.
for dir in /storage/roms/Anbernic-RGDSi-Menu* /storage/roms/ports/Anbernic-RGDSi-Menu* /storage/Anbernic-RGDSi-Menu*; do
    if [ -f "$dir/install.sh" ]; then
        RGDSI_DETACHED=1 systemd-run --unit="rgdsi-install-$(date +%s)" --collect --setenv=RGDSI_DETACHED=1 \
            /bin/bash "$dir/install.sh"
        exit 0
    fi
done
command -v mako-notify >/dev/null 2>&1 && mako-notify "RGDSi Menu: folder Anbernic-RGDSi-Menu not found in roms"
sleep 3
exit 1
