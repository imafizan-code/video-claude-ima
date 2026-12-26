import bpy,bmesh,math,random,sys,numpy as np
from mathutils import Vector as V, Matrix, Euler
LOOK,POSE,OUT=sys.argv[1:4]; PCT=int(sys.argv[4]); SPP=int(sys.argv[5])
random.seed(4); rng=np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
def srgb(h): return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
# ---------- images
def img(name,a):
    h,w=a.shape[:2]; im=bpy.data.images.new(name,w,h)
    b=np.ones((h,w,4),np.float32); b[...,:3]=np.clip(a,0,1); im.pixels.foreach_set(b[::-1].ravel()); im.pack(); return im
def noise(h,w,sy,sx):
    g=rng.random((h//sy+3,w//sx+3)); y=np.arange(h)/sy; x=np.arange(w)/sx
    yi=y.astype(int);xi=x.astype(int);fy=(y-yi)[:,None];fx=(x-xi)[None]
    fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx)
    return (g[yi][:,xi]*(1-fy)+g[yi+1][:,xi]*fy)*(1-fx)+(g[yi][:,xi+1]*(1-fy)+g[yi+1][:,xi+1]*fy)*fx
def planks(h,w,n,cols,seam=5):
    a=np.zeros((h,w,3)); ph=h//n
    gr=.55*noise(h,w,3,160)+.3*noise(h,w,9,300)+.15*noise(h,w,2,40)
    for i in range(n+1):
        sl=slice(i*ph,min(h,(i+1)*ph))
        if sl.start>=h: break
        c=srgb(cols[i%len(cols)])*(.9+.2*rng.random()); a[sl]=c
        a[sl.start:sl.start+seam]*=.25; a[sl.start+seam:sl.start+seam+4]*=1.15
    return a*(.62+.75*gr)[...,None]
def weave(n,cell,c1,c2,border=None):
    N=n*cell; y,x=np.mgrid[0:N,0:N]; cy,cx=y//cell,x//cell; o=(cx+cy)%2==0
    fx=(x%cell+.5)/cell*2-1; fy=(y%cell+.5)/cell*2-1
    across=np.where(o,fy,fx); along=np.where(o,fx,fy)
    sh=(1-.55*np.abs(across)**6)*(1-.35*along**4)*(.93+.07*np.cos(across*14))
    a=np.where(o[...,None],srgb(c1),srgb(c2))
    if border: a=border(a,cx,cy,o)
    return a*sh[...,None]
# ---------- materials
def mat(name,col=None,im=None,rough=.6,metal=0,emit=0,bump=0,scale=None,trans=0,sheen=0,nb=None,sss=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N.get('Principled BSDF')
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if col: b.inputs['Base Color'].default_value=lin(col)
    if trans: b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=1.3
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.02
    if emit: b.inputs['Emission Color'].default_value=lin(col or '#ffffff'); b.inputs['Emission Strength'].default_value=emit
    tc=N.new('ShaderNodeTexCoord'); h=None
    if im:
        t=N.new('ShaderNodeTexImage'); t.image=im
        if scale:
            mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3
            L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],t.inputs[0]); t.projection='BOX'; t.projection_blend=.3
        L.new(t.outputs[0],b.inputs['Base Color']); h=t.outputs[0]
        if emit: L.new(t.outputs[0],b.inputs['Emission Color'])
    if nb:
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=nb; n.inputs['Detail'].default_value=4
        L.new(tc.outputs['Object'],n.inputs['Vector']); h=n.outputs[0]
    if bump and h:
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01
        L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
# ---------- geometry
def obj(name,vs,fs,m,uv=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs); me.update()
    if uv:
        l=me.uv_layers.new()
        for p in me.polygons:
            for li in p.loop_indices: l.data[li].uv=uv[me.loops[li].vertex_index]
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if m: me.materials.append(m)
    o=bpy.data.objects.new(name,me); C.objects.link(o); return o
def grid(name,f,nu,nv,m):
    vs=[f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    uv=[(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    return obj(name,vs,fs,m,uv)
def box(c,s,m,rot=(0,0,0),bev=.004):
    x,y,z=[k/2 for k in s]
    vs=[(a,b,d) for a in(-x,x) for b in(-y,y) for d in(-z,z)]
    o=obj('box',vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,smooth=False)
    o.location=c;o.rotation_euler=rot
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
def lathe(prof,m,loc=(0,0,0),n=40,sx=1,sy=1):
    vs=[(r*sx*math.cos(2*math.pi*i/n),r*sy*math.sin(2*math.pi*i/n),z) for r,z in prof for i in range(n)]
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    o=obj('lathe',vs,fs,m); o.location=loc; return o
def tube(pts,r,m,cyc=False,bez=True):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; cu.use_fill_caps=True; cu.resolution_u=10
    if bez:
        s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
        for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
    else:
        s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
        for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=cyc; cu.materials.append(m)
    o=bpy.data.objects.new('t',cu); C.objects.link(o); return o
def ball(c,r,m,sub=3):
    me=bpy.data.meshes.new('b'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free();me.materials.append(m);o=bpy.data.objects.new('b',me);C.objects.link(o)
    o.location=c;o.scale=r if isinstance(r,tuple) else (r,)*3;return o
def blob(chains,m,vox=.011,zmin=None,it=10,base=(0,0,0)):
    bm=bmesh.new()
    for ch in chains:
        for (p,r),(q,s) in zip(ch,ch[1:]) if len(ch)>1 else [(ch[0],ch[0])]:
            p,q=V(p),V(q); r=V(r if isinstance(r,tuple) else (r,)*3); s=V(s if isinstance(s,tuple) else (s,)*3)
            k=max(1,int((q-p).length/.012))
            for i in range(k+1):
                t=i/k; c=p.lerp(q,t); rr=r.lerp(s,t)
                bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1,matrix=Matrix.Translation(c)@Matrix.Diagonal((*rr,1)))
    me=bpy.data.meshes.new('blob');bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new('blob',me);C.objects.link(o);me.materials.append(m)
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;r.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH');s.factor=.5;s.iterations=it
    dg=bpy.context.evaluated_depsgraph_get(); me2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me2
    if zmin is not None:
        for v in me2.vertices: v.co.z=max(v.co.z,zmin)
    if not me2.materials: me2.materials.append(m)
    o.location=base; return o
def move(objs,loc=(0,0,0),rz=0,sc=1):
    M=Matrix.Translation(loc)@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(sc,4)
    for o in objs:
        o.matrix_basis=M@o.matrix_basis
def group(f,loc=(0,0,0),rz=0,sc=1,**k):
    before=set(C.objects); f(**k); new=[o for o in C.objects if o not in before]; move(new,loc,rz,sc); return new
def light(kind,loc,to,e,size=(.5,.7),col='#ffffff'):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=lin(col)[:3]
    if kind=='AREA': l.shape='RECTANGLE'; l.size,l.size_y=size
    else: l.shadow_soft_size=size[0]
    o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc
    o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
# ---------- pattern images
def songket(bg,fg,n=256):
    a=np.tile(srgb(bg),(n,n,1)); y,x=np.mgrid[0:n,0:n]; u=x/n*4%1-.5; v=y/n*4%1-.5
    d=np.abs(u)+np.abs(v); r=np.hypot(u,v); th=np.arctan2(v,u)
    k=(np.abs(d-.44)<.025)|(r<.13+.07*np.cos(8*th))&(r>.05)
    k&=((x//2)%2==0)|(r<.2); a[k]=srgb(fg); return a
def batik(bg,cols,n=512,k=22,rs=(28,52)):
    a=np.tile(srgb(bg),(n,n,1)); y,x=np.mgrid[0:n,0:n]; pts=[]
    for _ in range(4000):
        p=rng.random(2)*n; r=rng.uniform(*rs)
        if all(np.hypot(*((np.abs(p-q)+n/2)%n-n/2))>.85*(r+s) for q,s in pts): pts.append((p,r))
        if len(pts)>=k: break
    for i,((px,py),r) in enumerate(pts):
        dx=(x-px+n/2)%n-n/2; dy=(y-py+n/2)%n-n/2; d=np.hypot(dx,dy); th=np.arctan2(dy,dx)+i
        R=r*(.72+.28*np.abs(np.cos(2.5*th))); c=srgb(cols[i%len(cols)])
        a[d<R+3]=srgb(cols[-1]); q=d<R; a[q]=(c*(.65+.5*(d/R)[...,None]))[q]; a[d<r*.2]=srgb('#f3cf6b')
    return a
# ---------- props
G={}
def initmats():
    G.update(gold=mat('gold','#d9a441',rough=.28,metal=1),brass=mat('brass','#c28f3a',rough=.35,metal=1),
     rattan=mat('rattan','#c08a4c',rough=.5,nb=60,bump=.2),wood=mat('wood','#7a4a28',rough=.5,nb=30,bump=.2),
     black=mat('black','#15130f',rough=.6),string=mat('str','#d8c79a',rough=.8),
     ketG=mat('ketG',im=img('kg',weave(6,64,'#8fb53a','#5f8f28')),rough=.5,bump=.5),
     ketY=mat('ketY',im=img('ky',weave(6,64,'#e7c65a','#c79a34')),rough=.45,bump=.5),
     leafG=mat('lg','#7fa834',rough=.5),leafY=mat('ly','#d9b049',rough=.5),
     palm=mat('palm','#3f7a35',rough=.45),flame=mat('flame','#ffb347',emit=9),bulb=mat('bulb','#ffd9a0',emit=14),
     glass=mat('glass','#ffffff',rough=.04),skin=mat('skin','#c99a78',rough=.55,sss=.15),
     red=mat('red','#b3202c',rough=.35),green=mat('green','#1f7a4c',rough=.5),cookie=mat('ck','#d99a45',rough=.8,nb=40,bump=.4),
     cookie2=mat('ck2','#8a5328',rough=.8,nb=40,bump=.4),bamboo=mat('bam','#b9a45c',rough=.4),bamG=mat('bamg','#7c8f45',rough=.45,nb=30,bump=.15),
     cream=mat('cream','#efe3cb',rough=.8),banana=mat('banana','#4d8a37',rough=.4))
def ketupat(p,s=.09,yel=False,top=None,rz=0):
    m=G['ketY' if yel else 'ketG'];lm=G['leafY' if yel else 'leafG']; objs=[]
    for sg in(1,-1):
        def f(u,v):
            a,b=u*2-1,v*2-1; t=.42*max(0,(1-a**6)*(1-b**6))**.5; x,z=(a-b)*.7071,(a+b)*.7071
            return (x*s,sg*t*s,z*s)
        objs.append(grid('ket',f,24,24,m))
    d=s*1.41
    for i in range(5):
        a=random.uniform(-.7,.7); L=random.uniform(1.3,2.3)*s; w=s*.13
        def g(u,v,a=a,L=L,w=w): 
            ww=w*(1-v**3); return ((u-.5)*2*ww+a*L*.6*v*v+a*s*.3,(-.02+a*.5*v)*s,-d*.93-L*v+abs(a)*L*.25*v*v)
        objs.append(grid('tail',g,2,8,lm))
    for a in(-1,1):
        def g(u,v,a=a): return ((u-.5)*s*.22+a*s*.9*v,0,d*.93+s*.9*math.sin(v*2.6))
        objs.append(grid('tl',g,2,8,lm))
    move(objs,p,rz)
    if top: tube([(p[0],p[1],p[2]+d*.9),(p[0],p[1],top)],.0022,G['string'],bez=False)
def pelita(p,s=1):
    def f():
        lathe([(0,0),(.045,0),(.05,.01),(.05,.075),(.045,.085),(.018,.115),(.014,.118),(.014,.14),(.006,.142),(.006,.155),(0,.155)],G['brass'],n=28)
        lathe([(0,.15),(.009,.16),(.0125,.172),(.009,.19),(.003,.21),(0,.216)],G['flame'],n=16)
    group(f,p,0,s); light('POINT',(p[0],p[1]-.02,p[2]+.24*s),(0,0,0),1.6,(.03,),'#ffb060')
def jar(p,ck,lid='red',h=.16,r=.055):
    def f():
        o=lathe([(0,0),(r,0),(r,h),(r*.85,h+.012)],G['glass']);
        lathe([(0,h+.045),(r*.9,h+.045),(r*1.02,h+.04),(r*1.02,h+.005),(0,h+.005)],G[lid])
        for k in range(6):
            for i in range(7):
                a=i*math.tau/6+k*.5; q=0 if i==6 else r*.62
                ball((q*math.cos(a),q*math.sin(a),.013+k*.022),(.016,.016,.011),G[ck],2)
    group(f,p)
def palm(p,n=9,L=.75,seed=1,pot=True,h0=.3):
    R=random.Random(seed)
    if pot: lathe([(0,0),(.12,0),(.155,.13),(.15,.26),(.135,.27),(.13,.24),(0,.24)],G['basket'],p)
    for k in range(n):
        az=k*math.tau/n+R.uniform(-.3,.3); el=R.uniform(.2,.62); l=L*R.uniform(.8,1.15)
        def P(t): 
            r=l*(.95*el*t+.45*t*t); z=l*(1.25*t-.42*t*t*(1+el)); return V((p[0]+r*math.cos(az),p[1]+.55*r*math.sin(az)-.0,p[2]+h0-.05+z))
        tube([P(i/6) for i in range(7)],.004,G['palm'])
        vs=[];fs=[]
        for i in range(24):
            t=.25+.75*i/23; c=P(t); d=(P(t+.01)-P(t-.01)).normalized(); sd=d.cross(V((0,0,1))).normalized()
            ll=l*.36*math.sin(math.pi*(.12+.8*(i/23)))+.02
            for sg in(-1,1):
                dr=(sd*sg+d*.7).normalized(); b=len(vs); wv=d*.011
                for q in range(6):
                    u=q/5; cc=c+dr*ll*u+V((0,0,-.35*ll*u*u)); w=wv*math.sin(math.pi*(.12+.88*u))*1.0
                    vs+=[cc-w,cc+w]
                fs+=[(b+2*q,b+2*q+1,b+2*q+3,b+2*q+2) for q in range(5)]
        obj('lf',vs,fs,G['palm'])
def cushion(p,s,m,rot):
    fs=[]
    for sg in(1,-1):
        def f(u,v):
            a,b=u*2-1,v*2-1; k=1-.08*(1-a*a)*1; t=.34*max(0,(1-a**4)*(1-b**4))**.55
            return (a*s/2*(1-.07*(1-b*b)),sg*t*s/2,b*s/2*(1-.07*(1-a*a)))
        fs.append(grid('cu',f,28,28,m))
    M=Matrix.Translation(p)@Euler(rot).to_matrix().to_4x4()
    for o in fs:o.matrix_basis=M
def chair():
    r=G['rattan']; R=.29
    def ring(z,a,b,rr=.013,y0=0): tube([(a*math.cos(t),y0+b*math.sin(t),z) for t in np.linspace(0,math.tau,17)[:-1]],rr,r,True)
    ring(.42,R,.27,.017); ring(.39,R*.97,.26); ring(.17,.22,.2); ring(.012,.27,.25,.015)
    lathe([(0,.425),(.27,.425),(.285,.42)],G['seat'],sy=.93)
    for i in range(18):
        t=i*math.tau/18
        tube([(a*math.cos(t+d),b*math.sin(t+d),z) for z,a,b,d in[(.41,R*.97,.26,0),(.2,.2,.18,.18),(.012,.27,.25,.36)]],.007,r)
        tube([(a*math.cos(t+d),b*math.sin(t+d),z) for z,a,b,d in[(.41,R*.97,.26,0),(.2,.2,.18,-.18),(.012,.27,.25,-.36)]],.007,r)
    # belakang bulat ala merak
    def H(t,k): # t 0..pi
        return (.42*k*math.cos(t),.2+.10*math.sin(t)*k+.06*abs(math.cos(t))*-1.6*k,.62+.55*k*math.sin(t))
    for k,rr in((1,.017),(.93,.009),(.62,.010),(.57,.007)): tube([H(t,k) for t in np.linspace(-.35,math.pi+.35,19)],rr,r)
    for t in np.linspace(-.1,math.pi+.1,25): tube([(.15*math.cos(t),.24,.44),H(t,.58),H(t,1)],.0055,r)
    for i,t in enumerate(np.linspace(0,math.pi,17)):
        c=V(H(t,.78)); e=V(H(t,.9))-c; u=e.normalized(); w=V((-u.z,0,u.x))
        tube([c+u*.05*math.cos(a)+w*.032*math.sin(a) for a in np.linspace(0,math.tau,9)[:-1]],.0045,r,True)
    for s in(-1,1): tube([(s*.41,.13,.66),(s*.37,-.08,.65),(s*.31,-.17,.55),(s*.27,-.12,.42)],.014,r)
def stool(c=(0,0,0),h=.45,w=.34,cloth=None):
    x,y,z=c
    for a in(-1,1):
        for b in(-1,1): box((x+a*w*.42,y+b*w*.42,z+h/2),(.025,.025,h),G['black'])
    for b in(-1,1):
        box((x,y+b*w*.42,z+.1),(w*.84,.02,.02),G['black']);box((x+b*w*.42,y,z+.1),(.02,w*.84,.02),G['black'])
    box((x,y,z+h),(w,w,.03),G['wood'])
    if cloth:
        def f(u,v):
            a=(u-.5)*2;b=(v-.5)*2; 
            q=(w/2+.012); X=a*(q+.0);Y=-q-.006
            return (x+X,y+Y-.012*math.sin(a*14)*v, z+h+.018-v*.24)
        grid('dr',f,60,12,cloth); box((x,y,z+h+.012),(w+.03,w+.03,.012),cloth)
def lantern(p,s=1):
    def f():
        g=G['gold']; n=6
        lathe([(0,0),(.09,0),(.09,.02),(.075,.03),(0,.03)],g,n=6).data.polygons.foreach_set('use_smooth',[False]*24)
        for i in range(6):
            a=i*math.tau/6; tube([(.075*math.cos(a),.075*math.sin(a),.03),(.082*math.cos(a),.082*math.sin(a),.24)],.005,g,bez=False)
            b=a+math.tau/6
            for k in range(1,5):
                z=.03+.21*k/5; tube([(.077*math.cos(a),.077*math.sin(a),z),(.077*math.cos(b),.077*math.sin(b),z+.02)],.002,g,bez=False)
                tube([(.077*math.cos(a),.077*math.sin(a),z+.02),(.077*math.cos(b),.077*math.sin(b),z)],.002,g,bez=False)
        lathe([(.09,.24),(.095,.25),(.07,.29),(.03,.34),(.012,.36),(0,.365)],g,n=6)
        tube([(.022*math.cos(t),0,.385+.022*math.sin(t)) for t in np.linspace(0,math.tau,9)[:-1]],.003,g,True)
        lathe([(0,.03),(.025,.03),(.025,.1),(0,.1)],G['cream'],n=20); lathe([(0,.1),(.009,.115),(.005,.135),(0,.145)],G['flame'],n=12)
    group(f,p,.3,s); light('POINT',(p[0],p[1],p[2]+.19*s),(0,0,0),2.2,(.03,),'#ffb060')
def lemang(p):
    for i,(dx,a,h) in enumerate([(-.05,-.1,.42),(.01,.03,.46),(.065,.14,.40)]):
        def f():
            lathe([(0,0),(.028,0),(.028,h*.5),(.031,h*.5+.006),(.028,h*.5+.012),(.028,h),(.022,h),(.022,h-.03),(0,h-.03)],G['bamG'],n=24)
            lathe([(.02,h-.03),(.019,h+.018),(.021,h+.02),(.0,h-.005)],G['banana'],n=14)
        new=group(f); M=Matrix.Translation((p[0]+dx,p[1],p[2]))@Euler((-.12,a,0)).to_matrix().to_4x4()
        for o in new:o.matrix_basis=M
def packets(p,n=5):
    for i in range(n): box((p[0]+i*.012,p[1]-i*.008,p[2]+.004+i*.004),(.085,.16,.003),G['pkt'],(0,0,.3+i*.16),0)
def tray(p,r=.17):
    lathe([(0,0),(r*.8,0),(r,.02),(r*1.03,.022),(r*.98,.026),(r*.8,.008),(0,.008)],G['brass'],p)
def moon(c,R,m,th=.03):
    A=[(R*math.cos(t),R*math.sin(t)) for t in np.linspace(math.radians(38),math.radians(322),80)]
    d=.37*R; e=V((A[0][0]-d,A[0][1])); r=e.length; a0=math.atan2(e.y,e.x)
    B=[(d+r*math.cos(t),r*math.sin(t)) for t in np.linspace(a0,math.tau-a0,80)]
    n=80; vs=[(x,-th,z) for x,z in A]+[(x,-th,z) for x,z in B]+[(x,0,z) for x,z in A]+[(x,0,z) for x,z in B]; fs=[]
    for i in range(n-1): fs+=[(i,i+1,n+i+1,n+i),(2*n+i,2*n+i+1,i+1,i),(n+i,n+i+1,3*n+i+1,3*n+i)]
    o=obj('moon',vs,fs,m,smooth=False); o.location=c; o.rotation_euler=(0,math.radians(-18),0); return o,A
def star(p,s,m,top):
    vs=[(0,-.012*1,0),(0,.012,0)]+[((s if i%2==0 else s*.42)*math.sin(i*math.pi/5),0,(s if i%2==0 else s*.42)*math.cos(i*math.pi/5)) for i in range(10)]
    fs=[(0,2+i,2+(i+1)%10) for i in range(10)]+[(1,2+(i+1)%10,2+i) for i in range(10)]
    o=obj('star',vs,fs,m,smooth=False);o.location=p;o.rotation_euler=(0,0,random.uniform(-.4,.4)); tube([(p[0],p[1],p[2]+s),(p[0],p[1],top)],.0015,G['string'],bez=False)
# ---------- patung skala (tanpa wajah)
def head(z,y,hijab=None,songkok=False):
    ball((0,y-.012,z),(.072,.088,.108),G['skin'],4)
    if hijab:
        blob([[((0,y+.022,z+.012),(.1,.108,.128))],[((0,y+.02,z-.07),(.088,.09,.07)),((0,y+.012,z-.16),(.115,.088,.05)),((0,y,z-.235),(.175,.112,.05))],
              [((0,y-.05,z-.17),(.085,.05,.05)),((0,y-.065,z-.30),(.09,.05,.06))]],hijab,.009,it=8)
    else:
        blob([[((0,y+.01,z-.07),.05),((0,y+.02,z-.2),.055)]],G['skin'],.01,it=3)
        for s in(-1,1): ball((s*.073,y,z-.005),(.012,.02,.028),G['skin'])
        ball((0,y+.012,z+.03),(.078,.09,.09),G['black'])
    if songkok: 
        o=lathe([(.082,0),(.079,.085),(.074,.092),(0,.088)],G['velvet'],(0,y+.006,z+.045),sy=1.22); o.rotation_euler=(-.06,0,0)
def hand(p,r=.03): ball(p,(r*.95,r*1.1,r*1.15),G['skin'])
def f_stand(cl,hj):
    blob([[((0,0,.05),(.2,.16,.04)),((0,0,.5),(.17,.135,.04)),((0,0,.95),(.15,.11,.04))]],G[cl+'2'],.012,.02)
    blob([[((0,0,.52),(.205,.16,.04)),((0,0,.84),(.19,.14,.04)),((0,0,1.02),(.155,.11,.04)),((0,-.01,1.17),(.165,.118,.05)),((0,0,1.29),(.14,.085,.045))]]+
      [[((s*.14,0,1.285),.055),((s*.235,.03,1.03),.056),((s*.06,-.16,.965),.052)] for s in(-1,1)],G[cl],.011,.52,8)
    hand((.02,-.205,.955),.036);hand((-.02,-.2,.935),.034); packets((-.02,-.24,.93),0)
    for s in(-1,1): blob([[((s*.07,-.1,.03),(.035,.03,.025)),((s*.075,-.2,.022),(.033,.04,.02))]],G['gold'],.008,0,3)
    head(1.49,0,G[hj])
def m_stand(cl):
    for s in(-1,1):
        blob([[((s*.085,0,.86),.082),((s*.1,0,.5),.078),((s*.11,0,.07),.07)]],G[cl],.012,.05)
        blob([[((s*.11,.03,.04),(.042,.045,.035)),((s*.125,-.13,.03),(.042,.05,.025))]],G['black'],.008,0,3)
    blob([[((0,0,.62),(.19,.145,.04)),((0,0,.9),(.18,.135,.04)),((0,0,1.0),(.172,.128,.04))]],G['sampin'],.011,.6)
    blob([[((0,0,.98),(.158,.112,.04)),((0,0,1.22),(.18,.118,.05)),((0,0,1.35),(.165,.09,.05)),((0,.01,1.42),(.085,.07,.04)),((0,.01,1.455),(.058,.058,.02))],
      [((.165,0,1.34),.058),((.235,.03,1.09),.056),((.225,-.09,.86),.05)],[((-.165,0,1.34),.058),((-.26,.02,1.1),.056),((-.12,-.17,1.05),.05)]],G[cl],.011,None,8)
    hand((.222,-.1,.80),.04);hand((-.08,-.19,1.05),.038)
    for i in range(4): ball((0,-.128+.004*abs(i-1.5)-(.0 if i<3 else -.02),1.12+.075*i),.008,G['gold'])
    head(1.575,0,None,True)
def m_sit(cl,sh=.45):
    z=sh
    for s in(-1,1):
        blob([[((s*.1,.02,z+.09),.1),((s*.18,-.40,z+.075),.08),((s*.185,-.42,.3),.072),((s*.19,-.40,.09),.072)]],G[cl],.012,.06)
        blob([[((s*.19,-.38,.04),(.042,.045,.035)),((s*.205,-.53,.03),(.042,.05,.025))]],G['black'],.008,0,3)
    blob([[((0,.03,z+.24),(.165,.125,.05)),((0,.02,z+.1),(.19,.15,.09)),((0,-.12,z+.09),(.2,.1,.095)),((0,-.27,z+.085),(.225,.06,.09))]],G['sampin'],.011,None,8)
    b=z-.02
    blob([[((0,.04,b+.24),(.155,.112,.04)),((0,.03,b+.44),(.18,.118,.05)),((0,.03,b+.565),(.165,.09,.05)),((0,.035,b+.635),(.085,.07,.04)),((0,.035,b+.67),(.058,.058,.02))]]+
      [[((s*.165,.03,b+.555),.058),((s*.265,-.02,b+.33),.056),((s*.19,-.27,b+.235),.049)] for s in(-1,1)],G[cl],.011,None,8)
    for s in(-1,1): hand((s*.18,-.325,b+.215),.04)
    for i in range(4): ball((0,-.095+(.0 if i<3 else .022),b+.35+.075*i),.008,G['gold'])
    head(b+.79,.025,None,True)
def f_sit(cl,hj,sh=.45):
    z=sh
    blob([[((s*.09,.0,z+.09),.1),((s*.09,-.4,z+.06),.088),((s*.09,-.43,.3),.095),((s*.1,-.43,.08),.11)] for s in(-1,0,1)],G[cl+'2'],.012,.035)
    blob([[((0,.03,z+.12),(.2,.15,.1)),((0,-.2,z+.105),(.2,.1,.09)),((0,-.38,z+.08),(.2,.09,.09)),((0,-.44,z-.03),(.205,.075,.07))],
      [((0,.03,z+.12),(.17,.13,.05)),((0,.03,z+.28),(.15,.11,.04)),((0,.02,z+.42),(.162,.118,.05)),((0,.03,z+.54),(.14,.085,.045))]]+
      [[((s*.14,.03,z+.535),.055),((s*.235,.0,z+.31),.055),((s*.06,-.24,z+.225),.05)] for s in(-1,1)],G[cl],.011,None,8)
    hand((.02,-.285,z+.215),.036);hand((-.02,-.28,z+.2),.034)
    for s in(-1,1): blob([[((s*.07,-.5,.03),(.035,.03,.025)),((s*.075,-.58,.022),(.033,.04,.02))]],G['gold'],.008,0,3)
    head(z+.74,.03,G[hj])
# ================= SET
initmats()
G['glass'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.10
G['velvet']=mat('velvet','#0d0c10',rough=.9,sheen=.6)
G['seat']=mat('seat',im=img('seat',weave(16,24,'#d1a164','#b98848')),rough=.5,scale=3,bump=.3)
G['basket']=mat('basket',im=img('bask',weave(12,32,'#c99c5e','#a87a40')),rough=.7,scale=4,bump=.6)
p=np.tile(srgb('#1f7a4c'),(128,64,1)); p[6:10]=p[-10:-6]=srgb('#e2b750'); yy,xx=np.mgrid[0:128,0:64]; p[np.abs(np.hypot(xx-32,yy-64)-14)<2]=srgb('#e2b750')
G['pkt']=mat('pkt',im=img('pk',p),rough=.4,scale=9)
G['sampin']=mat('sampin',im=img('smp',songket('#571420','#dcae52')),rough=.4,scale=5,sheen=.3)
G['kA']=mat('kA',im=img('ka',batik('#f0dccb',['#d98a86','#c9677a','#e5a98f','#7fa37a'],k=40,rs=(18,30))),rough=.6,scale=4,sheen=.3); G['kA2']=mat('kA2','#d98f88',rough=.55,sheen=.3,nb=6,bump=.4)
G['hA']=mat('hA','#e9c4b4',rough=.65,sheen=.4,nb=9,bump=.5)
G['kB']=mat('kB',im=img('kb',songket('#1d6b55','#d8b560')),rough=.5,scale=4,sheen=.3); G['kB2']=mat('kB2',im=G['kB'].node_tree.nodes['Image Texture'].image,rough=.5,scale=4,sheen=.3)
G['hB']=mat('hB','#e6d3a8',rough=.6,sheen=.4,nb=9,bump=.5)
G['mA']=mat('mA','#2f7d6b',rough=.8,sheen=.2,nb=7,bump=.6); G['mB']=mat('mB','#e9dcc0',rough=.8,sheen=.2,nb=7,bump=.6)
bk=batik('#7d1f2b',['#e0a04a','#e9d3a2','#c8524a','#f0dfb8']); G['batR']=mat('batR',im=img('br',bk),rough=.7,scale=3)
G['batG']=mat('batG',im=img('bg',batik('#1f5a4a',['#e2b75a','#efdfb4','#6fa77c','#f3e6c4'])),rough=.7,scale=3)
SY=-.98 # kedudukan model
if LOOK=='A':
    wall=mat('wall',im=img('w',planks(2048,2048,16,['#a98360','#9d7855','#b38d69','#a27d5a'])),rough=.7,bump=.25)
    grid('wall',lambda u,v:((u-.5)*3.6,0,v*3.6),2,2,wall)
    fl=mat('fl',im=img('f',planks(2048,2048,14,['#7d5230','#754a2a','#87593a'])),rough=.45,bump=.2)
    # lantai papan ke arah kamera
    o=grid('floor',lambda u,v:((v-.5)*3.6,-u*3.6,0),2,2,fl)
    # tingkap
    wd=mat('wd','#6b3f20',rough=.5,nb=25,bump=.2); wx,z0,z1=.56,.98,2.12
    n=512; y,x=np.mgrid[0:n,0:n]/n; sky=srgb('#fff3d2')*(1-y)[...,None]+srgb('#a9c47a')*y[...,None]; 
    yy,xx=np.mgrid[0:n,0:n]
    for _ in range(170):
        px,py=rng.random()*n,(1-rng.random()**1.6*.95)*n; rr=rng.uniform(14,46); d=np.hypot(xx-px,yy-py)
        k=(np.clip((rr-d)/9,0,1)*rng.uniform(.15,.45))[...,None]; sky=sky*(1-k)+srgb(['#7fa653','#a6c472','#5f8c45','#e9efb4'][rng.integers(4)])*k
    grid('out',lambda u,v:((u-.5)*2*wx,-.006,z0+v*(z1-z0)),1,1,mat('out',im=img('out',sky),emit=.75,rough=1))
    for s in(-1,1): box((s*wx,-.035,(z0+z1)/2),(.07,.07,z1-z0+.14),wd)
    box((0,-.035,z1),(2*wx+.16,.07,.07),wd);box((0,-.055,z0),(2*wx+.24,.11,.06),wd);box((0,-.03,(z0+z1)/2),(.035,.04,z1-z0),wd)
    for i in range(9): # jerejak bawah
        X=-wx+2*wx*(i+.5)/9; lathe([(.012,0),(.018,.04),(.009,.08),(.02,.14),(.009,.2),(.018,.24),(.012,.28)],wd,(X,-.04,z0+.03),n=14)
    box((0,-.04,z0+.32),(2*wx,.03,.03),wd)
    # kerawang
    for i in range(9):
        X=-wx+2*wx*(i+.5)/9; c=V((X,-.03,z1+.15))
        for a in range(4): 
            t=a*math.pi/2+math.pi/4; tube([c+V((.027*math.cos(t)+.024*math.cos(k),0,.027*math.sin(t)+.024*math.sin(k))) for k in np.linspace(0,math.tau,9)[:-1]],.007,wd,True)
    box((0,-.03,z1+.23),(2*wx+.16,.05,.03),wd); 
    # langsir
    cur=mat('cur',im=img('cur',batik('#f6ecd9',['#d9797a','#e7a2a0','#7fa77a','#efe0c4'],k=26,rs=(22,40))),rough=.8,scale=2.2,sheen=.3)
    tube([(-.78,-.12,z1+.06),(.78,-.12,z1+.06)],.012,G['gold'],bez=False)
    for s in(-1,1):
        def f(u,v,s=s):
            z=z1+.05-v*1.42; tie=math.exp(-((v-.62)/.2)**2); w=.40*(1-.62*tie-.15*v*0); xo=.76-.02*tie
            return (s*(xo-u*w),-.125-.024*math.sin(u*math.tau*6)*(1-.4*tie)-.03*tie,z)
        grid('cur',f,110,50,cur); box((s*.685,-.155,z1+.05-.62*1.42),(.17,.085,.028),G['gold'],bev=.012)
    # galah buluh + ketupat
    zp=2.56
    tube([(-1.3,-.38,zp),(1.3,-.38,zp)],.02,G['bamboo'],bez=False)
    for X in np.arange(-1.2,1.3,.3): lathe([(.02,-.006),(.024,0),(.02,.006)],G['bamboo'],(X,-.38,zp),n=20).rotation_euler=(0,math.pi/2,0)
    for X,Z,sz,yl in[(-.74,2.2,.085,0),(-.55,2.38,.07,1),(-.36,2.2,.075,0),(-.12,2.40,.07,0),(.1,2.27,.075,1),(.33,2.4,.07,0),(.52,2.17,.085,0),(.74,2.34,.075,1)]: ketupat((X,-.38,Z),sz,yl,zp,random.uniform(-.5,.5))
    # tikar mengkuang
    def bd(a,cx,cy,o):
        n=84; e=np.minimum(np.minimum(cx,n-1-cx),np.minimum(cy,n-1-cy)); a=a.copy()
        a[(e==2)|(e==3)|(e==7)]=srgb('#a5323a'); a[(e==5)&(cx+cy)%2==1]=srgb('#2f7a55')
        q=(((cx-42)%12-6)**2<10)&(np.abs((cx-42)%12-6)+np.abs((cy-42)%12-6)<3)&(e>8); a[q]=srgb('#b9474a'); return a
    grid('tikar',lambda u,v:((u-.5)*1.75,-.32-(1-v)*1.75,.006),2,2,mat('tk',im=img('tk',weave(84,20,'#dcc08a','#cfae74',bd)),rough=.7,bump=.4))
    palm((-.80,-.30,0),10,.95,3); 
    sit=POSE=='duduk'
    cp=(0,-.80,0) if sit else (.44,-.60,0)
    group(chair,cp,0 if sit else -.3)
    if not sit: cushion((.44,-.56,.60),.33,G['batR'],(-.22,0,-.3))
    # meja kecil + juadah
    tx,ty=(.62,-.62) if sit else (-.60,-.62)
    if sit or 1:
        h=.36; stool((tx,ty,0),h,.36,G['batR']); t=h+.025
        jar((tx-.1,ty+.05,t),'cookie'); jar((tx+.03,ty+.09,t),'cookie2','gold',.13)
        pelita((tx+.12,ty-.03,t)); ketupat((tx-.03,ty-.09,t+.05),.05,False)
    ox=-1 if sit else 1
    lemang((-.60,-.52,.0) if sit else (.80,-.50,0))
    for X,Y in ([(-.42,-1.02),(.47,-1.10),(-.60,-.88)] if sit else [(-.52,-1.10),(.50,-1.12),(.66,-1.0)]): pelita((X,Y,.008))
    if sit: tray((-.40,-1.24,.008),.12); ketupat((-.43,-1.24,.055),.05); packets((-.37,-1.27,.02),4); m_loc=(0,-.80,0); group(m_sit,m_loc,cl='mA')
    else:
        tray((.36,-1.32,.008),.13); ketupat((.32,-1.31,.06),.055); packets((.40,-1.34,.02),4)
        group(f_stand,(-.08,SY,.008),.1,cl='kA',hj='hA')
    key,fill,amb='#fff0dc','#fff4e6',.32
else:
    # kain muslin gelap sedia ada
    n=1024; q=.5*noise(n,n,180,180)+.3*noise(n,n,60,60)+.2*noise(n,n,14,14); st=np.clip((noise(n,n,8,8)*noise(n,n,70,70)-.5)*2,0,1)
    a=srgb('#24373a')*(.55+.85*q)[...,None]+st[...,None]*.12
    mus=mat('mus',im=img('mus',a),rough=.85,bump=.5)
    def sw(u,v):
        s=v*6.6; r=.35; X=(u-.5)*4; top=3.2; w=.012*math.sin(X*5+1)+.007*math.sin(X*13)
        if s<top-r: return (X,w,top-s)
        if s<top-r+r*math.pi/2: a=(s-top+r)/r; return (X,-r+r*math.cos(a)+w*(1-a/1.57),r-r*math.sin(a))
        return (X,-r-(s-top+r-r*math.pi/2),0)
    grid('mus',sw,120,160,mus)
    # bulan sabit
    mc=(0,-.30,1.52); R=.70
    m,A=moon(mc,R,mat('mg','#e0b04e',rough=.38,metal=.85,nb=8,bump=.1),.035)
    M=Euler((0,math.radians(-18),0)).to_matrix()
    for i in range(0,80,2): ball(V(mc)+M@V((A[i][0]*1.0,-.045,A[i][1]*1.0)),.0085,G['bulb'],2)
    tube([(-.25,-.29,2.15),(-.25,-.29,3.2)],.0015,G['string'],bez=False);tube([(.4,-.29,2.0),(.4,-.29,3.2)],.0015,G['string'],bez=False)
    # tirai lampu LED
    for X in np.linspace(-1.15,1.15,12):
        L=random.uniform(.5,1.25) if abs(X)<.8 else random.uniform(1.3,2.0)
        tube([(X,-.08,3.1),(X,-.08,3.1-L)],.0012,G['string'],bez=False)
        for z in np.arange(.08,L,.13): ball((X+random.uniform(-.01,.01),-.085,3.1-z),.0065,G['bulb'],1)
    top=3.2
    for X,Z,sz,yl in[(-.80,2.36,.085,1),(-.58,2.52,.07,0),(-.82,1.86,.07,0),(-.18,2.52,.07,1),(.22,2.44,.08,0),(.56,2.50,.07,1),(.80,2.18,.085,0),(.66,1.86,.065,1)]: ketupat((X,-.42,Z),sz,yl,top,random.uniform(-.5,.5))
    for X,Z,s in[(-.40,2.36,.05),(.42,2.26,.055),(.88,2.52,.05),(.02,2.62,.04)]: star((X,-.40,Z),s,G['gold'],top)
    # permaidani (corak songket)
    n=1024;y,x=np.mgrid[0:n,0:n]; a=np.tile(srgb('#6d1a26'),(n,n,1)); e=np.minimum(np.minimum(x,n-1-x),np.minimum(y,n-1-y))
    a[(e>30)&(e<42)|(e>120)&(e<130)]=srgb('#c9994a'); k=(e>=42)&(e<=120); a[k]=srgb('#1d4a42')
    u=(x%64)/64-.5;v=(y%64)/64-.5;a[k&(np.abs(u)+np.abs(v)<.28)]=srgb('#c9994a')
    u=(x%128)/128-.5;v=(y%128)/128-.5;r=np.hypot(u,v);th=np.arctan2(v,u); k=(e>130)&(((r<.2+.1*np.cos(8*th))&(r>.09))|(np.abs(np.abs(u)+np.abs(v)-.45)<.02)); a[k]=srgb('#c58f4a')
    a*=(.85+.3*noise(n,n,3,3))[...,None]
    grid('rug',lambda u,v:((u-.5)*1.7,-.42-(1-v)*1.6,.008),2,2,mat('rug',im=img('rug',a),rough=.95,bump=.4,sheen=.3))
    G['palm']=mat('pampas','#d8bd88',rough=.8); palm((-.80,-.42,0),9,.92,5); 
    sit=POSE=='duduk'
    st=(0,-.86,0) if sit else (.46,-.66,0)
    stool(st,.45,.36,G['batG'])
    if sit:
        cushion((.47,-.62,.19),.38,G['batG'],(-.3,0,-.15)); cushion((.70,-.52,.19),.36,G['gc'] if 'gc' in G else mat('gc','#c9983f',rough=.5,sheen=.5,nb=8,bump=.3),(-.3,.0,.2))
        lantern((-.52,-.86,.01),1.25); lantern((-.37,-1.12,.01),.8); lantern((.55,-1.0,.01),1.0)
        tray((.40,-1.28,.01),.12); ketupat((.37,-1.28,.06),.05,True); packets((.43,-1.31,.022),4)
        group(f_sit,(0,-.84,.03),0,cl='kB',hj='hB')
    else:
        t=.475; jar((.37,-.60,t),'cookie','gold'); jar((.50,-.58,t),'cookie2','gold',.13); lantern((.58,-.72,t),.72); ketupat((.42,-.76,t+.05),.05,True)
        lantern((-.52,-.90,.01),1.25); lantern((-.40,-1.22,.01),.8)
        tray((.36,-1.28,.01),.12); ketupat((.33,-1.28,.06),.05); packets((.39,-1.31,.022),4)
        group(m_stand,(-.08,SY,.01),.08,cl='mB')
    key,fill,amb='#fff2e0','#ffeeda',.10
# ---------- 2 softbox studio sedia ada
E=(34,20) if LOOK=='A' else (30,15)
light('AREA',(-1.25,-2.75,2.05),(0,-.8,1.05),E[0],(.6,.8),key); light('AREA',(1.25,-2.75,1.95),(0,-.8,1.0),E[1],(.6,.8),fill)
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=lin('#fff1df');W.node_tree.nodes['Background'].inputs[1].default_value=amb
# ---------- kamera: 287cm dari backdrop, menegak 9:16
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);C.objects.link(cam);S.camera=cam
cam.location=(0,-2.87,1.14);cam.rotation_euler=(math.pi/2,0,0);cd.sensor_fit='VERTICAL';cd.angle=math.radians(69);cd.shift_y=-.06
cd.dof.use_dof=True;cd.dof.focus_distance=1.92;cd.dof.aperture_fstop=5.6;S.render.threads_mode='FIXED';S.render.threads=int(sys.argv[6])
R=S.render;R.engine='CYCLES';R.resolution_x,R.resolution_y=1080,1920;R.resolution_percentage=PCT
c=S.cycles;c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.05;c.use_denoising=True;c.max_bounces=7;c.sample_clamp_indirect=4;c.caustics_refractive=False
S.view_settings.view_transform='AgX'
try:S.view_settings.look='AgX - Medium High Contrast'
except Exception as e:print(e)
S.view_settings.exposure=.35
R.image_settings.file_format='PNG';R.filepath=OUT;bpy.ops.render.render(write_still=True)
