'''roast chicken, lamb rack, octopus, black cod, tuna'''
import inspect, beef as BE, sea as SE
from new8 import *
import new8 as N8
Rz=lambda a:Matrix.Rotation(a,3,'Z')
def keep_parent(k,o): k.parent=o; k.matrix_parent_inverse=o.matrix_world.inverted()
def setat(o,**k):
    for n,v in k.items(): a=o.data.attributes.get(n) or o.data.attributes.new(n,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,np.float32).ravel())
def loc3(o): n=len(o.data.vertices); v=np.zeros(n*3,np.float32); o.data.vertices.foreach_get('co',v); return v.reshape(-1,3).astype(float)
def lean(S_,start,az,T,t0=1.13,dt=.085,da=.07,push=.0050,d0=.012,seed=11,over=.0007,spin=0.):
    """stand each slice against the one before it, tipping a little more each time"""
    rs=np.random.RandomState(seed); d=d0; O=[]
    for i,o in enumerate(S_):
        Vv=loc3(o)[::3]; t=t0-dt*i+rs.uniform(-.03,.03); a=az-da*i+rs.uniform(-.04,.04); M=Rz(a)@Matrix.Rotation(t,3,'Y')@Rz(spin+rs.uniform(-.10,.10)); Q=Vv@np.array(M).T; zb=np.percentile(Q[:,2],.15); lat=rs.uniform(-.0014,.0014)
        while True:
            x=start[0]+math.cos(az)*d-math.sin(az)*lat; y=start[1]+math.sin(az)*d+math.cos(az)*lat; p=Q+[x,y,Z-.0002-zb]; I=np.clip(((p[:,:2]+.075)/.15*900).astype(int),0,899); tt=T[I[:,0],I[:,1]]; k=tt>0
            if not k.any() or np.percentile((tt-p[:,2])[k],99.)<over or d>.09: break
            d+=.0004
        m=M.to_4x4(); m.translation=(x,y,Z-.0002-zb); o.matrix_world=m; bpy.context.view_layer.update(); O.append(o); T=np.maximum(T,topmap([world(q)[0] for q in group(o)])); d+=push
    return O,T
# ---- chicken: roasted on the bone, sliced thick
def chick_mat():
    w=Mt('chick',Subsurface_Weight=.75,Subsurface_Scale=.0020,Subsurface_Radius=(1.,.72,.48),IOR=1.41,Coat_Roughness=.10); e=w.at('edge'); cr=w.at('crust'); hh=w.at('hh'); gp=w.at('gap'); sk=w.at('skin')
    m=w.ramp(w.ma('ADD',w.ma('MULTIPLY',hh,.35),w.ma('MULTIPLY',w.noise(210,5,.62),.65)),[(.24,'#cfae88'),(.46,'#dfc6a4'),(.66,'#ead7bb'),(.84,'#f2e6d2')]); m=w.mix(w.ma('MULTIPLY',gp,.35),m,hx('#b98f68')); m=w.mix(w.rng(w.noise(70,4),0,.30,.50,.75),m,hx('#e3b8a0')); m=w.mix(w.rng(e,.85,0,.0002,.0024),m,hx('#c99a5c'))
    k=w.ma('ADD',w.ma('MULTIPLY',hh,.30),w.ma('ADD',w.ma('MULTIPLY',w.noise(95,6,.66),.42),w.ma('MULTIPLY',w.noise(520,5,.68),.28))); s=w.ramp(w.ma('ADD',k,w.at('br')),[(.26,'#d79a45'),(.42,'#be7422'),(.56,'#99500f'),(.72,'#6a2f08'),(.92,'#331404')]); u=w.ramp(k,[(.3,'#c79a66'),(.55,'#ab7238'),(.8,'#7c4517')]); c=w.mix(cr,m,w.mix(sk,u,s)); w.set('Base Color',c); w.set('Subsurface Weight',w.rng(cr,.75,.12)); w.set('Roughness',w.mix(cr,w.rng(w.noise(300,5,.65),.24,.50),w.rng(w.noise(300,5,.66),.18,.44))); w.set('Coat Weight',w.mix(cr,w.rng(w.noise(120,5,.65),.05,.75,.42,.66),w.rng(w.noise(100,5,.65),.35,1.,.36,.62))); w.set('Normal',w.bump(w.noise(620,5,.70,0,(1,.35,1)),.30,.00026,w.bump(w.noise(1700,4,.66),.25,.00018))); return w.m
CHK=chick_mat()
def dshape(sc_,seed):
    def f(th,s):
        x,y=np.cos(th),np.sin(th); up_=-x; R1=np.where(up_>0,.0150,.0098)*sc_; R2=.0205*sc_; ci=np.dstack([x,y,0*th]); r=1/(np.abs(x/R1)**2.35+np.abs(y/R2)**2.35)**(1/2.35); return r*(1+.05*n3(ci,1.2,91)+.035*n3(ci,1.7,seed)+.012*n3(ci,6.,seed+1))
    return f
def cslab(H,seed,sc_,heel=False):
    BE.outline,BE.BF=dshape(sc_,seed),CHK; o=BE.slab(H,seed,heel); P=loc3(o); [bpy.data.objects.remove(k) for k in list(o.children)]; r=np.hypot(P[:,0],P[:,1]); up_=-P[:,0]/np.maximum(r,1e-5); sk=ss(up_+.10*n3(P,150,seed),-.12,.12); cr=rd_v(o,'crust'); ed=rd_v(o,'edge'); bl=fbm(P,190,5,seed+9,.6); setat(o,skin=sk,br=-.14+.30*ss(up_,.2,1.)+.10*n3(P,60,seed+3)+(.05 if heel else 0)); N=np.zeros(len(P)*3,np.float32); o.data.vertices.foreach_get('normal',N); N=N.reshape(-1,3); o.data.vertices.foreach_set('co',(P+N*(cr*sk*(.00055*np.maximum(bl,0)+.00030*fbm(P,700,4,seed+10)+.0004))[:,None]).astype(np.float32).ravel()); o.data.update(); return o
def chicken():
    h=cslab(.0225,5,.96,True); h.matrix_world=Matrix.Translation((-.0275,.0130,Z))@Matrix.Rotation(-.40,4,'Z')@Matrix.Rotation(1.42,4,'Y'); bpy.context.view_layer.update(); drop(h,Z,.2); W=world(h)[0]; c=W.mean(0); a=2.45
    b=tube([(c[0]+.004*math.cos(a),c[1]+.004*math.sin(a),.0135),(c[0]+.017*math.cos(a),c[1]+.017*math.sin(a),.0165),(c[0]+.028*math.cos(a+.10),c[1]+.028*math.sin(a+.10),.0215),(c[0]+.0345*math.cos(a+.15),c[1]+.0345*math.sin(a+.15),.0248),(c[0]+.0385*math.cos(a+.16),c[1]+.0385*math.sin(a+.16),.0268),(c[0]+.0395*math.cos(a+.16),c[1]+.0395*math.sin(a+.16),.0274)],[.0044,.0031,.0030,.0041,.0036,.0008],BN2,30,.03); t_=rd_v(b,'t'); setat(b,dark=np.clip(1-t_*2.2,0,1)); keep_parent(b,h)
    S_=[cslab(.0150-.0012*i,i*5+12,1.02-.055*i) for i in range(4)]; O,T=lean(S_,(-.0255,.0120),-.50,topmap([W]),1.22,.10,.06,.0075,.012,7,.0009,0.)
    for i,o in enumerate(O): f=flakes(o,5,i+4,None,.0003,.0008); keep_parent(f,o)
    f=flakes(h,10,2); keep_parent(f,h); return [h]+O,[h]+O
# ---- lamb: three chops, herb crust, clean bones
_s=inspect.getsource(BE.beef_mat).replace("Mt('beef'","Mt('lamb'")
for a_,b_ in (("'#8c6b5c'","'#a07a66'"),("'#a47b6e'","'#c0917f'"),("'#b37d70'","'#cb8f80'"),("'#ae6657'","'#cd8072'"),("'#a34a3f'","'#c66c61'"),("'#c8817a'","'#dc988e'")): _s=_s.replace(a_,b_)
_e=dict(vars(BE)); exec(_s,_e); LAM=_e['beef_mat']()
HCR=Mt('hcrust',Roughness=.62,Subsurface_Weight=.25,Subsurface_Scale=.0006,Coat_Weight=.20,Coat_Roughness=.25); HCR.set('Base Color',HCR.ramp(HCR.at('tone'),[(0,'#1c2a0c'),(.26,'#34481a'),(.44,'#59652a'),(.56,'#96803a'),(.74,'#b88a3c'),(.88,'#7e5220'),(1,'#d2b06a')])); HCR=HCR.m; HLF=leaf_mat('hlf',('#1c3412','#2a481a','#3f6326'),'#56763a',rough=.6,coat=.05,ta=.0)
BN2=Mt('bone2',Roughness=.42,Subsurface_Weight=.7,Subsurface_Scale=.0014,Subsurface_Radius=(1,.82,.60),Coat_Weight=.20,Coat_Roughness=.2); BN2.set('Base Color',BN2.mix(BN2.at('dark'),BN2.ramp(BN2.noise(75,5,.6),[(.3,'#cdb48c'),(.55,'#dfcdaa'),(.8,'#ebdfc6')]),BN2.ramp(BN2.noise(300,5,.65),[(.3,'#3a1a0a'),(.6,'#7c4a26'),(.8,'#a87848')]))); BN2.set('Normal',BN2.bump(BN2.noise(420,5,.68),.28,.0003)); BN2=BN2.m
def eye(sc_):
    def f(th,s):
        x,y=np.cos(th),np.sin(th); ci=np.dstack([x,y,0*th]); el=1/np.sqrt((x/.0162)**2+(y/.0145)**2)*sc_; d=(th-2.42+np.pi)%(2*np.pi)-np.pi; return el*(1+.05*n3(ci,1.1,51)+.04*n3(ci,1.8,s)+.02*n3(ci,5.,s+1)+.20*np.exp(-(d/.34)**2)-.07*np.exp(-((d+.62)/.16)**2))
    return f
def chop(H,seed,sc_):
    BE.outline,BE.BF=eye(sc_),LAM; o=BE.slab(H,seed); [bpy.data.objects.remove(k) for k in list(o.children)]; P=loc3(o); N=np.zeros(len(P)*3,np.float32); o.data.vertices.foreach_get('normal',N); N=N.reshape(-1,3); th=np.arctan2(P[:,1],P[:,0]); ed=rd_v(o,'edge'); cr=rd_v(o,'crust'); q=np.random.RandomState(seed); d=(th-2.42+np.pi)%(2*np.pi)-np.pi
    fat=ss(ed+.0006*n3(P,190,seed),.0034,.0014)*ss(np.abs(d),.55,.95)*(1-cr); setat(o,fat=np.clip(rd_v(o,'fat')+fat*2.4,0,2.4),edge=ed*.80)
    k=np.flatnonzero((cr>.6)&(np.abs(N[:,2])<.75)&(np.abs(d)>.46)); i=q.choice(k,5200); s_=np.exp(q.uniform(np.log(.00018),np.log(.00078),5200)); c1=many('hcr',CBK,P[i]+N[i]*(q.uniform(-.1,.9,5200)[:,None]*.0009),frames(N[i],q,.9),s_,HCR); c1.parent=o; i=q.choice(k,700); c2=many('hcl',HZK,P[i]+N[i]*.0008,frames(N[i],q,.8),np.exp(q.uniform(np.log(.00025),np.log(.00085),700)),HLF); c2.parent=o
    a=2.42; u=np.array([math.cos(a),math.sin(a)]); n_=np.array([-u[1],u[0]]); L_=q.uniform(.029,.032); pts=[(u*r_+n_*b_) for r_,b_ in((.0125,0),(.0215,.0004),(.0215+L_*.33,-.0022),(.0215+L_*.68,-.0072),(.0215+L_*.94,-.0132),(.0215+L_*.985,-.0143),(.0215+L_,-.0147))]; b=tube([(p[0],p[1],H*.5) for p in pts],[.0036,.0031,.0027,.0027,.0032,.0024,.0005],BN2,30,.03); t_=rd_v(b,'t'); setat(b,dark=np.clip(ss(t_,.30,.10)*.9+.25*(n3(loc3(b),110,seed)>.45),0,1)); b.parent=o; return o
def lamb():
    S_=[chop(q_,s_,c_) for q_,s_,c_ in((.0150,4,1.0),(.0142,9,1.02),(.0136,15,.97))]; o=S_[0]; o.matrix_world=(Matrix.Translation((-.0225,.0005,.03))@Matrix.Rotation(-.50,4,'Z')@Matrix.Rotation(1.18,4,'Y')@Matrix.Rotation(.10,4,'Z')); drop(o,Z,.15); T=topmap([world(q)[0] for q in group(o)]); O,T=lean(S_[1:],(-.0225,.0005),-.50,T,1.06,.12,.10,.004,.014,5,.0012,.12)
    A=[o]+O; [keep_parent(flakes(x,7,i+4,None,.0003,.0009),x) for i,x in enumerate(A)]; return A,A
# ---- octopus: one long arm that curled on the grill
def oct_mat():
    w=Mt('octo',Subsurface_Weight=.55,Subsurface_Scale=.0014,Subsurface_Radius=(1.,.40,.34),IOR=1.41,Coat_Roughness=.08); t=w.ma('ADD',w.at('pale'),w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(230,6,.66),.5),.45)); c=w.ramp(t,[(0,'#4a1420'),(.22,'#74262f'),(.45,'#9c4a48'),(.70,'#cf9484'),(1,'#ecd0bc')]); c=w.mix(w.rng(w.noise(900,3,.6),0,.35,.60,.72),c,hx('#3a0f18')); k=w.ma('ADD',w.at('char'),w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(420,6,.70),.5),.8)); c=w.mix(w.rng(k,0,.94,.34,.62),c,w.ramp(w.noise(520,5,.66),[(.30,'#0c0605'),(.52,'#24100b'),(.74,'#54281a')])); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(300,5,.66),.14,.44)); w.set('Coat Weight',w.rng(w.noise(120,5,.64),.30,1.,.36,.62)); w.set('Normal',w.bump(w.noise(700,5,.72),.42,.00034,w.bump(w.noise(1700,3,.6),.25,.0002))); return w.m
OCT=oct_mat()
def suck_kit(n=6):
    K=[]
    for s in range(n):
        q=np.random.RandomState(s+3); nu,nv=44,24; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); r=np.linspace(0,1.30,nv)[None]*np.ones((nu,1)); C=np.dstack([np.cos(a),np.sin(a),0*a]); rim=np.exp(-((r-.80)/.17)**2); z=.62*rim-.38*np.exp(-(r/.42)**2)-.95*ss(r,.98,1.30)+.07*np.cos(a*11+s)*np.exp(-((r-.55)/.16)**2)+.05*n3(C*2,1.,s); R=r*(1+.08*n3(C,1.3,s+9)); K.append((np.dstack([R*np.cos(a),R*np.sin(a),z]).reshape(-1,3),grid(nu,nv,True),np.clip(.72+.35*rim-.55*np.exp(-(r/.34)**2)-.4*ss(r,1.,1.3),0,1).ravel()))
    return K
SUK=suck_kit()
def arm(pts,R0,R1,seed,side=1,pw=.85):
    q=np.random.RandomState(seed); from scipy.interpolate import CubicSpline as CS; C=CS(np.linspace(0,1,len(pts)),np.array(pts,float)); nu,nv=1500,150; u=np.linspace(0,1,nu); X=C(u); L_=np.cumsum(np.r_[0,np.linalg.norm(np.diff(X,axis=0),axis=1)]); u=np.interp(np.linspace(0,L_[-1],nu),L_,u); X=C(u); s=np.linspace(0,1,nu); R=R0+(R1-R0)*s**pw; Tn=np.gradient(X,axis=0); Tn/=np.linalg.norm(Tn,axis=1,keepdims=True); up_=np.array([0,0,1.]); B=np.cross(Tn,up_)*side; B/=np.linalg.norm(B,axis=1,keepdims=True); Nn=np.cross(B,Tn)*side; Nn*=np.sign(Nn[:,2:3]+1e-9)
    X[:,2]=np.maximum(X[:,2],0)+R*.92; a=np.linspace(0,2*np.pi,nv,endpoint=False); ca,sa=np.cos(a)[None],np.sin(a)[None]; K=np.dstack([s[:,None]*L_[-1]*np.ones((1,nv)),R[:,None]*ca,R[:,None]*sa]); f=1+.05*n3(K,60,seed)+.03*n3(K,170,seed+1)+.018*np.sin(s[:,None]*L_[-1]*900+3*n3(K,50,seed+2))*np.clip(sa,0,1); rr=R[:,None]*f; P=X[:,None]+B[:,None]*(rr*ca)[...,None]+Nn[:,None]*(rr*sa)[...,None]; P=P+(Nn[:,None]*.00022*fbm(K,420,4,seed+5)[...,None]); pale=np.clip(.16+.55*ss(ca-.55*sa,.2,1.2)+.15*n3(K,90,seed+6),0,1); ch=ss(sa+.30*n3(K,70,seed+7)+.2*s[:,None],.35,1.15)*.85+.35*ss(s[:,None],.75,1.); g=grid(nu,nv+0); idx=np.arange(nu*nv).reshape(nu,nv); F=np.stack([idx[:-1],np.roll(idx,-1,1)[:-1],np.roll(idx,-1,1)[1:],idx[1:]],-1).reshape(-1,4); o=mesh('octo',P,F,OCT,dict(pale=pale,char=ch))
    # two staggered rows of suckers on the side that faces you, shrinking to nothing at the tip
    pos,nor,scl=[],[],[]; d=0.; i=0
    while d<L_[-1]*.985:
        t=d/L_[-1]; k=min(nu-1,int(t*nu)); r_=R[k]; phi=(.62 if i%2 else -.02)+q.uniform(-.05,.05); n_=B[k]*math.cos(phi)+Nn[k]*math.sin(phi); sc_=r_*.36*(1 if i%2 else .92); pos.append(X[k]+n_*r_*1.0); nor.append(n_); scl.append(sc_); d+=max(r_*.40,.00045); i+=1
    pos,nor,scl=map(np.array,(pos,nor,scl)); rs=np.random.RandomState(seed+4); Fm=frames(nor,rs,.06); ch_=rs.randint(0,len(SUK),len(pos)); Vs,Fs,Pl=[],[],[]; o_=0
    for j in range(len(pos)): v,f_,pl=SUK[ch_[j]]; Vs.append(v@Fm[j].T*scl[j]+pos[j]); Fs.append(f_+o_); Pl.append(pl); o_+=len(v)
    Vv=np.concatenate(Vs); k=mesh('octo',Vv,np.concatenate(Fs),OCT,dict(pale=np.concatenate(Pl),char=np.clip(.30*ss(n3(Vv,60,seed+8),.0,.6)+.25*ss(Vv[:,2],.012,.022),0,1))); k.parent=o; return o
def octopus():
    a=arm([(-.046,.016,0),(-.030,-.004,0),(-.006,-.0155,0),(.018,-.0125,0),(.0335,.0030,0),(.0300,.0185,0),(.0165,.0215,0),(.0095,.0135,.001),(.0140,.0070,.003),(.0190,.0095,.0045)],.0118,.0012,3,1)
    b=arm([(-.040,.030,.001),(-.022,.0200,.001),(-.006,.0085,.002),(.0040,.0030,.006),(.0050,-.0040,.0135),(-.0020,-.0050,.0175),(-.0050,.0000,.0190)],.0085,.0010,8,1); keep_parent(flakes(a,16,4),a); return [a,b],[a,b]
# ---- black cod: big pearly flakes under a lacquered top
def cod_mat():
    w=Mt('cod',Subsurface_Weight=1.,Subsurface_Scale=.0026,Subsurface_Radius=(1.,.84,.62),IOR=1.40,Coat_Roughness=.07); ln=w.at('line'); gl=w.at('glz'); fk=w.at('flake'); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.noise(80,5,.6),.6),w.ma('MULTIPLY',fk,.4)),[(.25,'#d9c4a2'),(.5,'#e8d9be'),(.78,'#f3ead8')]); c=w.mix(w.ma('MULTIPLY',ln,.55),c,hx('#b89468')); k=w.ma('ADD',w.at('blis'),w.ma('MULTIPLY',w.noise(300,6,.70),.55)); g=w.ramp(k,[(.12,'#c97a22'),(.32,'#a5560f'),(.52,'#74320a'),(.72,'#3c1606'),(.92,'#140804')]); c=w.mix(gl,c,g); w.set('Base Color',c); w.set('Subsurface Weight',w.rng(gl,1.,.15)); w.set('Roughness',w.mix(gl,w.rng(w.noise(240,5,.65),.16,.40),w.rng(w.noise(260,5,.66),.05,.26))); w.set('Coat Weight',w.mix(gl,w.rng(w.noise(75,4,.6),.3,.9,.38,.60),hx('#ffffff'))); w.set('Normal',w.bump(w.noise(900,4,.64,0,(.3,1,1)),.18,.0002,w.bump(w.ma('MULTIPLY',w.noise(210,5,.66),gl),.5,.0006))); return w.m
COD=cod_mat()
def cod():
    old=SE.SAL; SE.SAL=COD; o=fillet(.060,.0400,.0230,8); SE.SAL=old; o.name='cod'; o.matrix_world=Matrix.Translation((-.003,.002,.03))@Matrix.Rotation(-.50,4,'Z')@Matrix.Rotation(-.04,4,'Y'); P=loc3(o); N=np.zeros(len(P)*3,np.float32); o.data.vertices.foreach_get('normal',N); N=N.reshape(-1,3); sg=np.sign((N*(P-P.mean(0))).sum()); N*=sg; ln=rd_v(o,'line'); fl=rd_v(o,'flake')
    # the flakes start to slide apart where it was pressed
    op=ss(ln,.18,.7)*ss(n3(P,38,5)+.35*ss(-P[:,1],.004,.018),-.05,.5); st=(fl-.5)*ss(n3(P,30,7),-.3,.5); P=P+N*(-.0016*op+.0009*st+.0004*fbm(P,300,4,9))[:,None]; o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); o.data.update(); lat=np.stack([P[:,0],P[:,1]*0,P[:,1]*0],-1); dr=.0035+.0075*np.clip(n3(lat,170,4)+.25*n3(lat,420,6),0,1); zt=P[:,2].max(); gz=np.clip(ss(N[:,2],.35,.75)+ss(P[:,2]-(zt-.0035-dr),-.0010,.0010)*(N[:,2]>-.3),0,1); setat(o,glz=gz,blis=.50*fbm(P,95,5,11,.62)+.10+.25*ss(np.abs(P[:,1]),.012,.0195)); drop(o,Z,.3); keep_parent(flakes(o,0+6,4),o); W,Nw=world(o); q=np.random.RandomState(4); k=np.flatnonzero((Nw[:,2]*sg>.6)); i=q.choice(k,46); L_=many('sesm',SES8,W[i]+Nw[i]*sg*.0003,frames(Nw[i]*sg,q,.25),q.uniform(.0007,.0010,46),SESM); keep_parent(L_,o); return [o],[o]
def seeds_kit():
    K=[]
    for s in range(5): d,a,b=ball(22,14); t=(d[...,0]+1)/2; P=d*[1.,.58,.34]; P[...,1]*=(1.12-.55*t); K.append((P.reshape(-1,3),grid(22,14,True)))
    return K
SES8=seeds_kit(); SESM=cut_mat('sesame8',[(.25,'#c79a58'),(.5,'#e2c48c'),(.8,'#f3e4c2')],sss=(1,.8,.5),rough=(.3,.5))
# ---- tuna, raw
def tuna_mat():
    w=Mt('tuna',Subsurface_Weight=1.,Subsurface_Scale=.0013,Subsurface_Radius=(1.,.22,.18),IOR=1.39,Coat_Roughness=.05); g=w.ma('ADD',w.ma('MULTIPLY',w.noise(150,5,.62,0,(.12,1,1)),.55),w.ma('MULTIPLY',w.noise(40,4,.6),.45)); c=w.ramp(g,[(.28,'#4a060e'),(.45,'#650c16'),(.60,'#7e1620'),(.78,'#982a30')]); c=w.mix(w.rng(w.noise(900,4,.65,0,(.08,1,1)),0,.35,.52,.74),c,hx('#a8484a')); c=w.mix(w.ma('MULTIPLY',w.at('line'),.34),c,hx('#b8686a')); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(260,5,.62),.34,.56)); w.set('Specular IOR Level',.35); w.set('Coat Weight',w.rng(w.noise(110,5,.66),.0,.42,.50,.70)); w.set('Normal',w.bump(w.noise(700,4,.62,0,(.12,1,1)),.20,.00022,w.bump(w.noise(1700,3,.6),.10,.00012))); return w.m
TUN=tuna_mat()
def sash(seed,L_=.0365,Wd=.0205,H=.0062):
    q=np.random.RandomState(seed); d=cube(420,40,150,.16); nu,nv=d.shape[:2]; m=np.abs(d).reshape(-1,3).max(0); u=d/m; P=u*np.array([L_/2,Wd/2,H/2]); P[...,1]*=1-.10*u[...,0]*q.uniform(.5,1.3)+.03*np.sin(u[...,0]*3+seed); P[...,0]+=.10*P[...,1]*q.uniform(-1,1)*2; P[...,2]*=1+.10*u[...,1]; N=d/np.linalg.norm(d,axis=2,keepdims=True); P[...,2]+=.0011*n3(P*[1,1,0],34,seed)-.0016*u[...,0]**2+.0004*n3(P*[1,1,0],90,seed+1); s_=(P[...,1]*1.0+P[...,0]*.22+.0008*n3(P,60,seed+2))/.0034; f=s_%1.; ln=np.exp(-(np.minimum(f,1-f)*.0034/.00022)**2)*ss(n3(P,50,seed+3),-.2,.5); P=P+N*(.00014*fbm(P*[.2,1,1],420,4,seed+4)+.00016*n3(P,200,seed+5)-.00008*ln)[...,None]; return mesh('tuna',P,grid(nu,nv,True),TUN,dict(line=ln))
def tuna():
    # two short rows, each slice resting its edge on the one before
    O=[]; T=np.zeros((900,900)); L=[(-.0290+.0118*i,.0215-.0030*i,-1.02-.05*i,.0365) for i in range(4)]+[(-.0155+.0122*i,-.0095-.0024*i,-.98-.06*i,.0345) for i in range(4)]
    for i,(x,y,a,l) in enumerate(L):
        o=sash(i*3+2,l,.0215,.0052); first=i%4==0; o.rotation_euler=(Rz(a)@Matrix.Rotation(.0 if first else .30,3,'X')).to_euler(); o.location=(x,y,.05); bpy.context.view_layer.update(); settle([o],T if not first else T*0,q=97.,extra=-.0003); T=up(T,o); O.append(o)
    q=np.random.RandomState(3)
    for j,o in enumerate(O): W,N=world(o); k=np.flatnonzero(N[:,2]>.6) if (N[:,2]>.6).sum()>200 else np.flatnonzero(N[:,2]<-.6); sg=np.sign(np.median(N[k,2])); i=q.choice(k,9); L_=many('sesm',SES8,W[i]+N[i]*sg*.0003,frames(N[i]*sg,q,.25),q.uniform(.0007,.0010,9),SESM); keep_parent(L_,o); keep_parent(flakes(o,3,j+3,None,.0004,.0009),o)
    return O,O
M8.update(chicken=chicken,lamb=lamb,octopus=octopus,cod=cod,tuna=tuna)
SPOT.update(chicken=((.003,-.012,.050,6,.20,1.25,-.35),(.001,-.012,.046,(-.002,.016,.050,3.7,5.2,.0100),1.2,-.35)),lamb=((.004,-.012,.049,9,.22,1.22,-.35),(.001,-.012,.045,(-.002,.016,.050,3.7,5.2,.0100),1.2,-.35)),octopus=((.0,-.006,.051,4,.18,1.18,-.1),(-.001,-.004,.0485,(-.002,.012,.046,3.6,5.3,.0100),1.18,-.1)),cod=((-.001,-.008,.046,12,.20,1.10,.1),None),tuna=((-.002,-.004,.050,5,.14,1.10,.1),None))
FOC8.update(chicken=(.006,-.018,.018),lamb=(.004,-.016,.018),octopus=(.004,-.018,.014),cod=(.004,-.016,.018),tuna=(.0,-.012,.008)); FST8.update(chicken=6.,lamb=5.6,octopus=6.,cod=6.,tuna=6.5)
if __name__=='__main__':
    m,k,pl,pct,spp,out=sys.argv[1:7]; P,cam=scene(); P['stone' if pl=='white' else 'white'].hide_render=True; cam.data.dof.focus_distance=(V(FOC8[m])-cam.location).length; cam.data.dof.aperture_fstop=FST8[m]; A,L=M8[m](); o=sauce8(m,k,L); print('built',m,round(time.time()-T0),flush=True); shoot(out,int(pct),int(spp))
