'''cured salmon, shrimp, and what goes with them: dill, cilantro, chili, garlic, cucumber'''
from herbs import *
import cv2
def threads(paths,mat,n=6,m=14,name='thread'):
    """many fine tubes in one mesh. paths: list of (points, r0, r1)"""
    Vs,Fs,T,o=[],[],[],0
    for P,r0,r1 in paths:
        P=np.asarray(P,float); C=CubicSpline(np.linspace(0,1,len(P)),P); tt=np.linspace(0,1,m); X=C(tt); D=C(tt,1); D/=np.linalg.norm(D,axis=1,keepdims=True)+1e-12; A=np.cross(D,[0.13,.21,1.]); A/=np.linalg.norm(A,axis=1,keepdims=True)+1e-12; B=np.cross(D,A); a=np.linspace(0,2*np.pi,n,endpoint=False); r=(r0+(r1-r0)*tt)[None,:,None]; Q=X[None]+(np.cos(a)[:,None,None]*A[None]+np.sin(a)[:,None,None]*B[None])*r; Vs.append(Q.reshape(-1,3)); Fs.append(grid(n,m,True)+o); T.append(np.tile(tt,n)); o+=n*m
    return mesh(name,np.concatenate(Vs),np.concatenate(Fs),mat,dict(t=np.concatenate(T)))
def resample(P,n):
    """even spacing along a closed outline"""
    Q=np.vstack([P,P[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; t=np.linspace(0,d[-1],n,endpoint=False); return np.stack([np.interp(t,d,Q[:,k]) for k in range(Q.shape[1])],-1)
def rrect(w,h,r,n):
    """rounded rectangle outline"""
    P=[]; 
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): P+=[(cx+r*math.cos(math.radians(a0+k*6)),cy+r*math.sin(math.radians(a0+k*6))) for k in range(16)]
    return resample(np.array(P),n)
def cube(nu,nc,ns,e):
    """a cube with soft corners, evenly gridded and closed at both poles"""
    rc=np.r_[np.linspace(.001,.93,nc),np.full(ns,np.nan),np.linspace(.93,.001,nc)]; zc=(1-.93**(2/e))**(e/2); z=np.r_[-(1-np.linspace(.001,.93,nc)**(2/e))**(e/2),np.linspace(-zc,zc,ns+2)[1:-1],(1-np.linspace(.93,.001,nc)**(2/e))**(e/2)]; k=np.isnan(rc); rc[k]=(1-np.abs(z[k])**(2/e))**(e/2); a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]; p=lambda c:np.sign(c)*np.abs(c)**e; return np.dstack([p(np.cos(a))*rc[None],p(np.sin(a))*rc[None],np.ones_like(a)*z[None]])
def dices(n=8,e=.34,rough=.16,asp=(.7,1.3)):
    """small knife-cut cubes with soft corners"""
    K=[]
    for s in range(n):
        d=cube(36,7,8,e); nu,nv=d.shape[:2]; q=np.random.RandomState(s+3); d=d*(1+rough*n3(d,1.2,s))[...,None]*q.uniform(asp[0],asp[1],3)*.8; sh=q.uniform(-.18,.18,(3,3)); d=d@(np.eye(3)+sh); K.append((d.reshape(-1,3),grid(nu,nv,True)))
    return K
# ---- salmon
def salmon_mat():
    w=Mt('salmon',Subsurface_Weight=1.,Subsurface_Scale=.0032,Subsurface_Radius=(1.,.30,.15),IOR=1.40,Coat_Roughness=.07,Coat_IOR=1.38); ln=w.at('line'); fa=w.at('fat'); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.noise(70,5,.6),.6),w.ma('MULTIPLY',w.at('flake'),.4)),[(.25,'#c2401a'),(.45,'#d2531f'),(.62,'#dd6528'),(.82,'#e67c3c')]); c=w.mix(w.rng(w.noise(900,4,.65,0,(.25,1,1)),0,.30,.50,.74),c,hx('#ef9a62')); c=w.mix(w.ma('MULTIPLY',ln,.72),c,hx('#f6cfae')); c=w.mix(w.ma('MULTIPLY',fa,.60),c,hx('#f0b98f')); w.set('Base Color',c)
    w.set('Roughness',w.rng(w.noise(240,5,.65),.14,.36)); w.set('Coat Weight',w.rng(w.noise(75,4,.6),.35,1.,.38,.60)); nb=w.bump(w.noise(1500,4,.6),.16,.00018); w.set('Normal',w.bump(w.noise(420,4,.6,0,(.3,1,1)),.16,.0003,nb)); return w.m
SAL=salmon_mat()
def fillet(L_=.076,Wd=.035,H=.0185,seed=5):
    """a bar of cured salmon, cut on the bias; the pale seams run right through it"""
    nv=560; c0,cb=70,820; nu=c0*2+cb; S=rrect(1,1,.10,nv)  # unit section, scaled below
    x=np.r_[np.zeros(c0),np.linspace(0,1,cb),np.ones(c0)]; k=np.r_[np.linspace(.0,1,c0,endpoint=False)**.8,np.ones(cb),np.linspace(1,.0,c0)**.8][:,None]; x=x[:,None]*np.ones((1,nv)); sx,sy=S[:,0][None]*np.ones((nu,1)),S[:,1][None]*np.ones((nu,1)); w=Wd*(1-.13*x+.03*np.sin(x*5+seed)); h=H*(1-.20*x+.03*np.sin(x*7+1)); y=sx*w*k; z=sy*h*k; soft=.0022*(1-np.clip(k,0,1)**8)*0
    ends=np.minimum(x,1-x); rnd=np.clip(1-(1-np.clip(ends*L_/.0022,0,1))**2,0,1)**.5; y=y*(.93+.07*rnd); z=z*(.90+.10*rnd); X=(x-.5)*L_+.42*y+.0012*np.sin(z*260+y*90); P=np.dstack([X,y,z]); P[...,2]+=.0016*n3(P*[1,1,0],26,seed)-.0010*(x-.5)**2*4+.0007*n3(P,60,seed+1); P[...,1]+=.0020*np.sin(x*2.6)
    gu,gv=np.gradient(P,axis=0),np.gradient(P,axis=1); N=np.cross(gu,gv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12; N*=np.sign((N*(P-P.mean((0,1)))).sum())
    yy=P[...,1]; s=(P[...,0]*.86-.60*yy+13.*(yy+.006)**2+.55*P[...,2]+.0011*n3(P,46,seed+2)+.0003*n3(P,150,seed+3))/.0040+.25*np.sin(P[...,0]*70); f=s%1.; i=np.floor(s); d=np.minimum(f,1-f)*.0040; r=np.random.RandomState(seed).rand(400)[(i.astype(int)+200)%400]; wl=(.00010+.00016*r)*(1+.8*n3(P,110,seed+4)); line=np.exp(-(d/np.maximum(wl,.00006))**2)*(.45+.55*r)*ss(n3(P,70,seed+5),-.75,-.1); halo=np.exp(-(d/.0007)**2)*.25; fat=ss(n3(np.dstack([P[...,0]*.3,yy,P[...,2]]),80,seed+6),.42,.75)*.8+ss(-yy,Wd*.36,Wd*.50)*.55
    D=-.00016*np.exp(-(d/.00028)**2)+.00013*(1-(2*f-1)**2)*(.4+.6*r)+.00010*fbm(P,260,4,seed+7)+.00005*n3(np.dstack([P[...,0]*.25,yy,P[...,2]]),900,seed+8)+.00030*n3(P,95,seed+9); P=P+N*D[...,None]
    g=grid(nv,nu,True); idx=np.arange(nu*nv).reshape(nu,nv).T.ravel(); return mesh('salmon',P,idx[g],SAL,dict(line=np.clip(line+halo*.35,0,1),fat=np.clip(fat,0,1),flake=r))
# ---- shrimp
def shrimp_mat():
    w=Mt('shrimp',Subsurface_Weight=1.,Subsurface_Scale=.0030,Subsurface_Radius=(1.,.48,.34),IOR=1.40,Coat_Roughness=.08,Coat_IOR=1.36); rd=w.at('red'); se=w.at('sear'); sh=w.at('shell'); c=w.ramp(w.noise(120,5,.6),[(.3,'#e2a97c'),(.55,'#eec09a'),(.75,'#f4d3b4')]); r=w.ramp(w.noise(420,5,.68),[(.3,'#c23c12'),(.55,'#dc6126'),(.75,'#ea8b4a')]); c=w.mix(w.ma('MULTIPLY',rd,.92),c,r); c=w.mix(w.rng(w.noise(1100,3,.7),0,.55,.60,.72),c,hx('#df7a3e')); c=w.mix(se,c,w.ramp(w.noise(600,4,.65),[(.3,'#8a4418'),(.6,'#c4752c'),(.8,'#dd9a4c')])); c=w.mix(sh,c,w.ramp(w.noise(260,5,.62,0,(.4,1,1)),[(.28,'#8c1c0a'),(.48,'#bf3a16'),(.68,'#d85c26'),(.85,'#eb8c4e')])); w.set('Base Color',c)
    w.set('Subsurface Weight',w.rng(sh,1.,.35)); w.set('Roughness',w.mix(sh,w.rng(w.noise(260,5,.65),.18,.42),w.rng(w.noise(300,5,.65),.16,.42))); w.set('Coat Weight',w.rng(w.noise(90,4,.6),.25,1.,.38,.60)); w.set('Normal',w.bump(w.noise(1300,4,.62),.22,.00018,w.bump(w.noise(380,4,.6),.14,.0003))); return w.m
SHR=shrimp_mat()
FANM=Mt('fan',Roughness=.24,Coat_Weight=.7,Coat_Roughness=.10); FANM.set('Base Color',FANM.mix(FANM.at('rib'),FANM.ramp(FANM.noise(330,5,.65,0,(1,1,1)),[(.3,'#a82a10'),(.5,'#d0481c'),(.72,'#ec7c3c')]),hx('#7c1808'))); FANM.set('Normal',FANM.bump(FANM.noise(900,3),.2,.0002)); FANM=FANM.m
def shrimp(size,seed,turn=4.9):
    """curled in its own xy plane, back outward, tail fan at the end; z is up"""
    q=np.random.RandomState(seed); nu,nv=1100,260; u=np.linspace(0,1,nu)[:,None]*np.ones((1,nv)); a=np.linspace(0,2*np.pi,nv,endpoint=False)[None]*np.ones((nu,1)); body=np.sqrt(np.clip(1-(1-np.clip(u/.075,0,1))**2,0,1)); thick=body*(1-.26*u**1.3-.20*ss(u,.66,1.)); R=.0076*size*thick*(1+.05*n3(np.dstack([u*4,0*u,0*u]),1,seed))
    # overlapping segments
    seg=6.2; sg=(u*seg+.12*np.sin(a+seed)+.06*n3(np.dstack([u*3,np.cos(a),np.sin(a)]),1.2,seed+1)); fs=sg%1.; step=ss(fs,0,.82)*(1-ss(fs,.90,1.)); R=R*(1+.075*(step-.5)*ss(u,.08,.16))
    ph=turn*(u**.92); r0=.0115*size*(1-.28*u)+.0035*size*ss(u,.72,1.); dl=1.; cx=r0*np.cos(ph); cy=r0*np.sin(ph); cz=.0030*size*np.sin(u*3.1+seed)*u+.0045*size*ss(u,.70,1.)
    c0=np.dstack([cx,cy,cz]); T=np.gradient(c0,axis=0); T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-12; O=np.dstack([np.cos(ph),np.sin(ph),0*ph]); O-=T*(O*T).sum(2,keepdims=True); O/=np.linalg.norm(O,axis=2,keepdims=True)+1e-12; B=np.cross(T,O); ca,sa=np.cos(a),np.sin(a) # O points to the back of the shrimp
    P=c0+O*(R*ca*1.12)[...,None]+B*(R*sa*.95)[...,None]; N=O*ca[...,None]+B*sa[...,None]
    back=np.arccos(np.clip(ca,-1,1)); slit=np.exp(-((back-.10*n3(np.dstack([u*9,0*u,0*u]),1,seed+2))/.17)**2)*ss(u,.02,.08)*(1-ss(u,.58,.72)); lip=np.exp(-((back-.36)/.13)**2)*ss(u,.03,.1)*(1-ss(u,.58,.72)); belly=ss(-ca,.45,.95)
    shell=ss(u+.006*n3(np.dstack([np.cos(a),np.sin(a),0*a]),1.5,seed+11),.800,.814)*1.; K=np.dstack([P[...,0],P[...,1],P[...,2]])
    D=-.0020*size*slit*(1+.4*n3(K,300,seed+3))+.00055*size*lip*(1+.9*n3(K,420,seed+4))+.00022*fbm(K,330,4,seed+5)*(1-.6*shell)+.0005*n3(K,140,seed+6)*(1-shell)-.0005*size*belly*(np.abs(np.sin(u*seg*np.pi))**6)*(1-shell)+.00022*shell; P=P+N*D[...,None]
    edge=np.exp(-((fs-.88)/.075)**2)*1.25+np.exp(-((fs-.0)/.07)**2)*.5+.35*np.exp(-((fs-.70)/.16)**2); net=ss(np.abs(n3(K,210,seed+7)),.0,.16); red=np.clip((.24+.90*edge)*(.35+.75*ss(ca,-.5,.8))*(1-.45*net)+.60*ss(ca,.1,1)*ss(n3(K,170,seed+8),-.25,.4)+.62*ss(u,.58,.80)-.45*slit,0,1)*ss(u,.03,.12); sear=np.clip(ss(fbm(K,150,4,seed+9)+.35*np.abs(sa)+.06,.16,.6)*.85*(1-shell)*np.abs(sa)**1.5,0,1)
    o=mesh('shrimp',P,grid(nu,nv),SHR,dict(red=red,sear=sear,shell=shell)); 
    from veg import close
    close(o,nu,nv,True); e=c0[-1,0]; t=T[-1,0]; O1,B1=O[-1,0],B[-1,0]; tw=q.uniform(.85,1.25); O1,B1=O1*math.cos(tw)-B1*math.sin(tw),B1*math.cos(tw)+O1*math.sin(tw); kids=[]
    # the fan: a pointed middle piece and two pairs of thin plates
    for j,(sp,ln,wd,lf) in enumerate(((0,.0105,.0050,.12),(.24,.0135,.0082,.04),(-.24,.0135,.0082,.02),(.50,.0125,.0076,-.10),(-.50,.0125,.0076,-.12))):
        m,n=90,34; s=np.linspace(0,1,m)[:,None]*np.ones((1,n)); v=np.linspace(-1,1,n)[None]*np.ones((m,1)); ln*=size*q.uniform(.92,1.08); w=wd*size*.5*(np.clip(s/.55,0,1)**.55*np.sqrt(np.clip(1-np.clip((s-.62)/.38,0,1)**2.2,0,1)) if j else (1-s**1.6)**.8*.8); sp+=q.uniform(-.08,.08); dr=t*math.cos(sp)+B1*math.sin(sp); sd=np.cross(dr,O1); sd/=np.linalg.norm(sd); rib=np.cos(v*9.)*.00010*size+np.exp(-(v/.12)**2)*.00035*size; lift=lf*ln*s**1.6+.10*ln*s*s*(1 if j else 0)+rib-.0010*size*np.abs(v)**2*s; Q=e[None,None]-dr*.0016*size+dr[None,None]*(s*ln)[...,None]+sd[None,None]*(v*w)[...,None]+O1[None,None]*(lift)[...,None]; b=mesh('fan',Q,grid(m,n),FANM,dict(rib=np.clip(np.exp(-(v/.10)**2)*.8+.5*(np.cos(v*17)>.8)*ss(s,.1,.4)+.6*ss(s,.86,1),0,1))); md=b.modifiers.new('s','SOLIDIFY'); md.thickness=.00030*size; md.offset=0; kids.append(b)
    for b in kids: b.parent=o
    return o
# ---- herbs and small cuts
DIL=leaf_mat('dill',('#23401f','#35592a','#4d7a38'),'#6c9650',rough=.42,trans='#7fa04a',ta=.15); CIL=leaf_mat('cilantro',('#2a5a20','#3b742b','#5b9440'),'#8fb968',rough=.50,coat=.04,ta=.42)
def dill_mat(): w=Mt('dillt',Roughness=.42,Subsurface_Weight=.5,Subsurface_Scale=.0006,Coat_Weight=.15); w.set('Base Color',w.ramp(w.at('t'),[(0,'#6f9c4c'),(.4,'#3f7a2c'),(1,'#5b9438')])); return w.m
DLM=dill_mat()
def dill(x,y,az,T,seed,L_=.018,lift=.25,z=None):
    """a frond: hair-fine threads that fork twice"""
    q=np.random.RandomState(seed); c,s=math.cos(az),math.sin(az); bow=q.uniform(-.25,.25); base=np.array([x,y,.001]); Pm=lambda t:base+np.array([c*L_*t-s*L_*bow*t*t,s*L_*t+c*L_*bow*t*t,L_*lift*math.sin(t*1.9)*.5]); W=[([Pm(0),Pm(.5),Pm(1)],.00034,.00012)]
    for i in range(17):
        t=.10+.88*i/16; sd=1 if i%2 else -1; p=Pm(t); ln=L_*(.44-.26*t)*q.uniform(.85,1.2); a=az+bow*2*t+sd*q.uniform(.55,.85); e=q.uniform(-.1,.55); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); fw=np.array([c,s,0]); P=[p,p+d*ln*.5+fw*ln*.08,p+d*ln+fw*ln*.30]; W.append((P,.00026,.00012)); C=CubicSpline([0,.5,1],P)
        for k in range(7):
            tt=.16+.12*k; pp=C(tt); a2=a+(1 if k%2 else -1)*q.uniform(.35,.7); e2=e+q.uniform(-.5,.5); l2=ln*(.50-.05*k)*q.uniform(.8,1.2); d2=np.array([math.cos(a2)*math.cos(e2),math.sin(a2)*math.cos(e2),math.sin(e2)]); W.append(([pp,pp+d2*l2*.55+fw*l2*.05,pp+d2*l2+fw*l2*.15],.00019,.00009))
    o=threads(W,DLM,5,10,'dill'); settle([o],T,q=94.) if z is None else setattr(o,'location',(0,0,z)); return o
def lobed(P0,az,size,mat,seed,lobes=3,tooth=.16,tilt=.25,cup=.25,name='lob'):
    """a fan-shaped leaf: lobes, and teeth on the lobes"""
    q=np.random.RandomState(seed); nu,nv=300,46; a=np.linspace(-2.55,2.55,nu)[:,None]*np.ones((1,nv)); r=np.linspace(0,1,nv)[None]*np.ones((nu,1)); lb=np.abs(np.cos(a*lobes/2*.62)) if lobes%2 else np.abs(np.sin(a*lobes/2*.62)); R=(.40+.60*lb**.85)*(1+tooth*(.5+.5*np.cos(a*lobes*3.9+seed))**1.3*ss(lb,.05,.4)-tooth*.45)*(1-.34*ss(np.abs(a),1.5,2.4)); R=R*(1+.05*n3(np.dstack([a,0*a,0*a]),2.,seed)); X=r*R*np.cos(a)*size; Y=r*R*np.sin(a)*size; Z=cup*size*(r**2)*.5*(1+.5*n3(np.dstack([np.cos(a)*r,np.sin(a)*r,0*a]),1.4,seed+1))+.05*size*np.cos(a*lobes*1.24)*r; ve=np.exp(-((np.abs(((a/5.1+.5)*lobes)%1-.5))*5.1/lobes*r*size/(size*.025))**2)*(1-r*.4); Z=Z-.018*size*ve
    ct,st=math.cos(tilt),math.sin(tilt); X,Z=X*ct-Z*st,X*st+Z*ct; c,s=math.cos(az),math.sin(az); Q=np.dstack([P0[0]+X*c-Y*s,P0[1]+X*s+Y*c,P0[2]+Z]); o=mesh(name,Q,grid(nu,nv),mat,dict(vein=np.clip(ve,0,1),rim=ss(r,.95,1),tone=np.full(a.shape,q.rand()))); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.00007; m.offset=0; return o
def fan_r(a,seed):
    """coriander: three lobes, each ending in round scallops"""
    q=np.random.RandomState(seed); R=.40*np.ones_like(a)*(1-.55*ss(np.abs(a),1.35,2.3))
    for c,d,r in((0,.80,.150),(-.27,.70,.130),(.27,.70,.130),(-.13,.62,.20),(.13,.62,.20),(-.74,.74,.140),(.74,.74,.140),(-.98,.64,.135),(1.0,.64,.135),(-.86,.52,.19),(.86,.52,.19),(-1.36,.52,.125),(1.36,.52,.125),(-1.68,.40,.12),(1.68,.40,.12)):
        c+=q.uniform(-.04,.04); d*=q.uniform(.94,1.07); r*=q.uniform(.9,1.12); dl=a-c; e=r**2-(d*np.sin(dl))**2; ok=(e>0)&(np.abs(dl)<1.2); R=np.maximum(R,np.where(ok,d*np.cos(dl)+np.sqrt(np.clip(e,0,None)),0))
    return R
def fanleaf(P0,az,size,mat,seed,tilt=.1,cup=.15):
    q=np.random.RandomState(seed); nu,nv=520,50; a=np.linspace(-2.5,2.5,nu)[:,None]*np.ones((1,nv)); r=np.linspace(0,1,nv)[None]*np.ones((nu,1)); R=fan_r(a,seed); R=cv2.GaussianBlur(R.astype(np.float32),(0,0),1.6,sigmaY=2.2); X=r*R*np.cos(a)*size; Y=r*R*np.sin(a)*size; C=np.dstack([X,Y,0*X])/size; rr=np.hypot(X,Y)/size; Z=cup*size*rr**2*(.6+.9*n3(C,1.5,seed+1))+.030*size*n3(C,4.5,seed+2)*ss(rr,.1,.5)
    ve=np.zeros_like(a)
    for c in(0,-.80,.80,-.26,.26,-1.05,1.05,-.56,.56,-1.42,1.42): w=.016 if abs(c) in(0,.8) else .010; ve=np.maximum(ve,np.exp(-(rr*np.sin(np.clip(a-c-.05*np.sin(rr*5+seed),-1.5,1.5))/w)**2)*(1-rr*.6)*(1 if abs(c) in(0,.8) else ss(rr,.25,.45)*.7))
    Z=Z-.020*size*ve+.012*size*np.cos(rr*24)*np.exp(-(rr/.9)**2)*0; ct,st=math.cos(tilt),math.sin(tilt); X,Z=X*ct-Z*st,X*st+Z*ct; c,s=math.cos(az),math.sin(az); Q=np.dstack([P0[0]+X*c-Y*s,P0[1]+X*s+Y*c,P0[2]+Z]); o=mesh('lob',Q,grid(nu,nv),mat,dict(vein=np.clip(ve,0,1),rim=ss(r,.95,1),tone=np.full(a.shape,q.rand()))); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.00007; m.offset=0; return o
def cilantro(x,y,az,T,seed,s=.0075):
    q=np.random.RandomState(seed)
    def go():
        c,sn=math.cos(az),math.sin(az); tip=(x+c*s*1.1,y+sn*s*1.1,.0022); tube([(x-c*s*.5,y-sn*s*.5,.0004),(x+c*s*.4,y+sn*s*.4,.0014),tip],[.00045,.00035],STG); fanleaf(tip,az+q.uniform(-.2,.2),s*q.uniform(.95,1.15),CIL,seed*3,q.uniform(-.05,.12),q.uniform(-.05,.25))
        for sd in(-1,1): p=(x+c*s*.45,y+sn*s*.45,.0015); fanleaf((p[0]-sn*sd*s*.22,p[1]+c*sd*s*.22,.0018),az+sd*q.uniform(.9,1.3),s*q.uniform(.65,.82),CIL,abs(seed*5+sd),q.uniform(-.12,.10),q.uniform(-.05,.25))
    o=new(go); settle(o,T,q=82.); return o
def cut_mat(n,cols,inner=None,sss=(1,.35,.2),rough=(.12,.3)):
    w=Mt(n,Subsurface_Weight=.8,Subsurface_Scale=.0016,Subsurface_Radius=sss,Coat_Weight=.6,Coat_Roughness=.08,IOR=1.40); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.at('tone'),.5),w.ma('MULTIPLY',w.noise(400,4,.6),.5)),cols); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(300,4),*rough)); w.set('Normal',w.bump(w.noise(900,3),.15,.00015)); return w.m
CHI=cut_mat('chili',[(.25,'#8a0f08'),(.5,'#b81c0e'),(.8,'#d2391c')]); GAR=cut_mat('garlic',[(.25,'#a5662a'),(.5,'#cf9f58'),(.8,'#e2c690')],sss=(1,.8,.5),rough=(.25,.45)); CUC=cut_mat('cucumber',[(.25,'#a9c57c'),(.5,'#c3d79a'),(.8,'#dbe6bb')],sss=(.7,1,.45))
CUS=Mt('cucskin',Roughness=.32,Coat_Weight=.4,Coat_Roughness=.12); CUS.set('Base Color',CUS.ramp(CUS.noise(420,4),[(.35,'#1c3f18'),(.65,'#3f6b2a')])); CUS=CUS.m
DCE=dices()
def sprinkle(pts,T,mat,s0,s1,seed,kit=None,name='dice',sink=.25):
    """drop small cuts on whatever is below"""
    q=np.random.RandomState(seed); P=np.array([(x,y,bed(T,x,y,3)) for x,y in pts]); sc_=q.uniform(s0,s1,len(P)); P[:,2]+=sc_*(1-sink)*.62; N=np.tile([0,0,1.],(len(P),1)); return many(name,kit or DCE,P,frames(N,q,.45),sc_,mat)
def around(n,cx,cy,sx,sy,seed,rot=0.):
    q=np.random.RandomState(seed); g=q.normal(size=(n,2))*[sx,sy]; c,s=math.cos(rot),math.sin(rot); return [(cx+a*c-b*s,cy+a*s+b*c) for a,b in g]
def garlic(x,y,T,seed,s=.0042):
    q=np.random.RandomState(seed); nu,nv=70,30; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); r=np.concatenate([np.linspace(0,1,15),np.linspace(1,0,15)])[None]*np.ones((nu,1)); up=np.r_[np.ones(15),-np.ones(15)][None]; R=s*(1+.10*np.cos(a)+.12*np.cos(2*a+1)+.05*n3(np.dstack([np.cos(a),np.sin(a),0*a]),1.5,seed)); th=s*.085*np.sqrt(np.clip(1-r**6,0,1)); P=np.dstack([r*R*np.cos(a),r*R*np.sin(a)*.78,up*th+.10*s*(r*np.cos(a))**2]); o=mesh('garlic',P,grid(nu,nv,True),GAR,dict(tone=np.clip(.05+.95*(1-r**5)-.35*np.exp(-(r/.16)**2),0,1))); put=(q.uniform(-.25,.25),q.uniform(-.25,.25),q.uniform(0,6.3)); o.rotation_euler=put; o.location=(x,y,.03); settle([o],T,q=95.); return o
def cuc_mat():
    w=Mt('cuc',Subsurface_Weight=1.,Subsurface_Scale=.0026,Subsurface_Radius=(.7,1,.45),Coat_Weight=.65,Coat_Roughness=.07,IOR=1.36); sk=w.at('skin'); c=w.ramp(w.noise(330,5,.6),[(.3,'#a3bd72'),(.55,'#bdd092'),(.75,'#d3dfb0')]); c=w.mix(w.at('rim'),c,hx('#86ab52')); c=w.mix(sk,c,w.ramp(w.noise(520,4,.65),[(.3,'#173815'),(.6,'#2f5f22'),(.8,'#5c8a3a')])); w.set('Base Color',c); w.set('Subsurface Weight',w.rng(sk,1.,.1)); w.set('Roughness',w.rng(w.noise(300,4),.14,.34)); w.set('Normal',w.bump(w.noise(700,4),.18,.0002)); return w.m
CUC2=cuc_mat()
def cucumber(pts,T,seed=3,s=.0030):
    """dice; the ones cut from the outside keep a strip of dark skin"""
    q=np.random.RandomState(seed); O=[]; H=T.copy(); D=cube(72,14,18,.24); nu,nv=D.shape[:2]
    for i,(x,y) in enumerate(pts):
        d=D*q.uniform(.82,1.2,3); d=d@(np.eye(3)+q.uniform(-.13,.13,(3,3))); d=d*(1+.05*n3(D,1.3,seed+i))[...,None]; hs=q.rand()<.6; d[...,2]+=(.12*(1-D[...,1]**2) if hs else 0)*ss(D[...,2],.5,1); sk=ss(D[...,2],.80,.93)*hs; o=mesh('dice',d*s*.80,grid(nu,nv,True),CUC2,dict(skin=sk,rim=ss(D[...,2],.35,.85)*hs*(1-sk)*.8)); o.rotation_euler=(q.uniform(-.4,.4)+q.choice([0,0,1.57,1.57,3.14]),q.uniform(-.4,.4),q.uniform(0,6.3)); o.location=(x,y,.04); bpy.context.view_layer.update(); settle([o],H,q=96.); O.append(o); H=np.maximum(H,topmap([world(o)[0]]))
    return O
