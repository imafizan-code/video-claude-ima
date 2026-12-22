"""Writes index.html from the cue table below. usage: build.py PROJECT"""
import sys,json
P=sys.argv[1]; D=round(json.load(open(P+'/edl.json'))['total'],3)
chk='<svg class="ic" viewBox="0 0 48 48"><circle cx="24" cy="24" r="22" fill="#12A454"/><path d="M14 25l7 7 14-15" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
bulb='<svg class="big" viewBox="0 0 64 64"><path d="M32 6a19 19 0 0 0-11 34c2 2 3 4 3 7h16c0-3 1-5 3-7A19 19 0 0 0 32 6z" fill="#FFC83D"/><path d="M25 52h14M27 58h10" stroke="#14231A" stroke-width="4" stroke-linecap="round"/><path d="M26 28l6 6 6-6M32 34v12" fill="none" stroke="#14231A" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
watch='<svg class="big" viewBox="0 0 64 64"><path d="M26 5h12M32 5v8M50 15l4 4" stroke="#14231A" stroke-width="5" stroke-linecap="round"/><circle cx="32" cy="37" r="22" fill="#fff" stroke="#14231A" stroke-width="5"/><g id="hand"><path d="M32 37V22" stroke="#12A454" stroke-width="5" stroke-linecap="round"/></g></svg>'
book='<svg class="big" viewBox="0 0 64 64"><path d="M32 16C26 11 16 10 7 12v38c9-2 19-1 25 4 6-5 16-6 25-4V12c-9-2-19-1-25 4z" fill="#DDF6E6" stroke="#12A454" stroke-width="4" stroke-linejoin="round"/><path d="M32 16v38M14 22c4 0 8 0 12 2M14 31c4 0 8 0 12 2M50 22c-4 0-8 0-12 2M50 31c-4 0-8 0-12 2" fill="none" stroke="#12A454" stroke-width="4" stroke-linecap="round"/></svg>'
home='<svg class="big" viewBox="0 0 64 64"><path d="M8 32L32 10l24 22" fill="none" stroke="#14231A" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path d="M15 30v24h34V30L32 15z" fill="#FFC83D"/><path d="M27 54V40h10v14z" fill="#14231A"/></svg>'
duo='<svg class="big" style="width:150px" viewBox="0 0 96 64"><circle cx="30" cy="20" r="12" fill="#14231A"/><path d="M8 58c0-14 9-22 22-22s22 8 22 22z" fill="#14231A"/><rect x="54" y="14" width="34" height="28" rx="9" fill="#12A454"/><path d="M71 14V7" stroke="#12A454" stroke-width="4" stroke-linecap="round"/><circle cx="71" cy="6" r="4" fill="#FFC83D"/><circle cx="64" cy="27" r="3.5" fill="#fff"/><circle cx="78" cy="27" r="3.5" fill="#fff"/><path d="M65 34c4 3 8 3 12 0" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M56 58c0-8 6-12 15-12s15 4 15 12z" fill="#12A454"/></svg>'
chars=lambda s,c:''.join(f'<span class="{c}">{x if x!=" " else "&nbsp;"}</span>' for x in s)
words=lambda s,c:' '.join(f'<span class="{c}">{x}</span>' for x in s.split())
# id, start, end, html, [(selector, time) staged pops]
C=[
('soal',0,2.66,f'<div class="card row"><div class="eq">7 × <b id="q">?</b> = 28</div><div id="w">{watch}</div></div>',[('#w',1.95)]),
('pening',3.25,4.96,'<div class="card photo"><img id="murid" src="assets/murid.jpg" alt=""></div><div class="qm" id="q1">?</div><div class="qm" id="q2">?</div>',[('#q1',3.55),('#q2',3.8)]),
('risau',5.5,6.5,f'<div class="card row">{chk}<span>Jangan risau</span></div>',[]),
('cara',8.15,10.95,f'<div class="card row">{bulb}<span>1 cara<br><em>lebih menarik</em></span></div>',[]),
('jenama',11.25,16.62,'<div class="card"><img id="logo1" class="logo" src="assets/logo.png" alt=""></div><div class="row chips"><div class="chip dark" id="j1">AI Tutor</div><div class="chip" id="j2">YTL AI Labs</div></div>',[('#j1',13.1),('#j2',14.85)]),
('tanya',17.5,21.25,f'<div class="card bubble">{words("Bagaimana cara mudah untuk ingat sifir darab?","tw")}</div>',[]),
('langkah',21.55,24.16,'<div class="card app"><div id="appslot"></div></div><div class="row chips"><div class="num" id="n1">1</div><div class="num" id="n2">2</div><div class="num" id="n3">3</div></div>',[('#n1',22.66),('#n2',23.02),('#n3',23.32)]),
('mudah',24.2,25.98,f'<div class="card row">{chk}<span>Lebih mudah</span></div>',[]),
('silibus',28.6,32.46,f'<div class="chip dark">Selari dengan silibus</div><div class="row chips"><div class="card row sm" id="s1">{chk}<span>KSSR</span></div><div class="card row sm" id="s2">{chk}<span>KSSM</span></div></div>',[('#s1',29.98),('#s2',31.4)]),
('bahasa',33.4,38.44,'<div class="chip dark">4 bahasa</div><div class="grid"><div class="card sm" id="b1">Bahasa Melayu</div><div class="card sm" id="b2">English</div><div class="card sm ta" id="b3">தமிழ்</div><div class="card sm zh" id="b4">中文</div></div>',[('#b1',34.7),('#b2',35.8),('#b3',37.1),('#b4',37.88)]),
('partner',41.45,44.2,f'<div class="card row">{duo}<span>Study<br><em>partner</em></span></div>',[]),
('ulang',45.1,48.26,f'<div class="row chips"><div class="card col" id="u1">{book}<span>Faham<br>pelajaran</span></div><div class="card col" id="u2">{home}<span>Ulang kaji<br>di rumah</span></div></div>',[('#u2',46.75)]),
('cta',48.5,D,f'<img id="logo2" class="logo" src="assets/logo.png" alt=""><div class="card url"><svg class="lock" viewBox="0 0 24 24"><rect x="4" y="10" width="16" height="11" rx="3" fill="#12A454"/><path d="M8 10V7a4 4 0 0 1 8 0v3" fill="none" stroke="#12A454" stroke-width="2.6"/></svg><span>{chars("cikguilmu.ai","ch")}</span></div><div class="chip dark" id="jom">Jom belajar dengan mudah</div>',[('#logo2',54.0),('#jom',55.8)]),
]
SFX=[('pop',0.02,.16),('click-soft',1.95,.3),('whoosh-short',3.2,.12),('pop',5.5,.14),('sparkle',8.15,.1),('chime',11.25,.22),('pop',13.1,.12),('pop',14.85,.12),('typing',17.9,.16),('whoosh-short',21.5,.12),('click-soft',22.66,.3),('click-soft',23.02,.3),('click-soft',23.32,.3),('ping',24.2,.12),('pop',28.6,.12),('ping',29.98,.12),('ping',31.4,.12),('pop',33.4,.13),('pop',34.7,.13),('pop',35.8,.13),('pop',37.1,.13),('pop',37.88,.13),('sparkle',41.45,.09),('pop',45.1,.13),('pop',46.75,.13),('whoosh-short',48.45,.12),('typing',50.7,.16),('typing',52.2,.12),('chime',54.0,.2),('pop',55.8,.13)]
dur={'pop':.72,'click-soft':.36,'chime':2.54,'sparkle':1.8,'whoosh-short':.57,'typing':1.5,'ping':1.3}
h=[f'''<!doctype html>
<html lang="ms"><head><meta charset="utf-8"><meta name="viewport" content="width=1080, height=1920"><title>Cikgu ILMU</title>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"PJS";font-weight:700;src:url(assets/fonts/plus-jakarta-sans-latin-700-normal.woff2)}}
@font-face{{font-family:"PJS";font-weight:800;src:url(assets/fonts/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:"NTamil";font-weight:700;src:url(assets/fonts/noto-sans-tamil-tamil-700-normal.woff2)}}
@font-face{{font-family:"NSCa";font-weight:700;src:url(assets/fonts/noto-sans-sc-118-700-normal.woff2)}}
@font-face{{font-family:"NSCb";font-weight:700;src:url(assets/fonts/noto-sans-sc-119-700-normal.woff2)}}
*{{box-sizing:border-box;margin:0}} body{{background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"PJS",sans-serif;font-weight:800;color:#14231A}}
#base{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.clip.g{{position:absolute;left:90px;top:206px;width:900px;height:420px;z-index:5}}
.in{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px}}
.card{{background:#fff;border-radius:38px;padding:34px 46px;font-size:68px;line-height:1.12;letter-spacing:-.02em;border:4px solid #BFE5CD;box-shadow:0 16px 40px rgba(11,60,32,.20)}}
.row{{display:flex;align-items:center;gap:28px}} .chips{{gap:22px;justify-content:center}} .col{{display:flex;flex-direction:column;align-items:center;gap:18px;font-size:42px;width:390px;text-align:center;padding:32px 24px}}
.sm{{font-size:58px;padding:26px 38px}} .ta{{font-family:"NTamil";font-weight:700;letter-spacing:0}} .zh{{font-family:"NSCa","NSCb";font-weight:700}}
.grid{{display:grid;grid-template-columns:auto auto;gap:16px;text-align:center}} .grid .card{{font-size:48px;padding:20px 32px}}
.chip{{background:#fff;border-radius:99px;padding:18px 38px;font-size:44px;letter-spacing:-.01em;border:4px solid #BFE5CD;box-shadow:0 10px 28px rgba(11,60,32,.18)}} .dark{{background:#0B7A3D;border-color:#0B7A3D;color:#fff}}
em{{font-style:normal;color:#0B7A3D}} .ic{{width:92px;height:92px;flex:none}} .big{{width:130px;height:130px;flex:none}}
.eq{{font-size:104px;font-weight:800;white-space:nowrap}} .eq b{{display:inline-block;width:130px;text-align:center;border:7px solid #12A454;border-radius:24px;color:#0B7A3D;line-height:1.15}}
.photo{{padding:16px 16px 16px}} .photo img{{display:block;width:390px;height:390px;object-fit:cover;border-radius:26px}}
.qm{{position:absolute;font-size:150px;color:#FFC83D;-webkit-text-stroke:14px #14231A;paint-order:stroke fill;line-height:1}} #q1{{left:130px;top:60px}} #q2{{right:130px;top:170px}}
.logo{{display:block;width:620px}} #cta .logo{{background:#fff;box-sizing:content-box;width:430px;padding:22px 34px;border-radius:30px;border:4px solid #BFE5CD;box-shadow:0 10px 28px rgba(11,60,32,.18)}}
.bubble{{width:800px;font-size:62px;border-bottom-right-radius:8px}}
.app{{padding:14px}} #appslot{{width:590px;height:302px}} #appv{{position:absolute;left:0;top:0;width:590px;height:340px}}
.num{{width:84px;height:84px;border-radius:50%;background:#0B7A3D;color:#fff;font-size:48px;display:grid;place-items:center}}
.url{{display:flex;align-items:center;gap:26px;font-size:92px;width:800px;padding:30px 44px;white-space:nowrap}} .lock{{width:68px;height:68px;flex:none}}
.cap{{position:absolute;left:60px;width:960px;top:1428px;height:110px;display:flex;align-items:center;justify-content:center;gap:.32em;font-size:66px;letter-spacing:-.015em;white-space:nowrap;color:#fff;-webkit-text-stroke:14px #10231A;paint-order:stroke fill;opacity:0}}
#captions{{position:absolute;inset:0;z-index:6}}
</style></head><body>
<div id="root" data-composition-id="root" data-start="0" data-width="1080" data-height="1920" data-duration="{D}">
<video id="base" class="clip" src="assets/base_white.mp4" data-start="0" data-duration="{D}" data-track-index="0" muted playsinline></video>''']
js=[]
for i,(id,a,b,html,st) in enumerate(C):
    if id=='langkah':
        html=html.replace('<div id="appslot"></div>',f'<div id="appslot" style="position:relative;overflow:hidden;border-radius:26px"><video id="appv" class="clip" src="assets/app.mp4" data-start="{a}" data-duration="{round(b-a,3)}" data-media-start="1.9" data-track-index="2" muted playsinline></video></div>')
    if id=='langkah': h.append(f'<div id="{id}" class="clip g"><div class="in" id="{id}-in" style="opacity:0">{html}</div></div>')  # the video inside carries the timing
    else: h.append(f'<div id="{id}" class="clip g" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="1" data-track-kind="graphics"><div class="in" id="{id}-in">{html}</div></div>')
    js.append(f'tl.fromTo("#{id}-in",{{opacity:0,y:46,scale:.8}},{{opacity:1,y:0,scale:1,duration:{.3 if a==0 else .42},ease:"back.out(1.5)"}},{a});')
    if id!='cta': js.append(f'tl.to("#{id}-in",{{opacity:0,y:-24,duration:.2,ease:"power2.in"}},{round(b-.22,3)});')
    for s,t in st: js.append(f'tl.fromTo("{s}",{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.38,ease:"back.out(2)"}},{t});')
js+=['tl.fromTo("#hand",{rotation:0,svgOrigin:"32 37"},{rotation:360,duration:.7,ease:"power1.inOut"},1.95);',
'tl.fromTo("#q",{scale:1},{scale:1.12,duration:.22,yoyo:true,repeat:3,ease:"sine.inOut"},.75);',
'tl.fromTo("#pening .photo",{rotation:-7},{rotation:-3,duration:1.6,ease:"sine.out"},3.25);',
'tl.fromTo("#tanya .tw",{opacity:0,y:12},{opacity:1,y:0,duration:.2,stagger:.24,ease:"power2.out"},17.95);',
'tl.fromTo("#cta .ch",{opacity:0},{opacity:1,duration:.01,stagger:.2},50.8);',
'tl.fromTo("#cta .url",{scale:1},{scale:1.04,duration:.3,yoyo:true,repeat:1,ease:"sine.inOut"},57.4);']
CAP=json.load(open(P+'/captions.json'))
h.append(f'<div id="captions" class="clip" data-start="0" data-duration="{D}" data-track-index="3" data-track-kind="captions">')
for i,g in enumerate(CAP):
    h.append(f'<div class="cap" id="c{i}">'+''.join(f'<span id="c{i}w{k}">{w[0]}</span>' for k,w in enumerate(g['words']))+'</div>')
    js.append(f'tl.set("#c{i}",{{opacity:1}},{g["start"]});tl.set("#c{i}",{{opacity:0}},{g["end"]});')
    for k,w in enumerate(g['words']):
        js.append(f'tl.set("#c{i}w{k}",{{color:"#FFD54A"}},{round(max(w[1]-.03,g["start"]),2)});')
        if k+1<len(g['words']): js.append(f'tl.set("#c{i}w{k}",{{color:"#FFFFFF"}},{round(g["words"][k+1][1]-.03,2)});')
h.append('</div>')
h.append(f'<audio id="voice" src="assets/voice.wav" data-start="0" data-duration="{D}" data-track-index="10" data-volume="1"></audio>')
h.append(f'<audio id="music" src="assets/music.wav" data-start="0" data-duration="{D}" data-track-index="11" data-volume="0.14"></audio>')
for i,(f,t,v) in enumerate(SFX): h.append(f'<audio id="sfx{i}" src="assets/sfx/{f}.mp3" data-start="{t}" data-duration="{dur[f]}" data-track-index="{12+i%3}" data-volume="{v}"></audio>')
h.append('</div>\n<script>\nconst tl=gsap.timeline({paused:true});\n'+'\n'.join(js)+'\nwindow.__timelines=window.__timelines||{};window.__timelines["root"]=tl;\n</script></body></html>')
open(P+'/index.html','w').write('\n'.join(h))
