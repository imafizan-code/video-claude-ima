#!/usr/bin/env python3
"""Generates the HyperFrames project (index.html + compositions/*.html) for the
Garnier Bright Complete Clinical Serum TikTok review.

All times in this file are GLOBAL seconds on the final video timeline.
Edit the EDL / POPUPS / CAPTIONS tables, then run:  python3 tools/build.py
"""
import json, os, textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
TOTAL = 56.15

# Garnier-inspired palette
YEL, GRN, DGRN, WHT, INK = "#FFD200", "#00A859", "#0B5E35", "#FFFFFF", "#10261A"

# ---------------------------------------------------------------- EDL ----
# id, file, start, dur, media_start, has_audio, zoom(from,to), fade_in
EDL = [
    ("v01", "1775r", 0.00, 1.80, 0.30, False, (1.00, 1.05), 0),
    ("v02", "1781r", 1.80, 3.00, 0.00, True,  (1.06, 1.00), 0),
    ("v03", "1780r", 4.80, 6.60, 0.00, False, (1.00, 1.06), 0),
    ("v04", "1780",  11.20, 1.60, 7.10, False, (1.00, 1.05), 0.2),
    ("v05", "1777",  12.80, 3.40, 0.00, True,  (1.00, 1.06), 0),
    ("v06", "1780",  16.00, 2.00, 10.80, False, (1.04, 1.00), 0.2),
    ("v07", "1805r", 18.00, 4.40, 1.95, True,  (1.00, 1.05), 0),
    ("v08", "1806r", 22.40, 3.60, 0.60, False, (1.00, 1.05), 0),
    ("v09", "1803",  25.80, 1.60, 0.00, False, (1.00, 1.10), 0.2),
    ("v10", "1806r", 27.40, 1.45, 7.30, True,  (1.00, 1.03), 0),
    ("v11", "1806r", 28.85, 1.50, 10.95, True, (1.07, 1.10), 0),
    ("v12", "1803",  30.15, 1.60, 1.00, False, (1.04, 1.12), 0.2),
    ("v13", "1807r", 31.75, 7.15, 0.00, True,  (1.00, 1.05), 0),
    ("v14", "1807r", 38.90, 2.30, 7.15, True,  (1.10, 1.14), 0),   # texture punch-in
    ("v15", "1807r", 41.20, 1.45, 12.35, True, (1.03, 1.06), 0),
]
# section transitions: white flash + whoosh
FLASHES = [1.80, 4.80, 18.00, 31.75, 42.65, 50.65]

SCENES = [  # id, start, end
    ("hook", 0.00, 4.80),
    ("serum", 4.80, 18.00),
    ("masks", 18.00, 42.65),
    ("promo", 42.65, 50.65),
    ("cta", 50.65, TOTAL),
]

# music volume envelope (global t, v) — voice segments ducked to ~0.15
MUSIC = [(0, 0.34), (1.75, 0.34), (1.95, 0.15), (4.75, 0.15), (4.95, 0.34), (12.7, 0.34),
         (12.9, 0.15), (15.95, 0.15), (16.15, 0.34), (17.95, 0.34), (18.1, 0.15), (22.35, 0.15),
         (22.55, 0.32), (27.35, 0.32), (27.5, 0.15), (30.3, 0.15), (30.45, 0.30), (31.7, 0.30),
         (31.85, 0.15), (42.5, 0.15), (42.75, 0.40), (54.9, 0.40), (TOTAL, 0.0)]

# sound effects: (global t, name, volume)
SFX = [
    (0.06, "whoosh-short", 0.35), (0.45, "pop", 0.45), (0.55, "sparkle", 0.25),
    (1.74, "whoosh", 0.30), (1.95, "pop", 0.40), (4.26, "sparkle", 0.25),
    (4.74, "whoosh", 0.30), (4.86, "pop", 0.45), (5.05, "sparkle", 0.25),
    (6.98, "whoosh-short", 0.35), (9.18, "pop", 0.40), (9.3, "sparkle", 0.2),
    (12.86, "pop", 0.40),
    (17.94, "whoosh", 0.30), (18.75, "pop", 0.40), (18.97, "click-soft", 0.45), (19.19, "pop", 0.40),
    (22.43, "whoosh-short", 0.35), (24.28, "whoosh-short", 0.35),
    (28.02, "pop", 0.45), (28.12, "sparkle", 0.25), (30.15, "whoosh-short", 0.3), (30.3, "sparkle", 0.25),
    (31.69, "whoosh", 0.30), (32.3, "pop", 0.40), (36.4, "pop", 0.40), (38.92, "pop", 0.40),
    (39.0, "sparkle", 0.22), (41.25, "sparkle", 0.28),
    (42.59, "whoosh", 0.32), (42.75, "pop", 0.45), (43.35, "click-soft", 0.45), (44.15, "pop", 0.40),
    (45.35, "pop", 0.40), (46.55, "sparkle", 0.28),
    (50.59, "whoosh", 0.32), (50.85, "sparkle", 0.28), (51.35, "pop", 0.38), (52.0, "pop", 0.38),
    (53.2, "chime", 0.25),
]

# --------------------------------------------------------- captions ----
# (start, end, top_y, [words], [highlight word indices])  — her real speech only
CAPTIONS = [
    (12.85, 13.95, 1170, ["Serum", "dia"], []),
    (14.10, 16.00, 1170, ["lembut", "✨"], [0]),
    (18.10, 19.67, 600, ["Ada", "3", "mask,"], [1, 2]),
    (19.67, 20.63, 600, ["korang", "rasa"], []),
    (20.63, 22.35, 600, ["aku", "nak", "cuba", "yang", "mana?"], [4]),
    (27.60, 28.80, 600, ["Saya", "nak", "cuba", "yang", "ini,"], [4]),
    (29.00, 30.28, 600, ["sebab", "teksturnya"], [1]),
    (31.80, 32.33, 600, ["Korang,"], []),
    (32.33, 33.72, 600, ["fresh", "gila!"], [0, 1]),
    (33.72, 34.89, 600, ["Kalau", "muka", "korang"], []),
    (34.89, 36.45, 600, ["kulit", "kering", "ke,"], [0, 1]),
    (36.45, 38.70, 600, ["I", "sangat", "recommend", "sangat."], [2]),
    (38.90, 40.11, 600, ["Tengok", "this", "one,"], []),
    (40.11, 41.15, 600, ["texture", "dia."], [0]),
    (41.30, 42.50, 600, ["Refreshing", "gila!"], [0]),
]


def css_common():
    return f"""
      .f {{ font-family: 'Montserrat', sans-serif; }}
      .abs {{ position: absolute; }}
      .in {{ position: absolute; inset: 0; }}
      .stk {{ position: absolute; background: #fff; padding: 8px; border-radius: 22px;
              box-shadow: 0 0 0 4px {YEL}, 0 10px 30px rgba(0,0,0,.35); overflow: hidden; }}
      .stk img {{ display: block; width: 100%; height: 100%; object-fit: cover; border-radius: 15px; }}
      .chip {{ position: absolute; font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: 28px;
               letter-spacing: .06em; color: {DGRN}; background: {YEL}; padding: 6px 16px; border-radius: 999px;
               white-space: nowrap; box-shadow: 0 4px 14px rgba(0,0,0,.25); }}
      .big {{ position: absolute; font-family: 'Montserrat', sans-serif; font-weight: 900; color: #fff;
              line-height: .98; letter-spacing: -.01em; -webkit-text-stroke: 3px {DGRN}; paint-order: stroke fill;
              text-shadow: 0 6px 0 {DGRN}, 0 10px 24px rgba(0,0,0,.45); }}
      .big .y {{ color: {YEL}; }}
      .card {{ position: absolute; background: rgba(255,255,255,.94); border-radius: 30px;
               box-shadow: 0 0 0 4px {YEL}, 0 14px 40px rgba(0,0,0,.35); }}
      .ttl {{ position: absolute; font-family: 'Montserrat', sans-serif; font-weight: 900; color: {DGRN};
              line-height: 1.04; font-size: 34px; }}
      .bul {{ position: absolute; font-family: 'Montserrat', sans-serif; font-weight: 700; color: {INK};
              font-size: 29px; line-height: 1.15; display: flex; align-items: center; gap: 12px; white-space: nowrap; }}
      .bul svg {{ flex: none; }}
      .spk {{ position: absolute; width: 46px; height: 46px; }}
    """


SPARK = f'<svg viewBox="0 0 40 40" width="100%" height="100%"><path d="M20 0 C21.5 13 27 18.5 40 20 C27 21.5 21.5 27 20 40 C18.5 27 13 21.5 0 20 C13 18.5 18.5 13 20 0Z" fill="{YEL}" stroke="#fff" stroke-width="1.5"/></svg>'
SPARK_W = '<svg viewBox="0 0 40 40" width="100%" height="100%"><path d="M20 0 C21.5 13 27 18.5 40 20 C27 21.5 21.5 27 20 40 C18.5 27 13 21.5 0 20 C13 18.5 18.5 13 20 0Z" fill="#fff"/></svg>'

ICONS = {
    "drop": f'<svg width="38" height="38" viewBox="0 0 24 24"><path d="M12 2C9 7 5 10.5 5 15a7 7 0 0 0 14 0c0-4.5-4-8-7-13z" fill="#2E9BE6"/><path d="M9 15a3 3 0 0 0 3 3" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/></svg>',
    "shield": f'<svg width="38" height="38" viewBox="0 0 24 24"><path d="M12 2l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5z" fill="{GRN}"/><path d="M8 12l3 3 5-6" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "glow": f'<svg width="38" height="38" viewBox="0 0 40 40"><path d="M20 0 C21.5 13 27 18.5 40 20 C27 21.5 21.5 27 20 40 C18.5 27 13 21.5 0 20 C13 18.5 18.5 13 20 0Z" fill="{YEL}" stroke="{DGRN}" stroke-width="2"/></svg>',
    "snow": '<svg width="38" height="38" viewBox="0 0 24 24" stroke="#1E88E5" stroke-width="2.2" stroke-linecap="round" fill="none"><path d="M12 2v20M3.3 7l17.4 10M3.3 17L20.7 7M9 3.5l3 2.5 3-2.5M9 20.5l3-2.5 3 2.5"/></svg>',
}

CITRUS = f'''<svg viewBox="0 0 200 200" width="100%" height="100%">
  <circle cx="100" cy="100" r="92" fill="#FF9F1C" stroke="#fff" stroke-width="8"/>
  <circle cx="100" cy="100" r="74" fill="#FFD166"/>
  <g stroke="#FFF4D6" stroke-width="7" stroke-linecap="round">
    {''.join(f'<line x1="100" y1="100" x2="{100+74*__import__("math").cos(a*__import__("math").pi/4):.1f}" y2="{100+74*__import__("math").sin(a*__import__("math").pi/4):.1f}"/>' for a in range(8))}
  </g>
  <circle cx="100" cy="100" r="12" fill="#FFF4D6"/>
  <path d="M150 30 q22 -24 40 -6 q-18 22 -40 6z" fill="{GRN}"/>
</svg>'''

TXA = f'''<svg viewBox="0 0 200 200" width="100%" height="100%">
  <circle cx="100" cy="100" r="94" fill="#E6F7EE" stroke="{GRN}" stroke-width="6"/>
  <g fill="none" stroke="{DGRN}" stroke-width="7" stroke-linejoin="round">
    <polygon points="78,60 112,60 129,90 112,120 78,120 61,90"/>
    <line x1="129" y1="90" x2="160" y2="90"/><line x1="61" y1="90" x2="38" y2="128"/>
    <line x1="112" y1="120" x2="128" y2="150"/>
  </g>
  <circle cx="166" cy="90" r="12" fill="#E53935"/><circle cx="34" cy="134" r="12" fill="#1E88E5"/>
  <circle cx="132" cy="156" r="11" fill="#E53935"/>
  <text x="100" y="186" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="26" fill="{DGRN}">TXA</text>
</svg>'''

NIA = f'''<svg viewBox="0 0 200 200" width="100%" height="100%">
  <circle cx="100" cy="100" r="94" fill="#FFF8D6" stroke="{YEL}" stroke-width="8"/>
  <path d="M100 26 C80 60 56 82 56 112 a44 44 0 0 0 88 0 c0-30-24-52-44-86z" fill="#FFE57A" stroke="#E0A800" stroke-width="5"/>
  <text x="100" y="128" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="46" fill="{DGRN}">B3</text>
  <path d="M78 98 q-6 14 4 26" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round"/>
</svg>'''

ARROW = f'<svg viewBox="0 0 60 90" width="100%" height="100%"><path d="M30 4 C 44 30, 14 50, 30 78" stroke="{YEL}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M16 64 L30 84 L44 64" stroke="{YEL}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'

CART = f'<svg viewBox="0 0 64 64" width="100%" height="100%"><circle cx="32" cy="32" r="31" fill="{GRN}"/><path d="M14 18h6l5 22h20l5-15H23" stroke="#fff" stroke-width="4" fill="none" stroke-linejoin="round" stroke-linecap="round"/><circle cx="27" cy="47" r="3.5" fill="#fff"/><circle cx="43" cy="47" r="3.5" fill="#fff"/></svg>'
BAG = f'<svg viewBox="0 0 64 64" width="100%" height="100%"><circle cx="32" cy="32" r="31" fill="{YEL}"/><path d="M18 24h28l-2 24H20z" fill="#fff" stroke="{DGRN}" stroke-width="3" stroke-linejoin="round"/><path d="M25 26v-5a7 7 0 0 1 14 0v5" stroke="{DGRN}" stroke-width="3" fill="none" stroke-linecap="round"/></svg>'
TAG = f'<svg viewBox="0 0 64 64" width="100%" height="100%"><circle cx="32" cy="32" r="31" fill="#fff" stroke="{GRN}" stroke-width="3"/><path d="M16 30V18h12l20 20-12 12z" fill="{GRN}"/><circle cx="23" cy="25" r="3" fill="#fff"/></svg>'


# ------------------------------------------------------------ helpers ----
class Scene:
    def __init__(self, sid, start, end):
        self.sid, self.start, self.end = sid, start, end
        self.html, self.js = [], []

    def L(self, t):  # global -> local
        return round(t - self.start, 3)

    def clip(self, eid, t0, t1, style, inner, z=10, cls=""):
        self.html.append(
            f'<div id="{eid}" class="clip abs {cls}" data-start="{self.L(t0)}" data-duration="{round(t1 - t0, 3)}" '
            f'data-track-index="1" style="{style};z-index:{z}">{inner}</div>')

    def tw(self, code):
        self.js.append(code)

    # standard pop in / exit on the .in child of a clip
    def pop(self, eid, t0, t1, kind="pop", bounce=True):
        a, b = self.L(t0), self.L(t1)
        sel = f"#{eid} > .in"
        if kind == "pop":
            self.tw(f'tl.fromTo("{sel}",{{scale:0.2,opacity:0,y:40}},{{scale:1,opacity:1,y:0,duration:0.45,ease:"back.out(2.4)"}},{a});')
        elif kind == "slide":
            self.tw(f'tl.fromTo("{sel}",{{x:-760,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"power3.out"}},{a});')
        elif kind == "float":
            self.tw(f'tl.fromTo("{sel}",{{y:120,opacity:0,scale:0.9}},{{y:0,opacity:1,scale:1,duration:0.6,ease:"power2.out"}},{a});')
        if bounce:
            n = max(1, int((b - a - 0.9) / 0.7))
            if kind == "float":
                self.tw(f'tl.to("{sel}",{{y:-14,duration:0.7,ease:"sine.inOut",yoyo:true,repeat:{n}}},{a + 0.6});')
            else:
                self.tw(f'tl.to("{sel}",{{y:-10,duration:0.35,ease:"sine.inOut",yoyo:true,repeat:{n * 2 - 1 if n > 1 else 1}}},{a + 0.45});')
        self.tw(f'tl.to("{sel}",{{scale:0.85,opacity:0,duration:0.2,ease:"power2.in",overwrite:false}},{round(b - 0.22, 3)});')

    def sparkles(self, eid, t0, t1, pts, white=False):
        """pts: list of (x,y,size) absolute positions."""
        a = self.L(t0)
        inner = "".join(
            f'<div class="spk s{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px">{SPARK_W if white else SPARK}</div>'
            for i, (x, y, s) in enumerate(pts))
        self.clip(eid, t0, t1, "left:0;top:0;width:1080px;height:1920px", inner, z=30, cls="")
        for i in range(len(pts)):
            st = round(a + 0.08 * i, 3)
            self.tw(f'tl.fromTo("#{eid} .s{i}",{{scale:0,rotation:-60,opacity:0}},{{scale:1,rotation:0,opacity:1,duration:0.35,ease:"back.out(3)"}},{st});')
            self.tw(f'tl.to("#{eid} .s{i}",{{scale:0.55,opacity:0.7,duration:0.45,ease:"sine.inOut",yoyo:true,repeat:{max(1, int((t1 - t0 - 0.8) / 0.45))}}},{round(st + 0.35, 3)});')

    def render(self):
        body = "\n    ".join(self.html)
        js = "\n      ".join(self.js)
        opaque = self.sid in ("promo", "cta")
        return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: visible; {'' if opaque else 'background: transparent;'} }}
    {css_common()}
    {EXTRA_CSS.get(self.sid, '')}
  </style>
  <div id="root" data-composition-id="{self.sid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
    {body}
  </div>
  <script>
      const tl = gsap.timeline({{ paused: true }});
      {js}
      window.__timelines["{self.sid}"] = tl;
  </script>
</template>
"""


EXTRA_CSS = {}


def sticker(src, x, y, w, h, rot=0, extra=""):
    return f'<div class="stk" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg);{extra}"><img src="assets/img/{src}" alt=""></div>'


# ============================================================= HOOK ======
def build_hook():
    s = Scene("hook", 0, 4.80)
    # "STRUGGLING WITH DARK SPOTS?" — big bold, top zone above head
    s.clip("hk-q", 0.08, 1.80, "left:0;top:300px;width:1080px;height:240px",
           '<div class="in">'
           '<div class="big hk-w1" style="left:0;width:1080px;top:0;text-align:center;font-size:64px">STRUGGLING WITH</div>'
           '<div class="big hk-w2" style="left:0;width:1080px;top:76px;text-align:center;font-size:118px"><span class="y">DARK SPOTS?</span></div>'
           '</div>', z=20)
    s.tw('tl.fromTo("#hk-q .hk-w1",{scale:1.8,opacity:0},{scale:1,opacity:1,duration:0.3,ease:"power4.out"},0.0);')
    s.tw('tl.fromTo("#hk-q .hk-w2",{scale:2.2,opacity:0},{scale:1,opacity:1,duration:0.32,ease:"back.out(1.8)"},0.16);')
    s.tw('tl.fromTo("#hk-q .hk-w2",{rotation:0},{rotation:-2,duration:0.08,yoyo:true,repeat:3,ease:"none"},0.48);')
    s.tw('tl.to("#hk-q > .in",{opacity:0,scale:0.92,duration:0.15,ease:"power2.in"},1.56);')
    # serum box sticker pops beside the head (right), with glow + sparkles
    s.clip("hk-box", 0.45, 1.80, "left:790px;top:560px;width:170px;height:250px",
           '<div class="in glow">' + sticker("serum_box.jpg", 0, 0, 170, 250, 6) + '</div>', z=22)
    s.pop("hk-box", 0.45, 1.80)
    s.tw('tl.fromTo("#hk-box .stk",{boxShadow:"0 0 0 4px #FFD200, 0 0 0px 0px rgba(255,210,0,0)"},{boxShadow:"0 0 0 5px #FFD200, 0 0 40px 14px rgba(255,210,0,.85)",duration:0.4,yoyo:true,repeat:2,ease:"sine.inOut"},0.6);')
    s.sparkles("hk-sp", 0.5, 1.80, [(770, 545, 40), (930, 600, 34), (945, 770, 44), (775, 790, 30)])
    # "NO DARK SPOT RELAPSE EVER AGAIN!" — her own words, revealed word by word
    words = [("NO", 1.96, 0, "y"), ("DARK", 2.64, 0, ""), ("SPOT", 3.02, 0, ""),
             ("RELAPSE", 3.30, 1, "y"), ("EVER", 3.72, 2, ""), ("AGAIN!", 4.28, 2, "y")]
    lines = {0: [], 1: [], 2: []}
    for i, (w, t, ln, c) in enumerate(words):
        lines[ln].append(f'<span class="nw nw{i} {c}" style="display:inline-block">{w}</span>')
    inner = '<div class="in">' + "".join(
        f'<div class="big" style="left:0;width:1080px;top:{ln * 82}px;text-align:center;font-size:{78 if ln != 1 else 84}px;word-spacing:.12em">{" ".join(lines[ln])}</div>'
        for ln in range(3)) + '</div>'
    s.clip("hk-no", 1.86, 4.80, "left:0;top:296px;width:1080px;height:250px", inner, z=20)
    for i, (w, t, ln, c) in enumerate(words):
        s.tw(f'tl.fromTo("#hk-no .nw{i}",{{scale:2,opacity:0,y:-20}},{{scale:1,opacity:1,y:0,duration:0.22,ease:"back.out(2.5)"}},{s.L(t - 0.04)});')
    s.tw('tl.to("#hk-no > .in",{opacity:0,y:-30,duration:0.18,ease:"power2.in"},4.58);')
    s.sparkles("hk-sp2", 4.28, 4.80, [(150, 470, 40), (890, 300, 36)])
    return s


# ============================================================ SERUM ======
def ingredient_card(s, eid, t0, t1, icon_svg, chip, big_html, big_size, kind):
    inner = (f'<div class="in">'
             f'<div class="abs ico" data-layout-ignore style="left:0;top:10px;width:200px;height:200px">{icon_svg}</div>'
             f'<div class="chip" style="left:222px;top:6px">{chip}</div>'
             f'<div class="big" style="left:222px;top:62px;width:640px;font-size:{big_size}px">{big_html}</div>'
             f'</div>')
    s.clip(eid, t0, t1, "left:120px;top:300px;width:840px;height:230px", inner, z=20)
    s.pop(eid, t0, t1, kind)


def build_serum():
    s = Scene("serum", 4.80, 18.00)
    # A. 30X VITAMIN C — pop-up + glow
    ingredient_card(s, "sr-vc", 4.85, 7.00, CITRUS, "ACTIVE 01 · VITAMIN C",
                    '<span class="y">30X</span><br>VITAMIN C', 80, "pop")
    s.tw(f'tl.fromTo("#sr-vc .ico",{{filter:"drop-shadow(0 0 0px rgba(255,190,0,0))"}},{{filter:"drop-shadow(0 0 26px rgba(255,190,0,1))",duration:0.45,yoyo:true,repeat:3,ease:"sine.inOut"}},{s.L(5.2)});')
    s.tw(f'tl.fromTo("#sr-vc .big .y",{{textShadow:"0 6px 0 #0B5E35, 0 0 0px rgba(255,210,0,0)"}},{{textShadow:"0 6px 0 #0B5E35, 0 0 30px rgba(255,210,0,1)",duration:0.45,yoyo:true,repeat:3,ease:"sine.inOut"}},{s.L(5.2)});')
    s.tw(f'tl.fromTo("#sr-vc .ico",{{rotation:-20}},{{rotation:15,duration:2,ease:"sine.inOut"}},{s.L(4.95)});')
    s.sparkles("sr-vc-sp", 5.0, 7.0, [(120, 290, 38), (330, 500, 30), (920, 330, 40)])
    # B. TRANEXAMIC ACID — slide-in
    ingredient_card(s, "sr-tx", 7.00, 9.20, TXA, "ACTIVE 02 · TRANEXAMIC ACID",
                    'HELPS TARGET<br><span class="y">DARK SPOTS</span>', 64, "slide")
    # C. NIACINAMIDE — floating
    ingredient_card(s, "sr-ni", 9.20, 11.30, NIA, "ACTIVE 03 · NIACINAMIDE",
                    'MAINTAINS SKIN<br><span class="y">BRIGHTNESS</span>', 60, "float")
    s.sparkles("sr-ni-sp", 9.4, 11.3, [(140, 300, 34), (900, 470, 36)])
    # product name when she says "Serum dia ..." on the texture shot (face at top of this shot -> card goes low)
    s.clip("sr-name", 12.85, 16.00, "left:120px;top:900px;width:660px;height:262px",
           '<div class="in">' + sticker("serum_bottle.jpg", 0, 0, 175, 258, -5) +
           '<div class="abs" style="left:200px;top:40px;width:460px">'
           '<div class="chip" style="position:relative;display:inline-block;font-size:30px">GARNIER</div>'
           f'<div class="ttl" style="position:relative;margin-top:10px;color:#fff;font-size:42px;-webkit-text-stroke:2px {DGRN};paint-order:stroke fill;text-shadow:0 4px 0 {DGRN},0 8px 18px rgba(0,0,0,.4)">BRIGHT COMPLETE<br>CLINICAL SERUM</div>'
           '</div></div>', z=20)
    s.pop("sr-name", 12.85, 16.00)
    s.tw(f'tl.fromTo("#sr-name .stk",{{boxShadow:"0 0 0 4px #FFD200, 0 0 0 0 rgba(255,210,0,0)"}},{{boxShadow:"0 0 0 5px #FFD200, 0 0 32px 10px rgba(255,210,0,.8)",duration:0.5,yoyo:true,repeat:3}},{s.L(13.2)});')
    s.sparkles("sr-name-sp", 13.0, 16.0, [(100, 880, 38), (290, 1120, 30)])
    return s


# ============================================================ MASKS ======
def spotlight(s, eid, t0, t1, img, title, bullets, kind="pop"):
    bl = "".join(f'<div class="bul" style="left:296px;top:{128 + i * 52}px">{ICONS[ic]}<span>{tx}</span></div>'
                 for i, (ic, tx) in enumerate(bullets))
    inner = ('<div class="in">'
             '<div class="card" style="left:0;top:0;width:840px;height:286px"></div>'
             + sticker(img, 14, 14, 266, 258, -3) +
             f'<div class="ttl" style="left:296px;top:22px;width:530px;font-size:33px">{title}</div>' + bl + '</div>')
    s.clip(eid, t0, t1, "left:120px;top:300px;width:840px;height:286px", inner, z=20)
    s.pop(eid, t0, t1, kind, bounce=False)
    s.tw(f'tl.fromTo("#{eid} .stk",{{y:0}},{{y:-8,duration:0.5,yoyo:true,repeat:{max(1, int((t1 - t0 - 0.7) / 0.5))},ease:"sine.inOut"}},{s.L(t0 + 0.5)});')


def benefit(s, eid, t0, t1, icon, text, sub=None):
    inner = ('<div class="in" style="display:flex;justify-content:center">'
             f'<div class="abs" style="left:0;width:840px;top:0;text-align:center">'
             f'<div class="big" style="position:relative;display:inline-block;font-size:76px">'
             f'<span style="display:inline-block;width:70px;height:70px;vertical-align:-6px;margin-right:12px">{icon}</span>{text}</div>'
             + (f'<div style="margin-top:12px"><span class="chip" style="position:relative">{sub}</span></div>' if sub else '') +
             '</div></div>')
    s.clip(eid, t0, t1, "left:120px;top:330px;width:840px;height:180px", inner, z=20)
    s.pop(eid, t0, t1)


def build_masks():
    s = Scene("masks", 18.00, 42.65)
    # "Ada 3 mask" — the real photo of all three packs (nothing cut off), above the head
    s.clip("mk-trio", 18.75, 22.35, "left:362px;top:296px;width:356px;height:290px",
           '<div class="in">' + sticker("mask_trio.jpg", 0, 0, 316, 290, -3) + '</div>', z=20)
    s.pop("mk-trio", 18.75, 22.35)
    s.tw(f'tl.fromTo("#mk-trio .stk",{{boxShadow:"0 0 0 4px #FFD200, 0 0 0 0 rgba(255,210,0,0)"}},{{boxShadow:"0 0 0 5px #FFD200, 0 0 36px 12px rgba(255,210,0,.85)",duration:0.45,yoyo:true,repeat:3}},{s.L(19.0)});')
    s.clip("mk-3", 18.85, 22.35, "left:700px;top:330px;width:200px;height:120px",
           f'<div class="in"><div class="big" style="left:0;top:0;font-size:96px"><span class="y">x3</span></div></div>', z=21)
    s.pop("mk-3", 18.85, 22.35)
    s.sparkles("mk-t-sp", 18.9, 22.3, [(300, 290, 38), (690, 520, 30), (905, 300, 40)])
    spotlight(s, "mk-br", 22.45, 24.30, "mask_trio_barrier.jpg", "GARNIER HYALURON+<br>BARRIER REPAIR<br>SERUM MASK",
              [("drop", "Hydrates &amp; repairs skin barrier"), ("shield", "Suitable for sensitive skin")], "slide")
    spotlight(s, "mk-gl", 24.30, 27.35, "mask_trio_glass.jpg", "GARNIER HYALURON<br>GLASS SKIN<br>JELLY SHEET MASK",
              [("glow", "Glass-like glow in 15 min"), ("snow", "Hydration &amp; cooling")], "slide")
    # CryoJelly chosen — "Saya nak cuba yang ini"
    s.clip("mk-cj", 27.95, 30.15, "left:120px;top:296px;width:840px;height:294px",
           '<div class="in">' + sticker("mask_cryo_full.jpg", 70, 0, 194, 290, -5) +
           f'<div class="ttl" style="left:296px;top:52px;width:540px;color:#fff;font-size:50px;-webkit-text-stroke:2px {DGRN};paint-order:stroke fill;text-shadow:0 4px 0 {DGRN},0 8px 18px rgba(0,0,0,.4)">HYALURONIC<br><span style="color:{YEL}">CRYOJELLY</span> MASK</div>'
           '<div class="chip" style="left:268px;top:186px">ANTI-FATIGUE JELLY SHEET MASK</div>'
           f'<div class="abs arw" style="left:0;top:190px;width:52px;height:82px">{ARROW}</div>'
           '</div>', z=20)
    s.pop("mk-cj", 27.95, 30.15)
    s.tw(f'tl.fromTo("#mk-cj .stk",{{boxShadow:"0 0 0 4px #FFD200, 0 0 0 0 rgba(255,210,0,0)"}},{{boxShadow:"0 0 0 5px #FFD200, 0 0 34px 12px rgba(255,210,0,.85)",duration:0.45,yoyo:true,repeat:3}},{s.L(28.3)});')
    s.tw(f'tl.fromTo("#mk-cj .arw",{{y:-10,opacity:0}},{{y:6,opacity:1,duration:0.4,yoyo:true,repeat:3,ease:"sine.inOut"}},{s.L(28.2)});')
    s.sparkles("mk-cj-sp", 28.0, 30.1, [(160, 285, 36), (940, 300, 32), (400, 560, 26)])
    # packaging close-up: -7°C
    s.clip("mk-7c", 30.20, 31.72, "left:120px;top:300px;width:840px;height:260px",
           '<div class="in">'
           f'<div class="big" style="left:0;width:840px;top:0;text-align:center;font-size:150px"><span class="y">-7°C</span></div>'
           '<div class="big" style="left:0;width:840px;top:160px;text-align:center;font-size:62px">INSTANT SKIN COOLING</div>'
           '</div>', z=20)
    s.pop("mk-7c", 30.20, 31.72)
    s.sparkles("mk-7c-sp", 30.25, 31.7, [(150, 330, 40), (900, 300, 44), (880, 520, 30)], white=True)
    # wearing the mask
    benefit(s, "mk-b1", 32.30, 36.35, ICONS["snow"].replace('width="38" height="38"', 'width="70" height="70"'), "INSTANT COOLING")
    s.sparkles("mk-b1-sp", 32.4, 36.3, [(130, 320, 36), (930, 470, 34)], white=True)
    benefit(s, "mk-b2", 36.40, 38.85, ICONS["drop"].replace('width="38" height="38"', 'width="70" height="70"'),
            "DRY SKIN?", "HIGHLY RECOMMENDED")
    # product pop-up when she says "this one"
    s.clip("mk-cj2", 38.92, 41.15, "left:120px;top:296px;width:840px;height:294px",
           '<div class="in">' + sticker("mask_cryo_full.jpg", 90, 0, 194, 290, 5) +
           f'<div class="ttl" style="left:316px;top:60px;width:520px;color:#fff;font-size:50px;-webkit-text-stroke:2px {DGRN};paint-order:stroke fill;text-shadow:0 4px 0 {DGRN},0 8px 18px rgba(0,0,0,.4)">HYALURONIC<br><span style="color:{YEL}">CRYOJELLY</span></div>'
           '<div class="chip" style="left:316px;top:190px">JELLY TEXTURE</div>'
           '</div>', z=20)
    s.pop("mk-cj2", 38.92, 41.15)
    s.sparkles("mk-cj2-sp", 39.0, 41.1, [(160, 290, 34), (930, 330, 34)])
    benefit(s, "mk-b3", 41.25, 42.62, ICONS["glow"].replace('width="38" height="38"', 'width="70" height="70"'), "15-MINUTE REFRESH")
    s.sparkles("mk-b3-sp", 41.3, 42.6, [(140, 300, 40), (920, 310, 40), (520, 270, 28)])
    return s


# ============================================================ PROMO ======
EXTRA_CSS["promo"] = f"""
  .bg {{ position:absolute; inset:0; background: radial-gradient(120% 70% at 50% 18%, #FFF6C2 0%, #FFE45C 38%, {YEL} 62%, #9BD77A 100%); }}
  .dot {{ position:absolute; border-radius:50%; background: rgba(255,255,255,.55); }}
  .deal {{ position:absolute; left:120px; width:660px; height:206px; background:#fff; border-radius:28px;
           box-shadow: 0 0 0 4px {GRN}, 0 14px 30px rgba(11,94,53,.25); }}
  .deal .k {{ position:absolute; left:206px; top:34px; font-family:Montserrat; font-weight:900; font-size:30px; color:{GRN}; letter-spacing:.04em; }}
  .deal .v {{ position:absolute; left:206px; top:76px; width:440px; font-family:Montserrat; font-weight:900; font-size:40px; color:{INK}; line-height:1.05; }}
"""


def build_promo():
    s = Scene("promo", 42.65, 50.65)
    dots = "".join(f'<div class="dot d{i}" style="left:{x}px;top:{y}px;width:{r}px;height:{r}px"></div>'
                   for i, (x, y, r) in enumerate([(60, 200, 140), (860, 140, 90), (900, 1350, 180), (40, 1500, 110), (700, 1700, 70), (300, 90, 50)]))
    s.html.append(f'<div class="bg"></div>{dots}')
    for i in range(6):
        s.tw(f'tl.fromTo("#root .d{i}",{{y:0}},{{y:{-60 - i * 10},duration:8,ease:"sine.inOut"}},0);')
    s.clip("pr-title", 42.70, 50.65, "left:120px;top:286px;width:840px;height:300px",
           '<div class="in">'
           f'<div class="big" style="left:0;width:840px;top:0;text-align:center;font-size:62px">GARNIER</div>'
           f'<div class="big pr-1212" style="left:0;width:840px;top:62px;text-align:center;font-size:164px;color:{GRN};-webkit-text-stroke:5px #fff;text-shadow:0 10px 0 {DGRN},0 18px 40px rgba(0,0,0,.25)">12.12</div>'
           f'<div class="big" style="left:0;width:840px;top:222px;text-align:center;font-size:70px">SALE!</div>'
           '</div>', z=20)
    s.tw(f'tl.fromTo("#pr-title > .in",{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(1.6)"}},{s.L(42.7)});')
    s.tw(f'tl.fromTo("#pr-title .pr-1212",{{scale:1}},{{scale:1.06,duration:0.5,yoyo:true,repeat:6,ease:"sine.inOut"}},{s.L(43.2)});')
    s.clip("pr-date", 43.30, 50.65, "left:120px;top:600px;width:840px;height:130px",
           '<div class="in" style="text-align:center">'
           f'<div style="display:inline-block;margin-top:0;background:{DGRN};color:{YEL};font-family:Montserrat;font-weight:900;font-size:48px;padding:8px 34px;border-radius:999px;box-shadow:0 8px 20px rgba(0,0,0,.25)">1 – 12 DECEMBER</div>'
           f'<div style="margin-top:14px;font-family:Montserrat;font-weight:900;font-size:40px;color:{DGRN};letter-spacing:.05em">EXCLUSIVE BUNDLE DEALS</div>'
           '</div>', z=20)
    s.tw(f'tl.fromTo("#pr-date > .in",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"power3.out"}},{s.L(43.3)});')
    s.clip("pr-d1", 44.10, 50.65, "left:0;top:744px;width:1080px;height:210px",
           '<div class="in"><div class="deal" style="top:0">'
           + sticker("serum_box.jpg", 16, 10, 168, 186, -4) +
           '<div class="k">SERUM BUNDLE</div><div class="v">Buy 2, Free 3x<br>7.5ml Mochi</div></div></div>', z=20)
    s.tw(f'tl.fromTo("#pr-d1 > .in",{{x:-700,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"power3.out"}},{s.L(44.1)});')
    s.clip("pr-d2", 45.30, 50.65, "left:0;top:966px;width:1080px;height:210px",
           '<div class="in"><div class="deal" style="top:0">'
           + sticker("mask_trio.jpg", 12, 10, 184, 186, 4) +
           '<div class="k">SHEET MASK DEALS</div><div class="v">Buy 10,<br>Free 10</div></div></div>', z=20)
    s.tw(f'tl.fromTo("#pr-d2 > .in",{{x:700,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"power3.out"}},{s.L(45.3)});')
    s.clip("pr-store", 46.50, 50.65, "left:120px;top:1186px;width:660px;height:72px",
           f'<div class="in" style="text-align:center;font-family:Montserrat;font-weight:800;font-size:28px;line-height:1.2;color:{INK}">'
           'Available at Garnier Official<br>Shopee &amp; Lazada Stores.</div>', z=20)
    s.tw(f'tl.fromTo("#pr-store > .in",{{y:20,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"power2.out"}},{s.L(46.5)});')
    # animated shopping icons (decoration, in the side margin)
    for i, (svg, x, y, t) in enumerate([(CART, 820, 780, 44.3), (BAG, 840, 1000, 45.5), (TAG, 810, 1180, 46.6)]):
        s.clip(f"pr-ic{i}", t, 50.65, f"left:{x}px;top:{y}px;width:110px;height:110px",
               f'<div class="in" data-layout-ignore>{svg}</div>', z=21)
        s.tw(f'tl.fromTo("#pr-ic{i} > .in",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.4,ease:"back.out(3)"}},{s.L(t)});')
        s.tw(f'tl.to("#pr-ic{i} > .in",{{y:-16,duration:0.4,yoyo:true,repeat:{int((50.65 - t - 0.6) / 0.4)},ease:"sine.inOut"}},{s.L(t + 0.4)});')
    s.sparkles("pr-sp", 42.9, 50.6, [(140, 300, 44), (900, 330, 50), (150, 600, 34), (930, 640, 30)], white=True)
    return s


# ============================================================== CTA ======
EXTRA_CSS["cta"] = f"""
  .bg {{ position:absolute; inset:0; background: linear-gradient(180deg, #FFFFFF 0%, #FFF7CF 45%, #FFE45C 100%); }}
  .ring {{ position:absolute; left:140px; top:470px; width:800px; height:800px; border-radius:50%;
           background: radial-gradient(circle, rgba(255,210,0,.55) 0%, rgba(255,210,0,0) 68%); }}
"""


def build_cta():
    s = Scene("cta", 50.65, TOTAL)
    s.html.append('<div class="bg"></div><div class="ring"></div>')
    s.tw('tl.fromTo("#root .ring",{scale:0.7,opacity:0.4},{scale:1.1,opacity:1,duration:5.5,ease:"sine.out"},0);')
    s.clip("ct-t1", 50.75, TOTAL, "left:120px;top:296px;width:840px;height:250px",
           '<div class="in">'
           f'<div class="big" style="left:0;width:840px;top:0;text-align:center;font-size:58px">DON\'T MISS</div>'
           f'<div class="big" style="left:0;width:840px;top:66px;text-align:center;font-size:88px"><span style="color:{GRN}">GARNIER 12.12</span></div>'
           f'<div class="big" style="left:0;width:840px;top:160px;text-align:center;font-size:80px">SALE!</div>'
           '</div>', z=20)
    s.tw(f'tl.fromTo("#ct-t1 > .in",{{scale:1.8,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(1.7)"}},{s.L(50.75)});')
    # final product showcase: every Garnier product in the video
    prods = [("serum_box.jpg", 236, 556, 236, 276, -5, 51.20), ("serum_bottle.jpg", 600, 552, 206, 282, 4, 51.35),
             ("mask_cryo_full.jpg", 236, 846, 178, 268, -4, 51.55), ("mask_trio.jpg", 452, 848, 300, 268, 3, 51.70)]
    for i, (img, x, y, w, h, r, t) in enumerate(prods):
        s.clip(f"ct-p{i}", t, TOTAL, f"left:{x}px;top:{y}px;width:{w}px;height:{h}px",
               '<div class="in">' + sticker(img, 0, 0, w, h, r) + '</div>', z=20 + i)
        s.tw(f'tl.fromTo("#ct-p{i} > .in",{{scale:0,y:60}},{{scale:1,y:0,duration:0.45,ease:"back.out(2.2)"}},{s.L(t)});')
        s.tw(f'tl.to("#ct-p{i} > .in",{{y:-12,duration:0.55,yoyo:true,repeat:{int((TOTAL - t - 0.6) / 0.55)},ease:"sine.inOut"}},{round(s.L(t) + 0.45 + 0.1 * i, 3)});')
    s.clip("ct-shop", 53.10, TOTAL, "left:120px;top:1124px;width:660px;height:136px",
           f'<div class="in" style="text-align:center">'
           f'<div style="display:inline-block;background:{GRN};color:#fff;font-family:Montserrat;font-weight:900;font-size:36px;padding:10px 30px;border-radius:999px;box-shadow:0 8px 20px rgba(0,0,0,.2)">SHOP NOW!</div>'
           f'<div style="margin-top:10px;font-family:Montserrat;font-weight:800;font-size:28px;line-height:1.2;color:{INK}">at Garnier Official<br>Shopee &amp; Lazada Stores!</div></div>', z=30)
    s.tw(f'tl.fromTo("#ct-shop > .in",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"power3.out"}},{s.L(53.1)});')
    s.tw(f'tl.fromTo("#ct-shop > .in > div:first-child",{{scale:1}},{{scale:1.08,duration:0.35,yoyo:true,repeat:5,ease:"sine.inOut"}},{s.L(53.6)});')
    s.clip("ct-ic", 53.10, TOTAL, "left:830px;top:1130px;width:110px;height:110px", f'<div class="in" data-layout-ignore>{CART}</div>', z=31)
    s.tw(f'tl.fromTo("#ct-ic > .in",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.4,ease:"back.out(3)"}},{s.L(53.15)});')
    s.sparkles("ct-sp", 51.0, TOTAL, [(120, 520, 40), (930, 520, 44), (110, 1000, 32), (940, 980, 36), (520, 460, 26)])
    return s


# ========================================================= CAPTIONS ======
def build_captions():
    s = Scene("captions", 0, TOTAL)
    s.html.append(f"""<style>
      .cap {{ font-family:'Montserrat',sans-serif; font-weight:900; font-size:56px; color:#fff; text-align:center;
              line-height:1.1; -webkit-text-stroke:9px rgba(0,0,0,.9); paint-order: stroke fill;
              text-shadow: 0 4px 12px rgba(0,0,0,.55); }}
      .cap .hl {{ color:{YEL}; }}
      .cap .w {{ display:inline-block; margin:0 .14em; }}
    </style>""")
    for gi, (a, b, top, words, hl) in enumerate(CAPTIONS):
        spans = "".join(f'<span class="w{" hl" if i in hl else ""}">{w}</span>' for i, w in enumerate(words))
        s.clip(f"cap{gi}", a, b, f"left:120px;top:{top}px;width:840px;height:100px",
               f'<div class="in cap">{spans}</div>', z=40)
        s.tw(f'tl.fromTo("#cap{gi} > .in",{{scale:0.7,opacity:0,y:14}},{{scale:1,opacity:1,y:0,duration:0.16,ease:"back.out(2.5)"}},{a});')
        s.tw(f'tl.to("#cap{gi} > .in",{{opacity:0,duration:0.1,ease:"power2.in"}},{round(b - 0.1, 3)});')
    return s


# ============================================================ INDEX ======
def build_index():
    vids = []
    zjs = []
    for i, (vid, f, st, du, ms, au, (z0, z1), fi) in enumerate(EDL):
        audio = 'data-has-audio="true" data-volume="1"' if au else "muted"
        vids.append(f'<video id="{vid}" class="clip" src="assets/video/{f}.mp4" data-start="{st}" data-duration="{du}" '
                    f'data-media-start="{ms}" data-track-index="0" {audio} playsinline style="z-index:{i + 1}"></video>')
        imm = "true" if i == 0 else "false"
        nxt = EDL[i + 1] if i + 1 < len(EDL) else None
        zend = nxt[2] if nxt and nxt[2] < st + du else st + du  # stop before next clip's crossfade
        zst = st + fi
        zjs.append(f'tl.fromTo("#cam",{{scale:{z0}}},{{scale:{z1},duration:{round(zend - zst, 3)},ease:"none",immediateRender:{imm}}},{round(zst, 3)});')
        if fi:
            zjs.append(f'tl.fromTo("#{vid}",{{opacity:0}},{{opacity:1,duration:{fi},ease:"power1.inOut",immediateRender:false}},{st});')
    for t in FLASHES:
        zjs.append(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:0.75,duration:0.07,ease:"power1.out",immediateRender:false}},{round(t - 0.07, 3)});')
        zjs.append(f'tl.to("#flash",{{opacity:0,duration:0.22,ease:"power2.out"}},{t});')
    hosts = []
    for sid, a, b in SCENES:
        hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                     f'data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="1" data-track-kind="graphics" '
                     f'data-width="{W}" data-height="{H}" style="z-index:{60 if sid in ("promo", "cta") else 40}"></div>')
    hosts.append(f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
                 f'data-start="0" data-duration="{TOTAL}" data-track-index="2" data-track-kind="captions" '
                 f'data-width="{W}" data-height="{H}" style="z-index:70"></div>')
    auto = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": t, "v": v} for t, v in MUSIC]}]})
    aud = [f"<audio id=\"music\" src=\"assets/audio/bgm.mp3\" data-start=\"0\" data-duration=\"{TOTAL}\" data-track-index=\"3\" "
           f"data-volume=\"1\" data-fade-out=\"1.2\" data-automation='{auto}'></audio>"]
    # sfx lanes: avoid overlaps on one lane
    lane_end = []
    for i, (t, name, vol) in enumerate(SFX):
        dur = {"pop": 0.72, "sparkle": 1.8, "whoosh": 0.57, "whoosh-short": 0.57, "click-soft": 0.37, "chime": 2.5}[name]
        lane = next((k for k, e in enumerate(lane_end) if e <= t), None)
        if lane is None:
            lane = len(lane_end); lane_end.append(0)
        lane_end[lane] = t + dur
        aud.append(f'<audio id="sfx{i:02d}" src="assets/sfx/{name}.mp3" data-start="{t}" data-duration="{dur}" '
                   f'data-track-index="{4 + lane}" data-volume="{vol}"></audio>')
    nl = "\n      "
    return f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Garnier Bright Complete Clinical Serum — TikTok review</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
      #cam {{ position: absolute; inset: 0; transform-origin: 50% 40%; }}
      #cam video {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      #flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; z-index: 55; pointer-events: none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
      <div id="cam">
      {nl.join(vids)}
      </div>
      <div id="flash" data-layout-ignore></div>
      {nl.join(hosts)}
      {nl.join(aud)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {nl.join(zjs)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(build_index())
    for fn in (build_hook, build_serum, build_masks, build_promo, build_cta, build_captions):
        sc = fn()
        with open(os.path.join(ROOT, "compositions", sc.sid + ".html"), "w") as f:
            f.write(sc.render())
    print("built", ROOT)
