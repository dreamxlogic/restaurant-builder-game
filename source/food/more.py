'''new sculpts: truffle, gold leaf, yuzu pearls, herb oil, smoked salt, lobster tail; and how each main changes with the way it is cooked'''
from dishes2 import *
# ---- black truffle: thin slices, dark flesh run through with pale veins, a warty rind
def truffle_mat():
    w=Mt('truffle',Subsurface_Weight=.25,Subsurface_Scale=.0007,Subsurface_Radius=(1,.7,.45),Roughness=.44,Coat_Weight=.22,Coat_Roughness=.22,IOR=1.42); v=w.ma('ADD',w.at('vein'),w.rng(w.noise(520,4,.62),0,.30,.56,.70)); r=w.at('rind')
    c=w.ramp(w.noise(420,5,.64),[(.28,'#2a1a12'),(.50,'#432e22'),(.74,'#5f4636')]); c=w.mix(v,c,w.ramp(w.noise(700,3,.6),[(.3,'#a88d70'),(.7,'#d2bc9c')])); c=w.mix(r,c,w.ramp(w.noise(900,4,.7),[(.3,'#080605'),(.7,'#211915')])); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(500,4,.6),.32,.58)); w.set('Normal',w.bump(w.noise(1300,4,.68),.30,.0002)); return w.m
TRF=truffle_mat()
def truffle(x,y,T,seed,R=.0088,q_=95.):
    q=np.random.RandomState(seed); nu,nv=420,170; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); k=np.linspace(0,1,nv)[None]*np.ones((nu,1)); C=np.dstack([np.cos(a),np.sin(a),0*a]); ol=1+.13*n3(C,1.1,seed)+.07*n3(C,2.6,seed+1)+.030*n3(C,9.,seed+2)+.018*n3(C,22.,seed+3); f=np.clip(k/.47,0,1); s=np.clip((k-.47)/.06,0,1); b=np.clip((k-.53)/.47,0,1); rad=np.where(k<.53,f,1-b); X=rad*ol*R*np.cos(a); Y=rad*ol*R*np.sin(a)*q.uniform(.82,.98); th=.00034
    F=np.dstack([X,Y,0*X])/R; w1=F+.20*np.dstack([n3(F,1.7,seed+5),n3(F,1.7,seed+6),0*X]); r1=np.abs(n3(w1,2.3,seed+7)); r2=np.abs(n3(w1+3.1,4.6,seed+8)); br=ss(n3(F,1.6,seed+9),-.5,.35)
    vein=np.clip(np.exp(-(r1/.050)**2)*(.45+.55*br)+.75*np.exp(-(r2/.055)**2)*br,0,1)*(1-ss(rad,.86,.97)); rind=ss(rad+.05*n3(C,14,seed+4),.93,1.0)
    cur=q.uniform(-1,1,3); Z=np.where(k<.50,th/2*(1-2*s*(k>.47)),-th/2)+R*(.13*cur[0]*F[...,0]**2+.11*cur[1]*F[...,1]**2+.12*cur[2]*F[...,0]*F[...,1]+.045*n3(F,1.5,seed+10))+rind*.00010*n3(C,30,seed+11)-.00003*vein
    o=mesh('truffle',np.dstack([X,Y,Z]),grid(nu,nv,True),TRF,dict(vein=vein,rind=rind)); o.rotation_euler=(q.uniform(-.34,.34),q.uniform(-.34,.34),q.uniform(0,6.3)); o.location=(x,y,.07); bpy.context.view_layer.update(); settle([o],T,q=q_); return o
# ---- gold leaf: thinner than anything else on the plate, so it creases and clings
def gold_mat():
    w=Mt('gold',Metallic=1.,Roughness=.24,Specular_IOR_Level=.6); w.set('Base Color',w.ramp(w.noise(260,4,.6),[(.3,'#e8b23a'),(.6,'#f6cf62'),(.8,'#ffe596')])); w.set('Roughness',w.rng(w.noise(400,4,.65),.16,.40)); w.set('Normal',w.bump(w.noise(900,5,.72,.6),.35,.0002)); return w.m
GLD=gold_mat()
def goldleaf(x,y,T,seed,s=.0095):
    q=np.random.RandomState(seed); n=230; g=np.linspace(-1,1,n); U,VV=np.meshgrid(g,g,indexing='ij'); G=np.dstack([U,VV,0*U]); r=np.hypot(U,VV*1.25); a=np.arctan2(VV,U); lim=.74*(1+.26*n3(np.dstack([np.cos(a),np.sin(a),0*a]),1.5,seed)+.16*n3(np.dstack([np.cos(a),np.sin(a),0*a]),5.,seed+1)+.08*n3(np.dstack([np.cos(a),np.sin(a),0*a]),15.,seed+2)); use=r<lim
    cr=lambda f,k:np.abs(n3(G+.25*np.dstack([n3(G,2.,k+5),n3(G,2.,k+6),0*U]),f,k)); Z=s*(.17*cr(1.3,seed+3)+.10*cr(2.9,seed+4)+.045*cr(7.,seed+7)+.02*cr(15.,seed+12)); X=U*s*(1-.10*cr(2.2,seed+8)); Y=VV*s*(1-.10*cr(2.2,seed+9)); idx=-np.ones((n,n),int); idx[use]=np.arange(use.sum()); qd=use[:-1,:-1]&use[1:,:-1]&use[1:,1:]&use[:-1,1:]; i,j=np.nonzero(qd); F=np.stack([idx[i,j],idx[i+1,j],idx[i+1,j+1],idx[i,j+1]],-1)
    P=np.stack([X[use],Y[use],Z[use]],-1); t=q.uniform(0,6.3); c,sn=math.cos(t),math.sin(t); P[:,:2]=P[:,:2]@np.array([[c,sn],[-sn,c]]); I=np.stack([P[:,0]+x,P[:,1]+y],-1); h=np.array([bed(T,a_,b_,1) for a_,b_ in I]); h=np.maximum(h,np.percentile(h,70)-.0022); P[:,2]+=h-np.percentile(P[:,2],12); P[:,0]+=x; P[:,1]+=y; return mesh('gold',P,F,GLD)
# ---- pearls of yuzu: juice held in a skin
def pearl_mat():
    w=Mt('pearl',Subsurface_Weight=.9,Subsurface_Scale=.0020,Subsurface_Radius=(1,.72,.18),Transmission_Weight=.22,Roughness=.05,IOR=1.36,Coat_Weight=1.,Coat_Roughness=.02); i=w.n('ShaderNodeObjectInfo'); lw=w.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.40; c=w.ramp(i.outputs['Random'],[(0,'#f2940a'),(.5,'#f8a612'),(1,'#ffbc26')]); w.set('Base Color',w.mix(w.ma('MULTIPLY',lw.outputs[1],.6),c,hx('#ffd98a'))); return w.m
PRL=pearl_mat()
def pearls(pts,T,seed,r=.00175,sink=.30):
    q=np.random.RandomState(seed); bpy.ops.mesh.primitive_uv_sphere_add(segments=44,ring_count=26,radius=1); b=bpy.context.object; b.data.materials.append(PRL); bpy.ops.object.shade_smooth(); eg=np.zeros((0,4)); O=[]
    for x,y in pts:
        R=r*q.uniform(.86,1.10); z=bed(T,x,y,2)+R*(1-sink)
        if len(eg): d2=((eg[:,:2]-[x,y])**2).sum(1); s=(R+eg[:,3])*.98; z=max(z,np.where(d2<s*s,eg[:,2]+np.sqrt(np.maximum(s*s-d2,0)),-1).max())
        eg=np.concatenate([eg,[[x,y,z,R]]]); o=bpy.data.objects.new('pearl',b.data); o.location=(x,y,z); o.scale=(R*1.02,R*1.02,R*.97); o.rotation_euler=q.uniform(0,6,3); sc.collection.objects.link(o); O.append(o)
    bpy.data.objects.remove(b); return O
# ---- herb oil: flat green lenses that sit on the sauce
def hoil_mat():
    w=Mt('hoil',Subsurface_Weight=.35,Subsurface_Scale=.0012,Subsurface_Radius=(.4,1,.1),Transmission_Weight=.35,Roughness=.03,IOR=1.46,Coat_Weight=1.,Coat_Roughness=.02); w.set('Base Color',w.ramp(w.noise(300,3,.5),[(.3,'#3d6a0c'),(.7,'#5f8f16')])); return w.m
HOL=hoil_mat()
def hoil(L,T):
    O=[]
    for i,(x,y,r) in enumerate(L): n,m=72,26; a=np.linspace(0,2*np.pi,n,endpoint=False)[:,None]*np.ones((1,m)); t=np.linspace(1.03,0,m)[None]*np.ones((n,1)); R=r*(1+.045*n3(np.dstack([np.cos(a),np.sin(a),0*a]),1.3,i+3)); h=np.where(t<=1,min(.00055,r*.24)*np.sqrt(np.clip(1-t**2,0,1)),-(t-1)*.006); X,Y=x+t*R*np.cos(a),y+t*R*np.sin(a); z0=np.median([bed(T,x+r*.5*math.cos(k),y+r*.5*math.sin(k),1) for k in range(6)]); O.append(mesh('hoil',np.dstack([X,Y,z0+h-.00006]),grid(n,m,True),HOL))
    return O
SMK=Mt('smoke',Roughness=.20,IOR=1.54,Transmission_Weight=.45,Subsurface_Weight=.25,Subsurface_Scale=.0006); SMK.set('Base Color',SMK.ramp(SMK.at('tone'),[(0,'#5c4230'),(.45,'#a07c58'),(1,'#e6d3b4')])); SMK=SMK.m
def smoked(pts,T,seed,lo=.0006,hi=.0017):
    q=np.random.RandomState(seed); K=[]
    for s in range(8): r=np.random.RandomState(s+20); b=r.uniform(.5,1); V=np.array([[x+r.normal()*.14,y*b+r.normal()*.14,z*.12+r.normal()*.03+.10*x*y] for z in(-1,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]); K.append((V,np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])))
    P=np.array([(x,y,bed(T,x,y,2)) for x,y in pts]); sc_=q.uniform(lo,hi,len(P))*.62; P[:,2]+=sc_*.22; m=many('smoked',K,P,frames(np.tile([0,0,1.],(len(P),1)),q,.5),sc_,SMK); [setattr(p,'use_smooth',False) for p in m.data.polygons]; return m
# ---- lobster tail, out of its shell: white meat under a freckled coral skin, the fan still on
def lob_mat():
    w=Mt('lobster',Subsurface_Weight=1.,Subsurface_Scale=.0036,Subsurface_Radius=(1.,.50,.36),IOR=1.40,Coat_Roughness=.08,Coat_IOR=1.36); rd=w.at('red'); se=w.at('sear'); sh=w.at('shell'); ch=w.at('char')
    c=w.ramp(w.noise(110,5,.6),[(.3,'#e8bd94'),(.55,'#f2d2b0'),(.78,'#f8e2c8')]); c=w.mix(w.rng(w.noise(700,3,.6,0,(.12,1,1)),0,.35,.50,.72),c,hx('#fff0dc')); r=w.ramp(w.noise(300,6,.70),[(.28,'#a8240a'),(.48,'#cc3f12'),(.66,'#e2652a'),(.82,'#f0935a')]); k=w.ma('ADD',rd,w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(520,5,.70),.5),.95)); c=w.mix(w.rng(k,0,.96,.34,.66),c,r); c=w.mix(w.rng(w.noise(1000,3,.7),0,.45,.62,.72),c,hx('#b8300e')); c=w.mix(se,c,w.ramp(w.noise(600,4,.65),[(.3,'#8a4418'),(.6,'#c4752c'),(.8,'#dd9a4c')])); c=w.mix(sh,c,w.ramp(w.noise(240,5,.64,0,(.4,1,1)),[(.28,'#6e1206'),(.48,'#a82a0e'),(.68,'#cc4a1c'),(.85,'#e67a40')])); c=w.mix(ch,c,w.ramp(w.noise(520,5,.66),[(.3,'#140a05'),(.6,'#4a200e'),(.82,'#8a4a22')])); w.set('Base Color',c)
    w.set('Subsurface Weight',w.rng(sh,1.,.30)); w.set('Roughness',w.mix(sh,w.rng(w.noise(240,5,.65),.16,.40),w.rng(w.noise(300,5,.65),.18,.44))); w.set('Coat Weight',w.rng(w.noise(80,4,.6),.35,1.,.38,.60)); w.set('Normal',w.bump(w.noise(1200,4,.62),.20,.00018,w.bump(w.noise(360,4,.6,0,(.35,1,1)),.18,.00035))); return w.m
LOB=lob_mat()
def lobster(L_=.080,seed=4,bend=.80):
    """lies along x, tail fan at +x, back up"""
    q=np.random.RandomState(seed); nu,nv=1300,420; u=np.linspace(0,1,nu)[:,None]*np.ones((1,nv)); a=np.linspace(0,2*np.pi,nv,endpoint=False)[None]*np.ones((nu,1)); ca,sa=np.cos(a),np.sin(a); C=np.dstack([u*5,ca,sa]); tip=np.sqrt(np.clip(1-(1-np.clip(u/.085,0,1))**2,0,1)); th=tip*(1-.20*u-.34*ss(u,.55,1.)); wy=.0178*th*(1+.05*n3(C*[1,0,0],1.,seed)); hz=.0168*th*(1+.05*n3(C*[1,0,0],1.3,seed+1))
    seg=5.6; sg=u*seg+.10*np.abs(ca)+.05*n3(C,1.1,seed+2); fs=sg%1.; step=ss(fs,0,.80)*(1-ss(fs,.88,1.)); up=ss(sa,-.35,.35); sw=1+.15*(step-.45)*ss(u,.07,.15)*(.45+.55*up)*(1-ss(u,.86,.95)); y=wy*np.sign(ca)*np.abs(ca)**.90*sw; z=hz*np.sign(sa)*np.abs(sa)**.94*sw; z=np.where(z<0,z*.60,z)
    ph=bend*(u-.45); R0=L_/bend; cx=R0*np.sin(ph); cy=R0*(1-np.cos(ph)); arch=.0028*np.sin(np.pi*np.clip(u*1.05,0,1)); X=cx-y*np.sin(ph); Y=cy+y*np.cos(ph); P=np.dstack([X,Y,z+arch]); gu,gv=np.gradient(P,axis=0),np.gradient(P,axis=1); N=np.cross(gu,gv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12; N*=np.sign((N*(P-P.mean(1,keepdims=True))).sum())
    b=np.arctan2(ca,sa); b_=b # 0 along the back
    slit=np.exp(-((b-.06*n3(C*[2,0,0],1,seed+3))/.085)**2)*ss(u,.05,.13)*(1-ss(u,.66,.80)); lip=np.exp(-((np.abs(b)-.20)/.085)**2)*ss(u,.05,.13)*(1-ss(u,.66,.80)); shell=ss(u+.030*np.cos(b_*1.0)*0+.016*n3(C*[0,1,1],1.6,seed+4),.915,.945)*1.; fib=n3(np.dstack([P[...,0]*.18,P[...,1],P[...,2]]),700,seed+5)
    D=-.0026*slit*(1+.3*n3(P,240,seed+6))+.0007*lip*(1+.8*n3(P,300,seed+7))+.00030*fbm(P,240,4,seed+8)*(1-.6*shell)+.0007*n3(P,95,seed+9)*(1-shell)+.00007*fib*(1-shell)+.0004*shell+.00016*n3(P,900,seed+10)*(1-shell); P=P+N*D[...,None]
    edge=np.exp(-((fs-.86)/.085)**2)*1.1+np.exp(-(fs/.07)**2)*.4; pat=ss(n3(P,120,seed+11),-.35,.45); red=np.clip((.20+.80*edge)*ss(sa,-.75,.25)*(.55+.45*pat)+.55*ss(sa,-.1,.75)*(.45+.55*pat)+.60*ss(u,.62,.90)*ss(sa,-.6,.2)-.80*slit-.22*lip,0,1)*ss(u,.02,.09); o=mesh('lobster',P,grid(nu,nv),LOB,dict(red=red,sear=0*u,shell=shell,char=0*u))
    close(o,nu,nv,True); e=np.array([R0*math.sin(bend*.55),R0*(1-math.cos(bend*.55)),.0050]); t=np.array([math.cos(bend*.55),math.sin(bend*.55),.16]); t/=np.linalg.norm(t); B1=np.array([-t[1],t[0],0]); B1/=np.linalg.norm(B1); O1=np.cross(t,B1); O1=O1 if O1[2]>0 else -O1
    for j,(sp,ln,wd,lf) in enumerate(((.02,.0270,.0160,.12),(.44,.0305,.0190,.08),(-.44,.0305,.0190,.07),(.92,.0285,.0185,.03),(-.92,.0285,.0185,.03))):
        m,n=150,70; s=np.linspace(0,1,m)[:,None]*np.ones((1,n)); v=np.linspace(-1,1,n)[None]*np.ones((m,1)); ln*=q.uniform(.94,1.06); w_=wd*.5*(np.clip(s/.60,0,1)**.55*np.sqrt(np.clip(1-np.clip((s-.70)/.30,0,1)**2.6,0,1))); w_=w_*(1+.05*np.sin(s*40+j)*ss(s,.8,.95)); sp+=q.uniform(-.05,.05); dr=t*math.cos(sp)+B1*math.sin(sp); sd=np.cross(O1,dr); sd/=np.linalg.norm(sd); G=np.dstack([s*6,v*2,0*s+j]); rib=.00012*np.cos(v*22)*ss(s,.15,.5)+.00075*np.exp(-(v/.13)**2)*(1-.5*s)+.00018*n3(G,1.6,seed+j); lift=lf*ln*s+.16*ln*s*s-.0012*np.abs(v)**2*s+rib+.0008*(j==0)-.0004*j; Q=e[None,None]-dr*.0060+dr[None,None]*(s*ln)[...,None]+sd[None,None]*(v*w_)[...,None]+O1[None,None]*lift[...,None]; f=mesh('fan',Q,grid(m,n),FANM,dict(rib=np.clip(np.exp(-(v/.09)**2)*.75+.45*(np.cos(v*22)>.7)*ss(s,.15,.5)+.55*ss(s,.90,1),0,1))); md=f.modifiers.new('s','SOLIDIFY'); md.thickness=.00055; md.offset=0; f.parent=o
    return o
def lobtail():
    o=lobster(); o.matrix_world=Matrix.Translation((.0060,.0040,.05))@Matrix.Rotation(-.62,4,'Z')@Matrix.Rotation(-.06,4,'X'); bpy.context.view_layer.update(); W=np.concatenate([world(b)[0] for b in group(o)]); o.location.z-=np.percentile(W[:,2],.6)-Z; bpy.context.view_layer.update(); return [o],[o]
def sauce3(k,A):
    if k=='pea': return puree(A,ZP,-.013,-.010,.0385,.0034,sauce_mat('pea'),7,(-.016,.004,.030,3.7,5.3,.0095),1.04,.3,.7)[0]
    M=sauce_mat('butter') if k=='butter' else cream('saffron',('#dd9a18','#e8ac2a','#f0bf48'),'#e6a21a',('#a8320a',1700,.85,.745)); return thin(A,ZP,blob(-.010,-.009,.044,15,.14,1.08,.4),.0015,.0009,.0016,M,2)[0]
# ---- cooking: the same piece of food, treated differently
def rd(o,k): n=len(o.data.vertices); v=np.zeros(n,np.float32); o.data.attributes[k].data.foreach_get('value',v); return v
def wr(o,k,v):
    if k not in o.data.attributes: o.data.attributes.new(k,'FLOAT','POINT')
    o.data.attributes[k].data.foreach_set('value',np.clip(np.asarray(v,np.float32),0,10)); o.data.update_tag()
