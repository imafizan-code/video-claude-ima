"""Cover image for TikTok and IG Reels (1080x1920).

Usage: python3 -I make_cover.py MATERIALS_DIR FRAME_PNG OUT_DIR [SHIFT_DOWN_PX]

SHIFT_DOWN_PX moves the photo down (the top is filled with a soft mirror) to free room
for the headline above the face.

Key content sits inside the centre 1080x1440 (3:4) band, which is what the
Instagram profile grid shows; the full 9:16 is what TikTok and the Reels tab show.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beautify import Beautifier  # noqa: E402

M, FRAME, OUT = sys.argv[1:4]
SHIFT = int(sys.argv[4]) if len(sys.argv) > 4 else 0
W, H = 1080, 1920
GRID_Y0 = (H - 1440) // 2          # IG grid crop: y 240..1680
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ORANGE, WHITE, INK, YELLOW = (238, 77, 45), (255, 255, 255), (25, 25, 35), (255, 214, 0)


def font(sz):
    return ImageFont.truetype(FB, sz)


def trim_white(im):
    a = np.array(im.convert("RGBA"))
    ys, xs = np.where((a[..., 3] > 10) & (a[..., :3].min(axis=2) < 245))
    return im.convert("RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def shadowed(im, off=(0, 12), blur=14, alpha=110):
    pad = blur * 3
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, alpha))
    sh.putalpha(Image.eval(im.getchannel("A"), lambda v: v * alpha // 255))
    out.alpha_composite(sh, (pad + off[0], pad + off[1]))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad))
    return out


def paste_c(base, im, cx, cy):
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def pill(text, f, bg, fg, padx=44, h=None, outline=None, tick=False):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = d0.textlength(text, font=f)
    h = h or int(f.size * 1.75)
    extra = h - 16 if tick else 0
    w = int(tw + padx * 2 + extra)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg, outline=outline, width=5 if outline else 0)
    x = padx
    if tick:
        r = (h - 28) // 2
        d.ellipse([padx - 14, h / 2 - r, padx - 14 + 2 * r, h / 2 + r], fill=WHITE)
        d.text((padx - 14 + r, h / 2 + 1), "✓", font=font(int(r * 1.3)), fill=bg, anchor="mm")
        x += extra
    d.text((x + tw / 2, h / 2 + 2), text, font=f, fill=fg, anchor="mm")
    return im


# ---- photo: retouched frame, gentle top/bottom gradients for legibility
photo = np.array(Image.open(FRAME).convert("RGB").resize((W, H)))
if SHIFT:
    top_fill = np.array(Image.fromarray(photo[:SHIFT][::-1]).filter(ImageFilter.GaussianBlur(6)))
    photo = np.concatenate([top_fill, photo[:H - SHIFT]])
photo = Beautifier(os.path.join(M, "models", "face_landmarker.task"))(photo)
img = Image.fromarray(photo).convert("RGBA")
grad = np.zeros((H, W, 4), np.uint8)
y = np.arange(H)[:, None]
top = np.clip(1 - (y - GRID_Y0) / 520, 0, 1) * 150
bot = np.clip((y - 1180) / 500, 0, 1) * 170
grad[..., 3] = np.maximum(top, bot).astype(np.uint8)
img.alpha_composite(Image.fromarray(grad))

# ---- logo
logo = trim_white(Image.open(os.path.join(M, "img", "logo_spay_h.png")))
lw = 270
logo = logo.resize((lw, int(lw * logo.height / logo.width)), Image.LANCZOS)
lp = Image.new("RGBA", (logo.width + 80, logo.height + 44), (0, 0, 0, 0))
ImageDraw.Draw(lp).rounded_rectangle([0, 0, lp.width - 1, lp.height - 1], lp.height // 2, fill=WHITE)
lp.alpha_composite(logo, (40, 22))
paste_c(img, shadowed(lp), W / 2, GRID_Y0 + 95)

# ---- headline
d = ImageDraw.Draw(img)
d.text((W / 2, GRID_Y0 + 245), "Berbaloi ke", font=font(104), fill=WHITE, anchor="mm",
       stroke_width=10, stroke_fill=INK)
head = Image.new("RGBA", (980, 170), (0, 0, 0, 0))
hd = ImageDraw.Draw(head)
hd.rounded_rectangle([0, 0, 979, 169], 44, fill=ORANGE, outline=YELLOW, width=8)
hd.text((490, 88), "ShopeePay App?", font=font(104), fill=WHITE, anchor="mm")
head = head.rotate(-2.5, resample=Image.BICUBIC, expand=True)
paste_c(img, shadowed(head), W / 2, GRID_Y0 + 390)

# ---- the three points, bottom of the grid band
f = font(44)
rows = [("Up to 20K Coins", ORANGE, WHITE),
        ("SPayLater 0% 3 Bulan", YELLOW, INK),
        ("Money+ up to 5% p.a.", ORANGE, WHITE)]
yy = 1330
for txt, bg, fg in rows:
    paste_c(img, shadowed(pill(txt, f, bg, fg, h=86, outline=WHITE, tick=True), blur=10), W / 2, yy)
    yy += 108

# ---- sparkles
def star(cx, cy, r, col):
    pts = [(cx + (r if k % 2 == 0 else r * 0.3) * np.cos(k * np.pi / 4),
            cy + (r if k % 2 == 0 else r * 0.3) * np.sin(k * np.pi / 4)) for k in range(8)]
    d.polygon(pts, fill=col)


d = ImageDraw.Draw(img)
for cx, cy, r in [(95, GRID_Y0 + 200, 30), (995, GRID_Y0 + 230, 24), (130, 1260, 22), (960, 1290, 30),
                  (240, GRID_Y0 + 70, 18), (850, GRID_Y0 + 60, 20)]:
    star(cx, cy, r, YELLOW + (255,))

os.makedirs(OUT, exist_ok=True)
full = img.convert("RGB")
full.save(os.path.join(OUT, "cover_tiktok_igreels_1080x1920.jpg"), quality=95)
full.save(os.path.join(OUT, "cover_tiktok_igreels_1080x1920.png"))
# how it looks on the IG profile grid (3:4 centre crop)
full.crop((0, GRID_Y0, W, GRID_Y0 + 1440)).save(os.path.join(OUT, "cover_ig_grid_preview_1080x1440.jpg"),
                                                quality=95)
print("ok")
