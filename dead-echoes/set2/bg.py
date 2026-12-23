# procedural haunted forest, 540x960: python3 bg.py start count out | "still" t out.png
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter
W,H=540,960;rng=np.random.default_rng(13)
def noise(w,h,s):
    o=np.zeros((h,w))
    for k,a in((s,1),(s/2,.5),(s/4,.25)): 
        n=gaussian_filter(rng.normal(size=(h,w)),(k*.45,k),mode='wrap');o+=a*n/n.std()
    o-=o.min();return (o/o.max()).astype(np.float32)
def branch(d,x,y,a,l,w,dep):
    x2=x+l*np.cos(a);y2=y-l*np.sin(a);d.line([x,y,x2,y2],fill=255,width=max(1,int(w)))
    if dep:
        for _ in range(rng.integers(2,4)): branch(d,x2,y2,a+rng.uniform(-.75,.75),l*rng.uniform(.6,.82),w*.62,dep-1)
def trees(n,w,seed,blur,dep=6):
    global rng;rng=np.random.default_rng(seed);im=Image.new('L',(W*2,H*2),0);d=ImageDraw.Draw(im)
    for i in range(n):
        x=W*2*(i+rng.uniform(.1,.9))/n;ww=w*rng.uniform(.7,1.3);x2=x+rng.uniform(-40,40);y=rng.uniform(500,900)
        d.polygon([(x-ww,H*2),(x+ww,H*2),(x2+ww*.5,y),(x2-ww*.5,y)],fill=255)
        branch(d,x2,y+10,1.57+rng.uniform(-.25,.25),rng.uniform(130,210),ww*.9,dep)
        for _ in range(3): branch(d,x+(x2-x)*.5,rng.uniform(y+80,1300),rng.choice([.5,2.6])+rng.uniform(-.3,.3),rng.uniform(80,130),ww*.4,4)
    return np.asarray(im.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur)),np.float32)/255
def ghost(s):
    # long-haired figure, head tilted, arms hanging
    im=Image.new('L',(400,1200),0);d=ImageDraw.Draw(im)
    d.ellipse([140,40,260,200],fill=255);d.polygon([(140,110),(262,110),(300,430),(250,520),(150,510),(104,420)],fill=255)
    d.polygon([(110,250),(290,250),(345,1200),(60,1200)],fill=255);d.line([(118,270),(70,560),(78,760)],fill=255,width=34);d.line([(284,270),(332,560),(320,770)],fill=255,width=34)
    for k in range(5): d.line([(66+k*7,750),(60+k*9,840)],fill=255,width=6);d.line([(308+k*7,760),(304+k*9,850)],fill=255,width=6)
    im=im.rotate(4,center=(200,250));im=im.resize((int(400*s),int(1200*s)),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6));return np.asarray(im,np.float32)/255
far=trees(9,13,3,3.2);mid=trees(4,26,8,1.4)
rng=np.random.default_rng(5);F1=noise(W*2,H,60);F2=noise(W*2,H,110)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
glow=np.exp(-(((X-300)/330)**2+((Y-470)/330)**2));low=np.clip((Y-420)/430,0,1);vig=1-.55*np.clip(((X-270)/330)**2+((Y-480)/620)**2-.35,0,1)
# (start,end,x centre,top y,scale)
GH=[(1.0,4.4,62,330,.42),(16.4,20.2,70,320,.44),(29.4,34.4,64,285,.52),(45.8,48.4,66,300,.48),(52.4,57.2,58,255,.60)]
GS={g[4]:ghost(g[4]) for g in GH}
FL=[.25,29.45,45.65,57.35]
def frame(i):
    t=i/30;s1=int(t*11)%(W*2);s2=int(t*-6)%(W*2)
    f1=np.roll(F1,-s1,1)[:,:W];f2=np.roll(F2,-s2,1)[:,:W]
    fl=1+.06*np.sin(t*2.1)+.05*np.sin(t*7.3+1)
    for a in FL:
        u=t-a
        if 0<=u<.5: fl+=.9*np.exp(-u*9)*(1 if u<.08 or u>.14 else .3)
    L=(.10+.52*glow*(.55+.6*f2))*fl
    sw=int(round(2*np.sin(t*.5)))
    L*=1-.62*np.roll(far,sw,1)
    L=L*(1-.5*low*f1)+.36*low*f1*f1*fl*1.25
    L*=1-.9*np.roll(mid,-sw,1);L+=.12*low*f2*fl
    eyes=np.zeros((H,W),np.float32)
    for a,b,x,y,s in GH:
        if a<t<b:
            o=min(1,(t-a)/.7,(b-t)/.35);g=GS[s];h,w=g.shape;x0=int(x-w/2+1.5*np.sin(t*1.3));xa=max(0,x0);h2=min(h,H-y)
            fade=np.clip((h2-np.arange(h2))/(h2*.45),0,1)[:,None]
            r=L[y:y+h2,xa:x0+w];r*=1-.93*o*g[:h2,xa-x0:]*fade
            e=max(0,min(1,(t-a-.9)/.5))*o*(.75+.25*np.sin(t*9))
            for dx in(-24,22):
                ex=x+1.5*np.sin(t*1.3)+dx*s;ey=y+118*s-dx*.07*s;eyes+=e*(np.exp(-((X-ex)**2/3.2+(Y-ey)**2/1.8))+.22*np.exp(-((X-ex)**2+(Y-ey)**2)/45))
    L=np.clip(L*vig,0,1)
    red=.10*np.clip((Y-560)/400,0,1)*f1*fl
    rgb=np.stack([L*.62+red+eyes*.95,L*.86+eyes*.5,L*.90+eyes*.42],2)*200+3
    rgb+=np.random.default_rng(i).normal(0,2.2,(H,W,1))
    return np.clip(rgb,0,255).astype(np.uint8)
if sys.argv[1]=='still': Image.fromarray(np.concatenate([frame(int(float(t)*30)) for t in sys.argv[3:]],1)).save(sys.argv[2])
else:
    s,n,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-threads','1','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-crf','12','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for i in range(s,s+n): q.stdin.write(frame(i).tobytes())
    q.stdin.close();q.wait()
