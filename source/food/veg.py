'''asparagus, halved roast carrots, rosemary'''
from herbs import *
def close(o,nu,nv,ends=True):
    """stitch an open tube grid round and cap both ends"""
    me=o.data; idx=np.arange(nu*nv).reshape(nu,nv); bm=__import__('bmesh').new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); v=bm.verts
    for i in range(nu-1): bm.faces.new([v[int(k)] for k in(idx[i,-1],idx[i+1,-1],idx[i+1,0],idx[i,0])])
    if ends: bm.faces.new([v[int(k)] for k in idx[0][::-1]]); bm.faces.new([v[int(k)] for k in idx[-1]])
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
def spear_mat():
    w=Mt('spear',Subsurface_Weight=.55,Subsurface_Scale=.0014,Subsurface_Radius=(.55,1,.22),Coat_Roughness=.12,IOR=1.42); t=w.at('t'); br=w.at('bract'); ch=w.at('char'); cu=w.at('cut')
    c=w.ramp(w.ma('ADD',t,w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(150,5,.6),.5),.30)),[(0,'#aeb676'),(.10,'#83954c'),(.32,'#5d7633'),(.70,'#4a662a'),(1,'#53652f')]); c=w.mix(.55,c,w.ramp(w.noise(560,5,.62,0,(.06,1,1)),[(.32,'#8f9c5e'),(.62,'#ffffff')]),'MULTIPLY')
    b=w.ramp(w.ma('ADD',br,w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(420,4,.6),.5),.5)),[(0,'#5f7d30'),(.35,'#6b7a38'),(.62,'#6a5b48'),(1,'#4d3a40')]); c=w.mix(w.ma('GREATER_THAN',br,.001),c,b); c=w.mix(cu,c,w.ramp(w.noise(700,4,.6),[(.35,'#a9b46b'),(.65,'#d3d39a')])); c=w.mix(ch,c,w.ramp(w.noise(500,4),[(.3,'#1e130a'),(.7,'#4a3118')])); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(260,5,.65),.22,.50)); w.set('Coat Weight',w.rng(w.noise(80,4,.6),.05,.75,.4,.62)); w.set('Normal',w.bump(w.noise(700,4,.62,0,(.06,1,1)),.40,.00035)); return w.m
SPM=spear_mat()
def spear(L_,R_,seed):
    """lies along x, tip at +x. blanched, then seared, cut on the bias"""
    q=np.random.RandomState(seed); nu,nv=560,132; u=np.linspace(0,1,nu)[:,None]*np.ones((1,nv)); a=np.linspace(0,2*np.pi,nv,endpoint=False)[None]*np.ones((nu,1)); K=np.dstack([u*L_*55,np.cos(a),np.sin(a)]); env=(1-.10*u)*(1+.10*ss(u,.70,.80)-.02)*(1-ss(u,.80,1.)**1.35*.93); rad=R_*env*(1+.045*n3(K,.8,seed)+.02*n3(K,2.2,seed+1)-.022*np.abs(np.sin(a*4.5+u*2))**3); by,bz=q.uniform(-.0035,.0035),q.uniform(-.0008,.0010); cy=by*np.sin(np.pi*u)+.0009*np.sin(u*9+seed); cz=bz*np.sin(np.pi*u*1.1); x=u*L_-L_/2; bias=.0040*(1-ss(u,0,.09)); x=x+bias*np.cos(a-.8)*rad/R_*1.0
    P=np.dstack([x,cy+rad*np.cos(a),cz+rad*np.sin(a)]); char=ss(fbm(K*[.6,1,1],1.6,4,seed+3)+.42*ss(np.sin(a-1.),.35,1)+.06,.16,.60)*.92*ss(u,.03,.10); o=mesh('spear',P,grid(nu,nv),SPM,dict(t=u,bract=0*u,char=char,cut=1-ss(u,.0,.0022))); close(o,nu,nv); C=[]
    def bract(u0,a0,sl,sw,lift,tone):
        m,n=40,25; s=np.linspace(0,1,m)[:,None]*np.ones((1,n)); t=np.linspace(-1,1,n)[None]*np.ones((m,1)); wd=sw*(1-s**1.55)**.85*(.80+.5*s*(1-s)); uu=u0+s*sl/L_; r0=np.interp(uu,u[:,0],rad.mean(1),right=R_*.05); r0=np.where(uu>1,R_*.05*np.clip(1-(uu-1)*20,0,1),r0); aa=a0+t*wd/np.maximum(r0,R_*.42); th=.00050*(1-s)**.7*(1-t*t)**.6+.00010; rr=r0+th+lift*s**2.2; Q=np.dstack([uu*L_-L_/2,np.interp(uu,u[:,0],cy[:,0])+rr*np.cos(aa),np.interp(uu,u[:,0],cz[:,0])+rr*np.sin(aa)]); Q+=.00012*n3(Q,700,seed)[...,None]; c=mesh('bract',Q,grid(m,n),SPM,dict(t=np.clip(uu,0,1),bract=np.clip(.12+tone*(.35+.65*s)+.30*np.abs(t)**3,.01,1),char=np.clip(ss(fbm(np.dstack([uu*L_*55,np.cos(aa),np.sin(aa)]),1.8,3,seed+4)+.30*ss(np.sin(aa-1.),.2,1)+.22*s,.16,.56),0,.92),cut=0*s)); C.append(c)
    g=2.399
    for i in range(5): bract(.10+.125*i+q.uniform(-.02,.02),i*g+q.uniform(-.3,.3)+seed,q.uniform(.0075,.0100),q.uniform(.0026,.0034),.00005,q.uniform(.45,.9))
    for i in range(30): f=i/29; bract(.715+.235*f**.92,i*g+seed+q.uniform(-.12,.12),.0098*(1-.55*f)*q.uniform(.9,1.1),.0030*(1-.50*f),.00022*(1-f)+.00003,q.uniform(.25,.75))
    for c in C: c.parent=o
    return o
def carrot_mat():
    w=Mt('carrot',Subsurface_Weight=.6,Subsurface_Scale=.0013,Subsurface_Radius=(1,.50,.14),Coat_Roughness=.10,IOR=1.42); f=w.at('face'); co=w.at('core'); ch=w.at('char'); g=w.at('green')
    sk=w.ramp(w.noise(150,5,.6,0,(.2,1,1)),[(.3,'#a33f0b'),(.55,'#c0560f'),(.8,'#d2741f')]); fc=w.ramp(w.ma('ADD',co,w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(420,5,.6,0,(.16,1,1)),.5),.16)),[(0,'#b9500d'),(.42,'#c65f12'),(.52,'#cf7a26'),(.60,'#c96a18'),(1,'#cc7420')]); c=w.mix(f,sk,fc); c=w.mix(w.rng(w.noise(75,5,.62),0,.55,.45,.72),c,hx('#a8480c')); c=w.mix(g,c,hx('#7f8a35')); c=w.mix(ch,c,w.ramp(w.noise(520,4,.6),[(.3,'#200e06'),(.7,'#6a3210')])); w.set('Base Color',c); w.set('Subsurface Weight',w.rng(ch,.6,.03)); w.set('Roughness',w.rng(w.noise(300,5,.65),.24,.52)); w.set('Coat Weight',w.rng(w.noise(110,4,.6),.05,.80,.42,.62)); w.set('Normal',w.bump(w.noise(900,5,.65,0,(.45,1,1)),.30,.00026)); return w.m
CTM=carrot_mat()
def half(L_,R_,seed):
    """a slim carrot split lengthwise and roasted cut side down; lies along x, cut face up"""
    q=np.random.RandomState(seed); nu,nv=720,260; u=np.linspace(0,1,nu)[:,None]*np.ones((1,nv)); k=np.linspace(0,1,nv)[None]*np.ones((nu,1)); taper=np.sqrt(np.clip(1-(1-np.clip(u/.05,0,1))**2,0,1))*(1-.40*u**.9)*(1-.52*u**2.6)*np.sqrt(np.clip((1-u)/.010,0,1)); K1=np.dstack([u*4,0*u,0*u]); rad=R_*taper*(1+.05*n3(K1*3,1,seed)+.028*n3(K1*9,1,seed+9)); cut=.52 # first half of k is the round back, the rest the cut face
    back=k<cut; a=np.pi+np.pi*np.clip(k/cut,0,1); v=np.clip((k-cut)/(1-cut),0,1)*2-1; y=np.where(back,np.cos(a),-v*-1.); y=np.where(back,np.cos(a),1-(v+1)); z=np.where(back,np.sin(a)*.94,0); f=(~back).astype(float); G=np.dstack([u*L_*70,y,z*1.0]); r2=rad*(1+.05*n3(G,1.1,seed+2)*(1-f))
    cre=0
    for i in range(20): u0=q.uniform(.04,.9); a0=q.uniform(np.pi,2*np.pi); w_=q.uniform(.3,.9); cre=np.maximum(cre,np.exp(-((u-u0+.003*np.sin(a*3+i))*L_/.00030)**2)*np.exp(-((a-a0)/w_)**4)*q.uniform(.4,1))
    ey=np.abs(y); core=ss(.40-ey+.05*n3(G*[.3,1,1],2,seed+3),-.05,.06)*ss(u,.03,.10); dome=f*(.10*R_*np.sqrt(np.clip(1-ey**2,0,1))+.030*R_*(1-ey**2)*0-.00055*ss(1-ey,.0,.5)+.00030*core*0+.00020*fbm(G*[.25,3,1],2.2,3,seed+5)-.00012*np.exp(-((ey-.40)/.035)**2)*ss(u,.05,.1)) # the face dries and sinks a little in the oven
    cy=q.uniform(-.0045,.0045)*np.sin(np.pi*u)+.0008*np.sin(u*11+seed); cz=q.uniform(0,.0012)*np.sin(np.pi*u); X=u*L_-L_/2; P=np.dstack([X,cy+r2*y,cz+r2*z*(1-f)+dome-(1-f)*.00028*cre+.00010*n3(G,9,seed+6)*(1-f)]); edge=ss(ey,.80,1.)*f; ch=np.clip(ss(1.5*fbm(G*[.45,.9,1],1.1,5,seed+7,.62)+.95*edge+.55*ss(u,.78,1)+.10*f,.20,.95)*.95+.35*cre*(1-f),0,.95)*ss(u,.02,.06); o=mesh('carrot',P,grid(nu,nv),CTM,dict(face=f,core=core*f,char=ch,green=(1-ss(u,.015,.055))*.8)); close(o,nu,nv,False)
    for i in range(q.randint(3,5)):
        yy=q.uniform(-.45,.45)*R_*.7; ln=q.uniform(.0025,.0065); s=tube([(-L_/2+.0012,yy,-.0010),(-L_/2-ln*.5,yy*1.1,-.0008+q.uniform(-.0004,.0008)),(-L_/2-ln,yy*1.35,-.0004+q.uniform(-.0008,.0014))],[.00095,.00085,.00075],STG,lump=.05); s.parent=o
    return o
def lay(o,T,x,y,az,Lh,roll=0.,z=.02):
    """rest something long across the plate: it tips until it touches at two places"""
    from mathutils import Matrix
    V0=np.zeros(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',V0); V0=V0.reshape(-1,3)[::3]; best=None
    for t in np.arange(-.30,.301,.02):
        M=Matrix.Rotation(az,3,'Z')@Matrix.Rotation(t,3,'Y')@Matrix.Rotation(roll,3,'X'); Q=V0@np.array(M).T+[x,y,0]; i=np.clip(((Q[:,0]+.075)/.15*900).astype(int),0,899); j=np.clip(((Q[:,1]+.075)/.15*900).astype(int),0,899); ok=(np.abs(Q[:,:2])<.0745).all(1); h=np.where(ok,np.maximum(T[i,j],0),0); z=np.percentile(h-Q[:,2],99.6); c=z # height of the middle
        if best is None or c<best[0]: best=(c,M,z)
    m=best[1].to_4x4(); m.translation=(x,y,best[2]-.0003); o.matrix_world=m; bpy.context.view_layer.update(); return np.maximum(T,topmap([world(o)[0]]))
def rosemary(p0,p1,T,seed=1,n=92):
    q=np.random.RandomState(seed); p0,p1=np.array(p0,float),np.array(p1,float); d=p1-p0; az=math.atan2(d[1],d[0]); L_=np.linalg.norm(d); m=11; tt=np.linspace(0,1,m); X=p0+d*tt[:,None]+np.stack([-d[1]*.07*np.sin(tt*3.0),d[0]*.07*np.sin(tt*3.0)],-1); hz=np.array([bed(T,a,b,4) for a,b in X])+.0010; hull=np.array([max([hz[i]]+[hz[a]+(hz[b]-hz[a])*(tt[i]-tt[a])/(tt[b]-tt[a]) for a in range(i) for b in range(i+1,m)]) for i in range(m)]); C=CubicSpline(tt,np.column_stack([X,hull])); tube(C(tt),[.0009,.0007,.0005],STW,lump=.06); O=[]
    for i in range(n):
        t=.03+.97*(i/(n-1)); p=C(min(t,1)); sd=(i%6)*1.047+(i//6)*.52+q.uniform(-.25,.25); ly,lz=math.cos(sd),math.sin(sd); young=ss(t,.72,1.); ln=q.uniform(.0105,.0165)*(1-.45*young); op=q.uniform(.45,.95)*(1-.55*young); b=blade(tuple(p+[0,0,lz*.0004]),az+ly*op,ln,q.uniform(.00125,.0017),ROS,lz*op*.75+.05,q.uniform(-.5,.10),-.55,q.uniform(-.6,.6),seed*7+i,(.30,.55,.55),yaw=q.uniform(-.3,.3)); O.append(b)
        W=world(b)[0]; I=np.clip(((W[:,:2]+.075)/.15*900).astype(int),0,899); pen=np.percentile(np.maximum(T[I[:,0],I[:,1]],0)-W[:,2],97)
        if pen>0: # a needle that would go into the meat bends up over it instead
            me=b.data; V=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); r=np.hypot(V[:,0]-p[0],V[:,1]-p[1]); V[:,2]+=pen*np.clip(r/(ln*.55),0,1); me.vertices.foreach_set('co',V.ravel()); me.update()
    return O
def whole_mat():
    w=Mt('roast',Subsurface_Weight=.55,Subsurface_Scale=.0014,Subsurface_Radius=(1,.45,.12),IOR=1.40,Coat_Roughness=.17,Coat_IOR=1.36); ch=w.at('char'); g=w.at('green'); cr=w.at('crease'); c=w.ramp(w.noise(95,6,.66,.4,(.45,1,1)),[(.28,'#a8480c'),(.44,'#c25d12'),(.58,'#d2731c'),(.76,'#dd8c36')]); c=w.mix(w.rng(w.noise(330,4,.6,0,(.12,1,1)),0,.38,.50,.74),c,hx('#e6a35a')); c=w.mix(w.ma('MULTIPLY',cr,.60),c,hx('#6b2a0a')); c=w.mix(g,c,w.ramp(w.noise(300,4),[(.3,'#6f7a30'),(.7,'#a08d3c')])); c=w.mix(ch,c,w.ramp(w.noise(600,5,.66),[(.28,'#160904'),(.52,'#47200c'),(.78,'#8a4a1a')])); w.set('Base Color',c); w.set('Subsurface Weight',w.rng(ch,.55,.03)); w.set('Roughness',w.rng(w.noise(260,5,.65),.30,.58)); w.set('Coat Weight',w.rng(w.noise(130,5,.65),.0,.65,.44,.62)); w.set('Normal',w.bump(w.noise(1300,4,.65),.28,.00020,w.bump(w.noise(420,4,.6,0,(.16,1,1)),.35,.00030))); return w.m
WHM=whole_mat()
def whole(L_,R_,seed):
    q=np.random.RandomState(seed); nu,nv=900,220; u=np.linspace(0,1,nu)[:,None]*np.ones((1,nv)); a=np.linspace(0,2*np.pi,nv,endpoint=False)[None]*np.ones((nu,1)); K1=np.dstack([u,0*u,0*u]); C=np.dstack([u*L_*85,np.cos(a)*.8,np.sin(a)*.8]); body=1-.52*u**.85-.30*ss(u,.55,.95); tail=1-ss(u,.80,.97)*.80; rad=R_*np.sqrt(np.clip(1-(1-np.clip(u/.055,0,1))**2,0,1))*body*tail*(1+.09*n3(K1*5,1,seed)+.045*n3(K1*13,1,seed+1)); rad=np.maximum(rad,R_*.045*np.clip((1-u)/.02,.25,1)*(u>.5)); rad=rad*(1-.16*np.exp(-(u/.014)**2)); f=ss(rad/R_,.10,.45)
    rad=rad*(1+f*(.055*n3(C*[.35,1,1],1.0,seed+2)+.03*n3(C,1.3,seed+3))); cre=0*u
    for i in range(46): u0=q.uniform(.02,.80)**1.1; a0=q.uniform(0,6.283); wd=q.uniform(.35,1.7); cre=np.maximum(cre,np.exp(-((u-u0+.0035*np.sin(a*2+i)+.002*np.sin(a*5+i*2))*L_/q.uniform(.00016,.00036))**2)*np.exp(-(((a-a0+np.pi)%(2*np.pi)-np.pi)/wd)**4)*q.uniform(.35,1))
    wr=np.abs(n3(np.dstack([u*L_*34,np.cos(a)*5.2,np.sin(a)*5.2]),1.,seed+4)); d=-.00034*cre*f-.00026*(1-ss(wr,0,.16))*f*ss(n3(C*.5,1,seed+5),-.3,.4)+f*.00020*fbm(C,3.2,4,seed+6,.6); by,bz=q.uniform(-.006,.006),q.uniform(.0,.0012); cy=by*np.sin(np.pi*u*.9)+.0012*np.sin(u*9+seed)*u+.004*q.uniform(-1,1)*ss(u,.75,1); cz=bz*np.sin(np.pi*u)-(R_-rad.mean(1,keepdims=True))*.55*ss(u,.1,.9); r=rad+d; P=np.dstack([u*L_-L_*.45,cy+r*np.cos(a),cz+r*np.sin(a)])
    ch=np.clip(ss(1.25*fbm(C*[.42,.9,.9],1.25,5,seed+7,.62)+.34*ss(np.sin(a+q.uniform(-.6,.6)),.1,1)+.55*ss(u,.70,.97)+.05,.22,.78)*.95+.25*cre,0,.96)*ss(u,.01,.05); o=mesh('carrot',P,grid(nu,nv),WHM,dict(char=ch,green=np.clip((1-ss(u+.012*n3(C,1.4,seed+8),.012,.045)),0,1)*.85,crease=cre)); close(o,nu,nv); x0=-L_*.45
    for i in range(q.randint(4,7)):
        t=i*1.2+q.uniform(-.3,.3); e=.0013*(i>0); ln=q.uniform(.0030,.0085); y0,z0=cy[0,0]+e*math.cos(t),cz[0,0]+e*math.sin(t); s=tube([(x0+.0016,y0,z0),(x0-ln*.45,y0+.4*e*math.cos(t),z0+.5*e*math.sin(t)),(x0-ln,y0+1.3*e*math.cos(t)+q.normal()*.0004,z0+1.0*e*math.sin(t)+q.normal()*.0004)],[.00080,.00070,.00066],STG,lump=.06); s.parent=o
    return o
