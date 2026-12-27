'''leaves, sprigs, chives, caviar, cream, grapefruit'''
from scal import *
from scipy.interpolate import CubicSpline
def leaf_mat(n,cols,vein,rough=.42,trans='#a8c93a',ta=.38,coat=.12):
    w=Mt(n,Roughness=rough,Specular_IOR_Level=.4,Coat_Weight=coat,Coat_Roughness=.25); v=w.at('vein'); u=w.at('tone'); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',w.noise(210,5,.62),.7),w.ma('MULTIPLY',u,.35)),[(.28,cols[0]),(.52,cols[1]),(.8,cols[2])]); c=w.mix(w.ma('MULTIPLY',v,.62),c,hx(vein)); c=w.mix(w.ma('MULTIPLY',w.at('rim'),.45),c,hx('#8a9a3c')); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(1500,3,.6),.30,.00016)); tr=w.n('ShaderNodeBsdfTranslucent'); w.put(tr.inputs[0],w.mix(.55,c,hx(trans))); mx=w.n('ShaderNodeMixShader'); mx.inputs[0].default_value=ta; w.t.links.new(w.b.outputs[0],mx.inputs[1]); w.t.links.new(tr.outputs[0],mx.inputs[2]); w.t.links.new(mx.outputs[0],w.t.nodes['Material Output'].inputs[0]); return w.m
TAR=leaf_mat('tarragon',('#23451f','#33602a','#4d7d3b'),'#86a866'); OVL=leaf_mat('oval',('#1f4a22','#2f6a2e','#4b8a3f'),'#8fb574'); CRE=leaf_mat('cress',('#2b5a24','#3f7a30','#62993f'),'#a5c67c'); PUR=leaf_mat('radishleaf',('#33203a','#47324a','#4d5a3c'),'#8b6a8a',trans='#8a5a7a'); ROS=leaf_mat('rosemary',('#1f3a22','#2f5230','#4a6b44'),'#a9bd9c',rough=.34,trans='#6f8f4a',ta=.10,coat=.35)
def stem_mat(n,a,b,sss=.5): w=Mt(n,Roughness=.32,Subsurface_Weight=sss,Subsurface_Scale=.0009,Coat_Weight=.2,Coat_Roughness=.15); w.set('Base Color',w.ramp(w.at('t'),[(0,a),(1,b)])); return w.m
STG=stem_mat('stemg','#9dbb72','#5f8a40'); STP=stem_mat('stemp','#e6e0cf','#a56f93'); STW=stem_mat('stemw','#6b5638','#6f8a4a',.1)
def tube(P,r,mat,n=14,lump=0.):
    P=np.asarray(P,float); t=np.linspace(0,1,len(P)); m=max(24,len(P)*8); C=CubicSpline(t,P); tt=np.linspace(0,1,m); X=C(tt); T=C(tt,1); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12; up=np.array([0.,0,1]); A=np.cross(T,up); bad=np.linalg.norm(A,axis=1)<.05; A[bad]=np.cross(T[bad],[1,0,0]); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(T,A); r=np.interp(tt,np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r)) if np.ndim(r) else np.full(m,r); a=np.linspace(0,2*np.pi,n,endpoint=False); r=r*(1+lump*np.sin(tt*60)); Q=X[None]+(np.cos(a)[:,None,None]*A[None]+np.sin(a)[:,None,None]*B[None])*r[None,:,None]; return mesh('stem',Q,grid(n,m,True),mat,dict(t=np.tile(tt,n)))
def blade(P0,az,L_,Wd,mat,lift,curl,fold=.35,twist=0.,seed=0,shape=(.55,1.,1.),nerves=0,wave=.0,notch=0.,yaw=0.):
    """one leaf: outline, folded along its rib, bending under its own weight. shape=(widest point, base power, tip power)"""
    nu,nv=110,41; u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); q=np.random.RandomState(seed); p,b,t=shape; wd=(np.clip(u/p,0,1)**b*(2-np.clip(u/p,0,1)**b))*(u<p)+(u>=p)*np.sqrt(np.clip(1-((u-p)/(1-p))**2,0,1))**t; wd*=Wd/2*(1+.03*np.sin(u*23+seed)+.02*np.sin(u*51+seed))
    el=lift+curl*u**1.2+.10*np.sin(u*5+seed); ya=yaw*u+.06*np.sin(u*4+seed*2); dl=L_/nu; X=np.cumsum(np.cos(el)*np.cos(ya))*dl; Y=np.cumsum(np.cos(el)*np.sin(ya))*dl; Z=np.cumsum(np.sin(el))*dl; T=np.stack([np.gradient(X),np.gradient(Y),np.gradient(Z)],-1); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.cross([0,0,1.],T); S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9; N=np.cross(T,S); tw=twist*u; S2=S*np.cos(tw)[:,None]+N*np.sin(tw)[:,None]; N2=-S*np.sin(tw)[:,None]+N*np.cos(tw)[:,None]
    U,VV=np.meshgrid(u,v,indexing='ij'); W=wd[:,None]; lat=VV*W; if_=1-notch*np.exp(-(VV/.28)**2)*ss(U,.8,1); up=fold*np.abs(lat)*(1+.3*np.sin(U*6+seed))+wave*W*np.sin(U*11+VV*2+seed)*np.abs(VV)**2; ve=np.exp(-(lat/(Wd*.022+1e-9))**2); 
    if nerves: k=np.abs(((U*nerves-np.abs(VV)*.8)%1)-.5)*2; k=np.exp(-((1-k)/.16)**2)*(1-np.abs(VV)*.5); ve=np.maximum(ve,k*.55); up=up+Wd*.035*np.abs(np.sin(np.pi*(U*nerves-np.abs(VV)*.8)))*(1-VV**2)
    up=up-Wd*.03*np.exp(-(lat/(Wd*.05))**2); Pm=np.stack([X,Y,Z],-1)*1.; Q=Pm[:,None]+S2[:,None]*lat[...,None]+N2[:,None]*up[...,None]; Q=Pm[:1,None]+(Q-Pm[:1,None])*np.where(True,if_,1)[...,None]; c,s=math.cos(az),math.sin(az); Q=np.stack([P0[0]+Q[...,0]*c-Q[...,1]*s,P0[1]+Q[...,0]*s+Q[...,1]*c,P0[2]+Q[...,2]],-1)
    o=mesh('leaf',Q,grid(nu,nv),mat,dict(vein=ve,rim=ss(np.abs(VV),.93,1.),tone=np.full(U.shape,q.rand()))); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.00016; m.offset=0; return o
def bed(T,x,y,w=2,n=900,L=.075): i=int((x+L)/(2*L)*n); j=int((y+L)/(2*L)*n); return max(0.,float(T[max(i-w,0):i+w+1,max(j-w,0):j+w+1].max()))
def settle(objs,T,gap=.00005,q=99.,extra=0.):
    """drop a group straight down until it rests on what is under it"""
    W=np.concatenate([world(o)[0] for o in objs]); i=np.clip(((W[:,0]+.075)/.15*900).astype(int),0,899); j=np.clip(((W[:,1]+.075)/.15*900).astype(int),0,899); d=np.percentile(W[:,2]-np.maximum(T[i,j],0),100-q)-gap+extra
    for o in objs: o.location.z-=d
    bpy.context.view_layer.update(); return d
def new(f,*a,**k): n=set(sc.objects); f(*a,**k); return list(set(sc.objects)-n)
def tarragon(x,y,az,T,seed,L_=.026,n=9,lift=.10):
    q=np.random.RandomState(seed)
    def go():
        c,s=math.cos(az),math.sin(az); b=q.uniform(-.004,.004); P=[(x+c*L_*t-s*b*t*t*2,y+s*L_*t+c*b*t*t*2,.0008+L_*lift*math.sin(t*2.4)) for t in(0,.33,.66,1)]; tube(P,[.00055,.0004,.0003],STG); C=CubicSpline([0,.33,.66,1],P)
        for i in range(n): t=.06+.90*i/(n-1); sd=1 if i%2 else -1; p=C(t); blade(p,az+sd*q.uniform(.35,.95)*(1.05-t*.85)+(b*30)*t,q.uniform(.013,.021)*(1-.25*t),q.uniform(.0021,.0032),TAR,q.uniform(.05,.45),q.uniform(-1.0,-.35),q.uniform(.3,.7),q.uniform(-.7,.7),seed*31+i,(.42,.9,1.35),yaw=q.uniform(-.5,.5))
    o=new(go); settle(o,T,q=97.); return o
def ovals(x,y,T,seed,s=.0085,n=4):
    """a small tip of round-leaved herb"""
    q=np.random.RandomState(seed)
    def go():
        z=.0035; tube([(x-.004*math.cos(seed),y-.004*math.sin(seed),0),(x-.0015,y,z*.6),(x,y,z)],[.0006,.0004],STG); a0=q.uniform(0,6.3)
        for i in range(n): a=a0+i*6.283/n+q.uniform(-.3,.3); blade((x,y,z),a,s*q.uniform(.8,1.15),s*q.uniform(.50,.62),OVL,q.uniform(.15,.55),q.uniform(-1.1,-.5),q.uniform(.15,.4),q.uniform(-.4,.4),seed*17+i,(.55,.75,1.05),nerves=5,wave=.06)
        for i in range(3): blade((x,y,z+.0006),a0+.8+i*2.1,s*.42,s*.24,OVL,1.0,-.5,.7,0,seed*19+i,(.5,.8,1.),nerves=4)
    o=new(go); settle(o,T,q=98.); return o
CTOL=[1.]
def cress(x,y,T,seed,n=5,s=.0055,mat=None,spread=.72):
    """micro cress: pale curved stems, each with a pair of notched leaves; they tangle and lie over"""
    q=np.random.RandomState(seed); O=[]
    for k in range(n):
        def go():
            a=q.uniform(0,6.3); L_=s*q.uniform(2.0,3.4)*spread; h=L_*q.uniform(.18,.55); b=(x+q.uniform(-.0035,.0035)*spread,y+q.uniform(-.0035,.0035)*spread); c,sn=math.cos(a),math.sin(a); bow=q.uniform(-.3,.3)*L_; P=[(b[0],b[1],.0004),(b[0]+c*L_*.35-sn*bow*.6,b[1]+sn*L_*.35+c*bow*.6,h*.55),(b[0]+c*L_*.72-sn*bow*.8,b[1]+sn*L_*.72+c*bow*.8,h*.95),(b[0]+c*L_-sn*bow*.5,b[1]+sn*L_+c*bow*.5,h)]; m=mat or(CRE if q.rand()<.72 else PUR); tube(P,[.00034,.00028,.00024],STP if m is PUR or q.rand()<.4 else STG)
            for sd in(-1,1): f=a+sd*q.uniform(.55,1.15); w=s*q.uniform(.75,1.05); blade(P[-1],f,w,w*q.uniform(.78,.95),m,q.uniform(-.1,.45),q.uniform(-.9,-.2),q.uniform(.05,.35),q.uniform(-.5,.5),seed*13+k*2+sd,(.62,.55,.75),notch=.16,wave=.08)
        for _ in range(16): # keep it only if it lies on something, all along
            o=new(go); settle(o,T,q=99.); W=np.concatenate([world(b)[0] for b in o]); I=np.clip(((W[:,:2]+.075)/.15*900).astype(int),0,899); c=W[:,2]-np.maximum(T[I[:,0],I[:,1]],0)
            if np.percentile(c,80)<s*.62*CTOL[0]: break
            [bpy.data.objects.remove(b) for b in o]
        else: continue
        O+=o
    return O
CHM=Mt('chive',Roughness=.30,Subsurface_Weight=.5,Subsurface_Scale=.0007,Subsurface_Radius=(.6,1,.25),Coat_Weight=.3,Coat_Roughness=.12); CHM.set('Base Color',CHM.mix(CHM.at('inn'),CHM.ramp(CHM.at('tone'),[(0,'#2f6a22'),(.5,'#478a2c'),(1,'#6fa83f')]),hx('#b9d489')))
def chives(pts,T,seed=6):
    q=np.random.RandomState(seed); O=[]
    for x,y in pts:
        R_=q.uniform(.00085,.0013); ln=q.uniform(.0007,.0016); sq=q.uniform(.45,1); nu=44; an=np.linspace(0,2*np.pi,nu,endpoint=False); wl=.00022; sl=q.uniform(-.5,.5); L=[(R_,0),(R_,ln*.5),(R_,ln),(R_-wl,ln),(R_-wl,ln*.5),(R_-wl,0),(R_,0)]; Q=np.array([[(rr*math.cos(t)*(1+.05*math.sin(3*t)),rr*math.sin(t)*sq,zz+sl*rr*math.cos(t)*(zz>0)) for rr,zz in L] for t in an]); inn=np.tile([0,0,.6,1,1,1,.6],nu); o=mesh('ch',Q,grid(nu,7,True),CHM.m,dict(inn=inn,tone=np.full(nu*7,q.rand()))); fl=q.rand()<.45; put_=(1.57 if fl else q.uniform(-.2,.2),0 if fl else q.uniform(-.2,.2),q.uniform(0,6.3)); o.rotation_euler=put_; o.location=(x,y,.004); bpy.context.view_layer.update(); settle([o],T,q=98.); O.append(o)
    return O
def scatter(n,r0,r1,cx,cy,seed,T=None):
    q=np.random.RandomState(seed); P=[]
    while len(P)<n:
        a,d=q.uniform(0,6.283),math.sqrt(q.uniform(r0*r0,r1*r1)); p=(cx+d*math.cos(a),cy+d*math.sin(a)*.95)
        if max(map(abs,p))<.072 and (T is None or bed(T,p[0],p[1],14)<.0045) and all(math.hypot(p[0]-b[0],p[1]-b[1])>.004 for b in P): P.append(p)
    return P
# ---- grapefruit: a supreme, all juice sacs, pale where the skin was
def fruit_mat():
    w=Mt('grapefruit',Subsurface_Weight=1.,Subsurface_Scale=.0022,Subsurface_Radius=(1,.42,.24),IOR=1.36,Roughness=.30,Coat_Weight=.28,Coat_Roughness=.16); h=w.at('h'); c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',h,.5),w.ma('MULTIPLY',w.noise(150,5,.6),.5)),[(.22,'#b93a1a'),(.45,'#c95228'),(.65,'#d56c3c'),(.85,'#df8d5e')]); c=w.mix(w.at('pale'),c,hx('#f3c0a0')); c=w.mix(w.ma('MULTIPLY',w.at('gap'),.22),c,hx('#f6b898')); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(300,4,.6),.22,.50)); w.set('Normal',w.bump(w.noise(800,3,.6),.16,.0002)); return w.m
FRM=fruit_mat()
def supreme(L_,Wd,H,seed,bend=.55):
    nu,nv=760,400; u=np.linspace(-1,1,nu)[:,None]*np.ones((1,nv)); a=np.linspace(0,2*np.pi,nv,endpoint=False)[None]*np.ones((nu,1)); rs=np.random.RandomState(seed); sp=np.clip(1-np.abs(u)**2.1,0,1)**.62; ca,sa=np.cos(a),np.sin(a)
    # wedge section: broad back, thin inner edge
    y=Wd*.5*np.sign(ca)*np.abs(ca)**.9*sp*(1+.06*n3(np.dstack([u*2,0*u,0*u]),1,seed)); f=np.clip((y/(Wd*sp+1e-9)+.5),0,1); z=H*.5*sa*(.22+.78*np.sin(np.pi*.5*f**.75))*sp**.7; z=np.where(z<0,z*.72,z); an=u*bend; Rr=L_/2/bend; ry=Rr+y; twist=.10*u; X=ry*np.sin(an); Y=ry*np.cos(an)-Rr; P=np.dstack([X,Y,z+y*twist+.0008*n3(np.dstack([u*1.5,0*u,0*u]),1,seed+3)])
    # sacs: long drops pointing at the core
    S=np.dstack([an*Rr*(1+.35*y/Rr)+.0009*n3(P,190,seed),y*.26+.0004*n3(P,300,seed+1),z*.85]); lo,hi=S.reshape(-1,3).min(0),S.reshape(-1,3).max(0); n=int(820*L_/.045); pt=lo+rs.rand(n,3)*(hi-lo); d1,e1,ci=cells(S.reshape(-1,3),pt); d1,e1=d1.reshape(nu,nv),e1.reshape(nu,nv); hh=rs.rand(n)[ci].reshape(nu,nv); gap=1-ss(e1,0,.00030); gu,gv=np.gradient(P,axis=0),np.gradient(P,axis=1); N=np.cross(gu,gv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12; N*=np.sign((N*(P-P.mean((0,1)))).sum()); torn=ss(n3(P,95,seed+5),.42,.7)*rs.uniform(.5,1); P=P+N*((.00040*np.sqrt(ss(e1,0,.0016))+.00020*(hh-.4)-.0007*torn*(1-ss(e1,.0002,.0012)))*sp**.5)[...,None]
    pale=np.clip(ss(np.abs(u),.80,1.)*.60+.40*ss(f,.90,1.)*ss(n3(P,120,seed+6),-.4,.5),0,.85); g=grid(nv,nu,True); idx=np.arange(nu*nv).reshape(nu,nv).T.ravel(); o=mesh('fruit',P,idx[g],FRM,dict(h=hh,gap=gap,pale=pale)); return o
# ---- caviar and cream
def egg_mat():
    w=Mt('caviar',Roughness=.10,IOR=1.38,Subsurface_Weight=.35,Subsurface_Scale=.0005,Subsurface_Radius=(1,.8,.45),Coat_Weight=1.,Coat_Roughness=.03); i=w.n('ShaderNodeObjectInfo'); lw=w.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; c=w.ramp(i.outputs['Random'],[(0,'#0d0d0c'),(.5,'#191916'),(.85,'#2a2821'),(1,'#3a362a')]); w.set('Base Color',w.mix(w.ma('MULTIPLY',lw.outputs[1],.55),c,hx('#5a5444'))); w.set('Normal',w.bump(w.noise(1.5,2),.05,.05)); return w.m
CAV=egg_mat(); CRM=Mt('creme',Subsurface_Weight=1.,Subsurface_Scale=.0030,Subsurface_Radius=(1,.92,.80),Roughness=.33,Coat_Weight=.30,Coat_Roughness=.14); CRM.set('Base Color',CRM.ramp(CRM.noise(60,3),[(.3,'#e6dcc4'),(.7,'#efe7d3')])); CRM.set('Normal',CRM.bump(CRM.noise(900,3,.6),.10,.0002)); CRM=CRM.m
def quenelle(L_,seed=1):
    """passed between two spoons: three soft faces, a ridge, pointed ends, faint drag lines"""
    nu,nv=300,200; u=np.linspace(-1,1,nu)[:,None]*np.ones((1,nv)); a=np.linspace(0,2*np.pi,nv,endpoint=False)[None]*np.ones((nu,1)); r=L_*.255*np.clip(1-np.abs(u)**2.3,0,1)**.52; k=a-.45+.25*u; tri=1+.075*np.cos(3*k)+.012*np.cos(6*k); drag=.010*np.sin(a*23+2.5*n3(np.dstack([u,np.cos(a),np.sin(a)]),2,seed))*ss(np.sin(a+.4),-.1,.7); rr=r*(tri+drag)*(1+.05*n3(np.dstack([u*1.3,np.cos(a),np.sin(a)]),1.2,seed)); P=np.dstack([u*L_/2*(1+.02*np.cos(a)),rr*np.cos(a)*1.06,rr*np.sin(a)*.92+.0010*(1-u*u)]); g=grid(nv,nu,True); idx=np.arange(nu*nv).reshape(nu,nv).T.ravel(); return mesh('quen',P,idx[g],CRM)
def spoonful(x,y,T,n,r,sig,seed=8,ax=None):
    """eggs dropped one by one, each rolls to the lowest gap it can find"""
    q=np.random.RandomState(seed); eg=np.zeros((0,4)); bpy.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=22,radius=1); b=bpy.context.object; b.data.materials.append(CAV); bpy.ops.object.shade_smooth(); O=[]
    for k in range(n):
        R=r*q.uniform(.90,1.07); g1_,g2_=q.normal(size=160)*sig,q.normal(size=160)*sig*.8; c=np.stack([x+g1_,y+g2_],-1) if ax is None else np.stack([x+g1_*ax[2]*ax[0]-g2_*ax[1],y+g1_*ax[2]*ax[1]+g2_*ax[0]],-1); z=np.array([bed(T,a,b_,2) for a,b_ in c])+R*.86
        if len(eg): d2=((c[:,None]-eg[None,:,:2])**2).sum(-1); s=(R+eg[:,3])*.955; z=np.maximum(z,np.where(d2<s*s,eg[:,2]+np.sqrt(np.maximum(s*s-d2,0)),-1).max(1))
        rr=np.hypot(c[:,0]-x,c[:,1]-y); z0=bed(T,x,y); la=rr if ax is None else np.hypot(((c[:,0]-x)*ax[0]+(c[:,1]-y)*ax[1])/ax[2],-(c[:,0]-x)*ax[1]+(c[:,1]-y)*ax[0]); j=np.argmin(z+(.40 if ax is None else .55)*la+.05*((la>sig*1.75)|(z<z0-sig*(.75 if ax is None else 1.2)))); eg=np.concatenate([eg,[[c[j,0],c[j,1],z[j],R]]]); o=bpy.data.objects.new('egg',b.data); o.location=eg[-1,:3]; o.scale=R*q.uniform(.94,1.03,3); o.rotation_euler=q.uniform(0,6,3); sc.collection.objects.link(o); O.append(o)
    bpy.data.objects.remove(b); return O
