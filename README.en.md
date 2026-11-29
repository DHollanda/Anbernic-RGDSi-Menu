# Anbernic RGDSi Menu

[Português](README.md) · **English**

A Nintendo DSi-style menu for **ROCKNIX**'s EmulationStation on the **Anbernic RG DS**. The menu spans both screens
(one 1920×480 canvas). The package also brings system tweaks: battery LED, fast volume, boot animation and more.

Based on the community theme [beebono/dii-ess-aye](https://github.com/beebono/dii-ess-aye) (MIT), adapted to the RG DS
by Claude and Codex.

## What changes

**In the menu**
- "Anbernic RGDSi Menu" title in the DSi font; light background with thin lines.
- Top bar with name, date, time (24 h), volume and a 4-segment battery (with a charging icon).
- DSi sounds: back, scroll and select, startup sound and menu music.
- Boot animation fading in sync on both screens, then the menu fades in.
- The **3DS** tab is always visible, even when empty (accepts `.3ds` and `.cia`).

**In the system** (everything is backed up and reverted by the uninstaller)
- **Battery LED** (upper LED, off the charger):

  | Battery | LED |
  |---|---|
  | above 20% | green |
  | 20% to 16% | red |
  | 15% to 11% | red, slow blink |
  | 10% to 6% | red, faster blink |
  | 5% to 3% | red, very fast blink |
  | 2% or less | steady red |

  On the charger it does not blink, and the amber (lower) LED shows charging. The state is read every 0.25 s, so the
  LED reacts as soon as the charger is plugged in or out.
- **Fast volume**: the volume changes as soon as you press + or −, and the buttons repeat faster without stalling. A
  DSi-style volume card shows only in the menu; nothing appears during games.
- **Original UI hidden**:
  - EmulationStation's volume popup and ROCKNIX's "Volume: X%" notice are replaced by the DSi card;
  - EmulationStation's loading screen is replaced by the boot animation;
  - the options menu no longer covers the whole screen, and its sliders (such as the volume ones) are no longer
    drawn over their labels;
  - the bottom screen is no longer turned off in the menu;
  - systems without games are hidden and come back by themselves once they get games (systems you hid by hand stay
    hidden).
- **Menu power saver off**: no wait after the menu has been idle.
- **DraStic (Nintendo DS)** opens across both screens, without a title bar.
- **RetroArch cores**: the boot recreates `/tmp/cores`. Without it, some games went straight back to the menu.

## Requirements

- Anbernic RG DS with ROCKNIX, tested on version `20261001`.
- The device must have been started at least once, so ROCKNIX creates its settings.
- Network (SSH or file share) **or** access to the card to copy the files.

## Installing

Download the repository (**Code → Download ZIP**) and extract it. The folder may be called `Anbernic-RGDSi-Menu` or
`Anbernic-RGDSi-Menu-main`.

### Option A: from the menu, no SSH

1. Copy the whole folder into `roms` (it becomes `/storage/roms/Anbernic-RGDSi-Menu`). You can use ROCKNIX's network
   share (`\\RG-DS-IP\roms` on Windows) or the card.
2. Copy **only** `ports/Install RGDSi Menu.sh` into `roms/ports`.
3. On the RG DS: **Start → Game Settings → Update Gamelists** (or reboot). Then open **Ports → Install RGDSi Menu**.
4. The menu restarts by itself after a few seconds, with the theme.

### Option B: over SSH

```sh
# on the PC (change the IP):
scp -r Anbernic-RGDSi-Menu root@RG-DS-IP:/storage/roms/
# on the RG DS:
ssh root@RG-DS-IP
bash /storage/roms/Anbernic-RGDSi-Menu/install.sh --name "Your name"
```

### Installer options

| Option | What it does |
|---|---|
| `--name NAME` | Name in the top-left corner (up to 10 characters; default `RG DS`). Saved for later installs. |
| `--keep-3ds-extensions` | Does not narrow the 3DS tab's extension list to `.3ds`/`.cia` |
| `--no-restart` | Does not restart the menu when done |
| `--force` | Installs even if it does not detect an RG DS + ROCKNIX (at your own risk) |

The log is at `/storage/.config/rgdsi-menu/install.log`.

### Faster boot (optional, over SSH)

ROCKNIX's U-Boot waits 2 s before loading the system, and the LED only lights after that. This tool sets that wait
to 0 (it changes 1 byte of U-Boot on the card and its sha256 check). The installer does not run it:

```sh
T=/storage/.config/emulationstation/themes/dii-ess-aye/tools
python3 $T/uboot_bootdelay.py check          # only shows the current value
python3 $T/uboot_bootdelay.py set 0 --yes    # writes it; first saves a backup in /storage/.config/rgdsi-menu/
python3 $T/uboot_bootdelay.py restore /storage/.config/rgdsi-menu/uboot-backup-<date>.img   # back to the original
```

It touches the card's boot area: keep a copy of the backup on your PC. If something goes wrong, the device will not
start until the backup is written back from sector 64 of the card. A ROCKNIX update that replaces U-Boot brings the
2 s wait back.

## After a ROCKNIX update

Almost everything lives in `/storage` and survives updates. If something goes back to default (for example the fast
volume, which is built from ROCKNIX's own script), run again:

```sh
bash /storage/.config/emulationstation/themes/dii-ess-aye/scripts/enable_theme_rgds.sh
```

If ROCKNIX's script changes and can't be adjusted, fast volume turns itself off, the stock volume keeps working and the
rest of the theme is not affected.

## Uninstalling

- From the menu: copy `ports/Uninstall RGDSi Menu.sh` into `roms/ports` and open it in **Ports**.
- Over SSH: `bash /storage/roms/Anbernic-RGDSi-Menu/uninstall.sh` (`--purge` also deletes the theme folder and the
  backups).

The uninstaller:
- removes the systemd overrides (launcher, volume, LED);
- brings back `system-theme`, the volume popup and the hidden systems;
- restores the 3DS extension list, the sway config and the notifications as they were before the first install.

## Where things go

| In the repository | On the RG DS |
|---|---|
| `theme/` | `/storage/.config/emulationstation/themes/dii-ess-aye` |
| — (created by the installer) | `/storage/.config/system.d/{essway,input,batteryledstatus}.service.d/rgdsi-menu.conf` |
| — | `/storage/.config/sway/config` ("DSi dual-screen theme window placement" block). ROCKNIX recreates this file at every boot, so the theme's launcher puts the block back before opening the menu. |
| `theme/assets/mako/config` | `/storage/.config/mako/config` |
| — | `/storage/.config/rgdsi-menu/` (backups, `original/`, name, log) |
| `theme/tools/rgdsi_config.py` | edits to `es_settings.cfg`, `es_systems.cfg`, sway and volume |
| `rocknix-config/` | reference only: a copy of the theme author's RG DS settings (not used by the installer) |
| `extras/` | previews, intermediate packages and original sounds used while building it |

## Troubleshooting

- **Menu ignores the buttons**: run `enable_theme_rgds.sh` again. It puts the sway focus rule back.
- **Old theme is back after a reboot**: check that
  `/storage/.config/system.d/essway.service.d/rgdsi-menu.conf` exists.
- **A game opens and goes back to the menu**: see `/var/log/es_launch_stderr.log`. The links in `/tmp/cores` are
  recreated at every boot.

## Credits and licenses

- Base theme: [beebono/dii-ess-aye](https://github.com/beebono/dii-ess-aye), MIT license (`theme/LICENSE`).
- NDS12 font by Caveras: CC BY-NC-SA, **non-commercial use** (`theme/assets/fonts/nds12/`).
- The DSi sounds and font belong to Nintendo and are included for personal use. Do not redistribute commercially.
- System scripts based on ROCKNIX's (GPL-2.0).
