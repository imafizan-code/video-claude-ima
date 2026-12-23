import json,wave,numpy as np
# (clip, in, out, zoom)
R=[('2522',7.37,12.02,1.0),('2508',0.0,9.94,1.0),('2516',0.0,13.32,1.0),('2520',1.09,16.32,1.0),('2533',1.58,15.80,1.0),
('2522',0.0,6.50,1.0),('2522',12.42,22.90,1.0),('2523',0.42,13.72,1.0),('2526',3.44,18.16,1.0)]
F=30
def sil(n):
    w=wave.open(f'w2/wav/IMG_{n}.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
    r=np.sqrt(np.array([np.mean(a[i:i+320]**2) for i in range(0,len(a)-320,160)])+1);db=20*np.log10(r/32768)
    q=db<-35
    out=[];s=None
    for i,x in enumerate(list(q)+[False]):
        if x and s is None:s=i
        if not x and s is not None:
            if i-s>=60:out.append((s/100,i/100))
            s=None
    return out
S={n:sil(n) for n in sorted({r[0] for r in R})}
E=[];t=0
for i,(n,a,b,z) in enumerate(R):
    p=a;parts=[]
    for s,e in S[n]:
        if s>a+.15 and e<b-.15: parts.append((p,s+.09));p=e-.09
    parts.append((p,b))
    for x,y in parts:
        x=round(x*F)/F;d=round((y-x)*F)
        E.append(dict(n=n,a=x,f=d,z=z,t=t/F,r=i));t+=d
json.dump(E,open('w2/edl.json','w'))
def T(n,s):
    for e in E:
        if e['n']==n and e['a']-.12<=s<e['a']+e['f']/F: return round(e['t']+max(0,s-e['a']),2)
    raise SystemExit(f'cut: {n} {s}')
if __name__=='__main__':
    print(len(E),'segments',t/F,'s')
    for e in E: print(f"{e['t']:.2f}",e['n'],f"{e['a']:.2f}+{e['f']/F:.2f}")
