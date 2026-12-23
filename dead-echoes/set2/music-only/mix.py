# remix audio from the composition's own audio tags; video stream is copied untouched
import re,sys,subprocess,numpy as np
html,ad,src,out,vol=sys.argv[1:];SR=48000
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
h=open(html).read();O=rd(src);N=len(O);V=np.zeros((N,2));M=np.zeros((N,2));C={}
for t in re.findall(r'<audio [^>]*>',h):
    g=lambda k:re.search(k+r'="([^"]+)"',t)[1];f=g('src').split('/')[-1];s=int(float(g('data-start'))*SR);n=int(float(g('data-duration'))*SR);v=float(g('data-volume'))
    x=C.setdefault(f,rd(f'{ad}/{f}'))[:n][:max(0,N-s)]
    if f=='music.wav': M[s:s+len(x)]+=x*float(vol)
    else: V[s:s+len(x)]+=x*v
c=np.corrcoef(V[:,0],O[:,0])[0,1];print('padan dengan audio asal',round(c,4),'| suara:muzik dB',round(20*np.log10(V.std()/M.std()),1))
Y=(V+M).astype(np.float32);print('peak',abs(Y).max())
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-f','f32le','-ar','48000','-ac','2','-i','-','-map','0:v','-map','1:a','-c:v','copy','-af','alimiter=limit=0.8:level=false','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',out],input=Y.tobytes(),check=True)
