from pathlib import Path
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
source = root / "tools" / "theme-rgds.upstream.xml"
target = root / "theme-rgds.xml"
theme = ET.parse(source).getroot()
theme.set("defaultView", "system")


def find(view_name, tag, name):
    view = next(v for v in theme.findall("view") if v.get("name") == view_name)
    return next(e for e in view.iter(tag) if e.get("name") == name)


def set_child(node, tag, value):
    child = node.find(tag)
    if child is None:
        child = ET.SubElement(node, tag)
    child.text = value


def hide(node):
    set_child(node, "visible", "false")

# Shared screen art and live status.
common = next(v for v in theme.findall("view") if v.get("name") == "system, gamecarousel")
background = next(e for e in common.findall("image") if e.get("name") == "background")
background.find("path").text = "${themePath}/assets/images/common/background.png"
dt = ET.Element("datetime", {"name": "rgdsi_datetime", "extra": "true"})
for tag, value in (("pos", "0.215 0.052"), ("origin", "0.5 0.5"), ("size", "0.105 0.06"), ("format", "%m/%d %H:%M"), ("fontPath", "${themePath}/assets/fonts/dsi_font.otf"), ("fontSize", "0.029"), ("color", "444444FF"), ("alignment", "center"), ("zIndex", "20")):
    set_child(dt, tag, value)
common.insert(list(common).index(background) + 1, dt)

# Replace the old left clock and extra status labels; keep the dynamic battery icon.
hide(find("system, gamecarousel", "clock", "system-clock"))
hide(find("system, gamecarousel", "batteryText", "system-battery-text"))
hide(find("system, gamecarousel", "networkIcon", "system-network-icon"))
for tag, name in (("image", "left_tab_image"), ("text", "left_tab_text"), ("image", "right_tab_image"), ("text", "right_tab_text"), ("image", "text_bubble"), ("image", "start_window")):
    hide(find("system, gamecarousel", tag, name))

# System screen: fixed DSi menu heading and centered channel row.
system_carousel = find("system", "carousel", "systemcarousel")
for tag, value in (("pos", "0.5 0.45"), ("size", "0.3333 0.30"), ("logoSize", "0.05 0.21")):
    set_child(system_carousel, tag, value)
for tag, name in (("image", "distro_logo"), ("text", "logoText"), ("text", "systemName"), ("text", "systemInfo")):
    hide(find("system", tag, name))
logo = find("system", "image", "logo")
for child in list(logo):
    if child.get("name") == "menu_slot":
        logo.remove(child)

# Game list: preserve the same DSi menu chrome and tile row; no artwork over the photo notice.
for tag, name in (("image", "preview_panel"), ("video", "md_video"), ("text", "systemNameFromGame"), ("text", "md_name"), ("text", "md_description"), ("text", "gamecarouselLogoText")):
    hide(find("gamecarousel", tag, name))
games = find("gamecarousel", "gamecarousel", "gamecarousel")
for tag, value in (("pos", "0.5 0.45"), ("size", "0.3333 0.30"), ("logoSize", "0.05 0.21")):
    set_child(games, tag, value)
game_logo = find("gamecarousel", "image", "gamecarouselLogo")
for child in list(game_logo):
    if child.get("name") == "game_slot":
        game_logo.remove(child)

ET.indent(theme, space="    ")
ET.ElementTree(theme).write(target, encoding="utf-8", xml_declaration=True)
print(target)