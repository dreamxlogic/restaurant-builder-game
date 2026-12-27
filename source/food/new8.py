'''eight new mains and seven new sauces'''
from grn import *
import grn
Z=.0002
def drop(o,z=Z,q=.4): bpy.context.view_layer.update(); W=np.concatenate([world(b)[0] for b in group(o)]); o.location.z-=np.percentile(W[:,2],q)-z; bpy.context.view_layer.update()
# ---- sauces
def bits(M_ins_h,mat,n,lo,hi,seed,kit=None,sink=.35):
    """solid pieces that belong to a sauce: they ride in it"""
    o=M_ins_h; W=world(o)[0]; k=np.flatnonzero(W[:,2]>.0007); q=np.random.RandomState(seed); i=q.choice(k,n); s=np.exp(q.uniform(np.log(lo),np.log(hi),n)); P=W[i].copy(); P[:,2]+=s*(1-2*sink)*.6; b=many('bit',kit or CBK,P,frames(np.tile([0,0,1.],(n,1)),q,.6),s,mat); b.parent=o; return b
CHF=leaf_mat('chf',('#24461a','#355f22','#54812f'),'#6f9a42',rough=.40,coat=.35,ta=.1); RCH=cut_mat('rchi',[(.25,'#7e0d06'),(.5,'#ab1d0d'),(.8,'#c83a1c')])
PPC=Mt('ppc',Roughness=.55,Coat_Weight=.35,Coat_Roughness=.15); PPC.set('Base Color',PPC.ramp(PPC.at('tone'),[(0,'#0f0b08'),(.45,'#241910'),(.75,'#4a3822'),(1,'#8a7350')])); PPC=PPC.m
ALM=cut_mat('alm',[(.25,'#a8692c'),(.5,'#cf9a58'),(.8,'#ecd0a0')],sss=(1,.8,.5),rough=(.3,.5))
def broth(): # clear: you look through it at the plate, and it only colours where it is deep
    w=Mt('dash',Base_Color=hx('#b57a22'),Roughness=.04,IOR=1.35,Subsurface_Weight=.0); t=w.at('th'); tr=w.n('ShaderNodeBsdfTransparent'); w.put(tr.inputs[0],w.mix(w.ma('SUBTRACT',1,w.ma('EXPONENT',w.ma('MULTIPLY',t,-1150.))),hx('#ffffff'),w.ramp(w.noise(50,4),[(.3,'#e2b362'),(.7,'#e9c37c')]))); gl=w.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.03; fr=w.n('ShaderNodeFresnel'); fr.inputs[0].default_value=1.36; w.put(fr.inputs['Normal'],w.bump(w.noise(160,3),.05,.0004)); m1=w.n('ShaderNodeMixShader'); L=w.t.links; L.new(fr.outputs[0],m1.inputs[0]); L.new(tr.outputs[0],m1.inputs[1]); L.new(gl.outputs[0],m1.inputs[2]); mx=w.n('ShaderNodeMixShader'); w.put(mx.inputs[0],w.ma('MULTIPLY',.10,w.ma('SUBTRACT',1,w.ma('EXPONENT',w.ma('MULTIPLY',t,-2500.))))); L.new(m1.outputs[0],mx.inputs[1]); L.new(w.b.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],w.t.nodes['Material Output'].inputs[0]); return w.m
MLK=cut_mat('milks',[(.25,'#4a1e06'),(.5,'#7a3e10'),(.8,'#b0702a')],rough=(.3,.5))
def smat(k):
    if k=='brownbutter': return cream('brownb',('#9a5606','#b8740c','#d2981e'),'#cc8a1c',('#4a2006',1500,.8,.70),640.,'#f6c654',(1,.66,.14),(.05,.14),.8,.0022)
    if k=='peppercorn': return cream('ppcs',('#b08a5c','#c09c6c','#d0b084'),'#a67f50',('#4a3420',1500,.6,.70),4200.,'#e6c89a',(1,.78,.48),(.16,.34),.45,.0018)
    if k=='chimi': return cream('chim',('#3f5414','#5a7020','#7c8c38'),'#8c9a34',('#1c3008',520,.9,.52),1700.,'#d8dc80',(.75,1,.2),(.08,.30),.7,.0010,1.2)
    if k=='romesco': return cream('roms',('#8e3a12','#a64e1e','#bd6e34'),'#b05a22',('#5a1c08',560,.75,.58),3200.,'#f0a070',(1,.48,.20),(.26,.52),.28,.0011,2.0)
    if k=='cherry': return cream('chry',('#2a0408','#3f060e','#5a0c18'),'#7a1424',None,1500.,'#d04050',(1,.12,.12),(.04,.12),1.,.0012)
    if k=='miso': return cream('misog',('#8a4a0e','#a5601a','#bf7c2e'),'#b47022',('#5a2a08',900,.4,.66),1900.,'#eeb868',(1,.6,.2),(.06,.16),.9,.0014)
    if k=='dashi': return broth()
    return None
def trim(o,k,seed=3):
    if k=='chimi': bits(o,CHF,360,.00035,.0011,seed,HZK,.30); bits(o,RCH,70,.0003,.0008,seed+1,HZK,.3); bits(o,GAR,60,.0003,.0007,seed+2,HZK,.35)
    if k=='romesco': bits(o,ALM,420,.0002,.0009,seed,None,.5); bits(o,RCH,160,.0002,.0007,seed+1,None,.5)
    if k=='peppercorn': bits(o,PPC,120,.00035,.0011,seed,None,.35)
    if k=='brownbutter': bits(o,MLK,520,.00010,.00042,seed,None,.5)
    return o
THK=dict(brownbutter=(.0011,.0008,.0016),peppercorn=(.0015,.0010,.0016),chimi=(.0012,.0009,.0015),romesco=None,cherry=(.0012,.0009,.0016),miso=(.0011,.0009,.0016),dashi=(.0013,.0010,.0018),tomato=(.0015,.0011,.0017),pesto=(.0013,.0011,.0017),butter=(.0014,.0009,.0016),jus=(.0010,.0008,.0016),saffron=(.0015,.0009,.0017),parm=(.0017,.0011,.0016),orange=(.0011,.0008,.0016),pea=None,carrot=None)
def smat_all(k):
    m=smat(k)
    if m: return m
    if k=='saffron': return cream('saffron',('#dd9a18','#e8ac2a','#f0bf48'),'#e6a21a',('#a8320a',1700,.85,.745))
    if k=='tomato': return cream('tomatos',('#86180a','#a3260e','#bd421c'),'#bb3a12',('#5a1204',900,.6,.66),3000.,'#f2a070',(1,.22,.10),(.16,.36),.45,.0014,.55)
    if k=='pesto': return cream('pestos',('#4c5510','#636b1e','#828438'),'#8f8c30',('#2c3a0a',460,.95,.56),2400.,'#dfd880',(.8,1,.22),(.16,.42),.5,.0010,1.3)
    if k=='parm': return cream('parms',('#e2cc98','#ecdab0','#f4e8c8'),'#e4cf9a',('#8a7350',1500,.35,.74),5200.,'#fff0d0',(1,.88,.6),(.22,.40),.30,.0020)
    if k=='orange': return amber()
    return sauce_mat(k)
def pour(k,low,b,p,seed=3,hug=.0030):
    """b: (cx,cy,R,seed,amp,ec,rot) for a poured sauce, p: puree arguments"""
    M=smat_all(k); t=THK[k]
    o=thin(low,ZP,blob(*b),*t,M,seed,hug)[0] if t else puree(low,ZP,p[0],p[1],p[2],.0036,M,5,p[3],p[4],p[5],.8)[0]
    return trim(o,k,seed)
SPOT=dict(burrata=((-.001,-.008,.048,11,.20,1.08,.1),(-.003,-.009,.044,(-.002,.010,.042,3.6,5.3,.0100),1.08,-.1)),cauli=((.002,-.010,.052,4,.22,1.12,-.1),(-.002,-.012,.048,(-.004,.012,.048,3.6,5.3,.0105),1.12,-.1)),ravioli=((.001,-.004,.050,13,.18,1.05,.2),None))
# ---- burrata, torn open
def burr_mat():
    w=Mt('burrata',Subsurface_Weight=1.,Subsurface_Scale=.0018,Subsurface_Radius=(1.,.86,.66),IOR=1.40,Coat_Roughness=.06); cu=w.at('curd'); c=w.ramp(w.noise(60,4,.55),[(.3,'#e6dcc6'),(.6,'#eee5d2'),(.8,'#f4ecdc')]); c=w.mix(cu,c,w.ramp(w.noise(210,4,.6),[(.3,'#e6d3a8'),(.7,'#f4e8cc')])); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(170,5,.62),.13,.36)); w.set('Coat Weight',w.rng(w.noise(70,4,.6),.35,1.,.35,.62)); w.set('Normal',w.bump(w.noise(900,4,.62),.12,.0002,w.bump(w.noise(260,4,.6,0,(1,1,.4)),.18,.0004))); return w.m
BUR=burr_mat()
CRL=Mt('creaml',Subsurface_Weight=1.,Subsurface_Scale=.0030,Subsurface_Radius=(1,.92,.76),IOR=1.36,Roughness=.12,Coat_Weight=.9,Coat_Roughness=.04,Base_Color=hx('#f4ecd8')).m
def burrata():
    R=.0245; nu,nv=1500,1000; d,a,b=ball(nu,nv); T_=np.array([.26,-.72,.56]); T_/=np.linalg.norm(T_); ang=np.arccos(np.clip(d@T_,-1,1)); e1=np.cross(T_,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(e1,T_); az=np.arctan2(d@e2,d@e1); C=np.dstack([np.cos(az),np.sin(az),0*az]); lim=.74*(1+.22*n3(C,1.3,5)+.16*n3(C,3.4,6)+.09*n3(C,9.,7))*(1+.45*np.clip(-(d@e2),0,1)); s=ang-lim # inside the tear s<0
    shape=np.array([1.,.97,.76]); prof=1+.05*n3(d,1.1,2)+.02*n3(d,2.6,3); po=np.hypot(d[...,0]+.18,d[...,1]-.22); kn=np.exp(-(po/.34)**2)*(d[...,2]>0); aa=np.arctan2(d[...,1]-.22,d[...,0]+.18); prof=prof+kn*(.028*np.cos(aa*8+1.3*n3(d,2.,9))+.05)-.10*np.exp(-(po/.07)**2)*(d[...,2]>0)
    lip=np.exp(-((s-.045)/.055)**2); prof=prof+.050*lip*(1+.8*n3(C,7.,12))-.10*ss(-s,-.05,.02)*0; ins=ss(-s,-.012,.05); dep=(.17+.20*ss(-s,.05,.50))*ins
    cu=fbm(d*[1,1,1.3],5.,4,21,.60); w1=d+.10*np.stack([n3(d,6,31),n3(d,6,32),n3(d,6,33)],-1); rd_=np.abs(n3(w1*[1.,1.,2.2],9.,34)); st=np.exp(-(rd_/.20)**2); prof=prof-dep+ins*(.13*cu+.085*st*ss(n3(d,4.,36),-.4,.2)+.028*n3(d,26,35)); P=d*(prof*R)[...,None]*shape; fl=ss(-d[...,2],.35,1.); P[...,2]=np.maximum(P[...,2],-R*.76*.72+.0004*n3(P,120,8)); P[...,:2]*=(1+.05*fl)[...,None]; P=P+d*(.00035*fbm(P,150,4,11)*(1-ins))[...,None]
    o=mesh('burrata',P,grid(nu,nv,True),BUR,dict(curd=ins)); o.location=(-.008,.005,0); drop(o,Z,.2); T=hmap([o]); q=np.random.RandomState(5)
    # the inside slumps out: cream, with soft lumps and shreds of curd carried in it
    W,N=world(o); M=cream('milk',('#f8eed4','#fcf4e2','#fffaf0'),'#f6e8cc',None,6000.,'#fff6e2',(1,.90,.70),(.10,.26),.6,.0012,.25); sd=np.maximum(blob(.0065,-.0245,.0135,8,.32,1.,.5),blob(.003,-.012,.014,4,.1,1.,0.)); F_=feet([o],ZP+.004); ins_=cv2.GaussianBlur((sd>0).astype(np.float32),(0,0),7)>.5; ins_|=F_&(sd>-.004); h=capillary(ins_,F_&ins_,np.float32(.0026),np.full(GX.shape,.0042),.0030); d_=edt(ins_)*DG
    w2=G3+.0022*np.dstack([n3(G3,170,61),n3(G3,170,62),0*GX]); sh=np.exp(-(np.abs(n3(w2*[1.,.55,1],330,63))/.22)**2)*ss(n3(G3,120,64),-.35,.25); lm=ss(n3(w2,430,65),.05,.6); h=h+ss(d_,.0004,.0030)*(.0011*sh+.0009*lm+.0006*n3(G3,150,66)); p=surf(h,ins_,ZP+.0007,M,'curdy')[0]; p.parent=o; p.matrix_parent_inverse=o.matrix_world.inverted()
    A=[o]; T=hmap([o,p]); O=[]
    for (x,y),s_,r in zip(((.029,.013),(.0335,-.004),(.0205,.026),(-.036,-.017)),(3,6,14,9),(.0100,.0088,.0082,.0086)): t=tomato(x,y,T*0,s_,r); O.append(t); t.name='tomA'
    pk=np.flatnonzero((N[:,2]>.35)); i=q.choice(pk,80); s_=np.exp(q.uniform(np.log(.00018),np.log(.0006),80)); c=many('pepb',CBK,W[i]+N[i]*(s_*.3)[:,None],frames(N[i],q,.6),s_,PPC); c.parent=o; c.matrix_parent_inverse=o.matrix_world.inverted(); f=flakes(o,16,4); f.parent=o; f.matrix_parent_inverse=o.matrix_world.inverted()
    return A+O,A+O
def rd_v(o,k): v=np.zeros(len(o.data.vertices),np.float32); o.data.attributes[k].data.foreach_get('value',v); return v
# ---- cauliflower, cut thick and roasted
def cau_mat():
    w=Mt('cauli',Subsurface_Weight=.55,Subsurface_Scale=.0016,Subsurface_Radius=(1.,.80,.45),IOR=1.42,Coat_Roughness=.14); gp=w.at('gap'); br=w.at('branch'); t=w.ma('ADD',w.at('toast'),w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(330,6,.70),.5),.70)); c=w.ramp(t,[(.02,'#e9d6a6'),(.20,'#dfbc78'),(.40,'#c98f3c'),(.62,'#96571b'),(.82,'#59290a'),(1,'#261005')]); c=w.mix(w.ma('MULTIPLY',gp,.75),c,hx('#6a3a14')); w.set('Base Color',c); w.set('Subsurface Weight',w.rng(t,.6,.1)); w.set('Roughness',w.rng(w.noise(420,5,.66),.30,.60)); w.set('Coat Weight',w.rng(w.noise(110,5,.62),.0,.75,.42,.66)); w.set('Normal',w.bump(w.noise(1600,4,.68),.30,.00022,w.bump(w.noise(620,4,.6,0,(1,1,1)),.25,.0003))); return w.m
CAU=cau_mat()
def bumps(P,s,seed,n):
    q=np.random.RandomState(seed); lo,hi=P.reshape(-1,3).min(0)-s,P.reshape(-1,3).max(0)+s; pt=q.uniform(lo,hi,(n,3)); d1,e1,ci=cells(P.reshape(-1,3),pt); m=np.sqrt(np.clip(1-(d1/s)**2,0,1)); return m.reshape(P.shape[:2]),e1.reshape(P.shape[:2])
def steak(seed=3,S=1.,nu=1700):
    q=np.random.RandomState(seed); th=np.linspace(0,2*np.pi,nu,endpoint=False); c0=np.array([0,-.004]); FL=[]
    for t in np.linspace(-.42,3.56,8): r=.0215+q.uniform(-.0015,.0020); FL.append((c0[0]+1.12*r*math.cos(t)+q.uniform(-.001,.001),c0[1]+r*math.sin(t),q.uniform(.0092,.0118)))
    FL.append((.004,.010,.011)); FL.append((-.007,.008,.010)); u=np.stack([np.cos(th),np.sin(th)],-1); ro=np.zeros(nu)
    for x,y,r in FL: v=np.array([x,y])-c0; pb=u@v; ds=pb**2-(v@v-r*r); ro=np.maximum(ro,np.where(ds>0,pb+np.sqrt(np.maximum(ds,0)),0))
    st=np.where(u[:,1]<-.2,np.minimum(.0245/np.maximum(-u[:,1],.01),.0066/np.maximum(np.abs(u[:,0]),1e-3)),0); ro=np.maximum(ro,st); ro=np.convolve(np.r_[ro[-6:],ro,ro[:6]],np.ones(13)/13,'valid')
    H=.0125; R=.030; rb=.0030; r,z,nr,nz=profile(R,H,rb,rb,(90,40,90,40,560)); nv=len(r); TH=th[:,None]*np.ones((1,nv)); c,s=np.cos(TH),np.sin(TH); rr=r*(ro[:,None]/R); X,Y=c0[0]+rr*c,c0[1]+rr*s; P=np.dstack([X,Y,np.broadcast_to(z,X.shape)]); N=np.dstack([nr*c,nr*s,np.broadcast_to(nz,X.shape)]); face=np.clip(np.abs(N[...,2]),0,1)**4; ed=ro[:,None]-rr
    def seg(p0,p1,w0,w1): d=np.array(p1)-p0; L=d@d; t=np.clip(((X-p0[0])*d[0]+(Y-p0[1])*d[1])/L,0,1); return np.hypot(X-p0[0]-t*d[0],Y-p0[1]-t*d[1])/(w0+(w1-w0)*t)
    WX=X+.0007*n3(P,170,seed+1); br=seg((0,-.0290),(0,-.010),.0068,.0060); own=np.full(X.shape,9.); fd=np.full(X.shape,9.)
    for i,(x,y,rf) in enumerate(FL):
        d=np.hypot(X-x,Y-y)/rf; fd=np.minimum(fd,d); base=np.array([0,-.012])+np.array([x,y+.012])*.18; tip=np.array([x,y]); br=np.minimum(br,seg(base,tip,.0042,.0026))
        o_=tip-base; a0=math.atan2(o_[1],o_[0])
        for k in range(9):
            a=a0+(k-4)*.40+q.uniform(-.16,.16); e=tip+rf*q.uniform(.45,.80)*np.array([math.cos(a),math.sin(a)]); st_=base+(tip-base)*q.uniform(.55,1.05); br=np.minimum(br,seg(st_,e,.0016,.00025)+.12*np.hypot(X-st_[0],Y-st_[1])/rf)
    br=br+.34*n3(P,210,seed+2)+.20*n3(P,520,seed+22); branch=1-ss(br,.45,1.55); srt=np.sort(np.stack([np.hypot(X-x,Y-y)/rf+.10*n3(P,190,30+j) for j,(x,y,rf) in enumerate(FL)],-1),-1); mid=srt[...,1]-srt[...,0]; gap=np.clip((1-ss(mid,.0,.11))*(1-ss(br,1.0,.7))*ss(srt[...,0],.62,.92)+(1-branch)*ss(srt[...,0],1.02,1.14),0,1)*ss(ed,.0,.0030)
    m1,e1=bumps(P,.0021,seed+3,2600); m2,e2=bumps(P,.00095,seed+4,16000); curd=(1-branch)*(1-gap); D=face*(-.0030*gap-.00030*curd*(1-m2)-.00045*curd*(1-m1)+.00026*n3(np.dstack([X*.4,Y,0*X]),420,seed+5)*branch+.00022*fbm(P,520,3,seed+15)+.00028*n3(P,85,seed+6)-.0003*(1-branch))+(1-face)*(.0020*(m1-.45)+.00085*(m2-.4)+.0012*n3(P,95,seed+7))*(1-.8*ss(-Y,.021,.026)); P=P+N*D[...,None]
    big=fbm(P,48,5,seed+8,.60); to=.22+.55*ss(big,-.25,.55)+.22*fbm(P,190,4,seed+9)+.13*curd*face*m2+.12*(1-face)*m2-.13*branch*(1-ss(big,.0,.5))+.24*np.exp(-(ed/.0032)**2); o=mesh('cauli',P*[S,S,1],grid(nu,nv,True),CAU,dict(gap=gap*face,branch=branch*face,toast=np.clip(to,0,1.1))); return o
def floret(seed,R=.0105):
    """a small one that broke off: round, tight, browned on the knuckles"""
    q=np.random.RandomState(seed); d,a,b=ball(520,380); kn=q.normal(size=(9,3)); kn[:,2]=np.abs(kn[:,2])*.9+.1; kn/=np.linalg.norm(kn,axis=1,keepdims=True); f=np.max(np.stack([np.sqrt(np.clip(1-(np.linalg.norm(d-k_*.62,axis=2)/.62)**2,0,1)) for k_ in kn],-1),-1); up_=ss(d[...,2],-.55,.05); P=d*R*(.40+.60*up_*(.72+.40*f)+.0*a)[...,None]; P[...,2]=np.where(d[...,2]<-.3,P[...,2]*1.7,P[...,2]); m1,_=bumps(P,.0016,seed+3,900); m2,_=bumps(P,.0008,seed+4,7000); P=P+d*(up_*(.0011*m1+.0007*m2))[...,None]; to=np.clip(.05+.55*up_*m2*ss(f,.2,.9)+.40*fbm(P,120,4,seed+5)+.25*d[...,2],0,1); return mesh('floret',P,grid(520,380,True),CAU,dict(gap=(1-f)*up_*.8,branch=1-up_,toast=to))
def cauli():
    o=steak(); o.matrix_world=Matrix.Translation((-.004,.003,.03))@Matrix.Rotation(-.42,4,'Z')@Matrix.Rotation(.13,4,'X')@Matrix.Rotation(-.05,4,'Y'); drop(o,Z,.3); L=[]
    for i,(x,y,r,e) in enumerate(((.040,.0165,.0098,(.5,.3,.4)),(.033,.030,.0080,(-.3,.9,2.)))): f=floret(i*3+4,r); f.rotation_euler=e; f.location=(x,y,.02); drop(f,Z,.3); L.append(f)
    f=flakes(o,18,4); f.parent=o; f.matrix_parent_inverse=o.matrix_world.inverted(); return [o]+L,[o]+L
# ---- ricotta ravioli
def rav_mat():
    w=Mt('ravi',Subsurface_Weight=.9,Subsurface_Scale=.0018,Subsurface_Radius=(1.,.66,.34),IOR=1.42,Coat_Roughness=.08); fi=w.at('fill'); c=w.ramp(w.noise(150,4,.6),[(.28,'#cf8a2c'),(.52,'#dc9e42'),(.78,'#e6b362')]); g=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.noise(240,5,.68),.8),w.ma('MULTIPLY',w.noise(90,3),.2)),[(.34,'#a08a3e'),(.44,'#dcae5c'),(.60,'#eac27c'),(.8,'#f0d29a')]); c=w.mix(w.ma('MULTIPLY',fi,.55),c,g); c=w.mix(w.ma('MULTIPLY',w.at('rim'),.45),c,hx('#c98f34')); c=w.mix(w.rng(w.noise(1300,2,.5),0,.5,.70,.76),c,hx('#8a5a1c')); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(260,5,.62),.14,.38)); w.set('Coat Weight',w.rng(w.noise(95,4,.6),.25,1.,.36,.60)); w.set('Normal',w.bump(w.noise(1100,4,.66),.22,.0002)); return w.m
RAV=rav_mat()
def ravi(seed,S=.0152,H=.0088):
    q=np.random.RandomState(seed); n=620; g=np.linspace(-1,1,n); u,v=np.meshgrid(g,g,indexing='ij'); m=np.maximum(np.abs(u),np.abs(v)); K=np.dstack([u*2,v*2,0*u]); al=np.where(np.abs(u)>np.abs(v),v,u); flu=np.abs(((al*7.5+.25)%1)-.5)*2; edge=1-.045*flu*ss(m,.80,1.); sk=q.uniform(-.05,.05); X,Y=(u+sk*v)*S*edge*(1+.02*n3(K,1.,seed)),(v-sk*u)*S*edge*(1+.02*n3(K,1.,seed+1))
    e=(np.abs(u)**3.2+np.abs(v)**3.2)**(1/3.2)/.80; mound=np.clip(1-e**2.4,0,1)**.62*(1+.10*n3(K,1.2,seed+2)+.05*n3(K,3.,seed+3)); F=np.dstack([X,Y,0*X]); wr_=np.exp(-((e-1.)/.16)**2)*n3(np.dstack([np.cos(np.arctan2(v,u))*5,np.sin(np.arctan2(v,u))*5,e*.8]),1.6,seed+4); Z_=H*mound+.0007*wr_+.00016*n3(F,420,seed+5)*mound+.0012*n3(K,.7,seed+6)*ss(m,.7,1.)*1.2+.0004*np.exp(-((e-1.10)/.05)**2)*np.abs(np.sin(al*26)); Z_=Z_-.0010*ss(m,.75,1.)*(.5+.5*n3(K,.9,seed+7))
    o=mesh('ravi',np.dstack([X,Y,Z_]),grid(n,n),RAV,dict(fill=np.clip(mound*1.3,0,1),rim=ss(m,.93,1.),hump=mound)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.0009; md.offset=-1; return o
def ravioli():
    O=[]; T=np.zeros((900,900)); L=[(-.026,.006,.35,.02,.05),(.004,.022,-.25,.04,-.03),(.0275,.004,.62,-.02,.04),(-.008,-.017,.10,.16,.06),(.012,-.003,.95,.10,-.14)]
    for i,(x,y,a,rx,ry) in enumerate(L): o=ravi(i*7+3,.0150+.0006*(i%3)); o.rotation_euler=(rx,ry,a); o.location=(x-.002,y,.05); bpy.context.view_layer.update(); settle([o],T,q=97. if i<3 else 95.,extra=-.0002); T=up(T,o); O.append(o)
    return O,O
M8=dict(burrata=burrata,cauli=cauli,ravioli=ravioli)
DEF=dict(burrata='pesto',cauli='romesco',ravioli='brownbutter',chicken='peppercorn',lamb='jus',octopus='romesco',cod='miso',tuna='dashi')
FOC8=dict(burrata=(.0,-.016,.024),cauli=(.002,-.016,.014),ravioli=(.0,-.016,.010)); FST8=dict(burrata=5.6,cauli=6.3,ravioli=6.3)
def sauce8(m,k,low): b,p=SPOT[m]; return pour(k,low,b,p,3,.0030 if m!='ravioli' else .0035)
if __name__=='__main__':
    m,k,pl,pct,spp,out=sys.argv[1:7]; P,cam=scene(); P['stone' if pl=='white' else 'white'].hide_render=True; cam.data.dof.focus_distance=(V(FOC8[m])-cam.location).length; cam.data.dof.aperture_fstop=FST8[m]; A,L=M8[m](); o=sauce8(m,k,L); print('built',m,round(time.time()-T0),flush=True); shoot(out,int(pct),int(spp))
