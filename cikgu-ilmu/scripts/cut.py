"""Cut list -> assets/base.mp4 (HLG to SDR, jump-cut punch-ins) + assets/voice.wav. usage: cut.py RAW_DIR PROJECT TMP"""
import sys,subprocess,json,numpy as np
from concurrent.futures import ThreadPoolExecutor
RAW,P,T=sys.argv[1:4]
EDL=[ # source, in, out, zoom
('2393',10.10,12.80,1.05),('2393',0.0,2.30,1.0),('2393',2.72,4.26,1.05),('2393',4.42,5.22,1.0),('2393',6.12,9.88,1.0),
('2395',0.34,6.00,1.0),('2395',6.14,12.16,1.06),('2395',12.42,13.42,1.0),('2395',14.76,17.00,1.06),
('2395',17.62,18.76,1.0),('2395',19.08,24.40,1.06),('2395',24.72,27.92,1.0),('2395',28.36,29.38,1.06),('2395',29.78,31.56,1.0),
('2395',33.98,39.80,1.06),('2395',41.08,45.04,1.0),
('2396',0.14,0.94,1.0),('2396',1.28,5.86,1.0),('2396',5.98,10.28,1.05),('2396',10.54,11.62,1.0)]
SR=48000; t=0; rows=[]; audio=[]
src={}
for s in {e[0] for e in EDL}:
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{RAW}/IMG_{s}.MOV','-map','0:a:0','-af','highpass=f=80,afftdn=nr=8:nf=-45','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    a=np.frombuffer(b,'f4'); r=np.sqrt((a**2).reshape(-1)[:len(a)//4800*4800].reshape(-1,4800).mean(1)); src[s]=a*(0.1/np.percentile(r,80))
for i,(s,a,b,z) in enumerate(EDL):
    n=round((b-a)*30); rows.append(dict(i=i,src=s,a=a,frames=n,z=z,t=round(t/30,3))); t+=n
    x=src[s][round(a*SR):round(a*SR)+n*SR//30].copy(); x=np.pad(x,(0,n*SR//30-len(x))); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); audio.append(x)
json.dump(dict(total=t/30,rows=rows),open(f'{P}/edl.json','w'),indent=1)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=9','-ar',str(SR),f'{P}/assets/voice.wav'],input=np.concatenate(audio).astype('f4').tobytes(),check=True)
def enc(r):
    z=r['z'];w=round(1080*z/2)*2;h=round(1920*z/2)*2
    vf=("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv:d=error_diffusion,format=yuv420p,"
        f"eq=saturation=0.86,scale={w}:{h}:flags=lanczos,crop=1080:1920:{(w-1080)//2}:{h-1920},setsar=1,fps=30")
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(r['a']),'-i',f"{RAW}/IMG_{r['src']}.MOV",'-map','0:v:0','-vf',vf,'-frames:v',str(r['frames']),'-c:v','libx264','-crf','16','-preset','veryfast','-g','30','-threads','1',f"{T}/{r['i']:02d}.mp4"],check=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(enc,rows))
open(f'{T}/l.txt','w').write(''.join(f"file '{T}/{r['i']:02d}.mp4'\n" for r in rows))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{T}/l.txt','-c','copy','-movflags','+faststart',f'{P}/assets/base.mp4'],check=True)
print('total',t/30)
