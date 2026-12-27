'''fifteen new garnishes: crispy sage, shallots, pancetta, roe, chives, horseradish, crumbs; capers, hazelnuts, pomegranate, black garlic; charred lemon, potatoes, figs, radish'''
import more
from more import *
def ball(nu,nv): a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); b=np.linspace(1e-3,np.pi-1e-3,nv)[None]*np.ones((nu,1)); return np.dstack([np.sin(b)*np.cos(a),np.sin(b)*np.sin(a),np.cos(b)]),a,b
def up(T,o): return np.maximum(T,topmap([world(o)[0]]))
# ---- crispy sage: fried until it is glassy, still pebbled
def sage_mat():
    w=Mt('sage',Roughness=.52,Specular_IOR_Level=.4,Coat_Weight=.22,Coat_Roughness=.28,Subsurface_Weight=.15,Subsurface_Scale=.0006); v=w.at('vein'); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.noise(190,6,.66),.75),w.ma('MULTIPLY',w.at('tone'),.25)),[(.26,'#27331a'),(.46,'#40502a'),(.64,'#5d6d3b'),(.82,'#87915a')]); c=w.mix(w.ma('MULTIPLY',v,.5),c,hx('#98a06a')); c=w.mix(w.ma('MULTIPLY',w.at('rim'),.7),c,hx('#6a4a20')); c=w.mix(w.rng(w.noise(60,4,.6),0,.6,.56,.74),c,hx('#74602c')); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(1700,3,.6),.9,.00045,w.bump(w.noise(620,4,.6),.7,.0006))); return w.m
SGE=sage_mat()
def sage(x,y,az,T,seed,L_=.021,W=.0088,lift=.25,curl=-.55):
    q=np.random.RandomState(seed)
    def go():
        c,s=math.cos(az),math.sin(az); tube([(x-c*.0055,y-s*.0055,.0002),(x-c*.002,y-s*.002,.0006),(x+c*.002,y+s*.002,.0010)],[.00050,.00046,.00040],STG); blade((x,y,.0009),az,L_,W,SGE,lift,curl,.42,q.uniform(-.55,.55),seed,(.42,.72,.85),nerves=11,wave=.34,yaw=q.uniform(-.25,.25))
    o=new(go); settle(o,T,q=97.); return o
# ---- crispy shallots
def shal_mat():
    w=Mt('shallot',Roughness=.42,Subsurface_Weight=.35,Subsurface_Scale=.0007,Subsurface_Radius=(1,.55,.2),Coat_Weight=.45,Coat_Roughness=.16); t=w.ma('ADD',w.at('toast'),w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(420,6,.68),.5),.75)); w.set('Base Color',w.ramp(t,[(.02,'#e0b061'),(.22,'#cb8a34'),(.46,'#a05c1a'),(.70,'#66300c'),(1,'#331505')])); w.set('Normal',w.bump(w.noise(1500,5,.7),.45,.00022)); return w.m
SHL=shal_mat()
def shallots(cx,cy,T,seed=3,n=20,sig=.0058,ax_=0.):
    q=np.random.RandomState(seed); O=[]; H=T.copy(); ca,sa=math.cos(ax_),math.sin(ax_)
    for i in range(n):
        nu,nv=170,22; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); b=np.linspace(0,2*np.pi,nv)[None]*np.ones((nu,1)); C=np.dstack([np.cos(a),np.sin(a),0*a]); r=q.uniform(.0026,.0068); full=q.rand()<.72; R=r*(1+.24*n3(C,1.1,seed*7+i)+.10*n3(C,3.,seed*7+i+50)); hh=q.uniform(.0007,.0013)*(1+.35*n3(C,2.4,i+90)); th=.00030*(1+.5*n3(C,4.,i+20)); tw=.55*n3(C,1.3,i+40)+q.uniform(-.4,.4); wv=.0011*n3(C,1.6,i+60)
        u,v=th*np.cos(b),hh*np.sin(b); rr=R+u*np.cos(tw)-v*np.sin(tw); z=u*np.sin(tw)+v*np.cos(tw)+wv+.00008*n3(np.dstack([rr*np.cos(a),rr*np.sin(a),v]),1700,i)
        P=np.dstack([rr*np.cos(a),rr*np.sin(a)*q.uniform(.62,1.),z]); F=grid(nu,nv,True)
        if not full: k=int(nu*q.uniform(.45,.75)); F=F[F.max(1)<k*nv]; # snapped ones
        to=np.clip(.22+.40*q.rand()+.35*np.abs(np.sin(b))**3+.45*n3(C,1.8,i+70),0,1); o=mesh('shallot',P,F,SHL,dict(toast=to)); o.rotation_euler=(q.uniform(-.75,.75),q.uniform(-.75,.75),q.uniform(0,6.3)); g1,g2=q.normal(size=2)*sig; f=1-.55*i/n; g1*=f*1.25; g2*=f*.75; o.location=(cx+g1*ca-g2*sa,cy+g1*sa+g2*ca,.09); bpy.context.view_layer.update(); settle([o],H,q=90.); H=up(H,o); O.append(o)
    return O
# ---- pancetta: a rasher that buckled in the pan
def panc_mat():
    w=Mt('pancetta',Roughness=.30,Subsurface_Weight=.45,Subsurface_Scale=.0010,Subsurface_Radius=(1,.45,.25),Coat_Weight=.75,Coat_Roughness=.12); k=w.ma('ADD',w.at('lean'),w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(300,5,.65,0,(.18,1,1)),.5),.5)); le=w.ramp(w.noise(360,6,.68,0,(.2,1,1)),[(.28,'#35100a'),(.46,'#642413'),(.64,'#8a3b20'),(.84,'#b0613a')]); fa=w.ramp(w.noise(260,5,.62),[(.3,'#c98a40'),(.55,'#dda95f'),(.80,'#efcd92')]); c=w.mix(w.rng(k,0,1,.38,.60),fa,le); c=w.mix(w.ma('MULTIPLY',w.at('rim'),.75),c,hx('#4a1c08')); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(900,5,.68,0,(.35,1,1)),.40,.00026)); return w.m
PNC=panc_mat()
def pancetta(x,y,az,T,seed,L_=.036,W=.0125,tilt=.25):
    q=np.random.RandomState(seed); nu,nv=420,120; u=np.linspace(-1,1,nu)[:,None]*np.ones((1,nv)); v=np.linspace(-1,1,nv)[None]*np.ones((nu,1)); G=np.dstack([u*3,v*1.2,0*u]); K=np.dstack([u*4,0*u,0*u]); ph=u*q.uniform(6.5,8.5)+q.uniform(0,6)+.7*n3(K,1.,seed); A=.0026*(1+.4*n3(K,.8,seed+1)); Z=A*np.sin(ph)+.0012*np.sin(ph*1.9+v*1.4+seed)*v+.00055*n3(G,5.,seed+2)+.00016*n3(G,16.,seed+3); wd=W/2*(1+.10*n3(K,1.6,seed+4)+.05*n3(K,5.,seed+5))*np.clip(1-np.abs(u)**14,.55,1); X=u*L_/2*(1-.05*np.sin(ph)**2)+.0006*n3(np.dstack([0*u,v*3,0*u]),1.5,seed+6)*np.abs(u)**8; Y=v*wd+.0010*np.sin(u*2.2+seed)
    s=v*2.1+.30*n3(K,.9,seed+7)+.12*n3(K,3.,seed+8); lean=np.clip(ss(np.sin(s*3.1+seed),-.25,.35)*.9+.25*n3(G,2.2,seed+9),0,1)*(1-ss(v,.62,.80)); Z=Z+.00020*lean; o=mesh('pancetta',np.dstack([X,Y,Z]),grid(nu,nv),PNC,dict(lean=lean,rim=ss(np.maximum(np.abs(v),np.abs(u)**1.),.93,1.))); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.00085; m.offset=0; o.rotation_euler=(tilt,q.uniform(-.12,.12),az); o.location=(x,y,.08); bpy.context.view_layer.update(); settle([o],T,q=94.); return o
# ---- salmon roe
def roe_mat():
    w=Mt('roe',Subsurface_Weight=.8,Subsurface_Scale=.0022,Subsurface_Radius=(1,.36,.08),Transmission_Weight=.30,Roughness=.04,IOR=1.36,Coat_Weight=1.,Coat_Roughness=.02); i=w.n('ShaderNodeObjectInfo'); lw=w.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.42; c=w.ramp(i.outputs['Random'],[(0,'#c62a04'),(.5,'#de4308'),(1,'#ef6210')]); w.set('Base Color',w.mix(w.ma('MULTIPLY',lw.outputs[1],.62),c,hx('#ffb072'))); return w.m
ROE=roe_mat()
def roe(pts,T,seed,r=.0024,sink=.12):
    old=more.PRL; more.PRL=ROE; O=pearls(pts,T,seed,r,sink); more.PRL=old; return O
# ---- chives, cut long
CHB=Mt('chiveb',Roughness=.42,Subsurface_Weight=.5,Subsurface_Scale=.0007,Subsurface_Radius=(.5,1,.2),Coat_Weight=.18,Coat_Roughness=.2); CHB.set('Base Color',CHB.mix(CHB.at('cut'),CHB.ramp(CHB.ma('ADD',CHB.ma('MULTIPLY',CHB.at('tone'),.5),CHB.ma('MULTIPLY',CHB.noise(160,5,.6,0,(.05,1,1)),.5)),[(.2,'#1f4217'),(.5,'#33601f'),(.8,'#58813a')]),hx('#b7d38a'))); CHB.set('Normal',CHB.bump(CHB.noise(900,3,.6,0,(.05,1,1)),.25,.0002)); CHB=CHB.m
def baton(L_,R_,seed):
    q=np.random.RandomState(seed); nu,nv=90,30; u=np.linspace(0,1,nu)[:,None]*np.ones((1,nv)); a=np.linspace(0,2*np.pi,nv,endpoint=False)[None]*np.ones((nu,1)); bw=q.uniform(-.10,.10)*L_; r=R_*(1-.18*u)*(1+.05*n3(np.dstack([u*5,np.cos(a),np.sin(a)]),1,seed)); P=np.dstack([(u-.5)*L_+(u-.5)*0+.0006*np.cos(a)*(u-.5),bw*np.sin(np.pi*u)+r*np.cos(a),r*np.sin(a)*.86]); o=mesh('chbat',P,grid(nu,nv),CHB,dict(tone=np.full(u.shape,q.rand()),cut=1-ss(np.minimum(u,1-u),.0,.012))); close(o,nu,nv,True); return o
# ---- horseradish, grated over at the last second
HRS=Mt('horse',Roughness=.5,Subsurface_Weight=1.,Subsurface_Scale=.0010,Subsurface_Radius=(1,.92,.75),Coat_Weight=.12,Coat_Roughness=.2,Base_Color=hx('#f1e9d6')).m
def horseradish(cx,cy,T,seed=3,n=150,s1=.0080,s2=.0045,ax_=0.):
    q=np.random.RandomState(seed); W=[]; ca,sa=math.cos(ax_),math.sin(ax_)
    for i in range(n):
        g=q.normal(size=2)*[s1,s2]*.62; x,y=cx+g[0]*ca-g[1]*sa,cy+g[0]*sa+g[1]*ca; d=math.hypot(g[0]/s1,g[1]/s2); z=bed(T,x,y,3)+.0003+max(0,.0042*(1-d*.8))*q.uniform(.1,1.); L_=q.uniform(.0025,.0072); a=q.uniform(0,6.3); e=q.uniform(-.35,.45); b=q.uniform(-1,1)*L_*.55; c,s=math.cos(a),math.sin(a); P=[]
        for t in np.linspace(0,1,5): l=(t-.5)*L_; k=b*(1-(2*t-1)**2); px,py=x+c*l-s*k,y+s*l+c*k; pz=max(z+math.sin(e)*l+.0006*math.sin(t*5+i),bed(T,px,py,2)+.00015); P.append((px,py,pz))
        W.append((P,q.uniform(.00013,.00026),q.uniform(.00008,.00015)))
    return threads(W,HRS,5,12,'horse')
# ---- toasted breadcrumbs
def crumb_mat():
    w=Mt('panko',Roughness=.62,Subsurface_Weight=.30,Subsurface_Scale=.0007,Subsurface_Radius=(1,.6,.25),Coat_Weight=.15,Coat_Roughness=.25); w.set('Base Color',w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.at('tone'),.62),w.ma('MULTIPLY',w.noise(700,5,.68),.38)),[(.14,'#5a2c0a'),(.34,'#94561a'),(.56,'#c08434'),(.78,'#dcae62'),(.95,'#eccd90')])); w.set('Normal',w.bump(w.noise(1700,5,.7),.5,.00022)); return w.m
CRB=crumb_mat(); CBK=crumbs(16,.75)
def crumble(cx,cy,T,seed,n=420,s1=.0105,s2=.0062,ax_=0.,lo=.00035,hi=.00125):
    q=np.random.RandomState(seed); H=T.copy(); O=[]; ca,sa=math.cos(ax_),math.sin(ax_)
    for k,f in enumerate((1.,.66,.40)):
        m=int(n*(.5,.32,.18)[k]); g=q.normal(size=(m,2))*[s1*f*.62,s2*f*.62]; X=cx+g[:,0]*ca-g[:,1]*sa; Y=cy+g[:,0]*sa+g[:,1]*ca; s_=np.exp(q.uniform(np.log(lo),np.log(hi),m)); P=np.array([(x,y,bed(H,x,y,1)) for x,y in zip(X,Y)]); P[:,2]+=s_*.42; o=many('panko',CBK,P,frames(np.tile([0,0,1.],(m,1)),q,1.),s_,CRB); H=up(H,o); O.append(o)
    return O
# ---- capers
def caper_mat():
    w=Mt('caper',Roughness=.30,Subsurface_Weight=.5,Subsurface_Scale=.0010,Subsurface_Radius=(.7,1,.25),Coat_Weight=.6,Coat_Roughness=.10); c=w.ramp(w.noise(330,5,.62),[(.28,'#3e4517'),(.50,'#5c6426'),(.72,'#828841')]); c=w.mix(w.at('fold'),c,hx('#2f3510')); c=w.mix(w.rng(w.noise(1300,2,.5),0,.6,.66,.72),c,hx('#c6c080')); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(900,4,.65),.30,.00022)); return w.m
CPR=caper_mat()
def caper(x,y,T,seed,r=.0021):
    q=np.random.RandomState(seed); d,a,b=ball(90,60); f=np.zeros(a.shape)
    for k in range(3): a0=q.uniform(0,6.3); f=np.maximum(f,np.exp(-(np.sin((a-a0-.8*np.cos(b)*(1 if k%2 else -1))/2)/.055)**2)*ss(np.cos(b),-.3,.2))
    R=r*(1+.05*n3(d,1.4,seed)-.055*f+.03*np.clip(np.cos(b),0,1)**6); P=d*R[...,None]*[1,.92,1.12]; o=mesh('caper',P,grid(90,60,True),CPR,dict(fold=f*.7)); st=tube([(0,0,-r*1.05),(.0003,0,-r*1.4),(.0009,.0003,-r*1.75)],[.00034,.00030,.00034],STG); st.parent=o; o.rotation_euler=(q.uniform(-1.4,1.4),q.uniform(-1.4,1.4),q.uniform(0,6.3)); o.location=(x,y,.04); bpy.context.view_layer.update(); settle([o],T,q=97.,extra=-.0003); return o
# ---- hazelnuts, roasted and broken
def haz_mat():
    w=Mt('hazel',Roughness=.42,Subsurface_Weight=.45,Subsurface_Scale=.0010,Subsurface_Radius=(1,.65,.3),Coat_Weight=.25,Coat_Roughness=.2); f=w.at('face'); sk=w.ramp(w.noise(260,6,.66,0,(1,1,.25)),[(.28,'#5a2c10'),(.46,'#8a4c1e'),(.62,'#b27a3c'),(.80,'#d8ab68')]); fc=w.ramp(w.noise(330,5,.62),[(.28,'#a86f30'),(.52,'#cfa05c'),(.78,'#e6c890')]); c=w.mix(f,sk,fc); c=w.mix(w.ma('MULTIPLY',w.at('slit'),.5),c,hx('#a87a42')); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(1000,5,.68),.35,.00024)); return w.m
HAZ=haz_mat(); HZK=dices(8,.5,.42)
def hazel(x,y,T,seed,r=.0046):
    q=np.random.RandomState(seed); nu,nv=120,110; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); k=np.linspace(0,1,nv)[None]*np.ones((nu,1)); C=np.dstack([np.cos(a),np.sin(a),0*a]); f=np.clip(k/.45,0,1); b=np.clip((k-.45)/.55,0,1); rad=np.where(k<.45,f,np.cos(b*np.pi/2)); X,Y=rad*r*np.cos(a),rad*r*.90*np.sin(a); X=X*(1+.10*np.cos(a)*(rad)); sl=np.exp(-(Y/(r*.10))**2)*ss(1-np.abs(X)/(r*.62),0,.3)*(k<.45); Z=np.where(k<.45,.00016*fbm(np.dstack([X,Y,0*X]),600,4,seed)-.00035*sl,-np.sin(b*np.pi/2)*r*.92*(1+.04*n3(C,1.6,seed)+.02*np.cos(a*11))); o=mesh('hazel',np.dstack([X,Y,Z]),grid(nu,nv,True),HAZ,dict(face=ss(k,.47,.44),slit=sl)); fl=q.rand()<.38; o.rotation_euler=((3.14 if fl else 0)+q.uniform(-.35,.35),q.uniform(-.35,.35),q.uniform(0,6.3)); o.location=(x,y,.05); bpy.context.view_layer.update(); settle([o],T,q=97.); return o
# ---- pomegranate
def pom_mat():
    w=Mt('pom',Subsurface_Weight=.55,Subsurface_Scale=.0022,Subsurface_Radius=(1,.10,.12),Transmission_Weight=.45,Roughness=.05,IOR=1.38,Coat_Weight=1.,Coat_Roughness=.03); lw=w.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.at('tone'),.6),w.ma('MULTIPLY',w.noise(300,3),.4)),[(.2,'#8c0618'),(.5,'#b80e26'),(.8,'#d82a40')]); c=w.mix(w.ma('MULTIPLY',w.at('tip'),.7),c,hx('#f0b0a0')); w.set('Base Color',w.mix(w.ma('MULTIPLY',lw.outputs[1],.35),c,hx('#ff8a90'))); return w.m
POM=pom_mat()
def aril(x,y,T,seed,r=.0027):
    q=np.random.RandomState(seed); d,a,b=ball(80,54); N=q.normal(size=(11,3)); N/=np.linalg.norm(N,axis=1,keepdims=True); h=q.uniform(.80,.98,11); dt=np.maximum(np.einsum('ijk,nk->ijn',d,N),.05); R=-np.log(np.exp(-14*np.concatenate([h/dt,np.full(dt.shape[:2]+(1,),1.02)],-1)).sum(-1))/14; tp=np.clip(d[...,2],0,1); P=d*(R*r)[...,None]*[.86,.78,1.12]; P[...,0]*=1-.42*tp**2; P[...,1]*=1-.42*tp**2; o=mesh('pom',P,grid(80,54,True),POM,dict(tone=np.full(a.shape,q.rand()),tip=ss(tp,.90,1.))); o.rotation_euler=(q.uniform(1.0,2.2),q.uniform(-.5,.5),q.uniform(0,6.3)); o.location=(x,y,.04); bpy.context.view_layer.update(); settle([o],T,q=98.); return o
# ---- black garlic
def bg_mat():
    w=Mt('bgarlic',Roughness=.38,Subsurface_Weight=.25,Subsurface_Scale=.0010,Subsurface_Radius=(1,.4,.2),Coat_Weight=.45,Coat_Roughness=.17,IOR=1.45); c=w.ramp(w.noise(240,6,.64),[(.28,'#120907'),(.50,'#27150d'),(.68,'#412516'),(.86,'#704a2e')]); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(700,5,.68),.35,.0003)); return w.m
BGL=bg_mat()
def bgarlic(x,y,T,seed,s=.0105):
    q=np.random.RandomState(seed); d,a,b=ball(150,110); z=d[...,2]; t=(z+1)/2; w_=np.sqrt(np.clip(1-z*z,0,1))**.85*(1-.40*t**2); P=np.dstack([z*s*.5+0*z,w_*np.cos(a)*s*.27,w_*np.sin(a)*s*.21*np.where(np.sin(a)<0,.75,1.15)]); P[...,1]+=.10*s*(1-z*z)*(1 if seed%2 else -1); wr=np.abs(n3(P*[.30,1,1],430,seed)+.4*n3(P*[.4,1,1],900,seed+7)); P=P*(1+(.10*n3(P,170,seed+1)-.10*(1-ss(wr,0,.30))+.02*n3(P,900,seed+3)))[...,None]; o=mesh('bgarlic',P,grid(150,110,True),BGL); o.rotation_euler=(q.uniform(-.4,.4),q.uniform(-.15,.15),q.uniform(0,6.3)); o.location=(x,y,.05); bpy.context.view_layer.update(); settle([o],T,q=97.); return o
# ---- half a lemon, face down in a hot pan
def lem_mat():
    w=Mt('lemon',Subsurface_Weight=.85,Subsurface_Scale=.0026,Subsurface_Radius=(1,.90,.32),IOR=1.37,Coat_Roughness=.07); wa=w.at('wall'); ri=w.at('rind'); pi_=w.at('pith'); ch=w.at('char'); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.at('sac'),.5),w.ma('MULTIPLY',w.noise(260,5,.6),.5)),[(.25,'#d2b226'),(.48,'#e2c840'),(.70,'#ecd968'),(.88,'#f4e998')]); c=w.mix(wa,c,hx('#f3e2a4')); c=w.mix(pi_,c,hx('#f0e3b4')); c=w.mix(ri,c,w.ramp(w.noise(220,4),[(.3,'#dcb400'),(.7,'#eecb14')])); c=w.mix(ch,c,w.ramp(w.noise(420,6,.68),[(.28,'#140a04'),(.48,'#3c1e0a'),(.66,'#7a4412'),(.84,'#b87a22')])); w.set('Base Color',c); w.set('Roughness',w.mix(ch,w.rng(w.noise(300,4),.10,.30),hx('#606060'))); w.set('Coat Weight',w.mix(ri,w.rng(ch,.95,.35),hx('#606060'))); w.set('Subsurface Weight',w.rng(ch,.85,.15)); w.set('Normal',w.bump(w.noise(1000,4,.62),.20,.0002,w.bump(w.noise(330,3,.5),.35,.0004))); return w.m
LEM=lem_mat()
def lemon(x,y,T,seed,R=.0145,rot=None):
    q=np.random.RandomState(seed); nu,nv=640,420; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); k=np.linspace(0,1,nv)[None]*np.ones((nu,1)); fc=k<.62; r=np.clip(k/.62,0,1); b=np.clip((k-.62)/.38,0,1); C=np.dstack([np.cos(a),np.sin(a),0*a]); el=1+.03*n3(C,1.3,seed); rad=np.where(fc,r,np.cos(b*np.pi/2)**.9); X,Y=rad*el*R*np.cos(a),rad*el*R*np.sin(a); Z=np.where(fc,0,-np.sin(b*np.pi/2)*R*1.02-(.0022*np.clip(b-.80,0,1)/.2))
    n=q.randint(8,10); w0=np.cumsum(np.r_[0,q.uniform(.8,1.2,n)]); w0=w0/w0[-1]*2*np.pi; dm=np.min([np.abs((a-t+np.pi)%(2*np.pi)-np.pi) for t in w0[:-1]],0)*rad*R; wall=np.clip(np.exp(-(dm/.00038)**2)+np.exp(-(rad/.085)**4),0,1)*fc; pith=ss(rad,.875,.915)*fc; fl=fc*(1-pith)*(1-wall)
    F=np.dstack([X,Y,0*X]); L=np.dstack([(a+.05*np.sin(rad*9+a*3))*R*.62,rad*R*.17,0*a]); pt=np.random.RandomState(seed).uniform([0,0,0],[2*np.pi*R*.62,R*.17,1e-6],(620,3)); d1,e1,ci=cells(L.reshape(-1,3),pt); e1=e1.reshape(nu,nv); hh=q.rand(1500)[ci].reshape(nu,nv); Z=Z+fl*(.00030*np.sqrt(ss(e1,0,.0007))+.00016*(hh-.5)-.0004+.00055*n3(F,170,seed+2))+fc*(.00020*wall)
    por=ss(n3(np.dstack([X,Y,Z]),620,seed+3),.25,.7)*(~fc); Z=Z+.00012*por; rn=np.where(fc,ss(rad,.965,.99),1.); ch=np.clip(ss(fbm(F,240,6,seed+4,.68)*1.1+.40*ss(rad,.55,.95)+.18*n3(F,60,seed+9)-.02+.35*wall,.08,.75)*.92,0,1)*fc*(1-ss(rad,.96,.99)*.5); o=mesh('lemon',np.dstack([X,Y,Z]),grid(nu,nv,True),LEM,dict(wall=wall,pith=pith*(1-rn),rind=rn,sac=hh,char=ch)); o.rotation_euler=rot or (.55,.10,q.uniform(0,6.3)); o.location=(x,y,.05); bpy.context.view_layer.update(); settle([o],T,q=99.); return o
# ---- crispy potatoes
def pot_mat():
    w=Mt('potato',Roughness=.48,Subsurface_Weight=.45,Subsurface_Scale=.0014,Subsurface_Radius=(1,.65,.25),Coat_Weight=.35,Coat_Roughness=.18); t=w.ma('ADD',w.at('toast'),w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(240,6,.70),.5),.85)); w.set('Base Color',w.ramp(t,[(.02,'#e0b860'),(.22,'#cf963a'),(.46,'#b06c1c'),(.74,'#8c4b12'),(1,'#421c06')])); w.set('Roughness',w.rng(w.noise(300,5,.66),.28,.66)); w.set('Normal',w.bump(w.noise(1100,6,.74),.60,.00034)); return w.m
PTT=pot_mat()
def potato(x,y,T,seed,s=.0050):
    q=np.random.RandomState(seed); d=cube(260,48,64,.30); nu,nv=d.shape[:2]; d=d*q.uniform(.80,1.25,3); d=d@(np.eye(3)+q.uniform(-.16,.16,(3,3))); P=d*s; N=d/np.linalg.norm(d,axis=2,keepdims=True); u_=np.abs(d)/np.abs(d).reshape(-1,3).max(0); ed=ss(np.sort(u_,axis=2)[...,1],.55,.98); bl=ss(fbm(P,300,5,seed+3,.66),.05,.45); fl=ss(fbm(P,620,5,seed+8,.7),-.1,.5); P=P+N*(.00085*fbm(P,330,6,seed,.70)+.00055*bl+.00042*fl+.0008*n3(P,140,seed+1)-.0007*ed)[...,None]; to=np.clip(.16+.38*fbm(P,260,6,seed+2,.68)+.42*ed+.24*bl+.20*fl,0,1); o=mesh('potato',P,grid(nu,nv,True),PTT,dict(toast=to)); o.rotation_euler=(q.uniform(-.3,.3),q.uniform(-.3,.3),q.uniform(0,6.3)); o.location=(x,y,.06); bpy.context.view_layer.update(); settle([o],T,q=94.); return o
# ---- figs, halved
def fig_mat():
    w=Mt('fig',Subsurface_Weight=.9,Subsurface_Scale=.0022,Subsurface_Radius=(1,.32,.24),IOR=1.38,Coat_Roughness=.08); sk=w.at('skin'); pi_=w.at('pith'); se=w.at('seed'); fl=w.at('deep'); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',fl,.55),w.ma('MULTIPLY',w.noise(330,6,.66),.45)),[(.18,'#c8604e'),(.38,'#ab3034'),(.58,'#861426'),(.82,'#560816')]); c=w.mix(pi_,c,w.ramp(w.noise(300,4),[(.3,'#cfae78'),(.7,'#e6d0a4')])); c=w.mix(se,c,w.ramp(w.noise(900,2),[(.4,'#c08a3c'),(.6,'#dcb468')])); c=w.mix(sk,c,w.ramp(w.noise(90,6,.66,0,(1,1,.4)),[(.28,'#1c0f22'),(.48,'#34182f'),(.66,'#52273c'),(.84,'#6e4a3c')])); w.set('Base Color',c); w.set('Roughness',w.mix(sk,w.rng(w.noise(300,4),.12,.34),hx('#606060'))); w.set('Coat Weight',w.mix(sk,w.rng(pi_,1.,.25),hx('#303030'))); w.set('Subsurface Weight',w.rng(sk,.9,.1)); w.set('Normal',w.bump(w.noise(900,5,.68),.35,.00026)); return w.m
FIG=fig_mat()
def fig(x,y,T,seed,R=.0108,rot=None):
    q=np.random.RandomState(seed); nu,nv=520,360; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); k=np.linspace(0,1,nv)[None]*np.ones((nu,1)); fc=k<.58; r=np.clip(k/.58,0,1); b=np.clip((k-.58)/.42,0,1); C=np.dstack([np.cos(a),np.sin(a),0*a]); pk=np.clip(np.cos(a),0,1); el=(1+.05*n3(C,1.2,seed))*(1+.62*pk**5-.10*pk); rad=np.where(fc,r,np.cos(b*np.pi/2)); X,Y=rad*el*R*np.cos(a),rad*el*R*np.sin(a)*.94; nk=ss(X/R,.75,1.35); Z=np.where(fc,0,-np.sin(b*np.pi/2)*R*.86*(1-.55*nk))
    F=np.dstack([X,Y,0*X]); e=np.hypot((X/R-.02)/(.98+.42*pk**4),(Y/R)/.855)+.05*n3(F,190,seed+1); fle=(1-ss(e,.92,1.02))*fc; cav=np.exp(-(np.hypot((X/R+.02)/.26,(Y/R)/.13)+.25*n3(F,260,seed+2))**2*1.3)*fc; an=np.arctan2(Y,X+.04*R); st=n3(np.dstack([np.cos(an)*9,np.sin(an)*9,e*1.2]),1.,seed+3); sd=np.zeros(k.shape); hz=0*k; pts=[]
    for i in range(150):
        t=q.uniform(0,6.28); d=math.sqrt(q.uniform(.05,.86)); cx,cy=(d*.78*math.cos(t)-.04)*R,d*.70*math.sin(t)*R; rr=q.uniform(.00026,.00044); w=np.hypot(X-cx,Y-cy)/rr; bb=np.sqrt(np.clip(1-w**2,0,1))*fc; hz=np.maximum(hz,bb*rr*.9); sd=np.maximum(sd,ss(bb,.05,.5))
    Z=Z+fle*(-.0004+.00040*fbm(np.dstack([e*R*.35,an*R*.25,0*an]),900,4,seed+4)+.00022*st)-.0021*cav+hz+(~fc)*(.00016*n3(np.dstack([np.cos(a)*14,np.sin(a)*14,0*a]),1.,seed+5)); sk=ss(k,.566,.580); o=mesh('fig',np.dstack([X,Y,Z]),grid(nu,nv,True),FIG,dict(skin=sk,pith=(1-fle)*fc*(1-sk),seed=sd*fle,deep=np.clip(.35+.75*cav+.45*st+.30*(1-e),0,1))); o.rotation_euler=rot or (q.uniform(.25,.55),q.uniform(-.25,.25),q.uniform(0,6.3)); o.location=(x,y,.05); bpy.context.view_layer.update(); settle([o],T,q=98.); return o
# ---- pickled radish, sliced so thin it folds
def rad_mat():
    w=Mt('radish',Subsurface_Weight=1.,Subsurface_Scale=.00030,Subsurface_Radius=(1,.72,.75),Roughness=.24,IOR=1.35,Coat_Weight=.55,Coat_Roughness=.10); r=w.at('rim'); c=w.ramp(w.noise(180,5,.6),[(.3,'#e89cab'),(.55,'#f1bcc4'),(.8,'#f6d6d6')]); c=w.mix(w.at('ray'),c,hx('#dc7f92')); c=w.mix(w.at('blush'),c,hx('#cf3f63')); c=w.mix(r,c,w.ramp(w.noise(300,4),[(.3,'#a80f3e'),(.7,'#d0305c')])); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(700,4,.6),.15,.0002)); return w.m
RDS=rad_mat()
def radish(x,y,T,seed,R=.0092,fold=None,rot=None,q_=96.):
    q=np.random.RandomState(seed); nu,nv=300,120; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); r=np.linspace(0,1,nv)[None]*np.ones((nu,1)); C=np.dstack([np.cos(a),np.sin(a),0*a]); Rr=R*(1+.035*n3(C,1.2,seed)+.012*n3(C,5.,seed+1)); X,Y=r*Rr*np.cos(a),r*Rr*np.sin(a); f=q.uniform(.7,1.6) if fold is None else fold; th=X/R*f; X2=R/f*np.sin(th); Z=R/f*(1-np.cos(th))+.0007*np.sin(Y/R*3+seed)+.0006*n3(np.dstack([X,Y,0*X]),110,seed+2); ray=np.clip(ss(n3(np.dstack([np.cos(a)*7,np.sin(a)*7,r*.8]),1.,seed+3),.25,.7)*ss(r,.12,.4)*.55+np.exp(-((r-.74)/.03)**2)*.35,0,1); o=mesh('radish',np.dstack([X2,Y,Z]),grid(nu,nv,True),RDS,dict(rim=ss(r,.945,.975),ray=ray*(1-ss(r,.93,.96)),blush=ss(r,.70,.97)*.42)); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.00062; m.offset=0; o.rotation_euler=rot or (q.uniform(-.5,.5),q.uniform(-.5,.5),q.uniform(0,6.3)); o.location=(x,y,.07); bpy.context.view_layer.update(); settle([o],T,q=q_); return o
if __name__=='__main__': # a tray of all fifteen
    pct,spp=int(sys.argv[1]),int(sys.argv[2]); P,cam=scene(); P['stone'].hide_render=True; cam.data.dof.use_dof=False; T=hmap([P['white']]); T[T<0]=0
    c=lambda i:(-.052+.030*(i%4),.040-.030*(i//4))
    x,y=c(0); [sage(x+dx,y+dy,a,T,s) for dx,dy,a,s in((-.006,.004,.2,3),(-.004,-.004,-.5,8))]
    shallots(*c(1),T); x,y=c(2); pancetta(x,y,.5,T,3); x,y=c(3); roe([(x+dx,y+dy) for dx,dy in((0,0),(.0045,.001),(.002,.004),(-.003,.0035),(-.004,-.001),(.0015,-.004),(.001,.001))],T,3)
    x,y=c(4); [lay(baton(.024,.0010,i+3),T,x+dx,y+dy,a,.02) for i,(dx,dy,a) in enumerate(((0,0,.3),(.001,.003,.9),(-.002,-.002,-.2),(.002,.001,2.4)))]
    horseradish(*c(5),T); crumble(*c(6),T,4); x,y=c(7); x+=.004; y+=.004; [caper(x+dx,y+dy,T,i+2) for i,(dx,dy) in enumerate(((0,0),(.006,.002),(-.004,.005),(.002,-.006)))]
    x,y=c(8); [hazel(x+dx,y+dy,T,i+2) for i,(dx,dy) in enumerate(((0,0),(.010,.003),(-.003,.009)))]; sprinkle(around(14,x+.006,y-.004,.005,.004,3),T,HAZ,.0009,.0018,3,HZK)
    x,y=c(9); [aril(x+dx,y+dy,T,i+2) for i,(dx,dy) in enumerate(((0,0),(.006,.001),(.002,.006),(-.005,.003),(-.002,-.006)))]; x,y=c(10); [bgarlic(x+dx,y+dy,T,i+2) for i,(dx,dy) in enumerate(((-.004,0),(.008,.004)))]
    lemon(.052,-.030,T,3); x,y=c(12); [potato(x+dx,y+dy,T,i+2) for i,(dx,dy) in enumerate(((-.002,0),(.012,.002)))]; fig(*c(13),T,3); x,y=c(14); [radish(x+dx,y+dy,T,i+2) for i,(dx,dy) in enumerate(((-.004,0),(.006,.004)))]
    print('built'); shoot('t/grn.png',pct,spp)
