#!/usr/bin/env python3
"""Configuration helper for the Anbernic RGDSi Menu (ROCKNIX on the Anbernic RG DS).

Every subcommand is idempotent and edits only what the theme needs, so it can be
run again after a ROCKNIX update without duplicating anything.

    rgdsi_config.py es-settings            theme + DSi behaviour in es_settings.cfg
    rgdsi_config.py es-settings --undo     back to system-theme, ES volume popup on
    rgdsi_config.py systems                3DS tab: name "3DS", only .3ds/.cia (+ .sh if present)
    rgdsi_config.py systems --undo --original <es_systems.cfg>
    rgdsi_config.py visibility             hide empty systems, keep 3DS visible
    rgdsi_config.py visibility --undo      unhide what this tool hid
    rgdsi_config.py sway <config>          one 1920x480 canvas over both screens
    rgdsi_config.py name <theme-rgds.xml> <name>
    rgdsi_config.py input-sense <stock> <output> <notify-script>
"""

from pathlib import Path
import os
import re
import sys
import xml.etree.ElementTree as ET

ES_DIR = Path("/storage/.config/emulationstation")
ES_SETTINGS = ES_DIR / "es_settings.cfg"
ES_SYSTEMS = ES_DIR / "es_systems.cfg"
STATE_DIR = Path("/storage/.config/rgdsi-menu")
AUTO_HIDDEN = STATE_DIR / "auto-hidden-systems.txt"
ALWAYS_VISIBLE = {"3ds", "favorites", "recent", "lastplayed", "all"}


def write_atomic(path, text):
    path = Path(path)
    try:
        if path.read_text(encoding="utf-8") == text:
            return  # unchanged: no write (this runs at every boot; SD writes are slow)
    except OSError:
        pass
    tmp = path.with_name(path.name + ".rgdsi-tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


# ---------------------------------------------------------------- es_settings
def set_es_value(data, kind, name, value):
    """Set <kind name="name" value="..."/>, whatever tag ES used before."""
    pattern = re.compile(r'<(string|bool|int|float)\s+name="' + re.escape(name) + r'"\s+value="[^"]*"\s*/>')
    element = f'<{kind} name="{name}" value="{value}" />'
    if pattern.search(data):
        return pattern.sub(lambda _: element, data, count=1)
    return data.replace("</config>", f"\t{element}\n</config>", 1)


def es_settings(undo=False):
    data = ES_SETTINGS.read_text(encoding="utf-8")
    if undo:
        values = [("string", "ThemeSet", "system-theme"), ("bool", "VolumePopup", "true"),
                  ("string", "ForceSmallScreen", "")]
    else:
        values = [
            ("string", "ThemeSet", "dii-ess-aye"),
            ("string", "FullScreenMenu", "false"),     # menu stays inside the DSi layout
            # 480 px tall = "small screen" for ES: its sliders become 25% of the 1920 px canvas
            # (= the whole 480 px menu) and are drawn over their labels. Off: 15% (288 px).
            ("string", "ForceSmallScreen", "false"),
            ("string", "GameTransitionStyle", "fade"),
            ("string", "PowerSaverMode", "disabled"),  # no wait after the menu is idle
            ("bool", "VolumePopup", "false"),          # ES popup replaced by the DSi volume card
        ]
    for kind, name, value in values:
        data = set_es_value(data, kind, name, value)
    write_atomic(ES_SETTINGS, data)


# ---------------------------------------------------------------- es_systems
def find_system(source, name):
    for match in re.finditer(r"<system>.*?</system>", source, re.DOTALL):
        if re.search(r"<name>\s*" + re.escape(name) + r"\s*</name>", match.group(0)):
            return match
    return None


def systems(undo=False, original=None):
    source = ES_SYSTEMS.read_text(encoding="utf-8")
    match = find_system(source, "3ds")
    if match is None:
        print("rgdsi: 3DS system not found in es_systems.cfg; left unchanged")
        return
    block = match.group(0)
    if undo:
        if not original or not Path(original).is_file():
            return
        old = find_system(Path(original).read_text(encoding="utf-8"), "3ds")
        if old is None:
            return
        new_block = old.group(0)
        # keep .sh launchers placed in 3ds after the install (e.g. native ports)
        cur = re.search(r"<extension>(.*?)</extension>", block, re.DOTALL)
        orig = re.search(r"<extension>(.*?)</extension>", new_block, re.DOTALL)
        if cur and orig and ".sh" in cur.group(1).split() and ".sh" not in orig.group(1).split():
            new_block = new_block.replace(orig.group(0), "<extension>" + orig.group(1).strip() + " .sh</extension>", 1)
    else:
        ext = re.search(r"<extension>(.*?)</extension>", block, re.DOTALL)
        if ext is None:
            print("rgdsi: 3DS extension list not found; left unchanged")
            return
        current = ext.group(1).split()
        wanted = [".3ds", ".cia"] + [e for e in (".sh",) if e in current]  # keep ports/launchers placed in 3ds
        new_block = block.replace(ext.group(0), "<extension>" + " ".join(wanted) + "</extension>", 1)
        new_block = re.sub(r"<fullname>.*?</fullname>", "<fullname>3DS</fullname>", new_block, count=1)
    write_atomic(ES_SYSTEMS, source[: match.start()] + new_block + source[match.end():])


# ---------------------------------------------------------------- visibility
def system_has_games(system):
    exts = {e.lower() for e in (system.findtext("extension") or "").split()}
    for entry in system.findall("path"):
        root = Path((entry.text or "").strip())
        if not root.is_dir():
            continue
        for current, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in {"images", "videos", "manuals", "media"}]
            for f in files:
                if not exts or os.path.splitext(f)[1].lower() in exts:
                    return True
    return False


def visibility(undo=False):
    """Hide systems without games (except 3DS) and remember which ones we hid, so
    systems the user hid by hand stay hidden and ours come back when they get games."""
    data = ES_SETTINGS.read_text(encoding="utf-8")
    m = re.search(r'<string\s+name="HiddenSystems"\s+value="([^"]*)"\s*/>', data)
    hidden = {s for s in (m.group(1) if m else "").split(";") if s}
    ours = set(AUTO_HIDDEN.read_text().split()) if AUTO_HIDDEN.is_file() else set()
    manual = hidden - ours

    if undo:
        new_hidden, new_ours = manual, set()
        data = set_es_value(data, "bool", "LoadEmptySystems", "false")
    else:
        root = ET.parse(ES_SYSTEMS).getroot()
        empty = {
            s.findtext("name", "").strip()
            for s in root.findall("system")
            if s.findtext("name", "").strip() not in ALWAYS_VISIBLE and not system_has_games(s)
        }
        empty.discard("")
        new_ours = empty - manual
        new_hidden = (manual | empty) - {"3ds"}
        data = set_es_value(data, "bool", "LoadEmptySystems", "true")  # lets the empty 3DS tab appear

    data = set_es_value(data, "string", "HiddenSystems", ";".join(sorted(new_hidden)))
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    write_atomic(ES_SETTINGS, data)
    write_atomic(AUTO_HIDDEN, "\n".join(sorted(new_ours)) + "\n")


# ---------------------------------------------------------------- sway
WINDOW_RULE = ('for_window [app_id="emulationstation"] floating enable, fullscreen disable, '
               'resize set width 1920 px height 480 px, move absolute position 0 0, focus, opacity 0')
# DraStic opens one 1280x480 window (both screens side by side). Sway floats it and, without these
# rules, gives it a desktop title bar and drops it in the middle of the screens.
EXTRA_RULES = [
    "default_floating_border none",
    'for_window [app_id="drastic"] border none, resize set width 1280 px height 480 px, move absolute position 0 0, focus',
]


def sway(path):
    path = Path(path)
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s == "workspace 1 output DP-1 DSI-2":
            out.append("workspace 1 output DSI-2")
        elif s == 'for_window [app_id="emulationstation"] move output DP-1':
            continue
        elif "focus output DSI-2, output DSI-1 power off" in line:
            continue  # stock rule turns the bottom screen off in the menu
        elif s.startswith('for_window [app_id="emulationstation"] floating enable'):
            continue  # re-added below in its current form
        elif s in ("# DSi dual-screen theme window placement", "output DSI-1 power on") or s in EXTRA_RULES:
            continue
        else:
            out.append(line)
    while out and not out[-1].strip():
        out.pop()
    out += ["", "# DSi dual-screen theme window placement", WINDOW_RULE, *EXTRA_RULES, "output DSI-1 power on"]
    write_atomic(path, "\n".join(out) + "\n")


# ---------------------------------------------------------------- profile name
def name(theme_xml, value):
    path = Path(theme_xml)
    data = path.read_text(encoding="utf-8")
    safe = (value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))[:10]
    new, count = re.subn(r'(<text name="e_rgds_user"[^>]*>\s*<text>)(.*?)(</text>)',
                         lambda m: m.group(1) + safe + m.group(3), data, count=1, flags=re.DOTALL)
    if count:
        write_atomic(path, new)


# ---------------------------------------------------------------- input_sense
FAST_VOLUME = r'''
### RGDSi Menu: fast volume. pactl directly (the system.cfg lock of set_setting slept 1 s when
### repeats collided), the DSi volume card on every step and audio.volume saved 1 s later.
### The first step of a press is a relative change sent before anything else (one pactl call), so
### the sound changes at once; the real level is read back afterwards for the card and the repeats.
VOL_STATE=/tmp/rgds-volume
fast_volume_done() {  # $1 = level now set: remember it, show the card, save it 1 s later
  echo "${1}" > "${VOL_STATE}"
  @NOTIFY@ "${1}" >/dev/null 2>&1 &
  ( sleep 1; read -r s < "${VOL_STATE}"; [ "${s}" = "${1}" ] && set_setting "audio.volume" "${1}" ) >/dev/null 2>&1 &
}
fast_volume_first() {
  local v out
  case ${1} in
    up)   pactl -- set-sink-volume @DEFAULT_SINK@ +5% >/dev/null 2>&1 ;;
    down) pactl -- set-sink-volume @DEFAULT_SINK@ -5% >/dev/null 2>&1 ;;
  esac
  out=$(pactl get-sink-volume @DEFAULT_SINK@ 2>/dev/null)
  if [[ ${out} =~ ([0-9]+)% ]]; then v=${BASH_REMATCH[1]}; else v=$(get_setting "audio.volume"); fi
  [ -z "${v}" ] && v=50
  if [ "${v}" -gt 100 ]; then
    v=100
    pactl -- set-sink-volume @DEFAULT_SINK@ 100% >/dev/null 2>&1
  fi
  fast_volume_done "${v}"
}
fast_volume() {  # repeats while the button is held: absolute steps from the remembered level
  local v
  { read -r v < "${VOL_STATE}"; } 2>/dev/null
  [ -z "${v}" ] && v=50
  case ${1} in
    up)   v=$(( v + 5 )) ;;
    down) v=$(( v - 5 )) ;;
  esac
  [ "${v}" -lt 0 ] && v=0
  [ "${v}" -gt 100 ] && v=100
  pactl -- set-sink-volume @DEFAULT_SINK@ "${v}%" >/dev/null 2>&1
  fast_volume_done "${v}"
}

'''


def input_sense(stock, output, notify):
    """Build input_sense_rgds.sh from this ROCKNIX's own /usr/bin/input_sense.
    Exit code 2 = the stock script changed and could not be patched (keep stock)."""
    src = Path(stock).read_text(encoding="utf-8")
    data = src
    steps = []
    data, n = re.subn(r"^VOLUME_REPEAT_DELAY=.*$", "VOLUME_REPEAT_DELAY=0.15 # RGDSi Menu", data, count=1, flags=re.M)
    steps.append(n == 1)
    data, n = re.subn(r"^VOLUME_REPEAT_INTERVAL=.*$", "VOLUME_REPEAT_INTERVAL=0.07 # RGDSi Menu", data, count=1, flags=re.M)
    steps.append(n == 1)
    anchor = "### Volume repeat function"
    steps.append(anchor in data)
    data = data.replace(anchor, FAST_VOLUME.replace("@NOTIFY@", notify).lstrip("\n") + anchor, 1)
    data, n = re.subn(r"^([ \t]*)volume \$\{direction\}[ \t]*$", r"\1fast_volume ${direction}", data, flags=re.M)
    steps.append(n >= 2)
    data, n = re.subn(r"^([ \t]*)# Initial volume adjustment\n([ \t]*)fast_volume ",
                      r"\1# Initial volume adjustment\n\2fast_volume_first ", data, count=1, flags=re.M)
    steps.append(n == 1)
    data, n = re.subn(r'^([ \t]*)CUR_VOLUME=\$\(get_setting "audio\.volume"\)\n[ \t]*/usr/bin/mako-notify "Volume: \$\{CUR_VOLUME\}%" -no-es[ \t]*$',
                      r"\1: # RGDSi Menu: the DSi card is shown on every step", data, flags=re.M)
    steps.append(n >= 1)
    if not all(steps):
        print("rgdsi: this ROCKNIX's input_sense is different; fast volume not applied (stock kept)")
        sys.exit(2)
    write_atomic(Path(output), data)
    os.chmod(output, 0o755)


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], argv[1:]
    undo = "--undo" in args
    if cmd == "es-settings":
        es_settings(undo)
    elif cmd == "systems":
        original = args[args.index("--original") + 1] if "--original" in args else None
        systems(undo, original)
    elif cmd == "visibility":
        visibility(undo)
    elif cmd == "sway":
        sway(args[0])
    elif cmd == "name":
        name(args[0], args[1])
    elif cmd == "input-sense":
        input_sense(*args[:3])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
