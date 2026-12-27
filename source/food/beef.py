'''roast fillet: wet torn grain on the cut face, a thin char, slices that lean on each other'''
from scal import *
def beef_mat():
    w=Mt('beef',Subsurface_Weight=.6,Subsurface_Scale=.0022,Subsurface_Radius=(1.,.42,.29),IOR=1.40,Coat_Roughness=.09,Coat_IOR=1.36); e=w.at('edge'); cr=w.at('crust'); hh=w.at('hh'); gp=w.at('gap'); ft=w.at('fat'); jl=w.at('jus')
    e2=w.ma('ADD',e,w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(150,5,.62),.5),.0042)); c=w.ramp(w.ma('MULTIPLY',e2,80.),[(0,'#46291c'),(.07,'#6d4c3d'),(.17,'#8c6b5c'),(.30,'#a47b6e'),(.46,'#b37d70'),(.66,'#ae6657'),(1,'#a34a3f')])
    c=w.mix(w.ma('MULTIPLY',hh,.30),c,w.mix(1.,c,hx('#d0a8a0'),'MULTIPLY')); c=w.mix(w.rng(w.noise(70,5,.62),0,.45,.45,.75),c,hx('#c8817a')); c=w.mix(w.ma('MULTIPLY',gp,.22),c,w.mix(1.,c,hx('#8a5650'),'MULTIPLY')); c=w.mix(w.rng(w.noise(900,3,.6,0,(1,.16,1)),0,.42,.52,.74),c,hx('#d9b3a8')); c=w.mix(w.ma('MULTIPLY',ft,.34),c,hx('#e6c9b2'))
    k=w.ramp(w.ma('ADD',w.ma('MULTIPLY',hh,.35),w.ma('MULTIPLY',w.noise(360,6,.68),.65)),[(.28,'#0f0704'),(.42,'#26130a'),(.56,'#472613'),(.70,'#6d4122'),(.86,'#8f5f36')]); c=w.mix(cr,c,k); jc=w.mix(1.,c,hx('#5a2412'),'MULTIPLY'); w.set('Base Color',w.mix(w.ma('MULTIPLY',jl,.66),c,w.mix(.30,jc,hx('#2a0d06'))))
    ro=w.mix(cr,w.rng(w.noise(330,5,.65),.16,.44),w.rng(w.noise(500,4,.6),.30,.60)); w.set('Roughness',w.mix(jl,ro,hx('#101010'))); w.set('Subsurface Weight',w.rng(cr,.6,.05)); ct=w.mix(cr,w.rng(w.noise(120,5,.65),.25,1.,.36,.58),w.rng(w.noise(90,5,.65),.0,.55,.42,.68)); w.set('Coat Weight',w.mix(jl,ct,hx('#ffffff')))
    nb=w.bump(w.noise(1800,4,.65),.28,.00018); w.set('Normal',w.bump(w.noise(600,4,.6,0,(1,.35,1)),.28,.00030,nb)); return w.m
BF=beef_mat()
def outline(th,seed):
    """one loin: every slice shares its silhouette, a little changed each time"""
    ci=np.dstack([np.cos(th),np.sin(th),0*th]); R1,R2=.0262,.0208; el=1/np.sqrt((np.cos(th)/R1)**2+(np.sin(th)/R2)**2); d=(th-2.15+np.pi)%(2*np.pi)-np.pi; return el*(1+.085*n3(ci,1.0,77)+.050*n3(ci,2.0,78)+.055*n3(ci,1.4,seed)+.022*n3(ci,4.5,seed+1)-.095*np.exp(-(d/.13)**2))
def slab(H,seed,heel=False):
    nu=1500; R=.0235; rb=.0009 if not heel else .0040; r,z,nr,nz=profile(R,H,rb,rb,(150 if not heel else 60,22 if not heel else 70,80 if not heel else 230,22 if not heel else 90,500 if not heel else 330)); nv=len(r); th=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); c,s=np.cos(th),np.sin(th); rs=np.random.RandomState(seed); ro=outline(th[:,:1],seed); lob=1+(ro/R-1)*ss(r/R,0,.7); rr=r*lob; one=np.ones_like(c); P=np.dstack([rr*c,rr*s,z*one]); N=np.dstack([nr*c,nr*s,nz*one]); face=np.abs(nz)**3*one; side=1-face; ed=ro-rr
    if heel: ed=np.minimum(ed,np.minimum(P[...,2],H-P[...,2])); cr=one.copy()
    else: cr=1-ss(ed+.0010*fbm(P,330,4,seed+1,.65),.00015,.0011)
    # muscle bundles: polygons stretched by the angle of the cut, each one tilted its own way
    fa=.5+.12*seed; ca,sa=math.cos(fa),math.sin(fa); q=P[...,:2]+.0011*np.dstack([n3(P,190,seed+3),n3(P,190,seed+4)])+.0030*np.dstack([n3(P,55,seed+5),n3(P,55,seed+6)]); U,W=q[...,0]*ca+q[...,1]*sa,-q[...,0]*sa+q[...,1]*ca; st=.30; nn=5200; pt=rs.uniform(-.031,.031,(nn,2))*[st,1]; d1,e1,ci=cells(np.stack([U*st,W],-1).reshape(-1,2),pt); e1=e1.reshape(nu,nv); hh=rs.rand(nn)[ci].reshape(nu,nv); tl=rs.normal(0,1,(nn,2))[ci].reshape(nu,nv,2); lu=U*st-pt[ci,0].reshape(nu,nv); lw=W-pt[ci,1].reshape(nu,nv); gap=1-ss(e1,.00002,.00030)
    # and coarse tears where the grain pulled apart
    sw=(W/.0031+1.9*n3(P,62,seed+7)+.60*n3(P,170,seed+8)+.25*n3(P,480,seed+21))%1.; tear=ss(sw,0,.86)-ss(sw,.90,1.); tm=ss(n3(P,75,seed+9),-.15,.45); vein=1-ss(np.abs(n3(P+[.013*seed,0,0]+.003*np.dstack([n3(P,80,5),n3(P,80,6),0*c]),70,31)),.0,.030); fat=vein*ss(n3(P,95,33),.30,.55)*face*(1-cr)*(0 if heel else 1)
    fd=.00010*(hh-.5)+np.clip(.20*(tl[...,0]*lu/st+tl[...,1]*lw),-.0003,.0003)-.00009*gap+.00075*tm*(tear-.5)+.00010*fbm(P,700,3,seed+10)+.00065*n3(P,58,seed+11)+.0003*n3(P,120,seed+12)-.00025*fat
    ax_=np.dstack([np.where(face>.5,P[...,0]*.35,c*R),np.where(face>.5,P[...,1],s*R),P[...,2]*.16]); cd=.00055*fbm(P,210,5,seed+13,.6)+.00022*np.abs(n3(ax_,900,seed+14))-.00040*ss(n3(ax_,330,seed+15),.30,.7)+.0007*n3(P,60,seed+16); D=face*(1-cr if not heel else 0)*fd+(cr if not heel else 1)*cd
    P=P+N*D[...,None]; P[...,2]+=(.0010*n3(P*[1,1,0],38,seed+17)+(.0011*(rr/R)**2*n3(np.dstack([c,s,0*c]),1.3,seed+18)))*(0 if heel else 1); hhc=np.where(cr>.5,np.clip(.5+.8*fbm(P,260,4,seed+19),0,1),hh)
    o=mesh('beef',P,grid(nu,nv,True),BF,dict(edge=ed,crust=cr,hh=hhc,gap=gap*face*(1-cr),fat=fat,jus=0*ed)); o['nv']=nv; Vf,Nf=P.reshape(-1,3),N.reshape(-1,3); ar=np.maximum(rr.ravel(),1e-5)
    wt=(cr*np.where(face>.5,.6,1)).ravel()*ar*(.1+ss(fbm(P,120,3,seed+20),-.2,.4)).ravel(); wt/=wt.sum(); kids=[]
    n=520 if heel else 200; i=rs.choice(len(wt),n,p=wt); sc_=rs.uniform(.00016,.00060,n)**1.; kids.append(many('pepper',CB,Vf[i]+Nf[i]*(sc_*.25)[:,None],frames(Nf[i],rs,1),sc_,PEP))
    wt=((face*(1-cr)).ravel()*ar*(Nf[:,2]>0))+1e-12; wt/=wt.sum(); n=60 if not heel else 1; i=rs.choice(len(wt),n,p=wt); sc_=rs.uniform(.00010,.00036,n); kids.append(many('pepper',CB,Vf[i]+Nf[i]*(sc_*.3)[:,None],frames(Nf[i],rs,1),sc_,PEP))
    for k in kids: k.parent=o
    return o
def pep_mat():
    w=Mt('pepper',Roughness=.5,Coat_Weight=.25,Coat_Roughness=.2); w.set('Base Color',w.ramp(w.at('tone'),[(0,'#0d0906'),(.55,'#21160e'),(.8,'#4a3622'),(1,'#a58a62')])); return w.m
PEP=pep_mat(); SALT=Mt('salt',Roughness=.12,IOR=1.54,Transmission_Weight=.75,Subsurface_Weight=.2,Base_Color=hx('#ffffff')).m
def flakes(o,n,seed,T=None,lo=.0004,hi=.0011):
    """flaky sea salt on whatever faces up"""
    rs=np.random.RandomState(seed); W,N=world(o); k=np.flatnonzero(N[:,2]>.35); i=rs.choice(k,n); K=[]
    for s in range(6): q=np.random.RandomState(s); a,b=1,q.uniform(.5,1); V=np.array([[x*a+q.normal()*.12,y*b+q.normal()*.12,z*.13+q.normal()*.03] for z in(-1,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]); K.append((V,np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])))
    m=many('salt',K,W[i]+N[i]*.0001,frames(N[i],rs,.5),rs.uniform(lo,hi,n)*.6,SALT); [setattr(p,'use_smooth',False) for p in m.data.polygons]; return m
def fan(z0=.0002,az=-.52,start=(-.030,.0125),n=5,seed=11):
    """the heel, then each slice eased down until it touches its neighbour"""
    from mathutils import Matrix
    O=[]; h=slab(.0215,3,True); h.matrix_world=Matrix.Translation((start[0],start[1],z0))@Matrix.Rotation(.2,4,'Z')@Matrix.Rotation(-.10,4,'Y'); bpy.context.view_layer.update(); W=world(h)[0]; h.location.z-=W[:,2].min()-z0; bpy.context.view_layer.update(); O.append(h); T=topmap([world(h)[0]]); rs=np.random.RandomState(seed); d=.012
    for i in range(n):
        o=slab(rs.uniform(.0072,.0100),seed+i*5); V=np.zeros(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3)[::3]; t=1.13-.085*i+rs.uniform(-.03,.03); a=az-.07*i+rs.uniform(-.05,.05); M=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(t,3,'Y')@Matrix.Rotation(1.35+rs.uniform(-.12,.12),3,'Z')@Matrix.Rotation(-t*0,3,'Z'); Q=V@np.array(M).T; zb=Q[:,2].min(); lat=rs.uniform(-.0018,.0018)
        while True:
            x=start[0]+math.cos(az)*d-math.sin(az)*lat; y=start[1]+math.sin(az)*d+math.cos(az)*lat; p=Q+[x,y,z0-.0003-zb]; I=np.clip(((p[:,:2]+.075)/.15*900).astype(int),0,899); tt=T[I[:,0],I[:,1]]; k=tt>0; 
            if not k.any() or np.percentile((tt-p[:,2])[k],99.0)<.0007 or d>.09: break
            d+=.0004
        m=M.to_4x4(); m.translation=(x,y,z0-.0003-zb); o.matrix_world=m; bpy.context.view_layer.update(); O.append(o); T=np.maximum(T,topmap([world(o)[0]])); d+=.0050
    return O,T
def glaze(O,az=-.52,seed=2):
    """jus spooned along the top edges: it slides down each face in uneven fingers"""
    b=np.array([-math.sin(az),math.cos(az)]); rs=np.random.RandomState(seed)
    for j,o in enumerate(O):
        me=o.data; W,N=world(o); lat=W[:,:2]@b; lo,hi=lat.min(),lat.max(); bi=np.clip(((lat-lo)/(hi-lo+1e-9)*199).astype(int),0,199); zt=np.full(200,-1.); np.maximum.at(zt,bi,W[:,2]); zt=np.convolve(np.pad(zt,6,'edge'),np.ones(13)/13,'valid'); dn=zt[bi]-W[:,2]; u=(lat-(lo+hi)/2)/((hi-lo)/2); L=np.stack([lat,0*lat+j*.013,0*lat],-1); f=n3(L,150,seed+3); ln=(.0016+.0110*np.clip(f-.16,0,1)*(1+rs.uniform(-.3,.6)))*ss(1-np.abs(u-.05),.12,.55); q=ss(ln-dn+.0011*fbm(W,260,4,seed),-.0010,.0009)
        if j==0: q=ss(n3(W,60,seed+5)+.5*ss(W[:,2],.012,.021)-.25,0,.12)*ss(W[:,2],.006,.016)
        a=me.attributes['jus']; a.data.foreach_set('value',q.astype(np.float32)); n=len(me.vertices); V=np.zeros(n*3,np.float32); me.vertices.foreach_get('co',V); Nl=np.zeros(n*3,np.float32); me.vertices.foreach_get('normal',Nl); V=V.reshape(-1,3)+Nl.reshape(-1,3)*(q*.00012)[:,None]; me.vertices.foreach_set('co',V.ravel()); me.update()
