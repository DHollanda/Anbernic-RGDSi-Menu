from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
COMMON = ROOT / "assets" / "images" / "common"
FONT = ROOT / "assets" / "fonts" / "dsi_font.otf"


def dsi_font(size):
    return ImageFont.truetype(str(FONT), size=size)


# DSi-like paper background: nearly white, with the fine horizontal LCD lines
# visible in the reference, but low contrast enough to sit behind the controls.
background = Image.new("RGB", (1920, 480), "#f5f5f5")
draw = ImageDraw.Draw(background)
for y in range(0, 480, 6):
    shade = "#eeeeee" if y % 12 == 0 else "#f0f0f0"
    draw.line((0, y, 1919, y), fill=shade, width=1)
for x in (639, 1279):
    draw.line((x, 0, x, 479), fill="#e2e2e2", width=1)
background.save(COMMON / "background.png", optimize=True)
# ClockComponent hardcodes a colon, so keep its live update while painting over
# only that glyph with the matching background pixels to leave a space.
background.crop((419, 8, 426, 35)).save(COMMON / "clock_separator_mask.png", optimize=True)

# Upper DSi panel art is kept separate so status indicators remain live.
top = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
d = ImageDraw.Draw(top)
d.rounded_rectangle((38, 38, 602, 431), radius=7, fill="#f8f8f8", outline="#cccccc", width=2)
d.rectangle((52, 50, 588, 418), fill="#a7d3ca", outline="#ffffff", width=3)
d.line((55, 54, 585, 54), fill="#c5e5df", width=2)
# Camera glyph.
d.rounded_rectangle((294, 94, 344, 128), radius=5, fill="#77b5aa")
d.rectangle((302, 88, 316, 96), fill="#77b5aa")
d.ellipse((306, 99, 331, 124), fill="#d0e8e3")
d.ellipse((313, 106, 324, 117), fill="#77b5aa")
lines = (
    "Photos will be displayed",
    "on the top screen. If you have",
    "lots of photos, a different one",
    "will be shown every time you",
    "turn the system on.",
)
notice_font = dsi_font(20)
for i, line in enumerate(lines):
    d.text((320, 169 + i * 27), line, font=notice_font, fill="#6fa99e", anchor="mm")

# Camera shortcuts are anchored along the lower edge like the reference.
tag_font = dsi_font(18)
tag_bold = dsi_font(15)
def camera_tag(left, marker):
    x0, x1 = (0, 165) if left else (473, 640)
    d.rounded_rectangle((x0, 449, x1, 477), radius=8, fill="#f4f4f4", outline="#d4d4d4", width=1)
    cx = 11 if left else 629
    d.ellipse((cx - 10, 453, cx + 10, 473), fill="#555555")
    d.text((cx, 463), marker, font=tag_bold, fill="#ffffff", anchor="mm")
    if left:
        d.text((31, 450), "Camera", font=tag_font, fill="#555555")
    else:
        d.text((609, 450), "Camera", font=tag_font, fill="#555555", anchor="ra")

camera_tag(True, "L")
camera_tag(False, "R")
top.save(COMMON / "distro_logo.png", optimize=True)

# Four visible segments correspond to the battery thresholds ROCKNIX supplies.
for percent, filled in ((0, 0), (25, 1), (50, 2), (75, 3), (100, 4)):
    bars = []
    for index in range(4):
        x = 4 + index * 5
        color = "#55a9dc" if index < filled else "#e5e5e5"
        bars.append(f'<rect x="{x}" y="4" width="3" height="8" rx="1" fill="{color}"/>')
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="18" viewBox="0 0 28 18">'
        '<path d="M2 3h20v12H2zM23 6h3v6h-3z" fill="#f8f8f8" stroke="#555" stroke-width="1.5"/>'
        + "".join(bars) + "</svg>"
    )
    (COMMON / f"battery_icon_{percent}.svg").write_text(svg, encoding="utf-8")

# Use the same four segment gauge while charging, with a small bolt to indicate
# power. This replaces the upstream theme's red/orange charging art.
charging_bars = []
for index in range(4):
    x = 4 + index * 5
    charging_bars.append(f'<rect x="{x}" y="4" width="3" height="8" rx="1" fill="#55a9dc"/>')
(COMMON / "battery_icon_charging.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="18" viewBox="0 0 28 18">'
    '<path d="M2 3h20v12H2zM23 6h3v6h-3z" fill="#f8f8f8" stroke="#555" stroke-width="1.5"/>'
    + "".join(charging_bars)
    + '<path d="m16 2-3 5h3l-1 5 4-6h-3l1-4z" fill="#fff" stroke="#555" stroke-width=".65"/>'
    + '</svg>', encoding="utf-8"
)

(COMMON / "volume.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
    '<path fill="#555" d="M3 9v6h4l5 4V5L7 9H3z"/>'
    '<path fill="none" stroke="#555" stroke-width="2" stroke-linecap="round" d="M15 9a4 4 0 0 1 0 6m2-9a8 8 0 0 1 0 12"/>'
    '</svg>', encoding="utf-8"
)

# The original selected tile has a cyan edge. Preserve its blue fill and label,
# but recolor the bright cyan rim to the white plastic used in the reference.
base_slot = ROOT.parent / "dii-ess-aye-main" / "assets" / "images" / "common" / "start_window.png"
slot = Image.open(base_slot).convert("RGBA")
pixels = slot.load()
for y in range(slot.height):
    for x in range(slot.width):
        r, g, b, a = pixels[x, y]
        if a and b - r > 55 and b - g > 20:
            pixels[x, y] = (248, 248, 248, a) if (r + g + b) > 430 else (191, 209, 216, a)
slot.save(COMMON / "start_window.png", optimize=True)
