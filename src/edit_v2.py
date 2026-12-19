"""Edit preview, video 2: ShopeePay Dec Masterbrand ("More Value In Every Way") KOL video,
from the talent's footage, banners and logos (Drive folder), arranged per the Dec brief.
Same look as edit_preview.py (video 1).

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
FINAL = "--final" in sys.argv[3:]           # no PREVIEW label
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
# Each block = one audio piece + the visuals laid over it.
#   VO block:  audio=("vo", file), pauses inside the VO are squeezed to ~0.12 s automatically.
#   Own block: audio=("own", file, [(a, b), ...]) talking head; each window is a jump cut (pauses removed).
#              optional vis_file shows other footage under that audio (e.g. Money+ screen).
#   vis: list of (kind, file, ss, dur); dur None = fill the rest of the block.
#   subs: (source-file time, text); each cue lasts until the next one.
BLOCKS = [
    dict(id="hook", audio=("vo", "hook.m4a"), tail=0.3,
         vis=[("clip", "IMG_3112.mov", 1.0, None)],
         subs=[(0.0, "Berbaloi ke ShopeePay App?")]),
    # SCENE 1  Scan & Pay / Coins Bonanza  (talent VO "Berbaloii sampai RM200!", split in two)
    dict(id="s1a", audio=("vo", "s1a.m4a"),
         vis=[("clip", "IMG_3102.mov", 0.3, 1.0), ("clip", "IMG_3104.mov", 2.6, 1.1), ("image", "banner_qr.jpg", 0, None)],
         subs=[(0.0, "Berbaloiii!"), (0.98, "Scan DuitNow QR di mana-mana dengan ShopeePay.")]),
    dict(id="s1b", audio=("vo", "s1b.m4a"),
         vis=[("clip", "IMG_3105.mov", 9.0, 2.0), ("image", "banner_coins.jpg", 0, 2.6),
              ("clip", "IMG_3105.mov", 23.0, None)],
         subs=[(0.05, "Tahu tak,"), (0.48, "setiap DuitNow QR payment korang"),
               (2.12, "boleh dapat up to 20K coins,"), (4.36, "bersamaan sehingga RM200!")]),
    dict(id="s1c", audio=("vo", "s1c.m4a"),
         vis=[("clip", "IMG_3105.mov", 26.9, 2.0), ("clip", "IMG_3106.mov", 0.3, None)],
         subs=[(0.0, "Coins tu boleh kumpul untuk next payment"), (2.04, "dan redeem rewards,"),
               (3.1, "Lebih ganjaran untuk korang!")]),
    # SCENE 2  SPayLater
    dict(id="s2a", audio=("vo", "s2a.m4a"),
         vis=[("clip", "IMG_3107.mov", 0.0, 1.9), ("clip", "IMG_3108.mov", 0.2, None)],
         subs=[(0.0, "Kalau belum dapat gaji lagi,"), (1.86, "korang boleh bayar dengan SPayLater"),
               (3.4, "via ShopeePay App dulu!")]),
    dict(id="s2b", audio=("vo", "s2b.m4a"),
         vis=[("clip", "IMG_3110.mov", 10.5, 2.5), ("image", "banner_spl.jpg", 0, 1.8),
              ("clip", "IMG_3110.mov", 21.8, 1.2), ("clip", "IMG_3140.mov", 0.2, None)],
         subs=[(0.0, "Split payment kepada 3 bulan dengan 0%."), (3.6, "Senang nak manage cash flow."),
               (5.2, "Bayaran lebih fleksibel,"), (6.72, "atur ikut cara korang!")]),
    # SCENE 3  Money+  (talking head, own audio)
    dict(id="s3a", audio=("own", "IMG_3119.mov", [(0.0, 4.75)]),
         subs=[(0.0, "Korang ingat ShopeePay App untuk payment je?"), (2.6, "Rupanya ShopeePay App pun ada Money+!")]),
    dict(id="s3b", audio=("own", "IMG_3125.mov", [(0.0, 5.08)]),
         subs=[(0.0, "Comes with up to 5% p.a."), (1.95, "Lagi best, korang boleh access dan withdraw balance bila-bila masa je!")]),
    dict(id="s3c", audio=("own", "IMG_3126.mov", [(0.0, 1.95)]),
         subs=[(0.0, "Lebih senang, MORE convenience!")]),
    # SCENE 4  Brand reinforcement
    dict(id="s4a", audio=("own", "IMG_3129.mov", [(0.0, 4.15)]),
         subs=[(0.0, "Serius, makin banyak I explore ShopeePay App,"), (2.46, "makin banyak benefits saya jumpa tau!")]),
    dict(id="s4b", audio=("own", "IMG_3135.mov", [(0.75, 2.45)]), tail=0.3,
         subs=[(0.75, "Memang Lebih Berbaloi untuk Semua!")]),
    # SCENE 5  CTA
    dict(id="s5", audio=("own", "IMG_3145.mov", [(0.0, 5.75)]), tail=0.5,
         subs=[(0.0, "Jadi, korang jangan tunggu lagi!"), (1.74, "ShopeePay, Lebih Berbaloi untuk Semua."),
               (3.74, "Muat Turun ShopeePay App sekarang!")]),
]
FIT = set()

# ------------------------------------------------------------------ audio helpers


def load_audio(path, ss=0.0, dur=None, norm=True):
    af = "loudnorm=I=-15:TP=-1.5:LRA=11," if norm else ""
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(ss)] + (["-t", str(dur)] if dur else []) + \
        ["-i", path, "-af", af + "aresample=48000", "-ac", "1", "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def speech_windows(path, pad=0.06):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                path], capture_output=True, text=True).stdout)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-35dB:d=0.15",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    import re
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    sil = list(zip(st, en + [dur] * (len(st) - len(en))))
    speech, cur = [], 0.0
    for a, b in sil:
        if a > cur:
            speech.append((cur, a))
        cur = b
    if cur < dur:
        speech.append((cur, dur))
    win = []
    for a, b in speech:
        if b - a < 0.08:
            continue
        a, b = max(0, a - pad), min(dur, b + pad)
        if win and a <= win[-1][1]:
            win[-1] = (win[-1][0], b)
        else:
            win.append((a, b))
    return win


def auto_windows(path, a=0.0, b=None, min_pause=0.2, pad=0.07):
    """Speech windows by energy relative to the clip's own level (works in noisy places).
    Pauses longer than min_pause inside [a, b] are cut out."""
    x = load_audio(path, norm=False)
    b = len(x) / SR if b is None else b
    seg = x[int(a * SR):int(b * SR)]
    hop = int(0.01 * SR)
    n = len(seg) // hop
    if n < 3:
        return [(a, b)]
    rms = np.sqrt(np.mean(seg[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    db = np.convolve(db, np.ones(5) / 5, mode="same")
    floor, peak = np.percentile(db, 15), np.percentile(db, 95)
    th = max(floor + 6, peak - 30)
    sp = db > th
    # fill short gaps, drop short blips
    idx = np.where(sp)[0]
    if len(idx) == 0:
        return [(a, b)]
    runs, s0, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - prev > min_pause / 0.01:
            runs.append((s0, prev))
            s0 = i
        prev = i
    runs.append((s0, prev))
    win = []
    for r0, r1 in runs:
        if (r1 - r0) * 0.01 < 0.08:
            continue
        w0, w1 = max(a, a + r0 * 0.01 - pad), min(b, a + (r1 + 1) * 0.01 + pad)
        if win and w0 <= win[-1][1] + 0.15:          # a cut shorter than this only clicks
            win[-1] = (win[-1][0], w1)
        else:
            win.append((w0, w1))
    return win or [(a, b)]


def remap(windows, t):
    """source time -> time inside the squeezed piece"""
    acc = 0.0
    for a, b in windows:
        if t < a:
            return acc
        if t <= b:
            return acc + t - a
        acc += b - a
    return acc


def fade(x, ms=12):
    fl = min(len(x) // 2, int(ms / 1000 * SR))
    if fl > 0:
        x[:fl] *= np.linspace(0, 1, fl)
        x[-fl:] *= np.linspace(1, 0, fl)
    return x


# ------------------------------------------------------------------ build timeline
SEGS, SUBS, PIECES = [], [], []
GAP = 0.06
t = 0.0
for B in BLOCKS:
    kind, src = B["audio"][0], B["audio"][1]
    path = vo(src) if kind == "vo" else clip(src)
    if kind == "vo":
        wins = auto_windows(path)
    else:
        wins = []
        for a0, b0 in B["audio"][2]:
            wins += auto_windows(path, a0, b0)
    print(f'  {B["id"]:5s} windows', [(round(p, 2), round(q, 2)) for p, q in wins])
    full = load_audio(path)
    parts = [fade(full[int(a * SR):int(b * SR)].copy()) for a, b in wins]
    alen = sum(b - a for a, b in wins)
    bdur = round((alen + B.get("tail", GAP)) * FPS) / FPS
    B["t0"], B["d"], B["wins"] = t, bdur, wins
    pos = t
    for x in parts:
        PIECES.append((pos, x))
        pos += len(x) / SR
    cues = B["subs"]
    for k, (ts, txt) in enumerate(cues):
        c0 = t + remap(wins, ts)
        c1 = t + remap(wins, cues[k + 1][0]) if k + 1 < len(cues) else t + bdur
        SUBS.append((c0, c1, txt))
    # visuals
    if kind == "own":
        vf = B.get("vis_file")
        acc = 0.0
        for j, (a, b) in enumerate(wins):
            d = (b - a) if j < len(wins) - 1 else bdur - acc
            d = round(d * FPS) / FPS
            if vf:
                SEGS.append(dict(id=f'{B["id"]}_{j}', v=("clip", vf[0], vf[1] + acc), d=d, fit=vf[0] in FIT))
            else:
                SEGS.append(dict(id=f'{B["id"]}_{j}', v=("clip", src, a), d=d))
            acc += d
    else:
        fixed = sum(v[3] for v in B["vis"] if v[3] is not None)
        acc = 0.0
        for j, (vk, vfile, ss, d) in enumerate(B["vis"]):
            d = bdur - fixed if d is None else d
            d = round(d * FPS) / FPS
            if j == len(B["vis"]) - 1:
                d = round((bdur - acc) * FPS) / FPS
            if isinstance(ss, str) and ss.startswith("end@"):
                ss = float(ss[4:]) - d
            v = ("clip", vfile, ss) if vk == "clip" else ("image", vfile)
            SEGS.append(dict(id=f'{B["id"]}_{j}', v=v, d=d, fit=vfile in FIT))
            acc += d
    t += bdur
SEGS.append(dict(id="end", v=("end",), d=1.3))
t = 0.0
for s in SEGS:
    s["t0"] = t
    t += s["d"]
TOTAL = t
NF = int(round(TOTAL * FPS))
print(f"total {TOTAL:.2f}s")
for s in SEGS:
    print(f'  {s["t0"]:6.2f} {s["d"]:5.2f} {s["id"]:10s} {s["v"]}')
BID = {B["id"]: B for B in BLOCKS}
SID = {s["id"]: s for s in SEGS}


def T(name, off=0.0):
    return (BID[name] if name in BID else SID[name])["t0"] + off


def TE(name):
    o = BID[name] if name in BID else SID[name]
    return o["t0"] + o["d"]


OVL = [
    (T("hook"), TE("hook"), "title", ("Berbaloi ke", "ShopeePay App?")),
    (T("s1a_1", 0.1), TE("s1a_1"), "tag", "Imbas DuitNow QR di mana-mana dengan ShopeePay."),
    (T("s1c_1"), TE("s1c_1"), "big", ("Lebih Ganjaran!", "Lebih ganjaran untuk anda.")),
    (T("s2a", 0.1), TE("s2a"), "logo", "spl"),
    (T("s2b_2"), TE("s2b"), "big", ("Lebih Flexible!", "Bayaran lebih fleksibel. Atur ikut cara anda.")),
    (T("s3a", 2.6), T("s3b", 1.85), "banner", "banner_money.jpg"),
    (T("s3c"), TE("s3c"), "big", ("Lebih Senang!", "Nikmati pulangan harian. Lebih senang, diakses bila-bila masa.")),
    (T("s4a"), TE("s4a"), "benefits", 2.46),
    (T("s5", 3.74), TE("s5"), "spaylogo", None),
]

# ------------------------------------------------------------------ pass 1: base video
base_parts = []
for i, s in enumerate(SEGS):
    out = os.path.join(TMP, f"seg{i:02d}.mp4")
    n = int(round(s["d"] * FPS))
    v = s["v"]
    if v[0] == "clip":
        if s.get("fit"):
            vf = ("[0:v]fps=30,tpad=stop_mode=clone:stop_duration=3,split[a][b];"
                  "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30[bg];"
                  "[b]scale=-2:1920[fg];[bg][fg]overlay=(W-w)/2:0,format=yuv420p[o]")
        else:
            vf = ("[0:v]fps=30,tpad=stop_mode=clone:stop_duration=3,"
                  "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p[o]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{v[2]:.3f}", "-i", clip(v[1]),
               "-filter_complex", vf, "-map", "[o]", "-frames:v", str(n), "-an",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", out]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r=30",
               "-frames:v", str(n), "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "veryfast", out]
    subprocess.run(cmd, check=True)
    base_parts.append(out)
lst = os.path.join(TMP, "list.txt")
with open(lst, "w") as f:
    f.writelines(f"file '{p}'\n" for p in base_parts)

# ------------------------------------------------------------------ audio mix
N = int(TOTAL * SR) + SR
voice = np.zeros(N, np.float32)
for at, x in PIECES:
    i0 = int(at * SR)
    x = x[:N - i0]
    voice[i0:i0 + len(x)] += x

# ------------------------------------------------------------------ music + sound effects
rng = np.random.default_rng(7)
T_SPL = BID["s2a"]["t0"] + remap(BID["s2a"]["wins"], 2.85)  # "...bayar dengan SPayLater"
T20K = BID["s1b"]["t0"] + remap(BID["s1b"]["wins"], 3.28)   # "...up to 20K coins"
SHOCK = T("s4b", 0.5)                                      # "Memang Lebih Berbaloi untuk Semua"
SHOCK_END = TE("s4b")
DROP = T("s1a")                                              # drums come in on "Berbaloiii!"


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(buf, at, x, gain=1.0):
    i0 = int(at * SR)
    if i0 >= len(buf) or i0 + len(x) <= 0:
        return
    if i0 < 0:
        x, i0 = x[-i0:], 0
    e = min(len(x), len(buf) - i0)
    buf[i0:i0 + e] += x[:e] * gain


def tvec(d):
    return np.arange(int(d * SR)) / SR


def kick():
    tt = tvec(0.32)
    f = 45 + 110 * np.exp(-tt * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)


def clap():
    tt = tvec(0.2)
    n = rng.standard_normal(len(tt))
    n = np.diff(n, prepend=0)
    env = np.exp(-tt * 22) + 0.6 * np.exp(-((tt - 0.012) * 300) ** 2)
    return n * env * 0.5


def hat(open_=False):
    tt = tvec(0.18 if open_ else 0.05)
    n = np.diff(rng.standard_normal(len(tt)), prepend=0)
    return n * np.exp(-tt * (14 if open_ else 70)) * 0.35


def pluck(m, d=0.45, bright=1.0):
    tt = tvec(d)
    f = mtof(m)
    x = sum(np.sin(2 * np.pi * f * k * tt) * (bright / k) * np.exp(-tt * (5 + 3 * k)) for k in range(1, 6))
    return x * np.minimum(1, tt * 400)


def bass(m, d):
    tt = tvec(d)
    f = mtof(m)
    x = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sign(np.sin(2 * np.pi * f * tt))
    env = np.minimum(1, tt * 300) * np.minimum(1, (d - tt) * 60) * np.exp(-tt * 1.5)
    return x * env


# ---- music: feel-good tropical house, 120 BPM, F major, F - Am - Dm - Bb (original, generated here)
def marimba(m, d=0.5):
    tt = tvec(d)
    f = mtof(m)
    x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7) + 0.35 * np.sin(2 * np.pi * 3.93 * f * tt) * np.exp(-tt * 22)
    return x * np.minimum(1, tt * 500)


def steelpan(m, d=0.6):
    tt = tvec(d)
    f = mtof(m)
    x = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * 2.01 * f * tt) * np.exp(-tt * 3)
         + 0.25 * np.sin(2 * np.pi * 3.02 * f * tt) * np.exp(-tt * 6))
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * tt)
    return x * vib * np.exp(-tt * 3.2) * np.minimum(1, tt * 300)


def stab(ms, d=0.16):
    tt = tvec(d)
    x = 0
    for m in ms:
        f = mtof(m)
        x = x + sum(np.sin(2 * np.pi * f * k * tt) / k for k in (1, 2, 3, 4)) * 0.4
    return x * np.minimum(1, tt * 400) * np.minimum(1, (d - tt) * 80) * np.exp(-tt * 6)


def shaker(acc=1.0):
    tt = tvec(0.06)
    n = np.diff(np.diff(rng.standard_normal(len(tt)), prepend=0), prepend=0)
    return n * np.exp(-((tt - 0.012) / 0.012) ** 2) * 0.25 * acc


def subbass(m, d):
    tt = tvec(d)
    f = mtof(m)
    x = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt) + 0.1 * np.sin(6 * np.pi * f * tt)
    return x * np.minimum(1, tt * 250) * np.minimum(1, (d - tt) * 50)


BPM = 120
beat = 60 / BPM
bar = beat * 4
#       bass root, chord voicing (smooth voice leading)
prog = [(41, [65, 69, 72]), (45, [64, 69, 72]), (38, [65, 69, 74]), (46, [65, 70, 74])]
# lead motif per chord, (beat position, scale note) — simple and sing-along, sits above the voice
motif = [[(0, 77), (0.75, 76), (1.5, 72), (2.5, 74), (3, 72)],
         [(0, 76), (0.75, 72), (1.5, 69), (3, 72)],
         [(0, 74), (0.75, 72), (1.5, 69), (2.5, 72), (3, 74)],
         [(0, 74), (1, 77), (2, 74), (2.5, 72)]]
music = np.zeros(N, np.float32)
nbars = int(TOTAL / bar) + 1
TALK = T("s3a")                               # talent's own voice from here: lighter arrangement
for b in range(nbars):
    root, ch = prog[b % 4]
    b0 = b * bar
    full = b0 >= DROP - 0.01
    light = b0 >= TALK
    # marimba broken chord in 8ths (always on, soft)
    for k in range(8):
        add(music, b0 + k * beat / 2, marimba(ch[[0, 1, 2, 1, 0, 2, 1, 2][k]], 0.4), 0.045 if full else 0.06)
    # lead steel pan: hook bars + scene 1-2, every other pass once the talking heads start
    if full and (not light or b % 2 == 0):
        for pos, m in motif[b % 4]:
            add(music, b0 + pos * beat, steelpan(m, 0.55), 0.028 if light else 0.04)
    for k in range(4):
        tb = b0 + k * beat
        stop = T20K - 0.55 <= tb < T20K       # break right before the 20K surprise
        if stop:
            continue
        for sx in range(4):                    # 16th shaker
            add(music, tb + sx * beat / 4, shaker(1.0 if sx == 2 else 0.55), 0.22 if full else 0.12)
        if full:
            add(music, tb, kick(), 0.5)
            add(music, tb + beat / 2, stab(ch, 0.15), 0.03)             # offbeat house stab
            if k in (1, 3):
                add(music, tb, clap(), 0.26)
            # syncopated bass: 1, and-of-2, 3, and-of-4
            for pos, off, dur in ((0, 0, 0.45), (1.5, 12, 0.3), (2, 0, 0.45), (3.5, 7, 0.3)):
                if int(pos) == k:
                    add(music, b0 + pos * beat, subbass(root + off, beat * dur * 2), 0.2)
            if k == 3 and b % 2 == 1:
                add(music, tb + beat / 2, hat(True), 0.12)               # little lift every 2 bars

# ---- sound effects
sfx = np.zeros(N, np.float32)


def sfx_pop():
    tt = tvec(0.09)
    f = 500 + 1400 * tt / 0.09
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 35)


def sfx_whoosh(d=0.4):
    tt = tvec(d)
    n = rng.standard_normal(len(tt))
    # sweep a simple one-pole lowpass
    out = np.zeros_like(n)
    y = 0.0
    for i in range(len(n)):
        a = 0.02 + 0.25 * np.sin(np.pi * i / len(n))
        y += a * (n[i] - y)
        out[i] = y
    return out * np.sin(np.pi * tt / d) ** 2 * 1.6


def sfx_bell(m=88, d=1.0):
    tt = tvec(d)
    f = mtof(m)
    return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 6)
            + 0.3 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 12)) * np.exp(-tt * 3.5)


def sfx_coins(d=1.4, n=26):
    out = np.zeros(int((d + 0.2) * SR), np.float32)
    for k in range(n):
        at = (k / n) ** 1.3 * d + rng.uniform(0, 0.04)
        tt = tvec(0.12)
        f = rng.uniform(2600, 5200)
        tink = (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.48 * tt)) * np.exp(-tt * 45)
        add(out, at, tink, rng.uniform(0.25, 0.5) * (1 - 0.5 * k / n))
    return out


def sfx_chaching():
    out = np.zeros(int(1.2 * SR), np.float32)
    for at in (0.0, 0.09):
        tt = tvec(0.08)
        add(out, at, np.diff(rng.standard_normal(len(tt)), prepend=0) * np.exp(-tt * 60), 0.5)
    add(out, 0.16, sfx_bell(91, 1.0), 0.45)
    add(out, 0.16, sfx_bell(96, 0.8), 0.25)
    return out


def sfx_riser(d=0.6):
    tt = tvec(d)
    f = 300 + 1500 * (tt / d) ** 2
    n = rng.standard_normal(len(tt)) * 0.3
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + n) * (tt / d) ** 2


def sfx_impact():
    tt = tvec(0.7)
    f = 30 + 90 * np.exp(-tt * 12)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5)
    crack = rng.standard_normal(len(tt)) * np.exp(-tt * 30) * 0.4
    return boom + crack


def sfx_sparkle():
    out = np.zeros(int(1.2 * SR), np.float32)
    for k, m in enumerate([84, 88, 91, 96, 100]):
        add(out, k * 0.07, sfx_bell(m, 0.7), 0.25)
    return out


def sfx_boing():
    tt = tvec(0.35)
    f = 260 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 6) + 200 * tt
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7)


# overlay pops / whooshes
for (o0, o1, kind, pl) in OVL:
    if kind == "benefits":
        for k in range(3):
            add(sfx, o0 + pl + k * 0.2, sfx_pop(), 0.3)
        add(sfx, o0 + pl + 0.45, sfx_sparkle(), 0.3)
    if kind in ("banner", "cta", "title", "spaylogo"):
        add(sfx, o0 - 0.15, sfx_whoosh(0.35), 0.35)
    add(sfx, o0, sfx_pop(), 0.35)
def sfx_soft_swish(d=0.9):
    """slower, darker swish with a gentle chime: sits under the voice"""
    tt = tvec(d)
    n = rng.standard_normal(len(tt))
    out = np.zeros_like(n)
    y = 0.0
    for i in range(len(n)):
        a = 0.01 + 0.06 * np.sin(np.pi * i / len(n))
        y += a * (n[i] - y)
        out[i] = y
    out = out * np.sin(np.pi * tt / d) ** 2 * 2.0
    add(out, d * 0.5, sfx_bell(84, 0.8) * 0.25, 1.0)
    return out


for sg in SEGS:                              # whoosh into every full-screen banner
    if sg["v"][0] == "image":
        if sg["id"] == "s2b_1":              # SPayLater banner: softer, slower, under the voice
            add(sfx, sg["t0"] - 0.45, sfx_soft_swish(0.9), 0.16)
        else:
            add(sfx, sg["t0"] - 0.2, sfx_whoosh(0.4), 0.45)
add(sfx, 0.25, sfx_boing(), 0.3)            # "hmm?" on the hook
# the 20K surprise
add(sfx, T_SPL, sfx_pop(), 0.4)                      # SPayLater logo pop
add(sfx, T20K - 0.6, sfx_riser(0.6), 0.25)
add(sfx, T20K, sfx_impact(), 0.55)
add(sfx, T20K, sfx_coins(1.6, 34), 0.6)
add(sfx, T20K + 0.05, sfx_bell(96, 1.2), 0.25)
# payment-success moments
add(sfx, T("s1b_2", 0.15), sfx_chaching(), 0.6)   # coins popup after payment
add(sfx, T("s1c_0", 0.2), sfx_coins(0.6, 8), 0.35)
add(sfx, T("s2b_2", 0.1), sfx_chaching(), 0.45)   # SPayLater payment success
add(sfx, T("end"), sfx_sparkle(), 0.6)
# shock moment on "Lebih Berbaloi untuk Semua"
add(sfx, SHOCK - 0.3, sfx_whoosh(0.3), 0.4)
add(sfx, SHOCK, sfx_impact(), 0.6)
for k, m in enumerate([60, 63, 67]):
    add(sfx, SHOCK + 0.02, pluck(m + 12, 0.9, 1.2), 0.18)
    add(sfx, SHOCK + 0.02, pluck(m, 0.9, 1.2), 0.18)
add(sfx, SHOCK + 0.05, sfx_bell(91, 1.0), 0.2)

env = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same")
duck = 1 - 0.6 * np.clip(env * 10, 0, 1)
mix = voice + music * duck * 0.9 + sfx * (1 - 0.35 * np.clip(env * 10, 0, 1))
end_i = int(TOTAL * SR)
mix = mix[:end_i]
fo = int(0.8 * SR)
mix[-fo:] *= np.linspace(1, 0, fo)
mix = mix * (0.85 / max(0.85, np.percentile(np.abs(mix), 99.95)))
mix = np.tanh(mix * 1.2) / np.tanh(1.2) * 0.85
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
            lw = int(min(520, 240 * LOGO_SPL_H.width / LOGO_SPL_H.height))      # square logo: cap the height
            lg = LOGO_SPL_H.resize((lw, int(lw * LOGO_SPL_H.height / LOGO_SPL_H.width)), Image.LANCZOS)
            pil = Image.new("RGBA", (lg.width + 80, lg.height + 50), (0, 0, 0, 0))
            ImageDraw.Draw(pil).rounded_rectangle([0, 0, pil.width - 1, pil.height - 1], 40, fill=WHITE)
            pil.alpha_composite(lg, (40, 25))
            return pil
        im = panel(("logo",), mk)
        pulse = 1 + 0.18 * np.exp(-((t - T_SPL) / 0.14) ** 2)          # pop on "SPayLater"
        paste_scaled(frame, im, W / 2, 300, back(lt / 0.4) * out_k * pulse)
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
    elif kind == "benefits":
        draw_benefits(frame, t, t1, lt, p)
    elif kind == "spaylogo":
        pil = panel(("spaypill_big",), lambda: logo_pill(340))
        paste_scaled(frame, pil, W / 2, 320 + 6 * np.sin(lt * 4), back(lt / 0.5) * out_k)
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


BENEFITS = ["Lebih Ganjaran", "Lebih Flexible", "Lebih Senang"]


def logo_pill(w=280):
    lg = LOGO_SPAY_H.resize((w, int(w * LOGO_SPAY_H.height / LOGO_SPAY_H.width)), Image.LANCZOS)
    pw, ph = lg.width + 90, lg.height + 56
    pil = Image.new("RGBA", (pw + 12, ph + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil)
    d.rounded_rectangle([6, 12, pw + 6, ph + 12], ph // 2, fill=(0, 0, 0, 80))
    d.rounded_rectangle([0, 0, pw, ph], ph // 2, fill=WHITE, outline=ORANGE, width=6)
    pil.alpha_composite(lg, (45, 28))
    return pil


def chip(txt, bg, fg):
    f = font(40)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = d0.textlength(txt, font=f)
    cw, ch = int(tw + 70 + 50), 80
    im = Image.new("RGBA", (cw + 10, ch + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 10, cw + 4, ch + 10], ch // 2, fill=(0, 0, 0, 90))
    d.rounded_rectangle([0, 0, cw, ch], ch // 2, fill=bg, outline=WHITE, width=4)
    d.ellipse([14, 14, 70, 70], fill=WHITE)
    d.text((42, 43), "\u2713", font=font(40), fill=bg, anchor="mm")
    d.text((84 + tw / 2, ch / 2 + 1), txt, font=f, fill=fg, anchor="mm")
    return im


def star(d, cx, cy, r, col):
    pts = []
    for k in range(8):
        a = k * np.pi / 4
        rr = r if k % 2 == 0 else r * 0.28
        pts.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    d.polygon(pts, fill=col)


def draw_benefits(frame, t, t1, lt, t_chips):
    out_k = ease((t1 - t) / 0.2)
    bob = 6 * np.sin(lt * 4)
    pil = panel(("spaypill",), logo_pill)
    paste_scaled(frame, pil, W / 2, 265 + bob, back(lt / 0.45) * out_k)
    cl = lt - t_chips
    if cl < 0:
        return
    cols = [(ORANGE, WHITE), (YELLOW, INK), (ORANGE, WHITE)]
    pos = [(W / 2 - 250, 415), (W / 2 + 250, 415), (W / 2, 510)]
    for k, (txt, (bg, fg), (x, y)) in enumerate(zip(BENEFITS, cols, pos)):
        a = back((cl - k * 0.2) / 0.4) * out_k
        if a <= 0:
            continue
        im = panel(("chip", txt), lambda: chip(txt, bg, fg))
        if k < 2 and im.width > 480:            # keep the top row inside the frame
            a *= 480 / im.width
        paste_scaled(frame, im, x, y + 5 * np.sin(lt * 5 + k * 2), a)
    # twinkling sparkles around the chips
    d = ImageDraw.Draw(frame)
    for k, (x, y, ph) in enumerate([(60, 360, 0), (1020, 350, 1.3), (190, 520, 2.1), (890, 520, 0.7),
                                     (360, 220, 1.7), (720, 215, 2.6)]):
        tw = max(0.0, np.sin(cl * 6 + ph))
        if tw > 0.05:
            star(d, x, y, 10 + 18 * tw, (255, 230, 90, int(255 * tw * out_k)))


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
    paste_scaled(frame, lg, W / 2, 720, a * 600 / lg.width)
    d.text((W / 2, 1010), "Lebih Berbaloi untuk Semua", font=font(62), fill=ORANGE, anchor="mm")
    d.text((W / 2, 1090), "More Value In Every Way", font=font(44), fill=INK, anchor="mm")
    d.rounded_rectangle([60, 1170, W - 60, 1290], 60, fill=ORANGE)
    d.text((W / 2, 1230), "Muat Turun ShopeePay App sekarang!",
           font=fit_font("Muat Turun ShopeePay App sekarang!", W - 200, 46), fill=WHITE, anchor="mm")
    d.text((W / 2, 1380), "@shopeepay.my  |  Link in bio", font=font(36), fill=(90, 90, 90), anchor="mm")


SUB_TOP = ["s1b_0", "s1b_2", "s2b_0"]                          # clips where the phone fills the lower frame


def draw_sub(frame, t):
    cur = [s for s in SUBS if s[0] <= t < s[1]]
    if not cur:
        return
    txt = cur[-1][2]
    d = ImageDraw.Draw(frame)
    f = font(56)
    lines = wrap(d, txt, f, 840)                # clear of the right-hand like/comment icons
    y = 1420 - (len(lines) - 1) * 34            # above the caption area at the bottom
    if any(T(sid) <= t < TE(sid) for sid in SUB_TOP):
        y = 300                                  # phone screen below: move subs up, under the top UI bar
    for ln in lines:
        d.text((W / 2, y), ln, font=f, fill=WHITE, anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        y += 70


COIN = None


def coin_sprite(r=46):
    im = Image.new("RGBA", (r * 2 + 8, r * 2 + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 8, r * 2 + 4, r * 2 + 8], fill=(190, 120, 0, 255))
    d.ellipse([4, 4, r * 2 + 4, r * 2 + 4], fill=(255, 200, 30, 255), outline=(220, 150, 0, 255), width=5)
    d.ellipse([18, 18, r * 2 - 10, r * 2 - 10], outline=(255, 235, 140, 255), width=4)
    d.text((r + 4, r + 4), "S", font=font(int(r * 1.0)), fill=(215, 130, 0), anchor="mm")
    return im


_coins = [dict(x=rng.uniform(40, W - 40), vy=rng.uniform(900, 1500), y0=rng.uniform(-900, -60),
               sp=rng.uniform(4, 9), ph=rng.uniform(0, 6.28), sc=rng.uniform(0.6, 1.25),
               vx=rng.uniform(-120, 120)) for _ in range(46)]


def punch_zoom(frame, t):
    z, sh = 1.0, 0
    x = (t - T20K) / 0.45
    if 0 <= x < 1:
        z = 1 + 0.16 * (1 - x) ** 2
        sh = int(18 * (1 - x) * np.sin(t * 90))
    if SHOCK <= t < SHOCK_END:                      # sustained shake on the shock line
        lt = t - SHOCK
        z = 1.06 + 0.14 * max(0, 1 - lt / 0.3) ** 2
        sh = int((22 * max(0, 1 - lt / 0.5) + 7) * np.sin(t * 77))
    if z == 1.0:
        return frame
    w2, h2 = int(W / z), int(H / z)
    x0, y0 = (W - w2) // 2 + sh, (H - h2) // 2 - sh // 2
    return frame.crop((x0, y0, x0 + w2, y0 + h2)).resize((W, H), Image.BILINEAR)


def draw_surprise(frame, t):
    global COIN
    lt = t - T20K
    if lt < 0 or lt > 2.0:
        return
    if COIN is None:
        COIN = coin_sprite()
    for c in _coins:                                  # coin rain
        y = c["y0"] + c["vy"] * lt + 600 * lt * lt
        if y > H + 100:
            continue
        sx = abs(np.cos(c["ph"] + c["sp"] * lt))
        w2, h2 = max(4, int(COIN.width * c["sc"] * sx)), int(COIN.height * c["sc"])
        frame.alpha_composite(COIN.resize((w2, h2)), (int(c["x"] + c["vx"] * lt - w2 / 2), int(y)))
    if lt < 1.8:                                      # big pop text
        def mk():
            f1 = font(120)
            im = Image.new("RGBA", (1000, 330), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.text((500, 95), "UP TO", font=font(64), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=ORANGE)
            d.text((500, 215), "20K COINS!", font=f1, fill=YELLOW, anchor="mm", stroke_width=12, stroke_fill=ORANGE)
            return im
        im = panel(("20k",), mk)
        sc = back(lt / 0.35) * (1 + 0.04 * np.sin(lt * 14)) * ease((1.8 - lt) / 0.2)
        r = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
        r = r.rotate(-6 * (1 - ease(lt / 0.4)), expand=True, resample=Image.BICUBIC)
        frame.alpha_composite(r, (int(W / 2 - r.width / 2), int(1130 - r.height / 2)))
    if lt < 0.18:                                     # flash
        a = int(200 * (1 - lt / 0.18))
        frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, a)))


def draw_shock(frame, t):
    lt = t - SHOCK
    if not 0 <= lt < SHOCK_END - SHOCK:
        return
    out_k = ease((SHOCK_END - t) / 0.15)
    # comic burst rays behind the text
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rays)
    cx, cy = W / 2, 470
    rot = lt * 0.8
    for k in range(18):
        a0 = rot + k * 2 * np.pi / 18
        a1 = a0 + np.pi / 30
        col = (255, 214, 0, int(170 * out_k)) if k % 2 else (255, 255, 255, int(120 * out_k))
        R = 620
        d.polygon([(cx, cy), (cx + R * np.cos(a0), cy + R * 0.75 * np.sin(a0)),
                   (cx + R * np.cos(a1), cy + R * 0.75 * np.sin(a1))], fill=col)
    # fade the rays out towards the edges so the face below stays clear
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([cx - 560, cy - 330, cx + 560, cy + 330], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(70))
    rays.putalpha(Image.fromarray((np.array(rays.split()[3]).astype(np.float32) * np.array(m) / 255).astype(np.uint8)))
    frame.alpha_composite(rays)

    def mk():
        im = Image.new("RGBA", (1060, 420), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        dd.text((530, 120), "LEBIH BERBALOI", font=fit_font("LEBIH BERBALOI", 1000, 118), fill=YELLOW,
                anchor="mm", stroke_width=14, stroke_fill=ORANGE)
        dd.text((530, 270), "UNTUK SEMUA!", font=fit_font("UNTUK SEMUA!", 960, 124), fill=WHITE,
                anchor="mm", stroke_width=14, stroke_fill=ORANGE)
        dd.text((530, 375), "More Value In Every Way", font=font(44), fill=WHITE, anchor="mm",
                stroke_width=6, stroke_fill=INK)
        return im
    im = panel(("shock",), mk)
    sc = (1 + 1.2 * max(0, 1 - lt / 0.18) ** 2) * out_k
    jx = int(9 * np.sin(t * 61)) if lt > 0.18 else 0
    jy = int(7 * np.cos(t * 53)) if lt > 0.18 else 0
    ang = 4 * np.sin(t * 40) * max(0.3, 1 - lt / 0.6)
    r = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    r = r.rotate(ang, expand=True, resample=Image.BICUBIC)
    frame.alpha_composite(r, (int(W / 2 - r.width / 2 + jx), int(470 - r.height / 2 + jy)))
    # "!!" marks
    for k, (x, y) in enumerate([(110, 200), (970, 210)]):
        a = ease((lt - 0.1 - k * 0.06) / 0.15) * out_k
        if a > 0:
            ImageDraw.Draw(frame).text((x + jx, y), "!!", font=font(int(110 * a) + 1), fill=YELLOW,
                                       anchor="mm", stroke_width=8, stroke_fill=ORANGE)


def draw_draft(frame, t=0.0):
    d = ImageDraw.Draw(frame)

    d.rounded_rectangle([W - 210, 30, W - 30, 82], 14, fill=(0, 0, 0, 140))
    d.text((W - 120, 56), "PREVIEW", font=font(28), fill=YELLOW, anchor="mm")


# ------------------------------------------------------------------ pass 2: composite
dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav_path,
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-profile:v", "high", "-level", "4.1", "-r", str(FPS), "-g", str(FPS * 2),
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-ar", "48000", "-ac", "2",
                        "-af", "volume=0.8,alimiter=limit=0.7:level=false", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT],
                       stdin=subprocess.PIPE)
BEAUTY = {"hook_0", "s1a_0", "s1c_1", "s2b_3", "s3a", "s3b", "s3c", "s4a", "s4b", "s5"}                            # clips that get the face retouch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beautify import Beautifier                # noqa: E402
BEAUTY_FX = Beautifier(os.path.join(M, "models", "face_landmarker.task"), lip_alpha=0.0, smooth=0.55, teeth=0.75)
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
    if s["v"][0] == "image":
        draw_image_seg(frame, s, lt)
    elif s["v"][0] == "end":
        draw_end(frame, lt)
    if s["id"] in BEAUTY or s["id"].rsplit("_", 1)[0] in BEAUTY:                       # light skin retouch + sheer lip tint
        frame = Image.fromarray(BEAUTY_FX(np.array(frame.convert("RGB")))).convert("RGBA")
    frame = punch_zoom(frame, t)
    for o in OVL:
        if o[0] <= t < o[1]:
            draw_overlay(frame, t, o)
    draw_surprise(frame, t)
    draw_shock(frame, t)
    draw_sub(frame, t)
    if not FINAL:
        draw_draft(frame, t)
    enc.stdin.write(frame.convert("RGB").tobytes())
    if fi % 300 == 0:
        print(f"{fi}/{NF}", flush=True)
enc.stdin.close()
enc.wait()
dec.kill()
print("done", OUT)
