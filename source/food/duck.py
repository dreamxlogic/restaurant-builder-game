'''confit duck leg: taut bronze skin, a gathered cuff, a bare bone; kumquat, currants, basil, mushrooms, thyme'''
import cv2
from sea import *; from veg import close
def skin_mat():
    w=Mt('duck',Subsurface_Weight=.45,Subsurface_Scale=.0018,Subsurface_Radius=(1.,.58,.32),IOR=1.42,Coat_Roughness=.10,Coat_IOR=1.42); br=w.at('brown'); me=w.at('meat'); pa=w.at('pale'); cr=w.at('crease'); k=w.ma('ADD',br,w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(190,6,.66),.5),.75)); c=w.ramp(k,[(.02,'#c08a4c'),(.20,'#a86d33'),(.40,'#87501f'),(.60,'#613312'),(.80,'#3c1c0a'),(1,'#200e05')]); c=w.mix(w.ma('MULTIPLY',pa,.8),c,hx('#cfa673')); c=w.mix(w.ma('MULTIPLY',cr,.65),c,hx('#4a1f0a')); m=w.ramp(w.noise(420,6,.68,0,(.18,1,1)),[(.28,'#2e130a'),(.48,'#5e2c18'),(.66,'#8a4a2c'),(.84,'#b0714a')]); c=w.mix(me,c,m); w.set('Base Color',c)
    w.set('Subsurface Weight',w.rng(br,.45,.08)); w.set('Roughness',w.mix(me,w.rng(w.noise(330,6,.68),.18,.46),w.rng(w.noise(400,4),.35,.62))); w.set('Coat Weight',w.mix(me,w.rng(w.noise(120,6,.68),.15,1.,.40,.62),w.rng(w.noise(120,4),.0,.5,.4,.65))); w.set('Normal',w.bump(w.noise(1500,4,.66),.24,.00018,w.bump(w.noise(480,6,.70),.42,.00040))); return w.m
DSK=skin_mat()
def bone_mat():
    w=Mt('bone',Roughness=.36,Subsurface_Weight=.5,Subsurface_Scale=.0012,Subsurface_Radius=(1,.7,.4),Coat_Weight=.35,Coat_Roughness=.18); c=w.ramp(w.noise(130,5,.62,0,(.25,1,1)),[(.28,'#8a5a30'),(.46,'#b98a55'),(.66,'#d6b586'),(.84,'#e4cda6')]); c=w.mix(w.at('dark'),c,w.ramp(w.noise(420,5,.65),[(.3,'#2c1206'),(.6,'#6a3314'),(.8,'#96582a')])); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(700,4,.65,0,(.2,1,1)),.30,.00026)); return w.m
BON=bone_mat()
def leg(seed=3,L_=.078,bone=.036):
    """lies along x: thigh at -x, ankle and bone at +x. skin side up"""
    q=np.random.RandomState(seed); nu,nv=1300,900; u=np.linspace(0,1,nu)[:,None]*np.ones((1,nv)); a=np.linspace(0,2*np.pi,nv,endpoint=False)[None]*np.ones((nu,1)); ca,sa=np.cos(a),np.sin(a); x=u
    # width and thickness: a broad thigh, a waist at the knee, a calf, then the ankle
    kx=np.array([0,.03,.10,.24,.40,.54,.64,.76,.88,.96,1.]); W=np.interp(0,[0],[0])
    from scipy.interpolate import PchipInterpolator as Pc
    wy=Pc(kx,np.array([.0,.0125,.0205,.0268,.0262,.0214,.0190,.0168,.0112,.0070,.0050]))(u); hz=Pc(kx,np.array([.0,.0085,.0135,.0172,.0176,.0160,.0154,.0140,.0100,.0065,.0048]))(u); cyl=Pc(kx,np.array([.004,.004,.003,.0015,.0,-.0010,-.0010,.0002,.0018,.0025,.0028]))(u)
    pw=.86; y=wy*np.sign(ca)*np.abs(ca)**pw; z=hz*np.sign(sa)*np.abs(sa)**pw; z=np.where(z<0,z*.62,z); C3=np.dstack([u*L_*32,ca,sa]); lump=1+.075*n3(C3*[1,1,1],.9,seed)+.045*n3(C3,1.9,seed+1); y,z=y*lump+cyl,z*lump; X=(u-.5)*L_+.0045*(1-ss(u,0,.12))*ca*.9; P=np.dstack([X,y,z])
    gu,gv=np.gradient(P,axis=0),np.gradient(P,axis=1); N=np.cross(gu,gv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12; N*=np.sign((N*(P-P.mean((0,1)))).sum()); top=ss(sa,-.45,.05)
    # the fold between thigh and drumstick, and skin gathered toward the ankle
    kn=np.exp(-((u-.565-.055*ca+.02*n3(C3,1.3,seed+2))/.026)**2)*ss(ca,-.9,.1)*top; ga=ss(u,.70,.93); wr=np.abs(n3(np.dstack([u*L_*62,ca*4.6,sa*4.6]),1.,seed+3)); wr2=np.abs(n3(np.dstack([u*L_*230+3*n3(C3,2,seed+9),ca*2.2,sa*2.2]),1.,seed+4)); fold=(1-ss(wr,0,.30))*(1-.35*ga)+(1-ss(wr2,0,.34))*ga*.9
    # tight, blistered, fine pored
    por=ss(n3(P,560,seed+5),.35,.75); bl=ss(fbm(P,150,4,seed+6),.10,.55); thin_=n3(P,60,seed+7)
    # where the skin ends: raw edge of the thigh and a torn cuff at the ankle
    edge=u+.030*n3(np.dstack([ca*2,sa*2,0*ca]),1.4,seed+8)+.018*n3(np.dstack([ca*2,sa*2,0*ca]),4.5,seed+10); me=1-ss(edge,.085,.110); me=np.maximum(me,ss(edge,.962,.978)); under=ss(-sa,.30,.75); me=np.maximum(me,under*ss(n3(P,70,seed+11),-.2,.3)*.9)
    D=-.0016*kn-.00052*fold*(1-me)*(.28+.72*ga)+.00016*por*(1-me)*0-.00010*por*(1-me)+.00042*bl*(1-me)+.00030*fbm(P,300,5,seed+19,.68)*(1-me)+.00055*thin_+.00018*fbm(P,420,4,seed+12)+me*(-.0011+.00095*fbm(np.dstack([P[...,0]*.35,P[...,1],P[...,2]]),240,5,seed+13,.62)); D=D+.0007*np.exp(-((edge-.115)/.012)**2)+.0009*np.exp(-((edge-.952)/.012)**2); P=P+N*D[...,None]
    hi=ss(N[...,2],.25,.95); br=np.clip(.40+.70*fbm(P,85,5,seed+14,.6)+.34*hi*ss(n3(P,42,seed+15),-.35,.4)+.28*bl+.30*np.exp(-((edge-.12)/.03)**2)+.34*ga*ss(n3(P,90,seed+16),-.3,.4)-.20*(1-top),0,1); pale=np.clip(ss(.10-N[...,2],-.1,.35)*.75*ss(n3(P,55,seed+17),-.5,.2)+.35*ss(n3(P,48,seed+18),.35,.7),0,1)*(1-.6*br)
    o=mesh('duck',P,grid(nu,nv),DSK,dict(brown=br,meat=me,pale=pale,crease=np.clip(kn+.55*fold*(1-me)*(.3+.7*ga),0,1))); close(o,nu,nv,True)
    # bone: a shaft with two knuckles, stained at the ends
    nu2,nv2=420,120; u=np.linspace(0,1,nu2)[:,None]*np.ones((1,nv2)); a=np.linspace(0,2*np.pi,nv2,endpoint=False)[None]*np.ones((nu2,1)); K=np.dstack([u*bone*60,np.cos(a),np.sin(a)]); r=.0024*(1+.10*n3(K,.8,seed+20)); hd=ss(u,.66,.88); r=r*(1+1.0*hd); kn1=np.cos(a-1.3)**2; r=r*(1+.40*hd*kn1)*np.sqrt(np.clip(1-np.clip((u-.86)/.14,0,1)**2.2,0,1)); r=r+.00016*fbm(K,1.6,4,seed+21)*(1+1.6*hd)*ss(1-u,0,.05); x0=L_*.5-.006; Q=np.dstack([x0+u*(bone+.006),.0028+.0016*np.sin(u*2.2)+r*np.cos(a),.0004+.0010*u+r*np.sin(a)*.92]); b=mesh('bone',Q,grid(nu2,nv2),BON,dict(dark=np.clip(.75*(1-ss(u,.10,.26+.0*u))+.85*ss(u+.12*n3(K,1.5,seed+22),.72,.92)*ss(n3(K,2.,seed+23),-.35,.35)+.25*ss(n3(K,1.1,seed+24),.2,.6),0,1))); close(b,nu2,nv2,True); b.parent=o
    # a few shreds of meat and sinew at the cuff
    W=[]; 
    for i in range(16): t=q.uniform(0,6.283); p=np.array([L_*.5-.0035,.0028+.0040*math.cos(t),.0035*math.sin(t)]); d=np.array([q.uniform(.003,.008),.0004*math.cos(t)-.0012*math.cos(t),-.0010*math.sin(t)]); W.append(([p,p+d*.5+q.normal(0,.0003,3),p+d+q.normal(0,.0005,3)],q.uniform(.0003,.0007),.00012))
    s=threads(W,DSK,6,10,'shred'); [s.data.attributes.new(k,'FLOAT','POINT') for k in('brown','meat','pale','crease')]; s.data.attributes['meat'].data.foreach_set('value',np.ones(len(s.data.vertices),np.float32)); s.parent=o; return o
# ---- kumquat, currants, basil
def kum_mat():
    w=Mt('kumquat',Subsurface_Weight=.8,Subsurface_Scale=.0016,Subsurface_Radius=(1,.55,.15),IOR=1.38,Coat_Weight=.6,Coat_Roughness=.07); r=w.at('rad'); m=w.at('memb'); c=w.ramp(r,[(0,'#e6b75e'),(.16,'#dfa23c'),(.30,'#db8a1c'),(.70,'#d67a12'),(.80,'#e0a040'),(.87,'#d9780f'),(1,'#c45a08')]); c=w.mix(w.ma('MULTIPLY',m,.45),c,hx('#edc070')); c=w.mix(w.at('seed'),c,hx('#d8b878')); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(300,4),.12,.34)); w.set('Normal',w.bump(w.noise(700,4),.16,.0002)); return w.m
KUM=kum_mat()
def kumquat(x,y,T,seed,R=.0078,tilt=None):
    q=np.random.RandomState(seed); nu,nv=300,120; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); k=np.linspace(0,1,nv)[None]*np.ones((nu,1)); h=.0021; r=np.clip(k/.52,0,1); side=np.clip((k-.52)/.12,0,1); bot=np.clip((k-.64)/.36,0,1); rad=np.where(k<.64,r+.045*np.sin(side*np.pi),1-bot); R_=R*(1+.02*n3(np.dstack([np.cos(a),np.sin(a),0*a]),1.4,seed)); X=rad*R_*np.cos(a); Y=rad*R_*np.sin(a)*.80; zt=h*(1-side)
    n=5; sg=(a/(2*np.pi)*n+.12*np.sin(a*2+seed))%1.; memb=np.exp(-((np.minimum(sg,1-sg)*2*np.pi/n*np.maximum(r,.12)*R)/.00022)**2)*(r>.14)*(r<.80); pulp=(r>.18)*(r<.80); F=np.dstack([X,Y,0*X]); zt=zt+(k<.52)*(-.00050*pulp*(1-memb)*ss(r,.2,.3)*(1-ss(r,.70,.80))+.00022*fbm(F,330,3,seed)*pulp+.00012*np.exp(-((r-.84)/.05)**2)-.0003*ss(.10-r,0,.1)); sd=0*r
    for j in range(q.randint(2,4)): t=q.uniform(0,6.28); d=R*.30; cx,cy=d*math.cos(t),d*math.sin(t)*.8; ct,st=math.cos(t),math.sin(t); dx,dy=X-cx,Y-cy; e=np.hypot((dx*ct+dy*st)/.0017,(-dx*st+dy*ct)/.00095); b_=np.sqrt(np.clip(1-e**2,0,1))*(k<.52); zt=zt+b_*.0008; sd=np.maximum(sd,ss(b_,.05,.35))
    zz=np.where(k<.64,zt,0); zz=zz+.0006*np.cos(a*2+seed)*rad**2; o=mesh('kum',np.dstack([X,Y,zz]),grid(nu,nv,True),KUM,dict(rad=np.where(k<.52,r,1.),memb=memb,seed=sd)); o.rotation_euler=tilt or (q.uniform(-.12,.12),q.uniform(-.12,.12),q.uniform(0,6.3)); o.location=(x,y,.05); bpy.context.view_layer.update(); settle([o],T,q=97.); return o
CUR=Mt('currant',Subsurface_Weight=1.,Subsurface_Scale=.0022,Subsurface_Radius=(1,.12,.08),Transmission_Weight=.30,Roughness=.07,IOR=1.38,Coat_Weight=1.,Coat_Roughness=.03); CUR.set('Base Color',CUR.mix(CUR.at('cap'),CUR.ramp(CUR.noise(260,4),[(.3,'#7a0610'),(.6,'#a80d18'),(.8,'#c0202a')]),hx('#3a1a0c'))); CUR=CUR.m
def currant(x,y,T,seed,r=.0029):
    q=np.random.RandomState(seed); nu,nv=64,40; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); b=np.linspace(0,np.pi,nv)[None]*np.ones((nu,1)); R=r*(1+.02*n3(np.dstack([np.sin(b)*np.cos(a),np.sin(b)*np.sin(a),np.cos(b)]),1.5,seed)); cap=ss(.20-b,0,.05); R=R*(1+.10*cap*np.abs(np.cos(a*2.5)))-.0004*np.exp(-((b-.24)/.08)**2); o=mesh('currant',np.dstack([R*np.sin(b)*np.cos(a),R*np.sin(b)*np.sin(a),R*np.cos(b)]),grid(nu,nv,True),CUR,dict(cap=cap)); o.rotation_euler=(q.uniform(-1.2,1.2),q.uniform(-1.2,1.2),0); o.location=(x,y,.05); bpy.context.view_layer.update(); settle([o],T,q=99.); return o
BAS=leaf_mat('basil',('#1f4a1c','#2f6a26','#4a8a36'),'#86b262',rough=.34,coat=.45,ta=.30)
def basil(x,y,az,T,seed,L_=.021,q_=96.,lift=.25,curl=-.8):
    q=np.random.RandomState(seed); o=new(lambda:(blade((x,y,.002),az,L_,L_*q.uniform(.56,.66),BAS,lift,curl,q.uniform(.18,.38),q.uniform(-.35,.35),seed,(.42,.75,1.15),nerves=5,wave=.10),tube([(x-.004*math.cos(az),y-.004*math.sin(az),.0008),(x,y,.002)],[.0006,.0005],STG))); settle(o,T,q=q_); return o
# ---- mushrooms and thyme
def mush_mat():
    w=Mt('mushroom',Subsurface_Weight=.55,Subsurface_Scale=.0018,Subsurface_Radius=(1,.6,.35),IOR=1.42,Coat_Roughness=.13); g=w.at('gill'); s=w.at('sear'); r=w.at('skin'); c=w.ramp(w.noise(200,5,.62),[(.3,'#c39a66'),(.55,'#dcbb8a'),(.78,'#ead2a8')]); c=w.mix(w.ma('MULTIPLY',g,.92),c,hx('#4a2814')); c=w.mix(s,c,w.ramp(w.noise(330,6,.68),[(.28,'#2c1805'),(.46,'#643c10'),(.64,'#906222'),(.82,'#b98c44')])); c=w.mix(r,c,w.ramp(w.noise(160,6,.66),[(.28,'#3a2413'),(.46,'#6b4726'),(.64,'#946a3f'),(.84,'#b98f60')])); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(300,5,.65),.22,.50)); w.set('Coat Weight',w.rng(w.noise(100,4,.62),.10,.95,.38,.60)); w.set('Normal',w.bump(w.noise(900,5,.66),.30,.00026)); return w.m
MUS=mush_mat()
def slice_(size,seed,th=.0030):
    """a mushroom cut top to bottom: cap, gills, stem"""
    q=np.random.RandomState(seed); nu,nv=420,120; a=np.linspace(-np.pi,np.pi,nu,endpoint=False); K=[(-180,.40),(-168,.36),(-150,.30),(-128,.34),(-112,.95),(-100,1.06),(-90,1.02),(-80,1.06),(-68,.95),(-52,.34),(-30,.30),(-14,.70),(-6,1.00),(2,1.04),(20,1.00),(50,.92),(90,.84),(130,.92),(160,1.00),(174,.98),(180,.40)]
    w1,w2=q.uniform(.92,1.10),q.uniform(.95,1.2); K=[(-180,.95),(-170,.93),(-158,.80),(-146,.56),(-134,.46*w1),(-124,.52*w1),(-113,.70*w2),(-105,.78*w2),(-90,.80*w2),(-75,.78*w2),(-67,.70*w2),(-56,.52*w1),(-46,.46*w1),(-34,.56),(-22,.80),(-10,.93),(0,.97),(16,1.),(45,.96),(90,.86),(135,.96),(164,1.),(180,.95)]
    from scipy.interpolate import PchipInterpolator as Pc
    r=Pc([k[0] for k in K],[k[1] for k in K])(np.degrees(a)); r=cv2.GaussianBlur(np.r_[r,r,r].astype(np.float32)[None],(0,0),4)[0][nu:2*nu]; r*=1+.05*n3(np.stack([np.cos(a),np.sin(a),0*a],-1),1.6,seed); R=r[:,None]; k=np.linspace(0,1,nv)[None]*np.ones((nu,1)); f=np.clip(k/.44,0,1); s=np.clip((k-.44)/.14,0,1); b=np.clip((k-.58)/.42,0,1); rad=np.where(k<.58,f+.025*np.sin(s*np.pi),1-b); A=a[:,None]*np.ones((1,nv)); X=rad*R*np.cos(A)*size; Y=rad*R*np.sin(A)*size*(1.0); Z=np.where(k<.44,th/2,np.where(k<.58,th/2*(1-2*s),-th/2)); F=np.dstack([X/size,Y/size,0*X]); ya=Y/size; xa=np.abs(X/size); gl=np.exp(-((ya+.17-.22*xa**2+.035*n3(np.dstack([X/size*2.2,0*X,0*X+seed]),1.5,seed+5))/.060)**2)*ss(xa,.30,.42)*(1-ss(xa,.76,.88))
    face=(k<.44)|(k>=.58); Z=Z+np.sign(Z)*face*(-.00045*gl+.00022*fbm(F,9,4,seed+1)*1.)+.0011*size/.008*np.cos(xa*2.2+seed)*np.sin(ya*2+seed)*1.+.0012*(X/size)**2*q.uniform(-1,1); skin=((k>=.40)&(k<.62))*(ya>-.12)*1.; sear=np.clip(ss(fbm(F,2.1,5,seed+2,.62)+.45*ss(rad,.5,1.),-.05,.55)*.95+.25*ss(rad,.92,1.),0,1)*(1-gl*.5)*.85
    return mesh('mush',np.dstack([X,Y,Z]),grid(nu,nv,True),MUS,dict(gill=gl*face,sear=sear,skin=skin))
def whole_m(size,seed):
    """a small cap on its stem, glazed"""
    q=np.random.RandomState(seed); nu,nv=240,220; a=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]*np.ones((1,nv)); pr=np.array([(0,.72),(.35,.70),(.70,.55),(.95,.25),(1.02,.02),(.95,-.10),(.70,-.08),(.40,-.04),(.30,-.12),(.27,-.40),(.30,-.62),(.22,-.70),(0,-.71)]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))]; t=np.linspace(0,d[-1],nv); from scipy.interpolate import PchipInterpolator as Pc; r,z=Pc(d,pr[:,0])(t)[None],Pc(d,pr[:,1])(t)[None]; C=np.dstack([np.cos(a),np.sin(a),0*a]); r=r*(1+.07*n3(C,1.3,seed)); X,Y,Z=r*np.cos(a)*size,r*np.sin(a)*size,z*np.ones_like(a)*size; X=X+.12*Z; P=np.dstack([X,Y,Z]); P=P*(1+.055*fbm(P,2.6/size,5,seed+1,.62))[...,None]; tt=t[None]/d[-1]*np.ones_like(a); cap=1-ss(tt,.38,.44); gl=ss(tt,.42,.47)*(1-ss(tt,.60,.66))*(.55+.45*np.cos(a*70)); return mesh('mushw',P,grid(nu,nv,True),MUS,dict(gill=np.clip(gl,0,1),sear=np.clip(.35+.5*fbm(P,1.6/size,4,seed+2),0,1)*(1-cap),skin=cap))
def mushrooms(L,T,seed=3):
    """L: (x,y,size,kind). they tumble into place one at a time"""
    q=np.random.RandomState(seed); O=[]; H=T.copy()
    for i,(x,y,s,k) in enumerate(L):
        o=slice_(s,seed+i*3,s*q.uniform(.30,.42)) if k=='s' else whole_m(s,seed+i*3); o.rotation_euler=(q.uniform(-.5,.5),q.uniform(-.5,.5),q.uniform(0,6.3)) if k=='s' else (q.uniform(-1.3,.3),q.uniform(-.6,.6),q.uniform(0,6.3)); o.location=(x,y,.05); bpy.context.view_layer.update(); settle([o],H,q=97.); O.append(o); H=np.maximum(H,topmap([world(o)[0]]))
    return O,H
THY=leaf_mat('thyme',('#2f4a2a','#46683a','#678a52'),'#94ad7a',rough=.5,coat=.08,trans='#7f9a50',ta=.2)
def thyme(x,y,az,T,seed,L_=.030,lift=.06):
    q=np.random.RandomState(seed); c,s=math.cos(az),math.sin(az); b=q.uniform(-.18,.18)
    def go():
        Pm=lambda t:np.array([x+c*L_*t-s*L_*b*t*t,y+s*L_*t+c*L_*b*t*t,.0010+L_*lift*math.sin(t*2.6)]); tube([Pm(t) for t in(0,.3,.6,1)],[.00042,.00034,.00022],STW); n=11
        for i in range(n):
            t=.05+.93*i/(n-1); p=Pm(t); k=.0046*(1-.40*t)*q.uniform(.75,1.25)
            for sd in(-1,1): blade(tuple(p),az+b*2*t+sd*q.uniform(.7,1.2)*(1-.3*t)+(.4*sd if i%2 else 0),k,k*q.uniform(.42,.55),THY,q.uniform(-.1,.7),q.uniform(-.6,.1),q.uniform(.1,.4),q.uniform(-.6,.6),seed*23+i*2+sd,(.5,.7,1.))
            if i%3==1: blade(tuple(p),az+q.uniform(-.5,.5),k*.7,k*.35,THY,1.,-.4,.3,0,seed*29+i,(.5,.7,1.))
    o=new(go); settle(o,T,q=96.); return o
