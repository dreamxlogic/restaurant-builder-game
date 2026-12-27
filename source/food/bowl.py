'''pasta nest, tomatoes, parmesan; risotto; soup with cream, seeds, croutons'''
from duck import *
from pool import *
def rope(paths,rad,mat,n=10,name='noodle',at=None):
    """many strands, one mesh. paths (k,m,3)"""
    X=np.asarray(paths,float); k,m,_=X.shape; D=np.gradient(X,axis=1); D/=np.linalg.norm(D,axis=2,keepdims=True)+1e-12; A=np.cross(D,[.11,.17,1.]); A/=np.linalg.norm(A,axis=2,keepdims=True)+1e-12; B=np.cross(D,A); a=np.linspace(0,2*np.pi,n,endpoint=False); R=np.broadcast_to(np.asarray(rad),(k,m)); Q=X[:,None]+(np.cos(a)[None,:,None,None]*A[:,None]+np.sin(a)[None,:,None,None]*B[:,None])*R[:,None,:,None]; g=grid(n,m,True); F=(g[None]+(np.arange(k)*n*m)[:,None,None]).reshape(-1,4); ex={q:np.broadcast_to(v[:,None],(k,n,m)).ravel() for q,v in (at or {}).items()}; return mesh(name,Q.reshape(-1,3),F,mat,ex)
def noodle_mat(kind):
    C=dict(tomato=(('#c98a45','#d9a05a','#e6b878'),('#8e1f08','#b5360f','#cf5a24')),pesto=(('#cfa65a','#dcb870','#e8cb90'),('#3a5a16','#577a22','#7a9a3a')))[kind]
    w=Mt('noodle',Subsurface_Weight=.8,Subsurface_Scale=.0016,Subsurface_Radius=(1.,.62,.28),IOR=1.42,Coat_Roughness=.09); s=w.at('sauce'); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.at('tone'),.45),w.ma('MULTIPLY',w.noise(170,4,.6),.55)),[(.28,C[0][0]),(.52,C[0][1]),(.78,C[0][2])]); k=w.ma('ADD',s,w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(260,5,.66),.5),1.1)); f=w.rng(k,0,.93,.30,.80); c=w.mix(f,c,w.ramp(w.noise(420,4,.6),[(.3,C[1][0]),(.55,C[1][1]),(.78,C[1][2])])); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(220,4),.16,.36)); w.set('Coat Weight',w.rng(w.noise(120,4,.6),.25,1.,.38,.60)); w.set('Normal',w.bump(w.noise(900,4,.62),.18,.00018)); return w.m
def nest(kind,cx=0.,cy=.004,seed=5):
    """twirled on a fork and set down: bundles that sweep round together, a coil on top, loops let go at the foot"""
    q=np.random.RandomState(seed); m=260; S=[]; sc=[]; tn=[]; rr=.00082; H=.0345; R0=.0232
    fld=lambda th,z,s:n3(np.stack([np.cos(th)*1.1,np.sin(th)*1.1,z*42.],-1),1.,s) # shared by neighbours, so strands run in sheaves
    for sh in range(4): # shells from the outside in
        n=[26,24,20,14][sh]
        for i in range(n):
            z0=(i+q.uniform(-.25,.25))/n*H*(1.0)+.0006; th0=q.uniform(0,6.283); tw=q.uniform(3.6,8.5); t=np.linspace(0,1,m); th=th0+tw*t; sl=(.0065+.0025*sh)*(q.uniform(.5,1.3))*(1 if sh%2==0 else -.8); z=z0+sl*(t-.5)+.0038*fld(th,np.full(m,z0),seed+1)+.0010*np.sin(th*3+q.uniform(0,6)); prof=R0*(1-.20*(z0/H)-.10*(z0/H)**4)+.0030*np.exp(-(z0/.006)**2); r=prof-sh*.0031+.0011*fld(th,z,seed+3)+q.uniform(-.0005,.0005)+.0012*np.exp(-((t-q.uniform(0,1))/.06)**2)*(q.rand()<.4); z=np.clip(z,rr*.8,H+.004*(1-sh*.1)); S.append(np.stack([r*np.cos(th),r*np.sin(th),z],-1)); sc.append(np.clip(.62-.55*z/H+.35*fld(th,z,seed+6)+q.uniform(-.12,.12),0,1)); tn.append(np.full(m,q.rand()))
    for i in range(34): # the coil on top, off centre, sinking to the eye
        f=i/33; r1=.0215*(1-f)**.8+.0016; th0=q.uniform(0,6.283); tw=q.uniform(3.2,6.6); t=np.linspace(0,1,m); th=th0+tw*t; r=r1*(1-.10*t)+.0010*fld(th,np.full(m,f*.05),seed+8); dome=H+.0012+.0070*np.sin(np.pi*np.clip((1-(r/.0225)),0,1)**.75)*(1.)-.0035*np.exp(-(r/.0045)**2); z=dome+.0011*np.sin(th*2+i)+q.uniform(-.0006,.0009)+.0016*fld(th,np.full(m,f*.07),seed+9); ox,oy=.0022*(1-r/.022),-.0012*(1-r/.022); S.append(np.stack([ox+r*np.cos(th),oy+r*np.sin(th),z],-1)); sc.append(np.clip(.16+.45*fld(th,z,seed+7)+q.uniform(-.1,.15),0,1)); tn.append(np.full(m,q.rand()))
    for i in range(16): # ends and loops that slipped off onto the plate
        th0=q.uniform(0,6.283); t=np.linspace(0,1,m); w=q.uniform(.5,1.5); th=th0+w*(t-.5); out=q.uniform(.0010,.0062); r=R0+.0010+out*np.sin(np.pi*t)**.8+.0006*np.sin(t*14+i); z=rr*.9+.0036*(1-np.sin(np.pi*t))**1.6+.0016*(i%3)*.6; S.append(np.stack([r*np.cos(th),r*np.sin(th),z],-1)); sc.append(np.full(m,q.uniform(.55,.95))); tn.append(np.full(m,q.rand()))
    for i in range(7): # a loose loop or two standing proud
        th0=q.uniform(0,6.283); t=np.linspace(0,1,m); th=th0+q.uniform(1.4,2.6)*t; z0=q.uniform(.012,H); r=R0*(1-.2*z0/H)+.0010+.0026*np.sin(np.pi*t)**2; z=z0+.0052*np.sin(np.pi*t*1.3+q.uniform(-.4,.4))-.004*t; S.append(np.stack([r*np.cos(th),r*np.sin(th),z],-1)); sc.append(np.full(m,q.uniform(.05,.5))); tn.append(np.full(m,q.rand()))
    S=np.array(S); S[...,0]+=cx+.0012*np.sin(S[...,2]*90); S[...,1]+=cy; S[...,2]+=ZP_; o=rope(S,rr,noodle_mat(kind),10,'noodle',dict(sauce=np.array(sc),tone=np.array(tn))); return o
ZP_=.0002
def tomato_mat():
    w=Mt('tomato',Subsurface_Weight=1.,Subsurface_Scale=.0024,Subsurface_Radius=(1,.20,.12),IOR=1.38,Coat_Roughness=.05); sk=w.at('skin'); ge=w.at('gel'); wa=w.at('wall'); se=w.at('seed'); c=w.ramp(w.noise(260,5,.62),[(.3,'#b22a12'),(.55,'#c83a1c'),(.78,'#d85a34')]); c=w.mix(w.ma('MULTIPLY',wa,.75),c,hx('#e08a5c')); c=w.mix(ge,c,w.ramp(w.noise(330,4),[(.3,'#9c1f08'),(.6,'#c04a14'),(.8,'#d07a2c')])); c=w.mix(se,c,hx('#d9b06a')); c=w.mix(sk,c,w.ramp(w.noise(60,3),[(.3,'#8e0f08'),(.7,'#b81a0e')])); w.set('Base Color',c); w.set('Roughness',w.mix(ge,w.rng(w.noise(300,4),.16,.34),hx('#141414'))); w.set('Coat Weight',w.ma('MAXIMUM',w.ma('MULTIPLY',ge,.95),w.ma('MAXIMUM',w.ma('MULTIPLY',sk,.9),.45))); w.set('Normal',w.bump(w.noise(800,4),.14,.0002)); return w.m
TOM=tomato_mat()
def tomato(x,y,T,seed,R=.0098,rot=None):
    """half a cherry tomato, cut face up: flesh, two or three chambers of jelly, seeds"""
    q=np.random.RandomState(seed); nu,nv=320,240; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); k=np.linspace(0,1,nv)[None]*np.ones((nu,1)); r=np.clip(k/.56,0,1); b=np.clip((k-.56)/.44,0,1); el=1+.10*np.cos(2*a+seed); C=np.dstack([np.cos(a),np.sin(a),0*a]); el=el*(1+.03*n3(C,1.5,seed)); rad=np.where(k<.56,r,np.cos(b*np.pi/2)); X,Y=rad*el*R*np.cos(a),rad*el*R*np.sin(a); Z=np.where(k<.56,0,-np.sin(b*np.pi/2)*R*.86)
    n=q.randint(2,4); ch=0; 
    for i in range(n):
        t=i*2*np.pi/n+q.uniform(-.2,.2)+seed; cx,cy=.50*math.cos(t),.50*math.sin(t); px,py=rad*np.cos(a)-cx,rad*np.sin(a)-cy; ct,st=math.cos(t),math.sin(t); e=np.hypot((px*ct+py*st)/.27,(-px*st+py*ct)/(.52 if n==2 else .36)); ch=np.maximum(ch,1-ss(e+.10*n3(np.dstack([px,py,0*px]),5,seed+i),.80,1.02))
    ch=ch*(k<.56); sd=0*k; F=np.dstack([X,Y,0*X]); hz=0*k
    for i in range(17):
        t=q.uniform(0,6.28); d=q.uniform(.26,.74)*R; cx,cy=d*math.cos(t),d*math.sin(t); an=q.uniform(0,3.14); ct,st=math.cos(an),math.sin(an); dx,dy=X-cx,Y-cy; e=np.hypot((dx*ct+dy*st)/.00115,(-dx*st+dy*ct)/.00078); b_=np.sqrt(np.clip(1-e**2,0,1))*(ch>.6); hz=np.maximum(hz,b_*.00055); sd=np.maximum(sd,ss(b_,.05,.45))
    wall=np.clip(np.exp(-((ch-.45)/.22)**2)*.6+.55*np.exp(-(r/.16)**2)+.35*np.exp(-((r-.80)/.05)**2),0,1)*(k<.56); Z=Z+(k<.56)*(-.00075*ch+hz+.00018*fbm(F,420,3,seed+4)*(1-ch)+.0003*ss(r,.86,1)*(1-r)*4); sk=ss(k,.548,.562); o=mesh('tomato',np.dstack([X,Y,Z]),grid(nu,nv,True),TOM,dict(skin=sk,gel=ch*(1-sd),wall=wall,seed=sd)); o.rotation_euler=rot or (q.uniform(.15,.55),q.uniform(-.35,.35),q.uniform(0,6.3)); o.location=(x,y,.05); bpy.context.view_layer.update(); settle([o],T,q=98.); return o
PAR=Mt('parmesan',Subsurface_Weight=.6,Subsurface_Scale=.0010,Subsurface_Radius=(1,.82,.5),Roughness=.46,Coat_Weight=.12,Coat_Roughness=.2); PAR.set('Base Color',PAR.mix(PAR.rng(PAR.noise(1200,3,.6),0,.6,.64,.72),PAR.ramp(PAR.noise(240,5,.65),[(.3,'#d6b26a'),(.55,'#e4c78a'),(.78,'#eed8a8')]),hx('#f5e8c8'))); PAR.set('Normal',PAR.bump(PAR.noise(700,5,.7),.45,.00030)); PAR=PAR.m
def shaving(x,y,T,seed,s=.012):
    """peeled off the block: thin, curled, crumbling at the edges"""
    q=np.random.RandomState(seed); nu,nv=150,70; u=np.linspace(-1,1,nu)[:,None]*np.ones((1,nv)); v=np.linspace(-1,1,nv)[None]*np.ones((nu,1)); G=np.dstack([u*3,v*2,0*u]); L_=s*q.uniform(.9,1.4); W=s*q.uniform(.42,.62); e=.10*n3(G,1.4,seed)+.05*n3(G,4.5,seed+1); X=u*L_*(1+e*np.abs(u)); Y=v*W*(1+(.16*n3(np.dstack([u*4,0*u,0*u]),1.2,seed+2)+.09*n3(np.dstack([u*4,0*u,0*u]),5.,seed+3))*np.abs(v))*(1-.18*np.abs(u)**3); c=q.uniform(.35,1.0)*(1 if q.rand()<.7 else -1); Z=c*L_*.42*(u**2)-c*L_*.10+.10*W*np.sin(v*2+u*1.5+seed)+.00012*n3(G,14,seed+4); o=mesh('parm',np.dstack([X,Y,Z]),grid(nu,nv),PAR); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.00075; m.offset=0; o.rotation_euler=(q.uniform(-.6,.6),q.uniform(-.4,.4),q.uniform(0,6.3)); o.location=(x,y,.06); bpy.context.view_layer.update(); settle([o],T,q=95.); return o
# ---- risotto
def rice_mat(kind):
    A=dict(parm=('#cda866','#dabb80','#e6cf9e'),saffron=('#c07e14','#d29a26','#e2b64e'))[kind]; w=Mt('rice',Subsurface_Weight=.85,Subsurface_Scale=.0014,Subsurface_Radius=(1.,.78,.45),IOR=1.40,Coat_Roughness=.08); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.at('tone'),.5),w.ma('MULTIPLY',w.noise(330,4),.5)),[(.25,A[0]),(.5,A[1]),(.78,A[2])]); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(300,4),.16,.38)); w.set('Coat Weight',w.rng(w.noise(110,4,.6),.25,1.,.38,.60)); w.set('Normal',w.bump(w.noise(900,4),.14,.00018)); return w.m
def grains(n=6):
    K=[]
    for s in range(n): q=np.random.RandomState(s); nu,nv=26,18; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); b=np.linspace(1e-3,np.pi-1e-3,nv)[None]*np.ones((nu,1)); X=np.cos(b); r=np.sin(b)**.80*.52; d=np.dstack([X+.0*r,r*np.cos(a)+.10*np.cos(X*1.6)*q.uniform(.2,1),r*np.sin(a)*.90]); d=d*(1+.05*n3(d,1.6,s))[...,None]; K.append((d.reshape(-1,3),grid(nu,nv,True)))
    return K
GRN=grains()
def risotto(kind,cx=-.002,cy=.001,R=.0450,H=.0110,seed=4):
    """all'onda: it has slumped into a wave of its own; grains packed, half drowned in the cream"""
    q=np.random.RandomState(seed); sd=blob(cx,cy,R,seed,.09,1.05,.3); D=np.clip(sd,0,1); h=H*np.sqrt(np.clip(1-(1-np.clip(D/.013,0,1))**2,0,1))*(.86+.20*n3(G3,45,seed)+.10*n3(G3,95,seed+1)); h=np.where(sd>0,h,0); C=[]; tries=q.uniform(-.056,.056,(60000,2)); i=ij(tries); hh=h[i[:,0],i[:,1]]; ok=hh>.0016; tries,hh=tries[ok],hh[ok]; L=.00300; grd=np.stack(np.gradient(cv2.GaussianBlur(h.astype(np.float32),(0,0),9),DG),-1); keep=np.zeros((0,3)); idx=[]; dmin=.00272; T_=np.zeros((0,2)); cell={}
    for k in range(len(tries)):
        p=tries[k]; c=(int(p[0]/dmin//1),int(p[1]/dmin//1)); near=[o for dx in(-1,0,1) for dy in(-1,0,1) for o in cell.get((c[0]+dx,c[1]+dy),[])]
        if any((p[0]-o[0])**2+(p[1]-o[1])**2<(dmin*(1.0 if len(idx)<1200 else .72))**2 for o in near): continue
        cell.setdefault(c,[]).append(p); idx.append(k)
        if len(idx)>1900: break
    P=tries[idx]; z=hh[idx]; n=len(P); g=grd[ij(P)[:,0],ij(P)[:,1]]; N=np.stack([-g[:,0],-g[:,1],np.ones(n)],-1); N/=np.linalg.norm(N,axis=1,keepdims=True); N+=q.normal(0,.22,N.shape); N/=np.linalg.norm(N,axis=1,keepdims=True); a=q.normal(size=N.shape); fl=np.stack([-(P[:,1]-cy),P[:,0]-cx,0*z],-1)*16; a=a*.8+fl; a-=N*(a*N).sum(1,keepdims=True); a/=np.linalg.norm(a,axis=1,keepdims=True); Rm=np.stack([a,np.cross(N,a),N],-1); sc_=L*q.uniform(.84,1.16,n); zz=z-.0011+q.uniform(-.0007,.0010,n); o=many('rice',GRN,np.column_stack([P,ZP_+zz]),Rm,sc_,rice_mat(kind))
    W=world(o)[0]; tm=np.zeros((NG,NG),np.float32); I=ij(W[:,:2]); np.maximum.at(tm,(I[:,0],I[:,1]),W[:,2].astype(np.float32)-ZP_); tm=cv2.morphologyEx(tm,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); ins=cv2.GaussianBlur((sd>-.0012).astype(np.float32),(0,0),7)>.5; ins|=tm>.0004; d=edt(ins)*DG; lvl=np.maximum(cv2.GaussianBlur(np.maximum(tm,h).astype(np.float32),(0,0),12)-.00066,.0007); film=cv2.GaussianBlur(tm,(0,0),3.0)+.00020*n3(G3,150,seed+5)+.00006; lv=np.maximum(lvl,film)*np.sqrt(np.clip(1-(1-np.clip(d/.0030,0,1))**2,0,1)); lv=np.where(ins,np.maximum(lv,.0002),0)
    M=dict(parm=lambda:C_('rcream',('#dcae5c','#e6c078','#efd096'),'#dfb260'),saffron=lambda:C_('rcream',('#c0800f','#d0961c','#dfae3c'),'#cc8a12'))[kind](); s,_=surf(cv2.GaussianBlur(lv.astype(np.float32),(0,0),1.6),ins,ZP_*0,M,'sauce',dict(th=np.clip(np.where(tm>.0008,(lv-tm)*.55,lv),0,.02))); return o,s
def C_(n,c,r):
    return cream(n,c,r,None,9000.,'#fff0c8',(1,.80,.45),(.14,.32),.55,.0020)
# ---- soup
def soupbowl(mat,name='bowl'): return lathe([(0,0),(.030,0),(.0405,.0012),(.0475,.0060),(.0520,.0128),(.0540,.0172),(.0560,.0186),(.0600,.0192),(.0850,.0205),(.1080,.0228),(.1105,.0232),(.1120,.0226),(.1105,.0208),(.0860,.0172),(.0600,.0120),(.0500,.0030),(.0440,-.0040),(.0400,-.0085),(.0,-.0085)],720,mat)
def soup_mat(kind):
    A=dict(pumpkin=('#b06206','#c4780c','#d68f22'),pea=('#74863a','#869a4a','#9cad62'),beet=('#7e1230','#96203f','#ad3c58'))[kind]; w=Mt('soup',Subsurface_Weight=.75,Subsurface_Scale=.0014,Subsurface_Radius=(1,.55,.15) if kind=='pumpkin' else (.65,1,.25) if kind=='pea' else (1,.18,.22),IOR=1.36,Coat_Weight=.10,Coat_Roughness=.12); c=w.ramp(w.noise(34,5,.58,1.4),[(.28,A[0]),(.52,A[1]),(.76,A[2])]); c=w.mix(w.rng(w.noise(1300,3,.62),0,.22,.60,.72),c,hx(A[2])); c=w.mix(w.at('ring'),c,hx(A[0])); c=w.mix(w.at('cream'),c,w.ramp(w.noise(200,3),[(.3,'#ead9b8'),(.7,'#f6eeda')])); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(140,4,.6),.24,.40)); w.set('Normal',w.bump(w.noise(1100,4,.66),.22,.00016,w.bump(w.noise(150,4,.55),.16,.0005))); return w.m
def soup(kind,garn,z=.0098,R=.0494,seed=2):
    """still warm: a soft skin of light, cream dragged through with a skewer"""
    n=1100; g=np.linspace(-R,R,n); X,Y=np.meshgrid(g,g,indexing='ij'); r=np.hypot(X,Y); G=np.dstack([X,Y,0*X]); cr=np.zeros_like(X)
    if garn=='seeds': # two strings of hearts
        for sx,rot,L in((-.0215,-.10,((.018,.0030),(.0065,.0040),(-.0060,.0046),(-.0185,.0040))),(.0205,.16,((.0165,.0036),(.0045,.0044),(-.0080,.0042),(-.0195,.0030)))):
            c,s=math.cos(rot),math.sin(rot); x,y=(X-sx)*c+Y*s,-(X-sx)*s+Y*c; x=x+.0011*n3(G,60,seed)
            for yy,rr in L: u=(y-yy)/rr; w=np.where(u>-.30,np.sqrt(np.clip(1-u**2,0,1)),.954*np.clip((u+2.1)/1.8,0,1)**1.7); cut=.30*ss(u,.10,1.05)*rr; cr=np.maximum(cr,np.minimum(ss(w*rr-np.abs(x),-.00012,.00030),ss(np.abs(x)-cut,-.00016,.00022)+(u<.10))); 
            cr=np.maximum(cr,ss(.00030-np.abs(x),-.0002,.0002)*(y<L[0][0])*(y>L[-1][0]-.012)*.85)
    else: # one loose swirl
        th=np.arctan2(Y-.004,X+.004); q=np.hypot(X+.004,Y-.004); sp=(q-(.0055+.0036*((th+np.pi)/(2*np.pi))*1.)-.0) ; 
        for k in range(4): d=np.abs(q-(.0050+.0070*(k+(th+np.pi)/(2*np.pi)))-.0012*n3(G,55,seed+k)); wd=(.00115-.00018*k)*(1+.6*n3(G,75,seed+9)); cr=np.maximum(cr,ss(wd-d,-.00025,.00030)*(1. if k<3 else ss(-th,-.6,1.2)))
    cr=cv2.GaussianBlur(cr.astype(np.float32),(0,0),1.4); rim=np.exp(-((R*.985-r)/.0012)**2); Z=z+.00055*ss(r,R*.95,R)+.00022*n3(G,38,seed+3)+.00012*n3(G,120,seed+4)+.00005*fbm(G,420,3,seed+6)+.00022*cr; use=r<R; idx=-np.ones((n,n),int); idx[use]=np.arange(use.sum()); qd=use[:-1,:-1]&use[1:,:-1]&use[1:,1:]&use[:-1,1:]; a,b=np.nonzero(qd); F=np.stack([idx[a,b],idx[a+1,b],idx[a+1,b+1],idx[a,b+1]],-1); o=mesh('sauce',np.stack([X[use],Y[use],Z[use]],-1),F,soup_mat(kind),dict(cream=cr[use],ring=(rim*.6)[use])); return o
def pep_mat2():
    w=Mt('pepita',Subsurface_Weight=.4,Subsurface_Scale=.0010,Subsurface_Radius=(.7,1,.4),Roughness=.50,Coat_Weight=.10,Coat_Roughness=.25); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.at('tone'),.5),w.ma('MULTIPLY',w.noise(330,5,.65,0,(.3,1,1)),.5)),[(.25,'#34391b'),(.5,'#555a2e'),(.75,'#83864f')]); c=w.mix(w.at('rim'),c,hx('#2c2f14')); c=w.mix(w.rng(w.noise(150,5,.7),0,.75,.60,.74),c,hx('#8a5a24')); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(800,4,.6,0,(.2,1,1)),.30,.0002)); return w.m
PPT=pep_mat2()
def pepita(x,y,T,seed,s=.0062,flat=True):
    q=np.random.RandomState(seed); nu,nv=90,44; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); k=np.linspace(0,1,nv)[None]*np.ones((nu,1)); r=np.where(k<.5,k*2,2-k*2); sg=np.where(k<.5,1,-1); R=.50*(1+.10*np.cos(a)-.04*np.cos(2*a)+.16*np.clip(np.cos(a),0,1)**14)*(1+.02*n3(np.dstack([np.cos(a),np.sin(a),0*a]),1.6,seed)); X=r*R*np.cos(a)*1.66*s; Y=r*R*np.sin(a)*s*(.98-.18*np.cos(a)); th=.098*s*np.sqrt(np.clip(1-r**3.5,0,1)); Z=sg*th+.10*s*(X/s)**2*(1 if seed%2 else -1)+.025*s*n3(np.dstack([X,Y,0*X])/s,2.2,seed); o=mesh('pepita',np.dstack([X,Y,Z]),grid(nu,nv,True),PPT,dict(rim=np.exp(-((r-.93)/.06)**2)*.7,tone=np.full(a.shape,q.rand()))); o.rotation_euler=(q.uniform(-.22,.22),q.uniform(-.22,.22),q.uniform(0,6.3)); o.location=(x,y,.06); bpy.context.view_layer.update(); settle([o],T,q=93.,extra=-.0004); return o
def crouton_mat():
    w=Mt('crouton',Subsurface_Weight=.35,Subsurface_Scale=.0010,Subsurface_Radius=(1,.6,.3),Roughness=.74,Coat_Weight=.04,Coat_Roughness=.3); t=w.at('toast'); c=w.ramp(w.ma('ADD',t,w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(260,6,.68),.5),.7)),[(.05,'#e8cb96'),(.28,'#d9aa62'),(.52,'#b67a30'),(.76,'#7d4714'),(1,'#452206')]); c=w.mix(w.ma('MULTIPLY',w.at('hole'),.55),c,hx('#8a5a28')); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(900,5,.7),.45,.00028)); return w.m
CRO=crouton_mat()
def crouton(x,y,T,seed,s=.0050):
    q=np.random.RandomState(seed); d=cube(170,34,44,.22); nu,nv=d.shape[:2]; d=d*q.uniform(.85,1.15,3); P=d*s; pt=q.uniform(-1.1,1.1,(240,3))*s; rr=q.uniform(.00025,.0015,240)**1.; P=P*(1+.05*n3(P,120,seed+7))[...,None]; t=cKDTree(pt); dd,ii=t.query(P.reshape(-1,3),k=3); h=np.clip(1-dd/rr[ii],0,1).max(1).reshape(nu,nv); N=d/np.linalg.norm(d,axis=2,keepdims=True); ed=ss(np.sort(np.abs(d),axis=2)[...,1],.55,.95); P=P-N*(.0011*ss(h,.0,.7))[...,None]+N*(.00075*fbm(P,420,5,seed,.62)+.0004*n3(P,140,seed+1))[...,None]; to=np.clip(.16+.55*fbm(P,130,5,seed+2,.6)+.62*ed*(.6+.6*n3(P,170,seed+5))-.30*h,0,1); o=mesh('crouton',P,grid(nu,nv,True),CRO,dict(toast=to,hole=h)); o.rotation_euler=(q.uniform(-.35,.35),q.uniform(-.35,.35),q.uniform(0,6.3)); o.location=(x,y,.06); bpy.context.view_layer.update(); settle([o],T,q=88.); return o
oil_mat=lambda:OIL
OIL=Mt('oil',Transmission_Weight=1.,Roughness=.02,IOR=1.46,Base_Color=hx('#d8c23a')).m
def oils(L,z):
    """drops of oil float flat on the soup"""
    O=[]
    for i,(x,y,r) in enumerate(L): n,m=48,16; a=np.linspace(0,2*np.pi,n,endpoint=False)[:,None]*np.ones((1,m)); t=np.linspace(1,0,m)[None]*np.ones((n,1)); O.append(mesh('oil',np.dstack([x+t*r*np.cos(a),y+t*r*np.sin(a),z+.00015+r*.22*np.sqrt(np.clip(1-t**2,0,1))]),grid(n,m,True),OIL))
    return O
