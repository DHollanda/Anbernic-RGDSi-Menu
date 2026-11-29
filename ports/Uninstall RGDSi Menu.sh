#!/bin/bash
# Anbernic RGDSi Menu - uninstalls from the EmulationStation "Ports" list. Back to the ROCKNIX menu.
S=/storage/.config/emulationstation/themes/dii-ess-aye/scripts/uninstall_rgds.sh
[ -f "$S" ] || exit 1
cp "$S" /tmp/rgdsi-uninstall.sh
systemd-run --unit="rgdsi-uninstall-$(date +%s)" --collect /bin/bash /tmp/rgdsi-uninstall.sh
