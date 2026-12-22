from edl import T,E,F
TOT=(E[-1]['t']+E[-1]['f']/F); END=round(TOT+0.6,2)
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
# 1 hook
h=T('2382',29.7)
g(.10,3.6,row(pic('doll.jpg',360,480,'it',pos='50% 40%'),col(big('TAK<br><b>EXPECT</b>',150),sm('langsung…',62,'it2'))),f'''tl.fromTo("#ID .pic img",{{scale:1.35}},{{scale:1.08,duration:3.4,ease:"none"}},A);tl.from("#ID .big",{{opacity:0,scale:1.15,duration:.35,ease:"power3.out"}},{h});tl.from("#ID .it2",{{opacity:0,duration:.5}},{T('2382',30.55)});''','thud',.4)
s(h,'stitch',.25)
# 2
a=T('2380',1.1);g(a,T('2380',3.6)+.3,col(big('KAKI<br><b>HORROR?</b>',190),row(*[X]*4,gap=36),gap=30),'tl.from("#ID .btn",{scale:0,duration:.35,stagger:.12,ease:"back.out(1.6)"},A+.35);')
for k in range(4): s(a+.35+k*.12,'tick',.22)
# 3 title
a=T('2380',7.45);g(a,T('2380',9.15),col('<img class="logo" style="width:980px" src="assets/logo.png">',pic('poster.jpg',370,465,'it',pos='50% 50%'),gap=20),'tl.from("#ID .logo",{opacity:0,scale:1.12,duration:.35,ease:"power2.out"},A+.02);','thud',.38)
# 4
a=T('2380',9.6);g(a,T('2380',12.3),col(big('<b>UN</b>PREDICTABLE',140),thread('M10 60H250C330 60 330 8 390 8S440 112 500 112 560 8 610 30 640 60 720 60H950',960,120,7),gap=20),'','riser',.16)
# 5 anthology
a=T('2380',12.62);g(a,T('2380',14.7),col(row(*[pic(p,235,330,'fr') for p in('reclaimed.jpg','line.jpg','bomoh.jpg','threesome.jpg')],gap=20),L,big('FILEM <b>ANTOLOGI</b>',140),gap=8),'tl.from("#ID .fr",{y:50,opacity:0,duration:.4,stagger:.1,ease:"power3.out"},A);')
# 6 collab
my='<svg class="flag" viewBox="0 0 280 160"><rect width="280" height="160" fill="#fff"/>'+''.join(f'<rect y="{i*160/14:.2f}" width="280" height="{160/14:.2f}" fill="#cc0001"/>' for i in range(0,14,2))+'<rect width="140" height="91.4" fill="#010066"/><circle cx="54" cy="46" r="32" fill="#fc0"/><circle cx="63" cy="46" r="28" fill="#010066"/><polygon fill="#fc0" points="'+' '.join(f'{91+(25 if k%2==0 else 13)*__import__("math").sin(k*3.14159265/14):.1f},{46-(25 if k%2==0 else 13)*__import__("math").cos(k*3.14159265/14):.1f}' for k in range(28))+'"/></svg>'
th='<svg class="flag" viewBox="0 0 280 160"><rect width="280" height="160" fill="#a51931"/><rect y="26.7" width="280" height="106.6" fill="#f4f5f8"/><rect y="53.3" width="280" height="53.4" fill="#2d2a4a"/></svg>'
a=T('2380',14.9);g(a,T('2380',18.2),col(row(col(my.replace('flag','flag L'),big('MALAYSIA',104),gap=16),big('<b>X</b>',110),col(th.replace('flag','flag L'),big('THAILAND',104),gap=16),gap=36),L,gap=14),f'tl.from("#ID .flag",{{opacity:0,y:40,duration:.4,stagger:.45,ease:"power3.out"}},A);')
# 7 directors
nm=lambda t,c:f'<div class="nm {c}">{t}</div>'
a=T('2380',19.46);b=T('2390',9.25);c=T('2390',10.5)
g(a,b,row(big('<b>4</b>',330),big('PENGARAH',130),gap=36),'tl.from("#ID .big",{opacity:0,y:40,duration:.4,stagger:.12,ease:"power3.out"},A);')
g(b,T('2390',12.6),col(*[f'<div class="row {c_}" style="gap:24px;width:100%;justify-content:flex-start">'+big('<b>2</b>',210)+fl.replace('flag','flag M')+'<div>'+nm(x,'n2')+nm(y,'n2')+'</div></div>' for fl,x,y,c_ in((my,'ANWARDI JAMIL','SAQINA LATIF',''),(th,'CHAWALIT PONGCHAIYONG','KARUN KUMANUWONG','late'))],gap=26),f'tl.from("#ID .late",{{opacity:0,y:30,duration:.4,ease:"power3.out"}},{c});')
s(c,'tick',.25)
# 8
a=T('2390',14.68);g(a,T('2390',16.05)+.25,col(sm('Pengarah Malaysia',72),big('ANWARDI<br><b>JAMIL</b>',190),L,gap=6),'tl.from("#ID .big",{opacity:0,x:-40,duration:.45,ease:"power3.out"},A+.05);','thud',.3)
# 9 cast
a=T('2390',16.6);tc=T('2390',19.54)
ns=lambda *x:''.join(f'<div class="nm" style="font-size:80px;line-height:1.2">{t}</div>' for t in x)
g(a,T('2390',20.1)+.75,col(big('PELAKON <b>2 NEGARA</b>',116),row(col(my.replace('flag','flag s'),ns('SABRI YUNUS','BULAN TERRY','JOYCE HARN'),gap=10,st='width:400px'),col(th.replace('flag','flag s'),ns('NOW TISANART','TOKTAK PIZZAMOVIE','PRAEWA NICHAPAT'),gap=10,st='width:570px').replace('class="col"','class="col late"',1),gap=30),gap=14),f'tl.from("#ID .late",{{opacity:0,y:30,duration:.4,ease:"power3.out"}},{a+.6});')
s(a+.6,'tick',.25)
a=T('2390',23.3);b=T('2390',24.98);g(a,T('2390',26.6)+.1,row(pic('bomoh.jpg',460,540,'it',pos='50% 20%'),col(big('SABRI<br>YUNUS',136),big('<b>BULAN<br>TERRY</b>',136,'late'),gap=10,st='align-items:flex-start')),f'tl.from("#ID .late",{{opacity:0,x:40,duration:.4,ease:"power3.out"}},{b});')
s(b,'tick',.25)
# 10
a=T('2380',25.8);g(a,T('2380',28.4),row(big('<b>4</b>',360),col(big('KISAH<br>SERAM',150)),gap=36),'tl.from("#ID .big",{opacity:0,scale:1.12,duration:.4,stagger:.12,ease:"power3.out"},A);','thud',.36)
# 11 titles
ts=[T('2382',x) for x in(5.05,6.95,7.98,8.54)]
cards=''.join(f'<div class="card c{k}">'+pic(p,236,410)+f'<div class="cap">{l}</div></div>' for k,(p,l) in enumerate([('reclaimed.jpg','RECLAIMED'),('line.jpg','THE LI(N)E'),('bomoh.jpg','BOMOH'),('threesome.jpg','THREESOME')]))
g(ts[0],T('2382',12.4),col(f'<div class="row" style="gap:20px">{cards}</div>',L,gap=10),''.join(f'tl.from("#ID .c{k}",{{opacity:0,y:60,rotation:{(-4,3,-3,4)[k]},duration:.4,ease:"power3.out"}},{t});' for k,t in enumerate(ts)))
for t in ts[1:]: s(t-.03,'whoosh',.17)
# 12 dendam
a=T('2382',13.0);g(a,T('2382',15.0),row(pic('doll.jpg',370,500,'it',pos='50% 90%'),col(big('ELEMEN<br><b>SERAM</b>',150))),'tl.fromTo("#ID .pic img",{scale:1.3},{scale:1.05,duration:2.4,ease:"none"},A);','riser',.14)
a=T('2382',14.96);g(a,T('2382',17.3),col(pic('karma.jpg',900,380,pos='50% 20%'),big('TEMA <b>DENDAM</b>',180),gap=20),'tl.fromTo("#ID .pic img",{scale:1.25},{scale:1.02,duration:2.6,ease:"none"},A);','thud',.42)
# 13 twist
a=T('2382',20.72);g(a,T('2382',22.6),col(big('PLOT<br><b>TWIST</b>',200),thread('M10 70H330C470 70 520 10 470 10S420 130 500 130 600 10 550 10 500 70 640 70H950',960,140,8),gap=16),'','riser',.18)
# 14 kejutan
a=T('2382',26.95);g(a,T('2382',28.3)+.8,col(pic('scream.jpg',980,440),big('BANYAK GILA <b>KEJUTAN</b>',124),gap=16),'tl.fromTo("#ID .pic img",{scale:1.2},{scale:1.04,duration:.5,ease:"power3.out"},A);','thud',.45)
# 15
a=T('2382',33.4);b=T('2382',35.12);g(a,T('2382',35.8)+.25,'<div style="position:relative">'+big('HORROR<br>BIASA',270)+'<svg class="strike" viewBox="0 0 960 600" preserveAspectRatio="none"><path class="late" pathLength="1" d="M10 500C250 400 600 260 950 80" stroke="#d3141c" stroke-width="26" stroke-linecap="round" fill="none"/></svg></div>',f'tl.fromTo("#ID .late",{{strokeDasharray:1,strokeDashoffset:1}},{{strokeDashoffset:0,duration:.35,ease:"power2.inOut"}},{b});')
s(b,'stitch',.3)
# 16 favourite: trailer footage
a=T('2382',37.1);b=T('2382',41.1)
clip=lambda v,a,d,k:f'<div class="pic" style="width:990px;height:460px"><video id="{k}" src="assets/{v}" muted playsinline data-start="{a}" data-duration="{d}" data-track-index="{6}"></video></div>'
V1=round(b-.05-a,2);g(a,b,col(clip('c1.mp4',round(a,2),V1,'v1'),big('PALING SUKA: <b>RECLAIMED</b>',112),gap=16),f'tl.from("#ID .big",{{opacity:0,y:20,duration:.4}},{T("2382",38.9)});')
e2=T('2382',46.3);g(b,e2,col(clip('c3.mp4',round(b,2),round(e2-b,2),'v2'),'<div style="position:relative;width:990px;height:135px">'+big('ROH <b>PENDENDAM</b>',124,'sy')+big('AKU <b>TAK EXPECT</b>',124,'late')+'</div>',gap=16),f'tl.from("#ID .late",{{opacity:0,y:20,duration:.35}},{T("2382",44.5)});tl.to("#ID .sy",{{opacity:0,duration:.2}},{round(T("2382",44.5)-.2,2)});')
# 17 again
tk='<svg class="tk" viewBox="0 0 300 170"><path d="M8 8H292V62A23 23 0 0 0 292 108V162H8V108A23 23 0 0 0 8 62Z" fill="#e9dfcf"/><path d="M210 14V156" stroke="#0b0a0a" stroke-width="5" stroke-dasharray="10 10"/><path d="M75 55L135 115M135 55L75 115" stroke="#d3141c" stroke-width="14" stroke-linecap="round"/></svg>'
a=T('2383',7.9);b=T('2383',8.86);g(a,T('2383',10.8),col(row(tk,tk.replace('class="tk"','class="tk late"'),gap=40),big('TENGOK <b>SEKALI LAGI</b>',105),gap=26),f'tl.from("#ID .late",{{opacity:0,x:-120,rotation:-8,duration:.45,ease:"back.out(1.4)"}},{b});')
s(b,'tick',.28)
# 18 different
dot='<svg class="btn" viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="none" stroke="#e9dfcf" stroke-width="5"/></svg>'
a=T('2383',11.2);g(a,T('2383',12.6)+.15,col(row(dot,dot,X,dot,dot,gap=34),big('MEMANG <b>LAIN</b>',130),gap=28),'tl.from("#ID .btn",{opacity:0,y:20,duration:.3,stagger:.05},A);','tick',.25)
# 19 tak bosan
a=T('2383',24.0);g(a,T('2383',25.8),col('<svg width="520" height="210" viewBox="0 0 520 210"><path class="th" pathLength="1" d="M260 105C200 20 40 10 40 105S200 190 260 105 480 10 480 105 320 190 260 105" fill="none" stroke="#d3141c" stroke-width="14" stroke-linecap="round"/></svg>',big('TAK <b>BOSAN</b>',130),gap=14))
# 20 watchlist
a=T('2382',48.6);g(a,T('2382',52.1),col(big('SUKA FEELING<br><b>HORROR?</b>',180),row(*[X]*3,gap=36),gap=30),'tl.from("#ID .btn",{scale:0,duration:.35,stagger:.12,ease:"back.out(1.6)"},A+.35);','whoosh',.18)
a=T('2382',52.7);b=T('2382',54.5)
bx=lambda t,c:f'<div class="ck {c}"><svg viewBox="0 0 60 60"><rect x="4" y="4" width="52" height="52" fill="none" stroke="#e9dfcf" stroke-width="5"/><path class="late" pathLength="1" d="M14 32L27 45L50 14" fill="none" stroke="#d3141c" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>{t}</div>'
g(a,T('2382',55.2)+.1,row(pic('poster.jpg',430,540,'it',pos='50% 50%'),col(sm('Watchlist',92),bx('DE4D<br>ECHOES',''),gap=20,st='align-items:flex-start')),f'tl.fromTo("#ID .late",{{strokeDasharray:1,strokeDashoffset:1}},{{strokeDashoffset:0,duration:.35}},{b});')
s(b,'tick',.32)
# 21 rating
a=T('2382',56.4);b=T('2382',59.93);O=X.replace('stroke-width="9"','stroke-width="9" style="display:none"').replace('class="btn"','class="btn off"')
g(a,T('2382',60.9),col(big('RATING',110,'rt'),big('<b>8</b>/10',330,'late'),'<div class="row rr" style="gap:14px">'+X*8+O*2+'</div>',gap=6),f'tl.from("#ID .btn",{{scale:0,duration:.3,stagger:.09,ease:"back.out(1.5)"}},A+.3);tl.from("#ID .late",{{opacity:0,scale:1.25,duration:.35,ease:"power3.out"}},{T("2382",59.1)});')
s(T('2382',59.1),'chime',.3)
# 22 date
a=T('2382',61.6);b=T('2382',65.66);g(a,b,col('<img class="logo" style="width:980px" src="assets/logo.png">',big('MENGHANTUI<br><b>PAWAGAM</b>',180),gap=16),'','thud',.36)
g(b,T('2382',68.9),row('<div class="cal"><div class="ct">DISEMBER</div><div class="cd">24</div></div>',col(big('DI<br><b>PAWAGAM</b>',140),st='align-items:flex-start'),gap=48),'tl.from("#ID .cd",{opacity:0,y:-40,duration:.35,ease:"power3.out"},A+.1);','thud',.45)
# 23 end
a=T('2382',68.6);g(a,END-.02,col('<img class="logo" style="width:980px" src="assets/logo.png">',row(pic('poster.jpg',350,440,'it',pos='50% 50%'),col(big('JANGAN<br><b>LUPA!</b>',170),sm('24 Disember',76),gap=8)),gap=22),'','chime',.3)
import os,json
SC=json.load(open('work/scale.json')) if os.path.exists('work/scale.json') else {}
def slot(x):
    m=(x['a']+x['b'])/2;c={e['n'] for e in E if e['t']<x['b']-.1 and e['t']+e['f']/F>x['a']+.1}
    return 440 if '2383' in c else 560 if '2390' in c else 625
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
    o=0 if e['n']=='2383' else 1
    if o!=pv: sj+=f'tl.set("#scrim2",{{opacity:{o}}},{round(e["t"],3)});';pv=o
open('proj/index.html','w').write(f'''<!doctype html><html lang="ms"><head><meta charset="utf-8"><title>Dead Echoes review</title><script src="assets/gsap.min.js"></script><style>
@font-face{{font-family:Anton;src:url(assets/Anton-400.woff2)}}
@font-face{{font-family:"Cormorant SC";font-weight:700;src:url(assets/CormorantSC-700.woff2)}}
*{{box-sizing:border-box;margin:0}}body{{background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000}}
#base{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
#scrim{{position:absolute;left:0;top:0;width:1080px;height:860px;z-index:1;background:linear-gradient(#050404 0,rgba(5,4,4,.9) 60%,rgba(5,4,4,.55) 78%,transparent)}}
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
