'''sea scallops: silky ivory flanks, a dark granular sear, crushed coriander fried into it'''
from base import *
def profile(R,H,rb,rt,n):
    """r,z and normals along bottom -> flank -> top; n=(bottom,corner,side,corner,top)"""
    r,z,a,b=[],[],[],[]
    for t in np.linspace(0,1,n[0],endpoint=False): r.append((R-rb)*t);z.append(0);a.append(0);b.append(-1)
    for t in np.linspace(0,np.pi/2,n[1],endpoint=False): r.append(R-rb+rb*np.sin(t));z.append(rb-rb*np.cos(t));a.append(np.sin(t));b.append(-np.cos(t))
    for t in np.linspace(0,1,n[2],endpoint=False): r.append(R);z.append(rb+(H-rb-rt)*t);a.append(1);b.append(0)
    for t in np.linspace(0,np.pi/2,n[3],endpoint=False): r.append(R-rt+rt*np.cos(t));z.append(H-rt+rt*np.sin(t));a.append(np.cos(t));b.append(np.sin(t))
    for t in np.linspace(0,1,n[4]): r.append((R-rt)*(1-t));z.append(H);a.append(0);b.append(1)
    return map(np.array,(r,z,a,b))
def many(name,kit,pos,rot,scl,mat,at=None):
    """thousands of small bits as one mesh. kit: list of (V,F); pos (n,3); rot (n,3,3); scl (n,)"""
    Vs,Fs,A,o=[],[],[],0; rs=np.random.RandomState(len(pos))
    ch=rs.randint(0,len(kit),len(pos)); tone=rs.rand(len(pos))
    for k,(V,F) in enumerate(kit):
        i=np.flatnonzero(ch==k)
        if not len(i): continue
        W=np.einsum('nij,vj->nvi',rot[i],V)*scl[i][:,None,None]+pos[i][:,None]; Vs.append(W.reshape(-1,3)); Fs.append((F[None]+(np.arange(len(i))*len(V))[:,None,None]).reshape(-1,4)+o); A.append(np.repeat(tone[i],len(V))); o+=W.shape[0]*W.shape[1]
    return mesh(name,np.concatenate(Vs),np.concatenate(Fs),mat,dict(tone=np.concatenate(A)))
def frames(N,rs,wob=.35):
    """random spin about each normal, with some wobble"""
    N=N+rs.normal(0,wob,N.shape); N/=np.linalg.norm(N,axis=1,keepdims=True); a=rs.normal(size=N.shape); a-=N*(a*N).sum(1,keepdims=True); a/=np.linalg.norm(a,axis=1,keepdims=True); return np.stack([a,np.cross(N,a),N],-1)
def husks(n=14):
    """broken coriander shells: thin curved cups with ragged rims"""
    K=[]
    for s in range(n):
        q=np.random.RandomState(s+5); nu,nv=22,9; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); lim=(.38+.30*q.rand())*np.pi*(1+.35*n3(np.dstack([np.cos(a),np.sin(a),0*a]),1.6,s)); b=lim*np.linspace(.03,1,nv)[None]
        d=np.dstack([np.sin(b)*np.cos(a),np.sin(b)*np.sin(a),np.cos(b)]); d=d*(1+.10*n3(d,2.2,s))[...,None]*[1,q.uniform(.65,1),q.uniform(.5,.9)]; ins=d*.84-[0,0,.03]; V=np.concatenate([d.reshape(-1,3),ins.reshape(-1,3)]); g=grid(nu,nv,True); m=nu*nv; e=np.arange(nu)*nv+nv-1; e2=np.roll(e,-1); rim=np.stack([e,e2,e2+m,e+m],-1); K.append((V,np.concatenate([g,g[:,::-1]+m,rim])))
    return K
def crumbs(n=10,rough=.45):
    K=[]
    for s in range(n):
        nu,nv=14,9; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); b=np.linspace(.03,np.pi-.03,nv)[None]*np.ones((nu,1)); d=np.dstack([np.sin(b)*np.cos(a),np.sin(b)*np.sin(a),np.cos(b)]); q=np.random.RandomState(s); d=d*(1+rough*n3(d,1.5,s))[...,None]*q.uniform(.55,1.1,3); K.append((d.reshape(-1,3),grid(nu,nv,True)))
    return K
HK,CB=husks(),crumbs()
def spice_mat():
    w=Mt('spice',Roughness=.34,Coat_Weight=.5,Coat_Roughness=.12,Subsurface_Weight=.25,Subsurface_Scale=.0006); w.set('Base Color',w.ramp(w.at('tone'),[(0,'#1b0c05'),(.35,'#3a1c0b'),(.62,'#5f3212'),(.85,'#8a5420'),(1,'#b07a35')])); return w.m
SPICE=spice_mat()
def scallop_mat():
    w=Mt('scallop',Subsurface_Weight=1.,Subsurface_Scale=.0044,Subsurface_Radius=(1.,.62,.40),IOR=1.38,Coat_IOR=1.38); s=w.at('sear'); g=w.at('gold'); st=w.at('stain'); hi=w.at('hh'); wet=w.at('wet')
    base=w.ramp(w.noise(95,4,.55),[(.3,'#d9bf92'),(.55,'#e6d0a8'),(.75,'#eddcbc')]); base=w.mix(w.at('warm'),base,hx('#d2a565')); base=w.mix(.26,base,w.ramp(w.noise(520,4,.6,0,(1,1,.09)),[(.32,'#cfae7c'),(.55,'#ffffff')]),'MULTIPLY'); base=w.mix(w.ma('MULTIPLY',st,.7),base,hx('#b98445')); gold=w.ramp(w.noise(420,5,.6),[(.3,'#a66a2a'),(.6,'#cc9a55')])
    c=w.mix(g,base,gold); k=w.ramp(w.ma('ADD',w.ma('MULTIPLY',hi,.55),w.ma('MULTIPLY',w.noise(520,6,.68),.50)),[(.18,'#150904'),(.34,'#33180a'),(.48,'#5c2f12'),(.62,'#85501f'),(.80,'#ad7532')]); c=w.mix(s,c,k); w.set('Base Color',c)
    w.set('Subsurface Weight',w.rng(s,1.,.10)); w.set('Roughness',w.mix(s,w.rng(w.noise(260,4,.6),.27,.50),w.rng(w.noise(700,4,.6),.30,.62))); w.set('Coat Weight',w.mix(s,w.rng(w.noise(60,3),.10,.50,.35,.65),w.rng(w.noise(150,5,.65),.0,.45,.45,.68))); w.set('Coat Roughness',.16)
    nb=w.bump(w.noise(1700,4,.65),.20,.00018); nb=w.bump(w.noise(520,3,.55,0,(1,1,.16)),.10,.0004,nb); w.set('Normal',nb); return w.m
SM=scallop_mat()
def scallop(R1,R2,H,seed,lean=0.,spice=1.,sear=1.):
    """returns object in its own space, foot at z=0"""
    rs=np.random.RandomState(seed); nu=900; R=(R1+R2)/2; r,z,nr,nz=profile(R,H,.0062,.0032,(46,90,150,70,250)); nv=len(r); th=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); c,s=np.cos(th),np.sin(th); ci=np.dstack([c,s,0*c]); hz=z/H*np.ones_like(c)
    lob=1/np.sqrt((c*R/R1)**2+(s*R/R2)**2)*(1+.055*n3(ci,.9,seed)+.040*n3(ci,1.9,seed+3)+.012*n3(ci,4.2,seed+5)); lob=1+(lob-1)*ss(r/R,.0,.8)
    wall=1+.085*np.sin(np.pi*np.clip(hz,0,1))*(1+.7*n3(np.dstack([c,s,hz*.9]),1.1,seed+60))-.075*hz+.055*n3(np.dstack([c*.8,s*.8,hz*1.3]),1.7,seed+61); rr=r*lob*wall
    P=np.dstack([rr*c+lean*z,rr*s,z*np.ones_like(c)]); N=np.dstack([nr*c,nr*s,nz*np.ones_like(c)]); top=np.clip(nz,0,1)**2*np.ones_like(c); side=1-top
    P[...,2]*=1+ss(hz,.2,1)*(.045*(c*math.cos(seed)+s*math.sin(seed))*r/R+.04*n3(ci,1.1,seed+62)) # the two faces are never parallel
    # flanks: a few soft seams between muscle bands, otherwise silk
    a=th+.05*np.sin(hz*3+seed); seam=0
    for k in range(9): a0=rs.uniform(0,6.283); d=(a-a0-.05*np.sin(hz*5+k)+np.pi)%(2*np.pi)-np.pi; seam=np.maximum(seam,np.exp(-(d*R/rs.uniform(.00022,.0006))**2)*rs.uniform(.25,1)*ss(hz+.2*n3(np.dstack([hz*2,0*hz+k,0*hz]),1,seed)*np.ones_like(c),rs.uniform(0,.35),.7))
    fl=side*(-.00020*seam+.00075*n3(P,75,seed+30)+.00012*n3(P,210,seed+31)+.00006*n3(np.dstack([c*R,s*R,P[...,2]*.10]),420,seed+33)+.00005*n3(np.dstack([c*R,s*R,P[...,2]*.12]),1100,seed+32))
    # sear: starts at a ragged line just over the edge
    dn=np.where(nz>.98,-(R-rr),H-z)*np.ones_like(c); line=.0010+.0016*n3(ci,1.3,seed+42)+.0005*n3(ci,3.6,seed+43)+.0011*fbm(P,330,5,seed+44,.75); se=ss(line-dn,-.0009,.0008)*(sear>0); gold=ss(line+.0016+.0030*np.clip(n3(ci,1.8,seed+45)+.25,0,1)-dn+.0010*fbm(P,260,4,seed+46,.7),-.0018,.0014)*(1-.12*se)*(.55+.45*ss(n3(P,150,seed+47),-.5,.4))
    gr=fbm(P,430,4,seed+22,.6); hh=np.clip(.5+.55*fbm(P,190,5,seed+23,.62)+.22*ss(rr/R,.55,1.)-.10,0,1); pit=ss(-n3(P,620,seed+25)-.35*n3(P,240,seed+26),.38,.75); crust=.00034*gr+.00026*fbm(P,1100,3,seed+24)-.00034*pit+.00070*n3(P,95,seed+27)+.00018
    hv=np.clip(.52+.75*gr-.55*pit-.34*(hh-.5)+.10*n3(P,60,seed+28),0,1); d=fl+se*crust; P=P+N*d[...,None]
    stain=np.clip(ss(n3(np.dstack([c*1.5,s*1.5,hz*2.2]),1.5,seed+70),.30,.8)*.5+.35*ss(.0025-P[...,2]+.002*n3(P,200,seed+71),0,.002),0,1)*side*(1-gold)
    o=mesh('scallop',P,grid(nu,nv,True),SM,dict(sear=se,gold=gold*(1-se),stain=stain,warm=np.clip(ss(hz+.25*n3(np.dstack([c*1.2,s*1.2,hz]),1.2,seed+75),.45,1.05)*.75,0,1)*side,hh=hv,wet=0*se)); kids=[]
    if spice>0:
        Vf=P.reshape(-1,3); Nf=N.reshape(-1,3); w=(se*top).ravel()*(.02+ss(fbm(P,130,3,seed+80),-.25,.45)).ravel()*np.maximum(rr.ravel(),1e-6); w/=w.sum()
        i=rs.choice(len(w),int(190*spice),p=w); sc_=rs.uniform(.00042,.00095,len(i)); up=np.where(rs.rand(len(i))<.72,1,-1)[:,None]*Nf[i]; kids.append(many('husk',HK,Vf[i]+Nf[i]*(sc_*.12)[:,None],frames(up,rs,.55),sc_,SPICE))
        i=rs.choice(len(w),int(950*spice),p=w); sc_=rs.uniform(.00010,.00036,len(i)); kids.append(many('crumb',CB,Vf[i]+Nf[i]*(sc_*.3)[:,None],frames(Nf[i],rs,1),sc_,SPICE))
        w=(side*ss(hz,.05,.9)*(1-se)*ss(n3(P,110,seed+81),-.3,.6)).ravel(); w/=w.sum(); i=rs.choice(len(w),int(240*spice),p=w); sc_=rs.uniform(.00005,.00020,len(i)); kids.append(many('speck',CB,Vf[i],frames(Nf[i],rs,1),sc_,SPICE))
    for k in kids: k.parent=o
    return o
