import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rng=np.random.default_rng(7)
def save(p,x,pk=.9):
    x=x/np.abs(x).max()*pk;y=(x*32767).astype(np.int16)
    w=wave.open(p,'w');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(y.tobytes());w.close()
def bp(x,lo,hi):
    return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,fs=SR,output='sos'),x)
def rev(x,sec=2.5,wet=.35):
    n=int(sec*SR);o=[]
    for c in range(2):
        ir=rng.normal(size=n)*np.exp(-np.linspace(0,7,n));ir=lp(ir,3500);ir/=np.sqrt((ir**2).sum())
        o.append(x[:,c]*(1-wet)+fftconvolve(x[:,c],ir)[:len(x)]*wet)
    return np.stack(o,1)
st=lambda x:np.stack([x,x],1)
# ---- music: 104s slow mystery bed, D minor with tritone colour
D=60;N=D*SR;t=np.arange(N)/SR;m=np.zeros((N,2))
f=lambda n:440*2**((n-69)/12)
dr=sum(np.sin(2*np.pi*f(k)*(1+d)*t+p)*a for k,d,p,a in[(38,0,0,.5),(38,.003,1,.4),(45,-.002,2,.22),(26,0,0,.45)])
m+=st(dr*(.75+.25*np.sin(2*np.pi*t/13))*.32)
air=bp(rng.normal(size=N),250,900)*(.5+.5*np.sin(2*np.pi*t/17+1))**2;m+=np.stack([air,np.roll(air,900)],1)*.35
ch=[[50,53,57],[50,53,56],[46,50,53],[45,49,52]]   # Dm, Ddim, Bb, A
for i in range(D//8+1):
    s=i*8*SR;n=min(10*SR,N-s)
    if n<=0:break
    u=np.arange(n)/SR;e=np.clip(u/3,0,1)*np.clip((10-u)/3,0,1)
    for j,k in enumerate(ch[i%4]):
        for d,pan in((-.004,.25),(.004,.75)):
            x=(np.sin(2*np.pi*f(k)*(1+d)*u+.6*np.sin(2*np.pi*4.3*u+j))+.25*np.sin(4*np.pi*f(k)*(1+d)*u))*e*.075
            m[s:s+n,0]+=x*(1-pan);m[s:s+n,1]+=x*pan
mel=[(0,81),(2,80),(3,77),(6,74),(8,80),(10.5,77),(12,74),(16,77),(18,74),(19,70),(22,69),(24,76),(25.5,73),(28,69)]
for r in range(4):
    for b,k in mel:
        s=int((r*32+b+2+rng.uniform(-.04,.04))*SR);n=min(4*SR,N-s)
        if n<=0:continue
        u=np.arange(n)/SR;w=f(k)*(1+rng.uniform(-.004,.004))
        x=(np.sin(2*np.pi*w*u)*np.exp(-1.6*u)+.4*np.sin(2*np.pi*2.76*w*u)*np.exp(-5*u)+.15*np.sin(2*np.pi*5.4*w*u)*np.exp(-12*u))*np.clip(u/.004,0,1)*.11
        p=rng.uniform(.3,.7);m[s:s+n,0]+=x*(1-p);m[s:s+n,1]+=x*p
for i in range(D//8+1):   # distant heartbeat
    for o in(0,.32):
        s=int((i*8+4+o)*SR);n=min(SR,N-s)
        if n>0:
            u=np.arange(n)/SR;m[s:s+n]+=st(np.sin(2*np.pi*(46*u+6*(1-np.exp(-18*u))))*np.exp(-7*u)*.3)
# ---- horror layers: sub rumble, beating cluster, breath-like whispers, reverse swells, metal scrapes
m+=st(lp(rng.normal(size=N),70)*(.6+.4*np.sin(2*np.pi*t/9))*1.5)
for k,d in[(62,0),(63,.3),(68,-.2),(69,.35),(74,.1),(75,-.3)]:
    e=(.5+.5*np.sin(2*np.pi*t/(15+k%5)+k))**3;v=np.sin(2*np.pi*f(k)*t+3*np.sin(2*np.pi*(.11+d*.05)*t)+1.2*np.sin(2*np.pi*5.7*t+k))
    p=(k%7)/6;m[:,0]+=v*e*.05*(1-p*.7);m[:,1]+=v*e*.05*(.3+p*.7)
for s0 in np.arange(5,D-3,6.5):
    s=int(s0*SR);u=np.arange(int(1.7*SR))/SR;b=bp(rng.normal(size=len(u)),1500,4200)*np.sin(np.pi*u/1.7)**2*(.55+.45*np.sin(2*np.pi*6.5*u+2*np.sin(9*u)))*.16
    p=rng.choice([.12,.88]);b=b[:N-s];m[s:s+len(b),0]+=b*(1-p);m[s:s+len(b),1]+=b*p
for s0 in(0.0,14.6,27.6,43.9,55.5):
    s=int(s0*SR);n=int(1.8*SR);u=np.arange(n)/SR;x=sum(np.sin(2*np.pi*w*u*(1+.02*u)) for w in(147,155.6,220,233,311))*(u/1.8)**3*np.clip((1.8-u)/.04,0,1)*.07
    x=x[:N-s];m[s:s+len(x)]+=st(x)
    s+=n
    if s<N: u=np.arange(min(3*SR,N-s))/SR;m[s:s+len(u)]+=st(np.sin(2*np.pi*(34*u+5*(1-np.exp(-14*u))))*np.exp(-1.8*u)*.7)
for s0 in(9.5,22.5,37.5,50.5):
    s=int(s0*SR);u=np.arange(int(2.4*SR))/SR;x=np.sin(2*np.pi*(830*u-70*u**2)+4*np.sin(2*np.pi*31*u))*np.sin(np.pi*u/2.4)**2*.035;m[s:s+len(x)]+=st(x)
m=rev(m,3.5,.4);m*=(np.clip(t/1.5,0,1)*np.clip((D-1.0-t)/3,0,1))[:,None];save('projB/assets/music.wav',m,.8)
# ---- soft sfx
def T(d):return np.arange(int(d*SR))/SR
def tail(x,d=1.2,w=.35):return rev(np.vstack([st(x) if x.ndim==1 else x,np.zeros((int(d*SR),2))]),1.6,w)
u=T(.55);n=rng.normal(size=len(u));save('projB/assets/whoosh.wav',tail((bp(n,300,900)*np.sin(np.pi*u/.55)**2+.6*bp(n,900,2600)*np.sin(np.pi*np.clip(u/.4,0,1))**3)))
u=T(.8);save('projB/assets/thud.wav',tail(np.sin(2*np.pi*(48*u+4*(1-np.exp(-25*u))))*np.exp(-6*u)+.05*lp(rng.normal(size=len(u)),700)*np.exp(-30*u)))
x=np.zeros(int(.5*SR))
for k in range(4):
    s=int((k*.1)*SR);u=T(.06);x[s:s+len(u)]+=bp(rng.normal(size=len(u)),1200,4200)*np.sin(np.pi*u/.06)**2*(1-.12*k)
save('projB/assets/stitch.wav',tail(x,.6,.25))
u=T(1.6);x=sum(np.sin(2*np.pi*w*u)*np.exp(-d*u)*a for w,d,a in[(587.3,2.2,1),(622.3,2.6,.55),(1621,5,.2)])*np.clip(u/.006,0,1);save('projB/assets/chime.wav',tail(x,1,.45))
u=T(1.4);x=bp(rng.normal(size=len(u)),400,2200)*(u/1.4)**3+.4*np.sin(2*np.pi*(110*u+45*u**2))*(u/1.4)**3;x*=np.clip((1.4-u)/.05,0,1);save('projB/assets/riser.wav',tail(x,.6,.35))
u=T(.05);save('projB/assets/tick.wav',tail(bp(rng.normal(size=len(u)),900,3000)*np.exp(-90*u)+.6*np.sin(2*np.pi*420*u)*np.exp(-80*u),.4,.2))
