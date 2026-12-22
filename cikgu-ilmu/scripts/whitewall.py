"""Swap the room for a plain white wall; people, book and pointing hand keep their own pixels.
usage: whitewall.py PROJECT RVM_ONNX TMP [test OUT.jpg]   needs onnxruntime, opencv, RobustVideoMatting weights"""
import sys,json,subprocess,numpy as np,cv2
from multiprocessing import Pool
P,M,T=sys.argv[1:4]; W,H=1080,1920; cv2.setNumThreads(1)
yy,xx=np.mgrid[0:H,0:W].astype('f4')
sh=1-.075*(yy/H)-.045*((xx-W*.35)/W)**2; sh+=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype('f4'),(0,0),1.2)*.006
WALL=np.stack([sh*.972,sh*.968,sh*.958],-1).astype('f4')
def book(f,y,x1):
    "column heights of the bright, un-tinted paper rising from the bottom edge"
    sub=f[1690:].astype('i2'); ok=(sub.min(2)>135)&(sub[...,2]>=sub[...,0]-28)
    ok=cv2.morphologyEx(ok.astype('u1'),cv2.MORPH_CLOSE,np.ones((41,9),'u1'))>0; ok[-6:]=ok[-12:-6]
    h=np.where(ok.all(0),0,ok.shape[0]-np.argmax(~ok[::-1],0)); h[x1:]=ok.shape[0]
    if x1==W: h=cv2.morphologyEx(cv2.copyMakeBorder(h.astype('f4')[None],0,0,200,200,cv2.BORDER_REPLICATE),cv2.MORPH_OPEN,np.ones((1,221),'u1'))[:,200:-200][0]  # fill the gutter between pages
    return cv2.GaussianBlur(cv2.medianBlur(h.astype('f4')[None],5),(9,1),0)[0]+1690
def comp(f,x,fg,a,keep):
    A=np.maximum(a,keep); fg=np.where((keep>a)[...,None],x,fg)
    sm=cv2.GaussianBlur(cv2.resize(A,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),7); sm=cv2.resize(cv2.warpAffine(sm,np.float32([[1,0,3],[0,1,3]]),(W//8,H//8),borderMode=cv2.BORDER_REPLICATE),(W,H))
    out=fg*A[...,None]+WALL*(1-.13*sm[...,None])*(1-A[...,None]); return (np.clip(out,0,1)*255+.5).astype('u1')
X0,X1,Y0,Y1=440,900,1380,1800
def sleeve(f,a):
    "GrabCut in lifted tones: black sleeve vs dark patterned sofa, where the matting net gets unsure"
    b=(np.sqrt(f[Y0:Y1,X0:X1]/255.)*255).astype('u1')[...,::-1].copy(); a=a[Y0:Y1,X0:X1]; K=np.ones((25,25),'u1')
    m=np.where(a>.5,3,2).astype('u1'); m[cv2.erode((a>.97).astype('u1'),K)>0]=1; m[cv2.dilate((a>.03).astype('u1'),K)==0]=0
    if not ((m==0)|(m==2)).any(): return np.ones_like(a,'u1')
    cv2.setRNGSeed(1); cv2.grabCut(b,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    g=((m==1)|(m==3)).astype('u1'); g=cv2.copyMakeBorder(g,30,30,30,30,cv2.BORDER_REPLICATE)
    g=cv2.morphologyEx(cv2.morphologyEx(g,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(17,17))),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(27,27)))[30:-30,30:-30]
    dk=((b.max(2)<185)&(g>0)).astype('u1'); dk=cv2.morphologyEx(dk,cv2.MORPH_OPEN,np.ones((3,3),'u1')); n2,l2,s2,_=cv2.connectedComponentsWithStats(dk)
    bg=cv2.dilate(1-g,np.ones((7,7),'u1'))
    for k in range(1,n2):  # sofa crumbs clinging to the pink sleeve: small, dark, on the outer edge
        if s2[k,4]<3000 and 50<s2[k,1]<370 and (bg[l2==k]>0).any(): g[cv2.dilate((l2==k).astype('u1'),np.ones((9,9),'u1'))>0]=0
    g=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(21,21)))
    nl,lab,st,_=cv2.connectedComponentsWithStats(g); return np.isin(lab,[k for k in range(1,nl) if st[k,4]>4000]).astype('u1')
def job(r):
    import onnxruntime as ort
    o=ort.SessionOptions(); o.intra_op_num_threads=1; s=ort.InferenceSession(M,o,providers=['CPUExecutionProvider'])
    n=r['n']; d=subprocess.Popen(['ffmpeg','-v','error','-ss',f"{max(0,r['t']-.01):.4f}",'-i',P+'/assets/base.mp4','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    e=None
    if not r.get('test'): e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','16','-g','30','-pix_fmt','yuv420p','-threads','1',f"{T}/w{r['i']:02d}.mp4"],stdin=subprocess.PIPE)
    st=[np.zeros((1,1,1,1),'f4')]*4; hb=None; buf=[]; cnt=0; ds=np.array([.3],'f4'); close=r['src']=='2396'
    for k in range(n):
        b=d.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        f=np.frombuffer(b,'u1').reshape(H,W,3); x=(f.astype('f4')/255); inp=x.transpose(2,0,1)[None]
        for _ in range(5 if k==0 else 1): fg,al,*st=s.run(None,dict(src=inp,r1i=st[0],r2i=st[1],r3i=st[2],r4i=st[3],downsample_ratio=ds))
        a=np.clip(al[0,0]*1.04-.02,0,1); fg=fg[0].transpose(1,2,0); keep=np.zeros((H,W),'f4')
        h=book(f,None,940 if close else W); hb=h if hb is None else hb*.6+h*.4
        keep=np.clip(yy-hb[None]+.5,0,1)
        if close:
            cr=cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_RGB2YCrCb)[...,1].astype('f4'),(0,0),1.5)
            q=np.clip((cr-147)/7,0,1); q[:420]=0; q[1550:]=0; q[:,:560]=0
            m=cv2.morphologyEx((q>.5).astype('u1'),cv2.MORPH_CLOSE,np.ones((25,25),'u1'))
            nl,lab,stt,_=cv2.connectedComponentsWithStats(m); big=np.isin(lab,[i for i in range(1,nl) if stt[i,4]>2500])
            q=np.maximum(q,cv2.erode(m,np.ones((5,5),'u1')))*cv2.dilate(big.astype('u1'),np.ones((9,9),'u1')); keep=np.maximum(keep,q)
        cnt+=1
        if r['src']=='2393': buf.append((f,(np.clip(fg,0,1)*255+.5).astype('u1'),a.astype('f2'),hb.copy(),sleeve(f,a))); continue
        u=comp(f,x,fg,a,keep)
        if e: e.stdin.write(u.tobytes())
    for k,(f,fg,a,hh,_) in enumerate(buf):
        w=np.stack([buf[min(max(q,0),len(buf)-1)][4] for q in range(k-3,k+4)]).mean(0).astype('f4')
        g=np.clip((cv2.GaussianBlur((w>.5).astype('f4'),(0,0),4)-.38)/.3,0,1); a=a.astype('f4').copy(); z=a[Y0:Y1,X0:X1]
        ramp=np.clip((yy[Y0:Y1,X0:X1]-1440)/40,0,1); v=f[Y0:Y1,X0:X1].max(2); v=cv2.GaussianBlur(v.astype('f4'),(0,0),4)
        dark=np.clip((150-v)/30,0,1)*ramp           # only touch dark cloth / sofa; skin and pink shirt keep the net's matte
        wide=np.clip(cv2.GaussianBlur(cv2.dilate((w>.5).astype('f4'),np.ones((7,7),'u1')),(0,0),3)*1.6-.3,0,1); wide=np.maximum(wide,np.clip((z-.9)/.08,0,1)); a[Y0:Y1,X0:X1]=np.minimum(z,1-ramp*(1-wide))*(1-dark)+g*dark; x=f.astype('f4')/255
        kp=np.clip(yy-hh[None]+.5,0,1); q=slice(Y0,1786),slice(560,860); vv=cv2.GaussianBlur(f[q].max(2).astype('f4'),(0,0),1.5)
        kp[q]*=np.clip((vv-120)/40,0,1)              # dark strip above the page is sofa or sleeve, not paper
        kp[:1774,604:]=0                             # right-hand page starts below this line
        u=comp(f,x,np.where((yy>1440)[...,None]&(f.max(2)<150)[...,None],x,fg.astype('f4')/255),a,kp)
        if e: e.stdin.write(u.tobytes())
    d.stdout.close(); d.wait()
    if e: e.stdin.close(); assert e.wait()==0 and cnt==n,(r,cnt)
    return u
if __name__=='__main__':
    J=json.load(open(P+'/edl.json')); R=[dict(i=x['i'],src=x['src'],t=x['t'],n=x['frames']) for x in J['rows']]
    if len(sys.argv)>4:
        J=[dict(i=0,src='2396' if t>48.3 else 'x',t=t,n=3,test=1) for t in (1,3.5,8,15,23.3,25,36.2,41,48.4,50.5,52.5,53.4,54,55,58)]
        with Pool(4) as p: I=[cv2.resize(i,(400,711),interpolation=cv2.INTER_AREA) for i in p.map(job,J,1)]
        cv2.imwrite(sys.argv[5],np.vstack([np.hstack(I[:8]),np.hstack(I[8:]+[I[0]*0])])[...,::-1])
    else:
        with Pool(4) as p: p.map(job,sorted(R,key=lambda r:-r['n']),1)
        open(T+'/w.txt','w').write(''.join(f"file '{T}/w{r['i']:02d}.mp4'\n" for r in R))
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',T+'/w.txt','-c','copy','-movflags','+faststart',P+'/assets/base_white.mp4'],check=True)
