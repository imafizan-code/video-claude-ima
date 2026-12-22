import json,wave,numpy as np
# (clip, in, out, zoom)
R=[('2382',28.48,32.40,1.0),('2380',5.66,10.92,1.05),('2380',11.25,16.53,1.0),
('2390',9.00,11.44,1.0),('2390',16.42,20.28,1.05),('2390',20.46,27.04,1.0),
('2382',1.30,9.42,1.0),('2382',12.97,16.56,1.05),('2382',32.72,35.86,1.0),('2382',36.45,39.70,1.05),
('2382',55.92,60.96,1.0),('2382',61.42,67.64,1.05),('2382',68.40,70.50,1.0)]
F=30
def sil(n):
    w=wave.open(f'work/wav/IMG_{n}.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
    r=np.sqrt(np.array([np.mean(a[i:i+320]**2) for i in range(0,len(a)-320,160)])+1);db=20*np.log10(r/32768)
    q=db<-34 if n!='2383' else db<-36
    out=[];s=None
    for i,x in enumerate(list(q)+[False]):
        if x and s is None:s=i
        if not x and s is not None:
            if i-s>=26:out.append((s/100,i/100))
            s=None
    return out
S={n:sil(n) for n in('2380','2382','2383','2390')}
E=[];t=0
for i,(n,a,b,z) in enumerate(R):
    p=a;parts=[]
    for s,e in S[n]:
        if s>a+.15 and e<b-.15: parts.append((p,s+.09));p=e-.09
    parts.append((p,b))
    for x,y in parts:
        x=round(x*F)/F;d=round((y-x)*F)
        E.append(dict(n=n,a=x,f=d,z=z,t=t/F,r=i));t+=d
json.dump(E,open('work/edl50.json','w'))
def T(n,s):
    for e in E:
        if e['n']==n and e['a']-.12<=s<e['a']+e['f']/F: return round(e['t']+max(0,s-e['a']),2)
    raise SystemExit(f'cut: {n} {s}')
if __name__=='__main__':
    print(len(E),'segments',t/F,'s')
    for e in E: print(f"{e['t']:.2f}",e['n'],f"{e['a']:.2f}+{e['f']/F:.2f}")
