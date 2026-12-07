"""Cartoon mock-up (storyboard animation) for the ShopeePay
"More Value In Every Way" KOL brief.

Part 1: contoh video KOL (<= 60s) with VO + subtitles + red "WAJIB" callouts.
Part 2: checklist of every mandatory item in the brief.

Usage: python3 make_video.py OUT_DIR
Needs: ffmpeg, Pillow, numpy, gTTS (network access to Google TTS).
"""
import math
import os
import random
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 720, 1280, 24, 24000
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, "tmp")
os.makedirs(TMP, exist_ok=True)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_fc = {}


def font(size, bold=True):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if bold else FR, size)
    return _fc[k]


ORANGE = (238, 77, 45)
ORANGE2 = (255, 140, 60)
RED = (214, 24, 40)
WHITE = (255, 255, 255)
INK = (35, 30, 45)
SKIN = (241, 194, 150)
TEAL = (30, 150, 160)
YELLOW = (255, 205, 40)
GREEN = (40, 170, 90)
PURPLE = (110, 70, 200)

# ---------------------------------------------------------------- scenes
# tts = what the robot voice reads (phonetic), sub = subtitle on screen
SCENES = [
    dict(kind="hook", head="HOOK", title="Hook (wajib ikut ayat ni)",
         tts="Berbaloi ke ShopeePay App? Jom kita tengok!",
         sub="Berbaloi ke ShopeePay App? Jom kita tengok!",
         calls=["Hook WAJIB: \"Berbaloi ke ShopeePay App?\"",
                "Mula dengan KOL ragu-ragu / tertanya",
                "Shoot: KOL tengah shopping di kedai"]),
    dict(kind="scan", head="SCENE 1", title="Scan & Pay - More Rewards",
         tts="Berbaloiii! Imbas DuitNow QR di mana-mana dengan ShopeePay. "
             "Setiap DuitNow QR payment, korang boleh dapat sehingga dua puluh ribu coins, "
             "bersamaan sehingga RM dua ratus! Kumpul dan redeem rewards. Lebih ganjaran untuk anda!",
         sub="Berbaloiii! Imbas DuitNow QR di mana-mana dengan ShopeePay. | "
             "Setiap DuitNow QR payment, korang boleh dapat sehingga 20K coins, | "
             "bersamaan sehingga RM200! | Kumpul & redeem rewards. | Lebih ganjaran untuk anda!",
         calls=["Few scenes KOL SCAN & BAYAR di kaunter",
                "Scan DuitNow QR guna ShopeePay App",
                "Tunjuk banner 20K Coins Bonanza",
                "Sebut: \"Lebih ganjaran!\" / \"More Rewards\"",
                "Guna \"up to / sehingga\" - bukan janji"]),
    dict(kind="spl", head="SCENE 2", title="SPayLater - 0% for 3 Months",
         tts="Kalau belum dapat gaji lagi, korang boleh bayar dengan S Pay Later dulu! "
             "Split payment kepada tiga bulan dengan kosong peratus. "
             "Bayaran lebih fleksibel. Atur ikut cara anda!",
         sub="Kalau belum dapat gaji lagi, korang boleh bayar dengan SPayLater dulu! | "
             "Split payment kepada 3 bulan dengan 0%. | "
             "Bayaran lebih fleksibel. Atur ikut cara anda!",
         calls=["Few scenes KOL bayar di kaunter guna SPayLater",
                "Tunjuk banner 0%, 3 Months",
                "Sebut: \"SPayLater 0% 3 bulan\"",
                "Sebut: \"Lebih flexible\" / \"More flexible\"",
                "Fokus benefit - TAK PERLU step-by-step"]),
    dict(kind="money", head="SCENE 3", title="Money+ - Up to 5% p.a. Bonus",
         tts="Korang ingat ShopeePay App untuk payment je? Rupanya ShopeePay App ada Money plus, "
             "comes with up to lima peratus p a. Nikmati pulangan harian. "
             "Lebih senang, boleh access dan withdraw balance bila-bila masa!",
         sub="Korang ingat ShopeePay App untuk payment je? | "
             "Rupanya ShopeePay App ada Money+, comes with up to 5% p.a. | "
             "Nikmati pulangan harian. | "
             "Lebih senang, boleh access & withdraw balance bila-bila masa!",
         calls=["Banner 5% p.a. keluar MASA sebut Money+",
                "Wajib sebut: up to 5% p.a.",
                "Wajib sebut: withdraw balance bila-bila masa",
                "JANGAN: suruh invest / janji untung",
                "JANGAN guna: \"interest\", \"fees\", \"money\""]),
    dict(kind="brand", head="SCENE 4", title="Brand Reinforcement",
         tts="Serius, makin banyak I explore ShopeePay App, makin banyak benefits I jumpa! "
             "Memang lebih berbaloi untuk semua!",
         sub="Serius, makin banyak I explore ShopeePay App, makin banyak benefits I jumpa! | "
             "Memang Lebih Berbaloi untuk Semua! (More Value In Every Way)",
         calls=["Ulang campaign line:",
                "\"Lebih Berbaloi untuk Semua\"",
                "/ \"More Value In Every Way\"",
                "Natural - jangan bunyi macam baca skrip"]),
    dict(kind="cta", head="SCENE 5", title="CTA (MUST FOLLOW - ayat tepat)",
         tts="Jadi korang jangan tunggu lagi! ShopeePay, lebih berbaloi untuk semua. "
             "Muat turun ShopeePay App sekarang!",
         sub="Jadi korang jangan tunggu lagi! | "
             "ShopeePay, Lebih Berbaloi untuk Semua. | Muat Turun ShopeePay App sekarang!",
         calls=["CTA WAJIB ayat tepat (BM atau EN)",
                "Link in bio + tag + hashtag (caption)"]),
]

CHECK = [
    dict(title="1. FORMAT VIDEO",
         tts="Checklist wajib. Satu, format. Post di TikTok, sync ke Instagram. "
             "Video maksimum enam puluh saat. Wajib ada voice over dan subtitle.",
         items=["Platform: TikTok, sync ke IG",
                "Video MAX 60 saat",
                "WAJIB voice-over (VO)",
                "WAJIB subtitle",
                "Content angle: \"Berbaloi ke ShopeePay App?\"",
                "Storyline: KOL ragu -> explore app ->",
                "   jumpa features, rewards & benefits",
                "Shoot: KOL shopping di kedai & scan bayar",
                "Gambar/video HD, lighting cantik, suara jelas"]),
    dict(title="2. TIGA TOPIK + BANNER",
         tts="Dua, wajib ada tiga topik, setiap satu dengan banner dan tagline dia. "
             "Tagline boleh BM atau English, tapi mesti tepat.",
         items=["[1] Scan & Pay  -> banner Coins Bonanza.jpg",
                "   \"Imbas DuitNow QR di mana-mana dengan",
                "   ShopeePay. Lebih ganjaran untuk anda.\"",
                "[2] SPayLater  -> banner SPayLater.jpg (0%, 3 Months)",
                "   \"Bayaran lebih fleksibel. Atur ikut cara anda.\"",
                "[3] Money+  -> banner Money+.jpg (5% p.a.)",
                "   \"Nikmati pulangan harian. Lebih senang,",
                "   diakses bila-bila masa.\"",
                "Logo: ShopeePay Logo + SPayLater Logo"]),
    dict(title="3. CTA + CAPTION",
         tts="Tiga, CTA wajib ikut ayat tepat. Lepas tu dalam caption, tag ShopeePay, "
             "letak hashtag, dan link dekat bio.",
         items=["CTA BM (ayat tepat):",
                "   \"ShopeePay, Lebih Berbaloi untuk Semua.",
                "   Muat Turun ShopeePay App sekarang!\"",
                "CTA EN (ayat tepat):",
                "   \"ShopeePay, More Value In Every Way.",
                "   Download the ShopeePay App now!\"",
                "Tag TT: @shopeepay.my",
                "Tag IG: @shopeepay_my",
                "#ShopeePayMY #ShopeePayApp",
                "#MoreValueInEveryWay",
                "Link in bio: app.shopeepay.com.my/u/P6o4tYn"]),
    dict(title="4. DO'S & DON'TS",
         tts="Empat, ejaan. ShopeePay App, S dan P huruf besar. S Pay Later, S, P dan L huruf besar. "
             "Jangan sebut interest, fees, atau money. Jangan janji untung. "
             "Jangan sebut competitor. Siap!",
         items=["DO: \"ShopeePay App\" - S & P huruf besar",
                "DO: \"SPayLater\" - S, P & L huruf besar",
                "DO: guna \"up to\" / \"sehingga\"",
                "DO: mechanics tepat & senang faham",
                "DON'T: bunyi scripted / over-promote",
                "DON'T: sebut \"interest\", \"fees\", \"money\"",
                "DON'T: suruh invest / janji pulangan",
                "DON'T: sebut competitor (TikTok Shop, Lazada, TnG)",
                "DON'T: scenario tak real / tak berkaitan"]),
]

# ---------------------------------------------------------------- audio


def tts(text, name):
    mp3 = os.path.join(TMP, name + ".mp3")
    wav = os.path.join(TMP, name + ".wav")
    if not os.path.exists(wav):
        from gtts import gTTS
        gTTS(text, lang="ms").save(mp3)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af",
                        "atempo=1.32,silenceremove=start_periods=1:start_threshold=-45dB,"
                        "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                        "-ac", "1", "-ar", str(SR), wav], check=True)
    with wave.open(wav) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return a


timeline = []  # (start, dur, kind, scene dict, vo audio)
t = 0.0
for i, s in enumerate(SCENES):
    a = tts(s["tts"], f"s{i}")
    d = len(a) / SR + 0.6
    timeline.append(dict(start=t, dur=d, part=1, s=s, audio=a, vo_at=t + 0.25))
    t += d
MAIN_END = t
# title card between the two parts
timeline.append(dict(start=t, dur=2.5, part=0, s=None, audio=None, vo_at=t))
t += 2.5
for i, c in enumerate(CHECK):
    a = tts(c["tts"], f"c{i}")
    d = max(len(a) / SR + 1.2, 7.5)
    timeline.append(dict(start=t, dur=d, part=2, s=c, audio=a, vo_at=t + 0.4))
    t += d
TOTAL = t
print(f"main part {MAIN_END:.1f}s, total {TOTAL:.1f}s")
if MAIN_END > 60:
    print("WARNING: main part over 60s")

N = int(TOTAL * SR) + SR
vo = np.zeros(N, np.float32)
for seg in timeline:
    if seg["audio"] is not None:
        i0 = int(seg["vo_at"] * SR)
        vo[i0:i0 + len(seg["audio"])] += seg["audio"]

# light background music: plucked chords, I-V-vi-IV
music = np.zeros(N, np.float32)
bpm, beat = 112, 60 / 112
chords = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
nb = int(TOTAL / beat) + 1
for b in range(nb):
    ch = chords[(b // 4) % 4]
    for j, m in enumerate(ch if b % 2 == 0 else ch[1:]):
        f = 440 * 2 ** ((m - 69 + 12 * (b % 4 == 3)) / 12)
        st = int((b * beat + j * 0.03) * SR)
        L = int(0.6 * SR)
        tt = np.arange(L) / SR
        note = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 6)
        music[st:st + L] += note[:max(0, min(L, N - st))] * 0.05
env = np.convolve(np.abs(vo), np.ones(2400) / 2400, mode="same")
duck = 1 - 0.55 * np.clip(env * 12, 0, 1)
mix = vo * 0.95 + music * duck
mix = np.clip(mix / max(1.0, np.abs(mix).max() / 0.95), -1, 1)
wav_out = os.path.join(TMP, "mix.wav")
with wave.open(wav_out, "w") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((mix * 32767).astype(np.int16).tobytes())


def loud(time):
    i = int(time * SR)
    return float(np.sqrt(np.mean(vo[max(0, i - 600):i + 600] ** 2) + 1e-9))


# ---------------------------------------------------------------- drawing helpers


def ease(x):
    x = min(1, max(0, x))
    return 1 - (1 - x) ** 3


def pop(x):
    x = min(1, max(0, x))
    return 1 + 0.25 * math.sin(x * math.pi) * (1 - x)


def text_c(d, xy, s, f, fill=WHITE, stroke=0, sfill=INK, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill, anchor=anchor)


def wrap(s, f, maxw, d):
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


def bg_shop(d, tt):
    # wall + shelves + floor
    d.rectangle([0, 0, W, H], fill=(255, 236, 214))
    for y in (330, 470, 610):
        d.rectangle([20, y, 330, y + 14], fill=(170, 110, 70))
        for k in range(6):
            col = [(240, 90, 80), (80, 160, 220), (250, 200, 60), (120, 200, 120)][(k + y) % 4]
            d.rounded_rectangle([30 + k * 50, y - 70, 70 + k * 50, y], 6, fill=col)
    d.rectangle([0, 880, W, H], fill=(225, 200, 170))
    for x in range(-200, W, 90):
        d.line([x, H, x + 200, 880], fill=(210, 182, 150), width=3)


def bg_counter(d, tt):
    d.rectangle([0, 0, W, H], fill=(225, 243, 255))
    d.rectangle([0, 880, W, H], fill=(200, 220, 235))
    # counter desk
    d.rounded_rectangle([360, 690, 760, 900], 18, fill=(150, 95, 60))
    d.rectangle([360, 690, 760, 720], fill=(185, 125, 80))


def bg_cafe(d, tt):
    d.rectangle([0, 0, W, H], fill=(236, 230, 255))
    for k in range(4):
        d.ellipse([60 + k * 170, 280, 120 + k * 170, 340], fill=(255, 225, 120))
        d.line([90 + k * 170, 200, 90 + k * 170, 280], fill=(120, 120, 120), width=3)
    d.rectangle([0, 880, W, H], fill=(205, 195, 235))
    d.rounded_rectangle([360, 690, 760, 900], 18, fill=(110, 80, 160))


def bg_home(d, tt):
    d.rectangle([0, 0, W, H], fill=(230, 255, 240))
    d.rounded_rectangle([420, 300, 680, 520], 12, fill=(170, 220, 255), outline=WHITE, width=10)
    d.rectangle([0, 880, W, H], fill=(190, 225, 200))
    d.rounded_rectangle([40, 700, 680, 900], 40, fill=(240, 120, 90))
    d.rounded_rectangle([20, 640, 140, 900], 40, fill=(220, 100, 75))
    d.rounded_rectangle([580, 640, 700, 900], 40, fill=(220, 100, 75))


def bg_party(d, tt):
    d.rectangle([0, 0, W, H], fill=ORANGE)
    for k in range(14):
        a = k / 14 * 2 * math.pi + tt * 0.6
        d.polygon([(W / 2, 640), (W / 2 + 1200 * math.cos(a), 640 + 1200 * math.sin(a)),
                   (W / 2 + 1200 * math.cos(a + 0.2), 640 + 1200 * math.sin(a + 0.2))],
                  fill=ORANGE2)


def qr(d, x, y, s, seed=3):
    rnd = random.Random(seed)
    d.rounded_rectangle([x - 14, y - 50, x + s + 14, y + s + 14], 12, fill=(230, 30, 90))
    text_c(d, (x + s / 2, y - 26), "DuitNow QR", font(18), fill=WHITE)
    d.rectangle([x, y, x + s, y + s], fill=WHITE)
    n = 13
    c = s / n
    for i in range(n):
        for j in range(n):
            corner = (i < 3 and j < 3) or (i > n - 4 and j < 3) or (i < 3 and j > n - 4)
            if corner or rnd.random() < 0.45:
                d.rectangle([x + i * c, y + j * c, x + (i + 1) * c - 1, y + (j + 1) * c - 1], fill=INK)


def phone(img, cx, cy, ang, screen, tt):
    pw, ph = 150, 280
    p = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], 24, fill=(30, 30, 40))
    d.rounded_rectangle([8, 18, pw - 9, ph - 18], 14, fill=WHITE)
    d.rectangle([8, 18, pw - 9, 56], fill=ORANGE)
    text_c(d, (pw / 2, 37), "ShopeePay", font(17), fill=WHITE)
    if screen == "scan":
        k = (tt * 1.5) % 1
        d.rectangle([28, 80, pw - 28, 180], outline=ORANGE, width=4)
        y = 80 + 100 * k
        d.line([30, y, pw - 30, y], fill=(255, 0, 80), width=3)
        text_c(d, (pw / 2, 210), "Scan", font(18), fill=INK)
    elif screen == "paid":
        d.ellipse([pw / 2 - 36, 80, pw / 2 + 36, 152], fill=GREEN)
        d.line([pw / 2 - 18, 116, pw / 2 - 4, 132, pw / 2 + 20, 100], fill=WHITE, width=7)
        text_c(d, (pw / 2, 180), "Berjaya!", font(18), fill=INK)
        text_c(d, (pw / 2, 214), "+ Coins", font(18), fill=(220, 150, 0))
    elif screen == "spl":
        text_c(d, (pw / 2, 90), "SPayLater", font(19), fill=ORANGE)
        for m in range(3):
            d.rounded_rectangle([22, 115 + m * 38, pw - 22, 145 + m * 38], 8,
                                fill=(255, 230, 215) if m else ORANGE2)
            text_c(d, (pw / 2, 130 + m * 38), f"Bulan {m + 1}", font(15), fill=INK)
    elif screen == "money":
        text_c(d, (pw / 2, 90), "Money+", font(22), fill=ORANGE)
        text_c(d, (pw / 2, 135), "up to", font(16, False), fill=INK)
        text_c(d, (pw / 2, 170), "5% p.a.", font(28), fill=GREEN)
        d.rounded_rectangle([24, 205, pw - 24, 240], 10, fill=ORANGE)
        text_c(d, (pw / 2, 222), "Withdraw", font(15), fill=WHITE)
    elif screen == "dl":
        d.rounded_rectangle([35, 80, pw - 35, 160], 20, fill=ORANGE)
        text_c(d, (pw / 2, 120), "S", font(50), fill=WHITE)
        d.rounded_rectangle([20, 185, pw - 20, 225], 18, fill=GREEN)
        text_c(d, (pw / 2, 205), "Install", font(18), fill=WHITE)
    p = p.rotate(ang, expand=True, resample=Image.BICUBIC)
    img.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p)


def kol(img, d, x, y, tt, talk, mood="happy", arm_up=True):
    """Simple cartoon KOL. (x, y) = feet centre."""
    bob = math.sin(tt * 6) * 5
    y = y + bob
    # legs
    d.rounded_rectangle([x - 55, y - 190, x - 10, y], 18, fill=(50, 60, 110))
    d.rounded_rectangle([x + 10, y - 190, x + 55, y], 18, fill=(50, 60, 110))
    d.ellipse([x - 70, y - 20, x - 5, y + 10], fill=INK)
    d.ellipse([x + 5, y - 20, x + 70, y + 10], fill=INK)
    # body
    d.rounded_rectangle([x - 85, y - 430, x + 85, y - 170], 50, fill=TEAL)
    text_c(d, (x, y - 300), "KOL", font(34), fill=WHITE)
    # left arm down / waving
    wave_a = math.sin(tt * 8) * 12 if mood == "excited" else 0
    d.line([x - 80, y - 400, x - 130, y - 300 + wave_a, x - 120, y - 210], fill=TEAL, width=36, joint="curve")
    d.ellipse([x - 142, y - 232, x - 98, y - 188], fill=SKIN)
    # head
    hx, hy = x, y - 520
    d.ellipse([hx - 95, hy - 100, hx + 95, hy + 95], fill=SKIN)
    # hair / cap
    d.chord([hx - 100, hy - 110, hx + 100, hy + 60], 180, 360, fill=(60, 40, 30))
    d.ellipse([hx - 105, hy - 30, hx - 75, hy + 20], fill=SKIN)
    d.ellipse([hx + 75, hy - 30, hx + 105, hy + 20], fill=SKIN)
    # eyes
    blink = (tt % 3.1) < 0.12
    for ex in (-35, 35):
        if blink:
            d.line([hx + ex - 12, hy + 5, hx + ex + 12, hy + 5], fill=INK, width=5)
        elif mood == "think":
            d.ellipse([hx + ex - 11, hy - 6, hx + ex + 11, hy + 16], fill=INK)
            d.ellipse([hx + ex - 2, hy - 4, hx + ex + 6, hy + 4], fill=WHITE)
        else:
            d.ellipse([hx + ex - 13, hy - 8, hx + ex + 13, hy + 18], fill=INK)
            d.ellipse([hx + ex - 3, hy - 4, hx + ex + 6, hy + 5], fill=WHITE)
    if mood == "think":
        d.line([hx - 50, hy - 30, hx - 20, hy - 38], fill=INK, width=5)
        d.line([hx + 20, hy - 25, hx + 50, hy - 20], fill=INK, width=5)
    # cheeks
    d.ellipse([hx - 70, hy + 25, hx - 45, hy + 42], fill=(250, 160, 150))
    d.ellipse([hx + 45, hy + 25, hx + 70, hy + 42], fill=(250, 160, 150))
    # mouth
    op = min(1.0, talk * 9)
    if op > 0.08:
        mh = 6 + 30 * op
        d.ellipse([hx - 22, hy + 40, hx + 22, hy + 40 + mh], fill=(150, 30, 50))
    elif mood == "think":
        d.line([hx - 15, hy + 50, hx + 15, hy + 46], fill=INK, width=5)
    else:
        d.arc([hx - 30, hy + 20, hx + 30, hy + 62], 20, 160, fill=INK, width=5)
    return hx, hy


def callouts(d, items, local, dur):
    """Red WAJIB stickers, appearing one by one."""
    y = 150
    n = len(items)
    for k, it in enumerate(items):
        appear = 0.4 + k * min(1.6, (dur - 1.5) / max(1, n))
        a = ease((local - appear) / 0.35)
        if a <= 0:
            continue
        f = font(21)
        tw = d.textlength(it, font=f)
        x0 = 18 - (1 - a) * 500
        d.rounded_rectangle([x0, y, x0 + tw + 92, y + 38], 10, fill=RED, outline=WHITE, width=2)
        d.text((x0 + 10, y + 19), "WAJIB", font=font(15), fill=YELLOW, anchor="lm")
        d.text((x0 + 76, y + 19), it, font=f, fill=WHITE, anchor="lm")
        y += 45


def header(d, head, title, gtime, part):
    d.rectangle([0, 0, W, 130], fill=INK)
    d.rounded_rectangle([16, 16, 170, 60], 12, fill=ORANGE)
    text_c(d, (93, 38), head, font(24))
    d.text((186, 38), title, font=font(24), fill=WHITE, anchor="lm")
    if part == 1:
        frac = min(1, gtime / 60)
        d.rounded_rectangle([16, 80, W - 16, 110], 15, fill=(70, 70, 90))
        d.rounded_rectangle([16, 80, 16 + (W - 32) * frac, 110], 15, fill=GREEN if gtime < 55 else RED)
        text_c(d, (W / 2, 95), f"{int(gtime):02d}s / max 60s", font(18))
    else:
        text_c(d, (W / 2, 95), "CHECKLIST BENDA WAJIB DALAM BRIEF", font(22), fill=YELLOW)


def subtitle(d, s, local, vo_off, vo_len):
    chunks = [c.strip() for c in s.split("|") if c.strip()]
    tot = sum(len(c) for c in chunks)
    tpos = (local - vo_off) / max(0.1, vo_len)
    acc = 0
    cur = chunks[0]
    for c in chunks:
        acc += len(c) / tot
        cur = c
        if tpos < acc:
            break
    if tpos > 1.15:
        return
    f = font(30)
    lines = wrap(cur, f, W - 80, d)
    y = 1125 - (len(lines) - 1) * 20
    for ln in lines:
        text_c(d, (W / 2, y), ln, f, fill=WHITE, stroke=5, sfill=(0, 0, 0))
        y += 42
    d.rounded_rectangle([W - 160, 1210, W - 14, 1250], 10, fill=(0, 0, 0))
    text_c(d, (W - 87, 1230), "SUBTITLE", font(16), fill=YELLOW)


def banner(img, d, local, start, label, big, sub, asset, col):
    a = ease((local - start) / 0.5)
    if a <= 0:
        return
    s = pop((local - start) / 0.6)
    bw, bh = 330 * s, 190 * s
    cx = W - 190 + (1 - a) * 400
    cy = 500
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 22, fill=col,
                        outline=YELLOW, width=6)
    text_c(d, (cx, cy - 55 * s), label, font(int(22 * s)), fill=YELLOW)
    text_c(d, (cx, cy + 2 * s), big, font(int(50 * s)), fill=WHITE, stroke=3)
    text_c(d, (cx, cy + 58 * s), sub, font(int(20 * s)), fill=WHITE)
    d.rounded_rectangle([cx - 150, cy + bh / 2 + 8, cx + 150, cy + bh / 2 + 40], 8, fill=(0, 0, 0))
    text_c(d, (cx, cy + bh / 2 + 24), "ASSET: " + asset, font(16), fill=YELLOW)


def coins(d, local, cx, cy, n=10):
    for k in range(n):
        ph = (local * 0.9 + k / n) % 1
        x = cx + math.sin(k * 2.3) * 160 * ph
        y = cy - 300 * ph + 280 * ph * ph
        r = 18
        d.ellipse([x - r, y - r, x + r, y + r], fill=YELLOW, outline=(200, 140, 0), width=3)
        text_c(d, (x, y), "S", font(16), fill=(200, 120, 0))


# ---------------------------------------------------------------- frame render


def render(gt):
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    seg = next((s for s in timeline if s["start"] <= gt < s["start"] + s["dur"]), timeline[-1])
    local = gt - seg["start"]
    talk = loud(gt)
    if seg["part"] == 0:
        bg_party(d, gt)
        text_c(d, (W / 2, 520), "TAMAT CONTOH VIDEO", font(46), stroke=4, sfill=INK)
        text_c(d, (W / 2, 600), f"(durasi: {MAIN_END:.0f} saat - bawah 60s)", font(28), stroke=3, sfill=INK)
        text_c(d, (W / 2, 720), "Seterusnya:", font(32), fill=YELLOW, stroke=3, sfill=INK)
        text_c(d, (W / 2, 780), "CHECKLIST WAJIB", font(52), stroke=4, sfill=INK)
        return img
    s = seg["s"]
    vo_off = seg["vo_at"] - seg["start"]
    vo_len = len(seg["audio"]) / SR
    if seg["part"] == 2:
        d.rectangle([0, 0, W, H], fill=(255, 245, 235))
        header(d, "WAJIB", s["title"], gt, 2)
        f = font(22)
        n = len(s["items"])
        y = 180
        for k, it in enumerate(s["items"]):
            ap = ease((local - 0.3 - k * (vo_len * 0.85 / n)) / 0.3)
            if ap <= 0:
                continue
            ind = it.startswith("   ")
            x = 40 + (1 - ap) * 300
            if not ind:
                bad = it.startswith("DON'T")
                d.rounded_rectangle([x, y + 6, x + 30, y + 36], 6, fill=RED if bad else GREEN)
                text_c(d, (x + 15, y + 21), "x" if bad else "v", font(20))
            d.text((x + (44 if not ind else 44), y + 21), it.strip(), font=f if not ind else font(22, False),
                   fill=INK, anchor="lm")
            y += 56
        subtitle(d, s["tts"].replace(". ", ". |").replace("S Pay Later", "SPayLater")
                 .replace("enam puluh saat", "60 saat"), local, vo_off, vo_len)
        return img

    kind = s["kind"]
    if kind == "hook":
        bg_shop(d, gt)
        hx, hy = kol(img, d, 360, 1040, gt, talk, "think")
        phone(img, 470, 760, 10, "dl", gt)
        a = pop(local / 0.6)
        bw = 300 * a
        d.rounded_rectangle([360 - bw, 300, 360 + bw, 400], 40, fill=WHITE, outline=INK, width=5)
        text_c(d, (360, 350), "Berbaloi ke ShopeePay App?", font(int(32 * min(1, a))), fill=ORANGE)
        for k in range(3):
            text_c(d, (530 + k * 45, 470 - k * 30), "?", font(50), fill=PURPLE)
    elif kind == "scan":
        bg_counter(d, gt)
        qr(d, 575, 700, 105)
        kol(img, d, 220, 1040, gt, talk, "happy")
        paid = (local % 4.5) > 2.6
        phone(img, 430, 640, -15, "paid" if paid else "scan", gt)
        if paid:
            coins(d, local, 430, 600)
        banner(img, d, local, 3.0, "COINS BONANZA", "20K", "coins (sehingga RM200)", "Coins Bonanza.jpg",
               (230, 150, 0))
    elif kind == "spl":
        bg_cafe(d, gt)
        kol(img, d, 220, 1040, gt, talk, "excited")
        phone(img, 430, 650, -12, "spl", gt)
        banner(img, d, local, 2.5, "SPayLater", "0%", "3 Months / 3 bulan", "SPayLater.jpg", ORANGE)
    elif kind == "money":
        bg_home(d, gt)
        kol(img, d, 260, 1040, gt, talk, "happy")
        phone(img, 470, 660, -8, "money", gt)
        # banner appears exactly when "Money+" is said (~2nd subtitle chunk)
        banner(img, d, local, vo_off + vo_len * 0.24, "MONEY+ BONUS", "5% p.a.", "up to", "Money+.jpg", GREEN)
    elif kind == "brand":
        bg_party(d, gt)
        kol(img, d, 360, 1040, gt, talk, "excited")
        a = pop(local / 0.7)
        d.rounded_rectangle([60, 350, 660, 470], 30, fill=WHITE)
        text_c(d, (360, 390), "Lebih Berbaloi untuk Semua", font(int(34 * min(a, 1.1))), fill=ORANGE)
        text_c(d, (360, 440), "More Value In Every Way", font(int(26 * min(a, 1.1))), fill=INK)
        for k in range(6):
            sx = 100 + k * 110
            sy = 470 + 20 * math.sin(gt * 4 + k)
            text_c(d, (sx, sy), "*", font(40), fill=YELLOW)
    elif kind == "cta":
        bg_party(d, gt)
        kol(img, d, 210, 1040, gt, talk, "excited")
        phone(img, 520, 640, 0, "dl", gt)
        a = ease((local - vo_off - vo_len * 0.3) / 0.4)
        if a > 0:
            d.rounded_rectangle([30, 260, 690, 430], 24, fill=WHITE, outline=YELLOW, width=6)
            text_c(d, (360, 300), "ShopeePay, Lebih Berbaloi untuk Semua.", font(26), fill=ORANGE)
            text_c(d, (360, 345), "Muat Turun ShopeePay App sekarang!", font(28), fill=INK)
            text_c(d, (360, 395), "[Logo ShopeePay di sini]", font(20, False), fill=(120, 120, 120))
    header(d, s["head"], s["title"], gt if gt < MAIN_END else 0, 1)
    callouts(d, s["calls"], local, seg["dur"])
    subtitle(d, s["sub"], local, vo_off, vo_len)
    return img


video = os.path.join(OUT, "contoh_video_shopeepay_kartun.mp4")
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
       "-r", str(FPS), "-i", "-", "-i", wav_out, "-c:v", "libx264", "-preset", "medium", "-crf", "22",
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", video]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
nf = int(TOTAL * FPS)
for fi in range(nf):
    p.stdin.write(render(fi / FPS).tobytes())
    if fi % 240 == 0:
        print(f"frame {fi}/{nf}", flush=True)
p.stdin.close()
p.wait()
print("done", video)
