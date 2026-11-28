from pathlib import Path
import xml.etree.ElementTree as ET

root_dir = Path(__file__).resolve().parents[1]
source = root_dir.parent / "dii-ess-aye-main" / "theme-rgds.xml"
target = root_dir / "theme-rgds.xml"
tree = ET.parse(source)
root = tree.getroot()
root.set("defaultView", "system")


def view(name):
    return next(node for node in root.findall("view") if node.get("name") == name)


def find(parent, tag, name):
    return next(node for node in parent.iter(tag) if node.get("name") == name)


def set_value(parent, tag, value):
    node = parent.find(tag)
    if node is None:
        node = ET.SubElement(parent, tag)
    node.text = value


common = view("system, gamecarousel")
logo = find(view("system"), "image", "distro_logo")
set_value(logo, "maxSize", "0.3333 0.95")

# ROCKNIX's live ClockComponent only emits HH:MM and ignores a theme format
# field. The date label is filled from the system date by update_rgds_date.py at
# menu startup; it remains current for the session without adding an OSD layer.
date = ET.Element("text", {"name": "e_rgds_date", "extra": "true"})
for tag, value in (
    ("text", "DD/MM"), ("pos", "0.145 0.0167"), ("size", "0.055 0.05"),
    ("fontPath", "${themePath}/assets/fonts/dsi_font.otf"),
    ("fontSize", "0.029"), ("color", "444444FF"), ("alignment", "center"),
    ("zIndex", "20"),
):
    set_value(date, tag, value)
common.insert(1, date)

# Give the clock and battery separate, compact top-right positions.
shared = find(common, "stackpanel", "system-indicators-left,system-indicators-right")
common.remove(shared)
left_panel = find(common, "stackpanel", "system-indicators-left")
right_panel = find(common, "stackpanel", "system-indicators-right")
for node, values in (
    (left_panel, (("w", "0.045"), ("h", "0.05625"), ("pos", "0.205 0.0167"))),
    (right_panel, (("w", "0.035"), ("h", "0.05625"), ("pos", "0.255 0.0167"), ("separator", "0"))),
):
    for tag, value in values:
        set_value(node, tag, value)

for tag, name in (("clock", "system-clock"), ("batteryText", "system-battery-text"), ("networkIcon", "system-network-icon")):
    node = find(common, tag, name)
    parent = next(p for p in common.iter("stackpanel") if node in list(p))
    parent.remove(node)

# Keep the live ROCKNIX clock (its system-indicator component refreshes every
# minute) and place it in the DSi status row. A normal datetime metadata element
# does not represent the current system clock on this EmulationStation build.
clock = ET.SubElement(left_panel, "clock", {"name": "system-clock"})
for tag, value in (
    ("fontPath", "${themePath}/assets/fonts/dsi_font.otf"),
    ("fontSize", "0.029"), ("color", "444444FF"),
    ("lineSpacing", "1"),
):
    set_value(clock, tag, value)

# Recreate only the live battery icon in the compact right-hand stack.
old_battery = find(common, "batteryIcon", "system-battery-icon")
old_battery_parent = next(p for p in common.iter("stackpanel") if old_battery in list(p))
old_battery_parent.remove(old_battery)
right_battery = ET.SubElement(right_panel, "batteryIcon", {"name": "system-battery-icon"})
set_value(right_battery, "maxSize", "1 1")
for state, filename in (
    ("full", "battery_icon_100.svg"), ("at75", "battery_icon_75.svg"),
    ("at50", "battery_icon_50.svg"), ("at25", "battery_icon_25.svg"),
    ("empty", "battery_icon_0.svg"), ("incharge", "battery_icon_charging.svg"),
):
    set_value(right_battery, state, "${themePath}/assets/images/common/" + filename)

# Volume glyph and owner label sit to the right of battery, as requested.
volume = ET.Element("image", {"name": "e_rgds_volume", "extra": "true"})
for tag, value in (
    ("path", "${themePath}/assets/images/common/volume.svg"),
    ("pos", "0.293 0.018"), ("size", "0.015 0.038"), ("zIndex", "21"),
):
    set_value(volume, tag, value)
common.insert(list(common).index(right_panel) + 1, volume)
user = ET.Element("text", {"name": "e_rgds_user", "extra": "true"})
for tag, value in (
    ("text", "Dan"), ("pos", "0.311 0.0167"), ("size", "0.02 0.05"),
    ("fontPath", "${themePath}/assets/fonts/dsi_font.otf"), ("fontSize", "0.029"),
    ("color", "444444FF"), ("alignment", "left"), ("zIndex", "21"),
):
    set_value(user, tag, value)
common.insert(list(common).index(volume) + 1, user)

# ROCKNIX's native clock does not expose a format property and always inserts a
# colon. This tiny background patch hides the colon so the live clock reads
# HH MM, matching the requested DSi status style.
clock_mask = ET.Element("image", {"name": "e_rgds_clock_separator_mask", "extra": "true"})
for tag, value in (
    ("path", "${themePath}/assets/images/common/clock_separator_mask.png"),
    ("pos", "0.21823 0.0167"), ("size", "0.003646 0.05625"), ("zIndex", "22"),
):
    set_value(clock_mask, tag, value)
common.insert(list(common).index(user) + 1, clock_mask)

# Hide the system-provided battery percentage in both menu views; the themed
# segmented battery above remains visible and updates at 25% thresholds.
native_battery = ET.Element("batteryIndicator", {"name": "batteryIndicator"})
set_value(native_battery, "visible", "false")
common.insert(1, native_battery)

# Drop the noninteractive tabs and bubble that diverged from the DSi layout.
for tag, name in (
    ("image", "left_tab_image"), ("text", "left_tab_text"),
    ("image", "right_tab_image"), ("text", "right_tab_text"),
    ("image", "text_bubble"),
):
    set_value(find(common, tag, name), "visible", "false")

# Show built-in navigation prompts: transparent help colors made the controls
# appear missing even though EmulationStation's controller map is present.
help_system = find(common, "helpsystem", "help")
set_value(help_system, "textColor", "555555FF")
set_value(help_system, "iconColor", "555555FF")
set_value(help_system, "pos", "0.34 0.96")
set_value(help_system, "fontPath", "${themePath}/assets/fonts/dsi_font.otf")
set_value(help_system, "fontSize", "0.022")

# DSi wording and the bundled DSi system font, instead of the Georgia bitmap
# title from the earlier experimental full-screen mockup.
title = find(view("system"), "text", "systemName")
set_value(title, "text", "Anbernic RGDSi Menu")
set_value(title, "fontPath", "${themePath}/assets/fonts/dsi_font.otf")
set_value(title, "fontSize", "0.046")
set_value(title, "color", "D4D4D4FF")
set_value(title, "pos", "0.5 0.15")

set_value(find(view("system"), "text", "systemInfo"), "visible", "false")

# Use each game's gamelist image metadata when building the game carousel.
games = find(view("gamecarousel"), "gamecarousel", "gamecarousel")
set_value(games, "imageSource", "image")
games.attrib.pop("imageSource", None)
for node in list(games):
    if node.tag == "imageSource" and node.get("if"):
        games.remove(node)
game_label = find(view("gamecarousel"), "text", "gamecarouselLogoText")
set_value(game_label, "fontPath", "${themePath}/assets/fonts/dsi_font.otf")
set_value(game_label, "fontSize", "0.022")
set_value(game_label, "color", "555555FF")

# Theme sounds are WAV-only in ROCKNIX EmulationStation.
for node in root.iter("scrollSound"):
    node.text = "${themePath}/assets/sounds/dsi-back.wav"
set_value(find(view("gamecarousel"), "sound", "launch"), "path", "${themePath}/assets/sounds/dsi-decide.wav")

ET.indent(root, space="    ")
tree.write(target, encoding="UTF-8", xml_declaration=True)
