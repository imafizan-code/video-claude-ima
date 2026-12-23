# person matte for a range of base frames: python3 matte.py start count out [step]
import sys,subprocess,numpy as np,onnxruntime as ort,time
s,n,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];W,H=540,960
so=ort.SessionOptions();so.intra_op_num_threads=1;S=ort.InferenceSession('w3/rvm.onnx',so,providers=['CPUExecutionProvider'])
p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',f'{s/30:.4f}','-i','projB/assets/base.mp4','-frames:v',str(n),'-vf',f'scale={W}:{H},eq=gamma=2.0:contrast=1.05','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','30','-i','-','-c:v','ffv1',o],stdin=subprocess.PIPE)
z=np.zeros((1,1,1,1),np.float32);R=[z]*4;t=time.time();first=True
for i in range(n):
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    x=(np.frombuffer(b,np.uint8).reshape(1,H,W,3).transpose(0,3,1,2)/255).astype(np.float32)
    for _ in range(4 if first else 1):
        f,a,*R=S.run(None,dict(src=x,r1i=R[0],r2i=R[1],r3i=R[2],r4i=R[3],downsample_ratio=np.array([.5],np.float32)))
    first=False;q.stdin.write((a[0,0]*255).astype(np.uint8).tobytes())
q.stdin.close();q.wait();print(s,i+1,f'{(i+1)/(time.time()-t):.1f} fps')
