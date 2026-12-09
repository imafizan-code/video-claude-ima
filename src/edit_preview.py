"""Edit preview: ShopeePay "More Value In Every Way" KOL video, from the creator's own
footage, VO, banners and logos (Drive folder), arranged per the brief.

Usage: python3 edit_preview.py MATERIALS_DIR OUT_MP4
MATERIALS_DIR has clip/, vo/, img/ (see README in repo for file names).
"""
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

M = sys.argv[1]
OUT = sys.argv[2]
TMP = os.path.join(os.path.dirname(os.path.abspath(OUT)), "_tmp_edit")
os.makedirs(TMP, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 48000

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fc = {}


def fit_font(text, maxw, start):
    sz = start
    d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while sz > 16 and d0.textlength(text, font=font(sz)) > maxw:
        sz -= 2
    return font(sz)


def font(sz):
    if sz not in _fc:
        _fc[sz] = ImageFont.truetype(FB, sz)
    return _fc[sz]


ORANGE = (238, 77, 45)
WHITE = (255, 255, 255)
INK = (25, 25, 35)
YELLOW = (255, 214, 0)
GREEN = (0, 176, 128)


def clip(n):
    return os.path.join(M, "clip", n)


def vo(n):
    return os.path.join(M, "vo", n)


def img(n):
    return os.path.join(M, "img", n)


# ------------------------------------------------------------------ edit decision list
# video: ("clip", file, ss) | ("image", file) | ("end",)
# audio: ("own",) uses the clip's sound | ("vo", file, ss) starts a VO piece at this cut | None
# subs: list of (rel_start, rel_end, text) relative to where the audio piece starts
# phone-screen box keyframes for IMG_2820 (source time s, x0, y0, x1, y1 in 1080x1920 frame)
PIN_2820 = [(1.85, 860, 980, 1080, 1420), (2.00, 840, 980, 1080, 1420), (2.25, 700, 1000, 1080, 1620),
            (2.50, 620, 1020, 1080, 1620), (2.75, 540, 1000, 1060, 1640), (3.00, 500, 1000, 1040, 1620),
            (3.25, 460, 1000, 980, 1660), (3.50, 460, 1000, 980, 1640), (3.75, 440, 1020, 960, 1660),
            (4.00, 440, 980, 960, 1620), (4.25, 500, 960, 980, 1600), (4.50, 540, 980, 1000, 1620),
            (4.60, 540, 980, 1000, 1620)]

SEGS = [
    # HOOK  (includes the part where she looks up, thinking)
    dict(id="hook", v=("clip", "IMG_2878.mov", 2.0), d=3.3,
         a=("vo", "berbaloi_ke.m4a", 0.0), subs=[(0.0, 2.3, "Berbaloi ke ShopeePay App?")]),
    # SCENE 1  Scan & Pay
    dict(id="s1a", v=("clip", "IMG_2816.mov", 0.2), d=2.0,
         a=("vo", "berbaloiii.m4a", 0.5),
         subs=[(0.1, 1.0, "Berbaloiii!"), (1.0, 3.5, "Scan DuitNow QR kat mana-mana dengan ShopeePay.")]),
    dict(id="s1qr", v=("image", "banner_qr.jpg"), d=1.6, a=None),
    # phone screen blurred while PIN is being entered
    dict(id="s1scan", v=("clip", "IMG_2820.mov", 1.5), d=3.0,
         a=("vo", "tau_tak.m4a", 0.0), blur=PIN_2820,
         subs=[(0.0, 1.0, "Tahu tak?"), (1.0, 3.5, "Setiap DuitNow QR payment korang"),
               (3.5, 5.7, "boleh dapat up to 20K coins,"), (5.7, 8.1, "bersamaan sehingga RM200!")]),
    dict(id="s1rec", v=("clip", "screenrec.mp4", 0.3), d=2.0, a=None, fit=True),
    dict(id="s1coins", v=("image", "banner_coins.jpg"), d=3.1, a=None),
    dict(id="s1show", v=("clip", "IMG_2817.mov", 0.0), d=2.4,
         a=("vo", "coins_kumpul.m4a", 0.0),
         subs=[(0.0, 2.4, "Coins tu boleh kumpul untuk next payment"),
               (2.4, 3.4, "dan redeem rewards."), (3.4, 5.0, "Lebih ganjaran untuk korang!")]),
    dict(id="s1end", v=("clip", "IMG_2830.mov", 0.3), d=2.6, a=None),
    # SCENE 2  SPayLater
    dict(id="s2a", v=("clip", "IMG_2821.mov", 3.0), d=5.8,
         a=("vo", "blum_gaji.m4a", 0.0),
         subs=[(0.0, 1.7, "Kalau belum dapat gaji lagi,"), (1.9, 3.7, "korang boleh bayar dengan SPayLater"),
               (3.7, 5.6, "via ShopeePay App dulu!")]),
    dict(id="s2banner", v=("image", "banner_spl.jpg"), d=3.6, a=("vo", "split_payment.m4a", 0.0, -0.1),
         subs=[(0.0, 3.0, "Split payment kepada 3 bulan dengan 0%,"), (3.0, 4.9, "senang nak manage cash flow,"),
               (4.9, 6.6, "bayaran lebih fleksibel,"), (6.6, 8.3, "atur ikut cara korang.")]),
    dict(id="s2flex1", v=("clip", "IMG_2825.mov", 5.0), d=2.0, a=None),
    dict(id="s2flex2", v=("clip", "IMG_2825.mov", 14.0), d=2.6, a=None),
    # SCENE 3  Money+  (talking head, own audio)
    dict(id="s3a", v=("clip", "IMG_2839.mov", 0.0), d=4.6, a=("own",),
         subs=[(0.0, 2.05, "Korang ingat ShopeePay App untuk payment je?"),
               (2.05, 4.6, "Rupanya ShopeePay App ada Money+!")]),
    dict(id="s3b", v=("clip", "IMG_2843.mov", 0.0), d=3.0, a=("own",),
         subs=[(0.0, 3.0, "Comes with up to 5% p.a.")]),
    dict(id="s3c", v=("clip", "IMG_2844.mov", 0.0), d=3.0, a=("own",),
         subs=[(0.0, 3.0, "Korang boleh access dan withdraw bila-bila masa je!")]),
    # her voice from IMG_2845, but showing the Money+ screen instead of the looking-down shot
    dict(id="s3d", v=("clip", "moneytopup.mp4", 32.0), d=2.1, a=("ext", "IMG_2845.mov", 0.0), fit=True,
         subs=[(0.0, 2.1, "More Convenience!")]),
    # SCENE 4  brand reinforcement
    dict(id="s4", v=("clip", "IMG_2855.mov", 0.0), d=4.3, a=("own",),
         subs=[(0.0, 2.2, "Serius, makin banyak I explore ShopeePay App,"),
               (2.2, 4.3, "makin banyak benefits I jumpa!")]),
    # SCENE 5  CTA
    dict(id="s5", v=("clip", "IMG_2871.mov", 0.0), d=5.7, a=("own",),
         subs=[(0.0, 2.05, "Jadi, korang jangan tunggu lagi!"),
               (2.05, 4.05, "ShopeePay, Lebih Berbaloi untuk Semua."),
               (4.05, 5.7, "Download ShopeePay App sekarang!")]),
    dict(id="end", v=("end",), d=1.8, a=None),
]

t = 0.0
for s in SEGS:
    s["t0"] = t
    t += s["d"]
TOTAL = t
NF = int(round(TOTAL * FPS))
print(f"total {TOTAL:.1f}s")


SID = {s["id"]: i for i, s in enumerate(SEGS)}


def T(name, off=0.0):
    return SEGS[SID[name]]["t0"] + off


def TE(name):
    return T(name) + SEGS[SID[name]]["d"]


OVL = [
    (T("hook"), TE("hook"), "title", ("Berbaloi ke", "ShopeePay App?")),
    (T("s1a", 0.2), TE("s1a"), "tag", "Imbas DuitNow QR di mana-mana dengan ShopeePay."),
    (T("s1end"), TE("s1end"), "big", ("Lebih Ganjaran!", "Lebih ganjaran untuk anda.")),
    (T("s2a", 0.3), TE("s2a"), "logo", "spl"),
    (T("s2flex1"), TE("s2flex2"), "big", ("Lebih Flexible!", "Bayaran lebih fleksibel. Atur ikut cara anda.")),
    (T("s3a", 2.0), TE("s3b"), "banner", "banner_money.jpg"),
    (T("s3c"), TE("s3d"), "big", ("Lebih Senang!", "Nikmati pulangan harian. Lebih senang, diakses bila-bila masa.")),
    (T("s5", 2.0), TE("s5"), "cta", None),
]

# ------------------------------------------------------------------ pass 1: base video
base_parts = []
for i, s in enumerate(SEGS):
    out = os.path.join(TMP, f"seg{i:02d}.mp4")
    n = int(round(s["d"] * FPS))
    v = s["v"]
    if v[0] == "clip":
        if s.get("fit"):
            vf = ("[0:v]fps=30,tpad=stop_mode=clone:stop_duration=2,split[a][b];"
                  "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30[bg];"
                  "[b]scale=-2:1920[fg];[bg][fg]overlay=(W-w)/2:0,format=yuv420p[o]")
        else:
            vf = ("[0:v]fps=30,tpad=stop_mode=clone:stop_duration=2,"
                  "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p[o]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(v[2]), "-i", clip(v[1]),
               "-filter_complex", vf, "-map", "[o]", "-frames:v", str(n), "-an",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", out]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r=30",
               "-frames:v", str(n), "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "veryfast", out]
    if not os.path.exists(out):
        subprocess.run(cmd, check=True)
    base_parts.append(out)
lst = os.path.join(TMP, "list.txt")
with open(lst, "w") as f:
    f.writelines(f"file '{p}'\n" for p in base_parts)

# ------------------------------------------------------------------ audio


def load_audio(path, ss, dur, norm=True):
    af = "loudnorm=I=-15:TP=-1.5:LRA=11," if norm else ""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-t", str(dur), "-i", path,
                          "-af", af + "aresample=48000", "-ac", "1", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


N = int(TOTAL * SR) + SR
voice = np.zeros(N, np.float32)
_starts = []
for s in SEGS:
    a = s.get("a")
    if a:
        _starts.append(s["t0"] + (a[3] if a[0] == "vo" and len(a) > 3 else 0.0))
_starts.append(TOTAL)
SUBS = []
for i, s in enumerate(SEGS):
    a = s.get("a")
    if not a:
        continue
    if a[0] in ("own", "ext"):
        src, ss = (s["v"][1], s["v"][2]) if a[0] == "own" else (a[1], a[2])
        x = load_audio(clip(src), ss, s["d"])
        at = s["t0"]
        # 15 ms fades to avoid clicks at cuts
        fl = int(0.015 * SR)
        x[:fl] *= np.linspace(0, 1, fl)
        x[-fl:] *= np.linspace(1, 0, fl)
    else:
        at = s["t0"] + (a[3] if len(a) > 3 else 0.0)
        nxt = min(x for x in _starts if x > at + 0.01)
        x = load_audio(vo(a[1]), a[2], nxt - at)
        fl = int(0.04 * SR)
        x[-fl:] *= np.linspace(1, 0, fl)
    i0 = int(at * SR)
    x = x[:N - i0]
    voice[i0:i0 + len(x)] += x
    for (r0, r1, txt) in s.get("subs", []):
        SUBS.append((at + r0, at + r1, txt))

# soft music bed (placeholder: KOL can swap with a TikTok sound)
music = np.zeros(N, np.float32)
beat = 60 / 108
chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
for b in range(int(TOTAL / beat) + 1):
    ch = chords[(b // 4) % 4]
    st = int(b * beat * SR)
    L = int(0.9 * SR)
    tt = np.arange(L) / SR
    for m in (ch if b % 2 == 0 else ch[1:]):
        f = 440 * 2 ** ((m - 69) / 12)
        note = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 4)
        e = min(L, N - st)
        if e > 0:
            music[st:st + e] += note[:e] * 0.035
    if b % 2 == 1:  # soft hat
        L2 = int(0.05 * SR)
        e = min(L2, N - st)
        if e > 0:
            music[st:st + e] += np.random.randn(e) * np.exp(-np.arange(e) / SR * 80) * 0.02
env = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same")
duck = 1 - 0.6 * np.clip(env * 10, 0, 1)
mix = voice + music * duck
end_i = int(TOTAL * SR)
mix = mix[:end_i]
fo = int(0.6 * SR)
mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.clip(mix, -0.98, 0.98)
wav_path = os.path.join(TMP, "mix.wav")
with wave.open(wav_path, "w") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((mix * 32767).astype(np.int16).tobytes())

# ------------------------------------------------------------------ graphics helpers


def trim_white(im):
    im = im.convert("RGBA")
    a = np.array(im)
    nonwhite = (a[..., 3] > 10) & (a[..., :3].min(axis=2) < 245)
    ys, xs = np.where(nonwhite)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def white_to_alpha(im):
    a = np.array(im.convert("RGBA")).astype(np.float32)
    lum = a[..., :3].min(axis=2)
    alpha = np.clip((255 - lum) / 40, 0, 1) * (a[..., 3] / 255)
    a[..., 3] = alpha * 255
    return Image.fromarray(a.astype(np.uint8))


LOGO_SPAY_H = trim_white(Image.open(img("logo_spay_h.png")))
LOGO_SPAY_V = trim_white(Image.open(img("logo_spay_v.png")))
LOGO_SPL_H = white_to_alpha(trim_white(Image.open(img("logo_spl_h.png"))))
IMGS = {}


def fit_image(name):
    if name in IMGS:
        return IMGS[name]
    im = Image.open(img(name)).convert("RGB")
    bg = im.resize((W, int(W * im.height / im.width))).resize((W, H)).filter(ImageFilter.GaussianBlur(40))
    IMGS[name] = (im, bg)
    return IMGS[name]


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def back(x):
    x = min(1.0, max(0.0, x))
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def wrap(d, s, f, maxw):
    out, line = [], ""
    for w in s.split():
        tr = (line + " " + w).strip()
        if d.textlength(tr, font=f) <= maxw:
            line = tr
        else:
            out.append(line)
            line = w
    if line:
        out.append(line)
    return out


def paste_scaled(frame, im, cx, cy, scale):
    if scale <= 0.01:
        return
    w2, h2 = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    r = im.resize((w2, h2), Image.LANCZOS)
    frame.alpha_composite(r, (int(cx - w2 / 2), int(cy - h2 / 2)))


def text_panel(lines, f, fill, bg, pad=(36, 22), radius=30, outline=None):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lh = f.size + 14
    tw = max(d0.textlength(l, font=f) for l in lines)
    pw, ph = int(tw + pad[0] * 2), int(lh * len(lines) + pad[1] * 2 - 14)
    im = Image.new("RGBA", (pw + 20, ph + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 16, pw + 10, ph + 16], radius, fill=(0, 0, 0, 90))  # shadow
    d.rounded_rectangle([6, 6, pw + 6, ph + 6], radius, fill=bg, outline=outline, width=6 if outline else 0)
    y = 6 + pad[1]
    for l in lines:
        d.text((6 + pw / 2, y + f.size / 2), l, font=f, fill=fill, anchor="mm")
        y += lh
    return im


_panel_cache = {}


def panel(key, fn):
    if key not in _panel_cache:
        _panel_cache[key] = fn()
    return _panel_cache[key]


def draw_overlay(frame, t, o):
    t0, t1, kind, p = o
    lt = t - t0
    out_k = ease((t1 - t) / 0.2)
    if kind == "title":
        f = font(78)
        im = panel(("title",), lambda: text_panel(list(p), f, ORANGE, WHITE, outline=ORANGE))
        paste_scaled(frame, im, W / 2, 470, back(lt / 0.45) * out_k)
    elif kind == "tag":
        f = font(40)
        d0 = ImageDraw.Draw(frame)
        im = panel(("tag", p), lambda: text_panel(wrap(d0, p, f, 860), f, WHITE, ORANGE + (235,)))
        a = ease(lt / 0.35) * out_k
        paste_scaled(frame, im, W / 2 - (1 - a) * 1100, 300, 1.0)
    elif kind == "big":
        f1, f2 = font(96), font(38)
        d0 = ImageDraw.Draw(frame)
        big = panel(("big1", p[0]), lambda: text_panel([p[0]], f1, WHITE, ORANGE, radius=40, outline=YELLOW))
        small = panel(("big2", p[1]), lambda: text_panel(wrap(d0, p[1], f2, 900), f2, INK, WHITE + (240,)))
        paste_scaled(frame, big, W / 2, 330, back(lt / 0.45) * out_k)
        a = ease((lt - 0.25) / 0.35) * out_k
        if a > 0:
            paste_scaled(frame, small, W / 2, 330 + big.height / 2 + small.height / 2 + 10 + (1 - a) * 60, 1.0)
    elif kind == "logo":
        def mk():
            lg = LOGO_SPL_H.resize((520, int(520 * LOGO_SPL_H.height / LOGO_SPL_H.width)), Image.LANCZOS)
            pil = Image.new("RGBA", (lg.width + 80, lg.height + 50), (0, 0, 0, 0))
            ImageDraw.Draw(pil).rounded_rectangle([0, 0, pil.width - 1, pil.height - 1], 40, fill=WHITE)
            pil.alpha_composite(lg, (40, 25))
            return pil
        im = panel(("logo",), mk)
        paste_scaled(frame, im, W / 2, 300, back(lt / 0.4) * out_k)
    elif kind == "banner":
        def mk():
            b = Image.open(img(p)).convert("RGBA")
            bw = 760
            b = b.resize((bw, int(bw * b.height / b.width)), Image.LANCZOS)
            card = Image.new("RGBA", (bw + 40, b.height + 40), (0, 0, 0, 0))
            ImageDraw.Draw(card).rounded_rectangle([6, 14, bw + 34, b.height + 38], 36, fill=(0, 0, 0, 110))
            mask = Image.new("L", b.size, 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, b.width - 1, b.height - 1], 30, fill=255)
            card.paste(b, (20, 14), mask)
            return card
        im = panel(("banner", p), mk)
        paste_scaled(frame, im, W / 2, 140 + im.height / 2, back(lt / 0.45) * out_k)
    elif kind == "cta":
        def mk():
            cw = 940
            card = Image.new("RGBA", (cw, 430), (0, 0, 0, 0))
            d = ImageDraw.Draw(card)
            d.rounded_rectangle([0, 10, cw - 1, 429], 40, fill=(0, 0, 0, 90))
            d.rounded_rectangle([0, 0, cw - 1, 419], 40, fill=WHITE, outline=ORANGE, width=8)
            lg = LOGO_SPAY_H.resize((300, int(300 * LOGO_SPAY_H.height / LOGO_SPAY_H.width)), Image.LANCZOS)
            card.alpha_composite(lg, (int(cw / 2 - 150), 40))
            d.text((cw / 2, 220), "Lebih Berbaloi untuk Semua.", font=font(52), fill=ORANGE, anchor="mm")
            d.rounded_rectangle([60, 280, cw - 60, 380], 50, fill=ORANGE)
            d.text((cw / 2, 330), "Muat Turun ShopeePay App sekarang!",
                   font=fit_font("Muat Turun ShopeePay App sekarang!", cw - 180, 40), fill=WHITE, anchor="mm")
            return card
        im = panel(("cta",), mk)
        paste_scaled(frame, im, W / 2, 420, back(lt / 0.5) * out_k)


def draw_image_seg(frame, s, lt):
    im, bg = fit_image(s["v"][1])
    frame.paste(bg, (0, 0))
    z = 1.0 + 0.05 * (lt / s["d"])
    w2 = int(W * z)
    h2 = int(w2 * im.height / im.width)
    r = im.resize((w2, h2), Image.BILINEAR)
    frame.paste(r, (int((W - w2) / 2), int((H - h2) / 2)))


def blur_box(frame, keys, ct):
    if ct < keys[0][0] or ct > keys[-1][0]:
        return
    for k0, k1 in zip(keys, keys[1:]):
        if k0[0] <= ct <= k1[0]:
            f = (ct - k0[0]) / (k1[0] - k0[0])
            x0, y0, x1, y1 = [int(a + (b - a) * f) for a, b in zip(k0[1:], k1[1:])]
            break
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    reg = frame.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(28))
    mask = Image.new("L", reg.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, reg.width - 1, reg.height - 1], 40, fill=255)
    frame.paste(reg, (x0, y0), mask.filter(ImageFilter.GaussianBlur(8)))


def draw_end(frame, lt):
    d = ImageDraw.Draw(frame)
    d.rectangle([0, 0, W, H], fill=WHITE)
    a = back(lt / 0.5)
    lg = LOGO_SPAY_V
    paste_scaled(frame, lg, W / 2, 620, a * 380 / lg.width)
    d.text((W / 2, 1010), "Lebih Berbaloi untuk Semua", font=font(62), fill=ORANGE, anchor="mm")
    d.text((W / 2, 1090), "More Value In Every Way", font=font(44), fill=INK, anchor="mm")
    d.rounded_rectangle([60, 1170, W - 60, 1290], 60, fill=ORANGE)
    d.text((W / 2, 1230), "Muat Turun ShopeePay App sekarang!",
           font=fit_font("Muat Turun ShopeePay App sekarang!", W - 200, 46), fill=WHITE, anchor="mm")
    d.text((W / 2, 1380), "@shopeepay.my  |  Link in bio", font=font(36), fill=(90, 90, 90), anchor="mm")


def draw_sub(frame, t):
    cur = [s for s in SUBS if s[0] <= t < s[1]]
    if not cur:
        return
    txt = cur[-1][2]
    d = ImageDraw.Draw(frame)
    f = font(56)
    lines = wrap(d, txt, f, 940)
    y = 1530 - (len(lines) - 1) * 34
    for ln in lines:
        d.text((W / 2, y), ln, font=f, fill=WHITE, anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        y += 70


def draw_draft(frame):
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle([W - 210, 30, W - 30, 82], 14, fill=(0, 0, 0, 140))
    d.text((W - 120, 56), "PREVIEW", font=font(28), fill=YELLOW, anchor="mm")


# ------------------------------------------------------------------ pass 2: composite
dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav_path,
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT],
                       stdin=subprocess.PIPE)
fsz = W * H * 3
for fi in range(NF):
    buf = dec.stdout.read(fsz)
    if len(buf) < fsz:
        buf = b"\0" * fsz
    t = fi / FPS
    frame = Image.frombuffer("RGB", (W, H), buf).convert("RGBA")
    si = max(i for i, s in enumerate(SEGS) if s["t0"] <= t + 1e-6)
    s = SEGS[si]
    lt = t - s["t0"]
    if s.get("blur"):
        blur_box(frame, s["blur"], s["v"][2] + lt)
    if s["v"][0] == "image":
        draw_image_seg(frame, s, lt)
    elif s["v"][0] == "end":
        draw_end(frame, lt)
    for o in OVL:
        if o[0] <= t < o[1]:
            draw_overlay(frame, t, o)
    draw_sub(frame, t)
    draw_draft(frame)
    enc.stdin.write(frame.convert("RGB").tobytes())
    if fi % 300 == 0:
        print(f"{fi}/{NF}", flush=True)
enc.stdin.close()
enc.wait()
dec.kill()
print("done", OUT)
