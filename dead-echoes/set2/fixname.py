import subprocess,numpy as np
SR=48000
def rd(f,ss=None,t=None,af=None):
    c=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+['-i',f]+(['-t',str(t)] if t else [])+['-vn']+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).copy()
def wr(f,x): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',f],input=x.astype(np.float32).tobytes(),check=True)
O=rd('src2/IMG_2533.MOV');rms=lambda x:np.sqrt(np.mean(x**2))
def patch(src0,src1,dst,cut0,cut1,p):
    s=rd('src/IMG_2390.MOV',src0-.5,src1-src0+1,f'rubberband=pitch={p}:formant=preserved:pitchq=quality')
    s=s[int(.5*SR):int((.5+src1-src0)*SR)]
    a,b=int(cut0*SR),int(cut1*SR);x=O.copy();s=s*rms(O[a:b])/rms(s)*1.08
    n=int(.012*SR);r=np.linspace(0,1,n);w=np.ones(len(s));w[:n]=r;w[-n:]=r[::-1]
    # original faded out around the replaced word, quiet car tone kept under it
    m=np.ones(len(x));m[a:b]=0;m[a-n:a]=r[::-1];m[b:b+n]=r
    tone=O[int(13.27*SR):int(13.50*SR)];L=(b-a)+2*n;t=np.concatenate([tone,tone[::-1]]*(L//(2*len(tone))+1))[:L]
    x=x*m;x[a-n:b+n]+=t*(1-m[a-n:b+n]);d=int(dst*SR);x[d:d+len(s)]+=s*w;return x
wr('w2/fixA.wav',patch(26.23,26.63,12.335,12.335,12.735,.87))
wr('w2/fixB.wav',patch(26.23,27.05,12.335,12.335,13.24,.90))
