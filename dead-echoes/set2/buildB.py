from edlB import T,E,F
TOT=(E[-1]['t']+E[-1]['f']/F); END=round(TOT+0.5,2)
G=[];S=[];A=[];n=0
def g(t0,t1,html,anim='',sfx='whoosh',v=.22,after=None):
    global n;n+=1;i=f'g{n}'
    if G and G[-1]['b']>t0-.05: G[-1]['b']=round(t0-.05,2)
    G.append(dict(i=i,a=round(t0,2),b=round(t1,2),h=html,an=anim)); 
    if sfx:S.append((round(max(0,t0-.05),2),sfx,v))
def s(t,k,v=.2):S.append((round(t,2),k,v))
def pic(src,w,h,cls='',st='',pos='50% 30%'): return f'<div class="pic {cls}" style="width:{w}px;height:{h}px;{st}"><img src="assets/{src}" style="object-position:{pos}"></div>'
def big(t,sz=110,cls=''): return f'<div class="big {cls}" style="font-size:{sz}px">{t}</div>'
def sm(t,sz=44,cls=''): return f'<div class="sm {cls}" style="font-size:{sz}px">{t}</div>'
X='<svg class="btn" viewBox="0 0 100 100"><circle cx="50" cy="50" r="45" fill="#0b0a0a" stroke="#e9dfcf" stroke-width="4"/><circle cx="50" cy="50" r="34" fill="none" stroke="#4a423c" stroke-width="3"/><path class="th" pathLength="1" d="M30 30L70 70M70 30L30 70" stroke="#d3141c" stroke-width="9" stroke-linecap="round" fill="none"/></svg>'
def thread(d,w=960,h=60,sw=6): return f'<svg class="line" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><path class="th" pathLength="1" d="{d}" fill="none" stroke="#d3141c" stroke-width="{sw}" stroke-linecap="round"/></svg>'
row=lambda *a,gap=46:f'<div class="row" style="gap:{gap}px">'+''.join(a)+'</div>'
col=lambda *a,gap=8,st='':f'<div class="col" style="gap:{gap}px;{st}">'+''.join(a)+'</div>'
L=thread('M10 34C200 4 330 58 520 30S800 6 950 34')
my='<svg class="flag" viewBox="0 0 280 160"><rect width="280" height="160" fill="#fff"/>'+''.join(f'<rect y="{i*160/14:.2f}" width="280" height="{160/14:.2f}" fill="#cc0001"/>' for i in range(0,14,2))+'<rect width="140" height="91.4" fill="#010066"/><circle cx="54" cy="46" r="32" fill="#fc0"/><circle cx="63" cy="46" r="28" fill="#010066"/><polygon fill="#fc0" points="'+' '.join(f'{91+(25 if k%2==0 else 13)*__import__("math").sin(k*3.14159265/14):.1f},{46-(25 if k%2==0 else 13)*__import__("math").cos(k*3.14159265/14):.1f}' for k in range(28))+'"/></svg>'
th='<svg class="flag" viewBox="0 0 280 160"><rect width="280" height="160" fill="#a51931"/><rect y="26.7" width="280" height="106.6" fill="#f4f5f8"/><rect y="53.3" width="280" height="53.4" fill="#2d2a4a"/></svg>'

nm=lambda t,c:f'<div class="nm {c}">{t}</div>'
late=lambda t,x='y:30':f'tl.from("#ID .late",{{opacity:0,{x},duration:.4,ease:"power3.out"}},{t});'
# hook
b=T('2522',10.75)
g(.10,T('2522',9.9),row(pic('doll.jpg',360,480,'it',pos='50% 40%'),col(big('ELEMEN<br><b>SERAM</b>',150))),'tl.fromTo("#ID .pic img",{scale:1.35},{scale:1.08,duration:3,ease:"none"},A);','thud',.4)
g(T('2522',10.5),T('2522',11.98),big('TAK SENANG<br><b>DUDUK</b>',230),'tl.from("#ID .big",{scale:1.12,duration:.35,ease:"power3.out"},A);','stitch',.32)
g(T('2508',.35),T('2508',3.3),row(pic('scream.jpg',360,480,'it',pos='50% 30%'),col(big('KAKI<br><b>HORROR?</b>',170))),'','thud',.34)
# title
g(T('2508',4.35),T('2508',5.6)+.35,col('<img class="logo" style="width:980px" src="assets/logo.png">',pic('poster.jpg',370,465,'it',pos='50% 50%'),gap=20),'tl.from("#ID .logo",{opacity:0,scale:1.12,duration:.35,ease:"power2.out"},A+.02);','thud',.38)
g(T('2508',7.4),T('2508',9.1),col(big('<b>UN</b>PREDICTABLE',140),thread('M10 60H250C330 60 330 8 390 8S440 112 500 112 560 8 610 30 640 60 720 60H950',960,120,7),gap=20),'','riser',.16)
# anthology / collab / directors / 4
g(T('2516',1.55),T('2516',3.6),col(row(*[pic(p,235,330,'fr') for p in('reclaimed.jpg','line.jpg','bomoh.jpg','threesome.jpg')],gap=20),L,big('FILEM <b>ANTOLOGI</b>',140),gap=8),'tl.from("#ID .fr",{y:50,opacity:0,duration:.4,stagger:.1,ease:"power3.out"},A);')
g(T('2516',3.65),T('2516',5.8),col(row(col(my.replace('flag','flag L'),big('MALAYSIA',104),gap=16),big('<b>X</b>',110),col(th.replace('flag','flag L'),big('THAILAND',104),gap=16),gap=36),L,gap=14),'tl.from("#ID .flag",{opacity:0,y:40,duration:.4,stagger:.45,ease:"power3.out"},A);')
c=T('2516',6.7)
g(T('2516',5.95),T('2516',9.1),col(big('4 <b>PENGARAH</b>',110),*[f'<div class="row {k}" style="gap:24px;width:100%;justify-content:flex-start">'+fl.replace('flag','flag M')+'<div>'+nm(x,'n2')+nm(y,'n2')+'</div></div>' for fl,x,y,k in((my,'ANWARDI JAMIL','SAQINA LATIF',''),(th,'CHAWALIT PONGCHAIYONG','KARUN KUMANUWONG','late'))],gap=20),late(c))
s(c,'tick',.25)
g(T('2516',9.9),T('2516',13.25),row(big('<b>4</b>',360),col(big('KISAH<br>SERAM',150)),gap=36),'tl.from("#ID .big",{opacity:0,scale:1.12,duration:.4,stagger:.12,ease:"power3.out"},A);','thud',.36)
# titles
ts=[T('2520',x) for x in(1.75,2.7,3.6,5.05)]
cards=''.join(f'<div class="card c{k}">'+pic(p,236,410)+f'<div class="cap">{l}</div></div>' for k,(p,l) in enumerate([('reclaimed.jpg','RECLAIMED'),('line.jpg','THE LI(N)E'),('bomoh.jpg','BOMOH'),('threesome.jpg','THREESOME')]))
g(ts[0],T('2520',5.9),col(f'<div class="row" style="gap:20px">{cards}</div>',L,gap=10),''.join(f'tl.from("#ID .c{k}",{{opacity:0,y:60,rotation:{(-4,3,-3,4)[k]},duration:.4,ease:"power3.out"}},{t});' for k,t in enumerate(ts)))
for t in ts[1:]: s(t-.03,'whoosh',.17)
g(T('2520',6.9),T('2520',10.3),col(big('JALAN CERITA',150),big('<b>TERSENDIRI</b>',210),L,gap=8),'','whoosh',.2)
# themes
a=T('2520',10.95);W=[('DENDAM',11.42),('TRAUMA',12.28),('KEHILANGAN',13.2),('MISTIK',14.12),('KARMA',15.26)];b=T('2520',16.28)
w=lambda k:f'<span class="w{k}"{" style=color:#e3222a" if k in(0,4) else ""}>{W[k][0]}</span>'
g(a,b,f'<div style="position:relative;width:1010px;height:519px;display:flex;align-items:center;justify-content:center"><div class="pic" style="position:absolute;inset:0"><video id="v2" src="assets/c2.mp4" style="opacity:.42" muted playsinline data-start="{a}" data-duration="{round(b-a,2)}" data-track-index="7"></video></div><div style="position:relative">'+col(big(w(0)+' &nbsp;'+w(1),150),big(w(2),150),big(w(3)+' &nbsp;'+w(4),150),gap=0)+'</div></div>',''.join(f'tl.from("#ID .w{k}",{{opacity:0,duration:.25}},{T("2520",x[1])});' for k,x in enumerate(W)),'thud',.38)
for x in W[1:]: s(T('2520',x[1]),'tick',.2)
# cast
g(T('2533',2.1),T('2533',5.55),col(big('PELAKON',190),row(my.replace('flag','flag L'),th.replace('flag','flag L'),gap=50),L,gap=22),'tl.from("#ID .flag",{opacity:0,y:40,duration:.4,stagger:.5,ease:"power3.out"},A+.5);')
g(T('2533',7.95),T('2533',9.05),row(pic('p1.jpg',400,500,'it',pos='50% 10%'),col(big('SABRI<br><b>YUNUS</b>',170)),gap=54),'','whoosh',.24)
g(T('2533',12.28),T('2533',13.2)+.75,row(pic('p2.jpg',400,500,'it',pos='50% 10%'),col(big('BULAN<br><b>TERRY</b>',170)),gap=54),'','whoosh',.24)
g(T('2533',13.95),T('2533',15.7),col(big('LAKONAN',170),big('<b>HEBAT</b>',250),gap=4),'','thud',.32)
# favourite
a=T('2522',.8);a=max(a,G[-1]['b']+.06);b=T('2522',5.72)
g(a,b,col(f'<div class="pic" style="width:990px;height:460px"><video id="v1" src="assets/c1.mp4" muted playsinline data-start="{round(a,2)}" data-duration="{round(b-a,2)}" data-track-index="6"></video></div>',big('PALING MELEKAT: <b>RECLAIMED</b>',112),gap=16),f'tl.from("#ID .big",{{opacity:0,y:20,duration:.35}},{T("2522",2.2)});')
g(T('2522',13.3),T('2522',15.8),col(big('SUKA GILA',200),big('<b>KONSEP</b> FILEM NI',130),L,gap=6),'','whoosh',.22)
g(T('2522',17.7),T('2522',19.6),row(pic('threesome.jpg',340,450,'it',pos='50% 30%'),col(big('ADA<br><b>KEJUTAN</b>',165))),'tl.fromTo("#ID .pic img",{scale:1.35},{scale:1.05,duration:2,ease:"none"},A);','thud',.36)
b=T('2522',21.9)
g(T('2522',20.35),T('2522',22.8),'<div style="position:relative">'+big('HORROR<br>BIASA',270)+'<svg class="strike" viewBox="0 0 960 600" preserveAspectRatio="none"><path class="late" pathLength="1" d="M10 500C250 400 600 260 950 80" stroke="#d3141c" stroke-width="26" stroke-linecap="round" fill="none"/></svg></div>',f'tl.fromTo("#ID .late",{{strokeDasharray:1,strokeDashoffset:1}},{{strokeDashoffset:0,duration:.35,ease:"power2.inOut"}},{b});')
s(b,'stitch',.3)
# rating
a=T('2523',.42);b=T('2523',2.25);O=X.replace('stroke-width="9"','stroke-width="9" style="display:none"').replace('class="btn"','class="btn off"')
g(a,T('2523',4.4),col(big('RATING',110,'rt'),big('<b>8</b>/10',330,'late'),'<div class="row rr" style="gap:14px">'+X*8+O*2+'</div>',gap=6),f'tl.from("#ID .btn",{{scale:0,duration:.3,stagger:.09,ease:"back.out(1.5)"}},A+.3);tl.from("#ID .late",{{opacity:0,scale:1.25,duration:.35,ease:"power3.out"}},{b});')
s(b,'chime',.3)
g(T('2523',5.7),T('2523',7.65),col(big('PEMINAT<br><b>HORROR</b>',210)),'','whoosh',.2)
g(T('2523',7.9),T('2523',9.6),col(big('<b>UN</b>PREDICTABLE',140),thread('M10 60H250C330 60 330 8 390 8S440 112 500 112 560 8 610 30 640 60 720 60H950',960,120,7),gap=20),'','riser',.14)
ck='<svg viewBox="0 0 100 100"><rect x="6" y="6" width="88" height="88" fill="none" stroke="#e9dfcf" stroke-width="7"/><path class="th" pathLength="1" d="M22 52L43 74L82 24" stroke="#d3141c" stroke-width="13" fill="none" stroke-linecap="round"/></svg>'
g(T('2523',10.3),T('2523',13.6),col(big('MASUKKAN DALAM',110),f'<div class="ck">{ck}WATCHLIST</div>',L,gap=14),'','stitch',.28)
# date + end
b=T('2526',6.3)
g(T('2526',3.6),b,col('<img class="logo" style="width:980px" src="assets/logo.png">',big('MENGHANTUI<br><b>PAWAGAM</b>',180),gap=16),'','thud',.36)
a=T('2526',10.1)
cal='<div class="cal"><div class="ct">DISEMBER</div><div class="cd">24</div></div>'
g(b,a,row(cal,col(big('DI<br><b>PAWAGAM</b>',140),st='align-items:flex-start'),gap=48),'tl.from("#ID .cd",{opacity:0,y:-40,duration:.35,ease:"power3.out"},A+.1);','thud',.45)
g(a,T('2526',13.1),col(big('SET <b>TARIKH</b>',190),big('SET <b>MASA</b>',190),gap=6),'tl.from("#ID .big",{opacity:0,x:-40,duration:.35,stagger:.45,ease:"power3.out"},A);','tick',.3)
g(T('2526',13.45),T('2526',14.82),big('RUGI KALAU<br><b>TAK TENGOK</b>',210),'','thud',.34)
a=T('2526',14.9)
g(a,END-.02,col('<img class="logo" style="width:980px" src="assets/logo.png">',row(pic('poster.jpg',350,440,'it',pos='50% 50%'),col(big('REPEAT<br><b>2 KALI!</b>',165),sm('24 Disember',76),gap=8)),gap=22),'','chime',.3)
import os,json
SC=json.load(open('w2/scale.json')) if os.path.exists('w2/scale.json') else {}
def slot(x):
    m=(x['a']+x['b'])/2;c={e['n'] for e in E if e['t']<x['b']-.1 and e['t']+e['f']/F>x['a']+.1}
    return min({'2508':520,'2516':500,'2526':525,'2533':510,'2520':545,'2522':560,'2523':575}[q] for q in c)
divs='';js=''
for x in G:x['H']=slot(x);x['h']=f'<div class="fit" data-h="{x["H"]}" style="transform:scale({SC.get(x["i"],1)})">{x["h"]}</div>'
for x in G:
    if "<video" in x["h"]: divs+=f'<div id="{x["i"]}" class="g" style="height:{x["H"]}px">{x["h"]}</div>\n'
    else: divs+=f'<div id="{x["i"]}" class="g clip" style="height:{x["H"]}px" data-start="{x["a"]}" data-duration="{round(x["b"]-x["a"],2)}" data-track-index="2">{x["h"]}</div>\n'
    I=x['i'];a,b=x['a'],x['b']
    js+=f'tl.from("#{I}",{{opacity:0,y:24,duration:.28,ease:"power2.out"}},{a});'
    if "<video" in x['h']: js+=f'tl.set("#{I}",{{visibility:"hidden"}},0);tl.set("#{I}",{{visibility:"visible"}},{a});tl.set("#{I}",{{visibility:"hidden"}},{b});'
    if x['b']<END-.1: js+=f'tl.to("#{I}",{{opacity:0,duration:.18}},{round(b-.2,2)});'
    if 'class="th"' in x['h']: js+=f'tl.fromTo("#{I} .th",{{strokeDasharray:1,strokeDashoffset:1}},{{strokeDashoffset:0,duration:.8,stagger:.08,ease:"power2.inOut"}},{round(a+.15,2)});'
    js+=x['an'].replace('ID',I).replace('A+',f'{a}+').replace(',A)',f',{a})')+'\n'
au=''.join(f'<audio id="s{k}" src="assets/{n}.wav" data-start="{t}" data-duration="{ {"whoosh":1.7,"thud":1.9,"stitch":1.05,"chime":2.5,"riser":1.9,"tick":.42}[n]}" data-volume="{v}" data-track-index="{10+k%6}"></audio>\n' for k,(t,n,v) in enumerate(sorted(S)) if t<TOT)
import re
au=re.sub(r'data-start="([\d.]+)" data-duration="([\d.]+)"',lambda m:f'data-start="{m[1]}" data-duration="{round(min(float(m[2]),END-float(m[1])),2)}"',au)
sj='';pv=None
for e in E:
    o=0
    if o!=pv: sj+=f'tl.set("#scrim2",{{opacity:{o}}},{round(e["t"],3)});';pv=o
open('projB/index.html','w').write(f'''<!doctype html><html lang="ms"><head><meta charset="utf-8"><title>Dead Echoes review</title><script src="assets/gsap.min.js"></script><style>
@font-face{{font-family:Anton;src:url(assets/Anton-400.woff2)}}
@font-face{{font-family:"Cormorant SC";font-weight:700;src:url(assets/CormorantSC-700.woff2)}}
*{{box-sizing:border-box;margin:0}}body{{background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000}}
#base{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
#scrim{{position:absolute;left:0;top:0;width:1080px;height:620px;z-index:1;background:linear-gradient(#050404 0,rgba(5,4,4,.9) 60%,rgba(5,4,4,.55) 78%,transparent)}}
.fit{{flex:none;width:max-content}}#scrim2{{position:absolute;left:0;top:480px;width:1080px;height:380px;z-index:1;background:linear-gradient(transparent,rgba(5,4,4,.62) 30%,rgba(5,4,4,.62) 62%,transparent)}}.g{{position:absolute;left:20px;top:130px;width:1040px;z-index:3;display:flex;align-items:center;justify-content:center;color:#e9dfcf}}
.row{{display:flex;align-items:center;justify-content:center}}.col{{display:flex;flex-direction:column;align-items:center;justify-content:center}}
.big{{font-family:Anton;line-height:1.08;letter-spacing:.01em;white-space:nowrap;text-shadow:0 4px 22px rgba(0,0,0,.7)}}.big b{{font-weight:400;color:#e3222a}}
.sm{{font-family:"Cormorant SC";font-weight:700;line-height:1.1;white-space:nowrap;text-shadow:0 2px 12px #000}}
.pic{{position:relative;overflow:hidden;flex:none;outline:4px dashed #d3141c;outline-offset:7px}}.pic img,.pic video{{width:100%;height:100%;object-fit:cover;display:block}}
.sy,.sy+.late{{position:absolute;inset:0;text-align:center}}.it{{transform:rotate(-2deg)}}.btn{{width:120px;height:120px;flex:none}}.rr .btn{{width:80px;height:80px}}.off{{opacity:.38}}
.logo{{width:570px;mix-blend-mode:screen;-webkit-mask:linear-gradient(90deg,transparent,#000 9%,#000 91%,transparent)}}.flag{{width:320px;height:183px;display:block}}.flag.L{{width:430px;height:246px}}.flag{{flex:none}}.flag.M{{width:215px;height:123px}}.col>.big{{text-align:center}}.nm.n2{{font-size:74px;line-height:1.2}}.flag.s{{width:190px;height:109px}}
.nm{{font-family:Anton;font-size:46px;line-height:1.3;white-space:nowrap}}
.card{{display:flex;flex-direction:column;align-items:center;gap:24px}}.cap{{font-family:Anton;font-size:57px;line-height:1.1;white-space:nowrap}}
.tk{{width:340px}}.strike{{position:absolute;left:-10px;top:0;height:100%;width:calc(100% + 20px);overflow:visible}}
.ck{{display:flex;align-items:center;gap:22px;font-family:Anton;font-size:150px;line-height:1.08;white-space:nowrap}}.ck svg{{width:120px;height:120px;flex:none}}
.cal{{width:330px;background:#e9dfcf;color:#0b0a0a;text-align:center;font-family:Anton;transform:rotate(-2deg)}}.ct{{background:#c8141b;color:#fff;font-size:64px;line-height:1.35}}.cd{{font-size:250px;line-height:1.18}}
</style></head><body><div id="root" data-composition-id="root" data-start="0" data-width="1080" data-height="1920" data-duration="{END}" data-fps="30">
<video id="base" src="assets/base.mp4" muted playsinline data-start="0" data-duration="{END}" data-track-index="0"></video>
<div id="scrim"></div><div id="scrim2"></div>
{divs}
<audio id="vo" src="assets/voice.wav" data-start="0" data-duration="{round(TOT,2)}" data-volume="1" data-track-index="8"></audio>
<audio id="mus" src="assets/music.wav" data-start="0" data-duration="{END}" data-volume="0.16" data-track-index="9"></audio>
{au}</div><script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{js}{sj}window.__timelines["root"]=tl;</script></body></html>''')
for x in G:print(x['i'],x['a'],x['b'],round(x['b']-x['a'],2))
print('END',END,len(S),'sfx')
