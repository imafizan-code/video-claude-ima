"""Original warm, slow bed (no samples, no licence needed). usage: music.py OUT.wav SECONDS"""
import sys,wave,numpy as np
SR=48000; D=float(sys.argv[2]); N=int(D*SR); L=np.zeros(N+SR*8); R=L.copy(); rng=np.random.default_rng(4)
f=lambda m:440*2**((m-69)/12); beat=60/76
def add(x,t,p,g):
    i=int(t*SR); 
    if i>=N:return
    x=x[:len(L)-i]; L[i:i+len(x)]+=x*g*np.cos((p+1)*np.pi/4); R[i:i+len(x)]+=x*g*np.sin((p+1)*np.pi/4)
def pad(m,d):
    t=np.arange(int((d+1.6)*SR))/SR; e=np.minimum(t/1.2,1)*np.clip((d+1.6-t)/1.6,0,1)
    return sum(np.sin(2*np.pi*f(m)*(1+c)*t+k)*a for c,k,a in((-.0015,0,.5),(.0015,1,.5)))*e+.15*np.sin(4*np.pi*f(m)*t)*e
def key(m,v):
    t=np.arange(int(2.6*SR))/SR; e=np.exp(-t*2.1)*np.minimum(t/.006,1)
    return v*e*np.sin(2*np.pi*f(m)*t+.9*np.exp(-t*5)*np.sin(2*np.pi*f(m)*2*t))
CH=[[48,55,64,67,74],[45,52,60,67,71],[41,53,60,64,69],[43,50,59,62,69]]
bar=beat*4; b=0
while b*bar<D:
    c=CH[b%4]
    for j,m in enumerate(c[:4]): add(pad(m,bar),b*bar,(-.5,.5,-.3,.3)[j],.10 if j else .14)
    for k,(p,o) in enumerate(zip([2,3,4,3,2,4,3,1],[0,0,0,12,0,0,0,12])):
        if b>0 or k%2==0: add(key(c[p]+o,.8+.2*rng.random()),b*bar+k*beat/2+rng.random()*.012,.45*(-1)**k,.10 if k%2 else .14)
    b+=1
for x in (L,R):  # soft echo
    d=int(beat*.75*SR); y=x.copy(); x[d:]+=.28*y[:-d]; x[2*d:]+=.12*y[:-2*d]
o=np.stack([L,R],1)[:N]; o*=.5/np.abs(o).max(); e=np.ones(N); a=int(.4*SR); z=int(2*SR); e[:a]=np.linspace(0,1,a); e[-z:]=np.linspace(1,0,z)**1.5
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o*e[:,None]*32767).astype('<i2').tobytes())
