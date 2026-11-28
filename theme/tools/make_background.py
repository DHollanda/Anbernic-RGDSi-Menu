from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images" / "common" / "background.png"
S = 3
W, H = 1920, 480
im = Image.new("RGB", (W * S, H * S), "#eeeeee")
d = ImageDraw.Draw(im)

def box(coords):
    return tuple(int(v * S) for v in coords)

def font(path, size):
    return ImageFont.truetype(path, int(size * S))

arial = r"C:\Windows\Fonts\arial.ttf"
arial_bold = r"C:\Windows\Fonts\arialbd.ttf"
georgia_bold = r"C:\Windows\Fonts\georgiab.ttf"

def panel(x0):
    # Light DSi LCD paper with very fine horizontal scan lines.
    d.rectangle(box((x0, 0, x0 + 640, 480)), fill="#f8f8f8")
    for y in range(4, 480, 7):
        d.line((int(x0*S), int(y*S), int((x0+640)*S), int(y*S)), fill="#e8e8e8", width=2)
    d.line((int(x0*S), 0, int((x0+640)*S), 0), fill="#ffffff", width=4)
    d.line((int(x0*S), int(478*S), int((x0+640)*S), int(478*S)), fill="#d7d7d7", width=4)

panel(0)
panel(640)
panel(1280)
# Screen seam on the combined virtual canvas.
d.line((639*S, 0, 639*S, H*S), fill="#cfcfcf", width=3)
d.line((1279*S, 0, 1279*S, H*S), fill="#cfcfcf", width=3)

# Upper screen profile badge.
d.ellipse(box((12, 15, 34, 37)), fill="#d1d1d1", outline="#999999", width=2*S)
d.ellipse(box((19, 18, 27, 26)), fill="#666666")
d.arc(box((16, 24, 30, 37)), start=180, end=360, fill="#666666", width=3*S)
d.text((42*S, 13*S), "User", font=font(arial, 25), fill="#555555")

# DSi photo notice frame and mint screen.
d.rounded_rectangle(box((46, 49, 594, 401)), radius=6*S, fill="#ffffff", outline="#c9c9c9", width=2*S)
d.rectangle(box((57, 60, 583, 390)), fill="#a5d2c9", outline="#ffffff", width=2*S)
d.line((59*S, 64*S, 581*S, 64*S), fill="#b9ded6", width=2*S)
notice = [
    "Photos will be displayed",
    "on the top screen. If you have",
    "lots of photos, a different one",
    "will be shown every time you",
    "turn the system on.",
]
notice_font = font(arial, 23)
for i, line in enumerate(notice):
    d.text((320*S, (165 + i*30)*S), line, font=notice_font, fill="#6fa99e", anchor="mm")

# Camera shortcuts at the lower edge of the upper screen.
cam_font = font(arial, 22)
small_bold = font(arial_bold, 17)
def camera_icon(cx, cy):
    d.rounded_rectangle(box((cx-11, cy-8, cx+12, cy+9)), radius=3*S, fill="#676767")
    d.rectangle(box((cx-5, cy-11, cx+4, cy-7)), fill="#676767")
    d.ellipse(box((cx-5, cy-5, cx+6, cy+6)), fill="#f6f6f6")
    d.ellipse(box((cx-2, cy-2, cx+3, cy+3)), fill="#a7a7a7")
# Left label and L marker.
d.ellipse(box((0, 408, 20, 428)), fill="#585858")
d.text((10*S, 418*S), "L", font=small_bold, fill="#ffffff", anchor="mm")
camera_icon(34, 418)
d.text((51*S, 403*S), "Camera", font=cam_font, fill="#555555")
# Right label and R marker.
d.text((586*S, 403*S), "Camera", font=cam_font, fill="#555555", anchor="ra")
camera_icon(605, 418)
d.ellipse(box((620, 408, 640, 428)), fill="#585858")
d.text((630*S, 418*S), "R", font=small_bold, fill="#ffffff", anchor="mm")

# Lower screen title, matching the light embossed DSi heading.
title_font = font(georgia_bold, 39)
d.text((960*S, 77*S), "Anbernic RGDSi Menu", font=title_font, fill="#d6d6d6", anchor="mm", stroke_width=1*S, stroke_fill="#eeeeee")

# Raised, pale channel buttons. The center position remains the selected item.
def channel_tile(x, selected=False):
    if selected:
        d.rounded_rectangle(box((x-2, 159, x+118, 303)), radius=13*S, fill="#b8ccd4")
        d.rounded_rectangle(box((x-7, 148, x+123, 299)), radius=12*S, fill="#ffffff", outline="#7899a9", width=5*S)
        d.rounded_rectangle(box((x+5, 160, x+111, 266)), radius=7*S, fill="#dcdfe0", outline="#bbc5c9", width=2*S)
        d.line((int((x+1)*S), 282*S, int((x+115)*S), 282*S), fill="#d5e0e5", width=5*S)
    else:
        d.rounded_rectangle(box((x, 160, x+116, 302)), radius=12*S, fill="#d4d4d4")
        d.rounded_rectangle(box((x, 153, x+116, 293)), radius=11*S, fill="#f9f9f9", outline="#c7c7c7", width=2*S)
        d.rounded_rectangle(box((x+11, 164, x+105, 264)), radius=7*S, fill="#dddddd", outline="#c3c3c3", width=2*S)
        d.line((int((x+8)*S), 278*S, int((x+108)*S), 278*S), fill="#ffffff", width=4*S)
for x in (648, 777, 902, 1027, 1156):
    channel_tile(x, selected=(x == 902))

OUT.parent.mkdir(parents=True, exist_ok=True)
im.resize((W, H), Image.Resampling.LANCZOS).save(OUT, optimize=True)
print(OUT)