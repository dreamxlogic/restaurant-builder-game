'''sauces as real pools: surface tension for thin ones, a yield-stress slump and spoon marks for purees'''
from base import *
import cv2
from scipy.ndimage import distance_transform_edt as edt, map_coordinates
HX=.066; DG=.00013; NG=int(2*HX/DG)
ax=(np.arange(NG)+.5)*DG-HX; GX,GY=np.meshgrid(ax,ax,indexing='ij'); G3=np.dstack([GX,GY,0*GX])
def ij(p): return np.clip(((p+HX)/DG).astype(int),0,NG-1)
def feet(objs,zt):
    """where solid food occupies the layer the sauce lives in"""
    M=np.zeros((NG,NG),np.uint8)
    for o in objs:
        W,_=world(o,1); k=(W[:,2]<zt); 
        if k.sum()<50: continue
        i=ij(W[k][:,:2]); m=np.zeros((NG,NG),np.uint8); m[i[:,0],i[:,1]]=1; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(m,cs,-1,1,-1); M|=m
    return M.astype(bool)
def capillary(inside,wet,h0,rise,lc,it=900):
    """h - lc^2 lap h = h0, h=0 on the outline, h=h0+rise where it wets the food"""
    a=(lc/DG)**2; h=np.where(inside,h0,0).astype(np.float32); K=np.array([[0,1,0],[1,0,1],[0,1,0]],np.float32); fx=(h0+rise).astype(np.float32); f0=np.float32(h0)
    for _ in range(it): h=(f0+a*cv2.filter2D(h,-1,K))/(1+4*a); h[~inside]=0; h[wet]=fx[wet]
    return h
def surf(h,inside,zp,mat,name='sauce',extra=None):
    """height field to mesh; it keeps falling below the plate outside the edge, so the plate cuts a clean outline"""
    d=edt(~inside)*DG; near=d<.0012; H=np.where(inside,h,-d*.55); H=cv2.GaussianBlur(H.astype(np.float32),(0,0),1.1); idx=-np.ones((NG,NG),int); use=near; idx[use]=np.arange(use.sum()); q=use[:-1,:-1]&use[1:,:-1]&use[1:,1:]&use[:-1,1:]; a,b=np.nonzero(q); F=np.stack([idx[a,b],idx[a+1,b],idx[a+1,b+1],idx[a,b+1]],-1); V=np.stack([GX[use],GY[use],zp+H[use]],-1); at=dict(th=np.clip(H,0,1)[use]); [at.__setitem__(k,v[use]) for k,v in (extra or {}).items()]; return mesh(name,V,F,mat,at),H
def blob(cx,cy,R,seed,amp=.16,ec=1.,rot=0.):
    """an outline like a ladled sauce: broad lobes, no two alike"""
    x,y=GX-cx,GY-cy; c,s=math.cos(rot),math.sin(rot); x,y=x*c+y*s,(-x*s+y*c)*ec; t=np.arctan2(y,x); q=np.random.RandomState(seed); return R*(1+amp*sum(q.uniform(.5,1)*g*np.sin(k*t+q.uniform(0,6.3)) for k,g in((1,.35),(2,.62),(3,.42),(4,.22),(5,.13),(7,.07),(9,.035))))-np.hypot(x,y)
def thin(objs,zp,sd,h0,rise,lc,mat,seed=1,hug=.0025):
    F=feet(objs,zp+h0*1.4); sd=np.maximum(sd,hug-edt(~F)*DG) # it always finds its way round the food
    ins=cv2.GaussianBlur((sd>0).astype(np.float32),(0,0),6)>.5; ins|=F&(hug>0); ri=rise*(.7+.6*n3(G3,140,seed)+.4*n3(G3,420,seed+1)); hb=h0*(1+.10*n3(G3,45,seed+2)); hb=np.where(ins,hb,0); h=capillary(ins,F,np.float32(h0),ri,lc); h=h*(1+.07*n3(G3,60,seed+3)+.03*n3(G3,170,seed+4))
    return surf(h,ins,zp,mat)
def puree(objs,zp,cx,cy,R,H,mat,seed,sweep,ec=1.,rot=0.,push=1.):
    """set down with a spoon, dragged once, then the food is pressed in and shoulders it aside"""
    sd=blob(cx,cy,R,seed,.10,ec,rot); x0,y0,r0,a0,a1,wd=sweep; dx,dy=GX-x0,GY-y0; rad=np.hypot(dx,dy); an=np.arctan2(dy,dx); u=((an-a0)%(2*np.pi))/((a1-a0)%(2*np.pi)); on=ss(u,-.0,.10)*(1-ss(u,.90,1.06))*(u<1.3); lat=(rad-r0*(1+.10*(u-.5)))/wd
    sd=np.maximum(sd,(wd*.95-np.abs(rad-r0*(1+.10*(u-.5))))*(on>.2)-.0006); ins=cv2.GaussianBlur((sd>0).astype(np.float32),(0,0),10)>.5; d=edt(ins)*DG
    h=H*np.sqrt(np.clip(1-(1-np.clip(d/(H*1.5),0,1))**2,0,1))*(.82+.18*ss(d,0,.012)) # yield stress leaves a rounded shoulder
    tr=np.exp(-(lat/.62)**2)*on; lev=(np.exp(-((lat-1.02)/.26)**2)*1.0+np.exp(-((lat+1.02)/.28)**2)*.75)*on; st=np.sin(lat*17+2.*n3(G3,60,seed+9)+3*n3(np.dstack([lat*.6,u*1.5,0*u]),1,seed+8))*np.exp(-(lat/.85)**4)*on; tail=np.exp(-((u-.97)/.045)**2)*np.exp(-(lat/.95)**4)
    h=h*(1-.62*tr)+H*(.30*lev+.030*st+.42*tail)*ss(d,0,.0035)
    F=feet(objs,zp+H*.8); out=edt(~F)*DG; vol=F.sum()*H*.5; rim=np.exp(-(out/.0024)**1.3)*~F; k=push*vol/max(rim.sum(),1); h=np.where(ins,h+rim*min(k,H*.55)*(1+.5*n3(G3,150,seed+5)),h); h=np.where(F&ins,np.maximum(h,H*.9),h) # displaced volume banks up against it
    h=h+ins*ss(d,0,.002)*(.00022*n3(G3,110,seed+6)+.00007*n3(G3,420,seed+7)); h=cv2.GaussianBlur(h.astype(np.float32),(0,0),2.2); h+=(ins*ss(d,0,.001)*(.000020*n3(G3,2600,seed+10)+.000022*n3(G3,1300,seed+11))).astype(np.float32)
    rs=np.random.RandomState(seed)
    for _ in range(26): # a few burst bubbles
        x,y,r=rs.uniform(-R,R)+cx,rs.uniform(-R,R)+cy,rs.uniform(.00018,.0005); q=np.hypot(GX-x,GY-y)/r; h=h-(ins*r*.55*np.exp(-q**2*1.6)).astype(np.float32)
    return surf(h,ins,zp,mat)
def sauce_mat(kind):
    if kind=='butter':
        w=Mt('butter',Subsurface_Weight=1.,Subsurface_Scale=.0024,Subsurface_Radius=(1,.92,.42),IOR=1.42,Coat_Weight=.16,Coat_Roughness=.18); t=w.at('th'); c=w.ramp(w.noise(42,4,.55),[(.3,'#eec84a'),(.55,'#f2d25a'),(.75,'#f6dd72')]); c=w.mix(w.rng(t,.25,0,.0001,.0006),c,hx('#f0c548')); sp=w.noise(1500,2,.5); c=w.mix(w.rng(sp,0,.55,.735,.77),c,hx('#b8781a')); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(130,4,.6),.30,.44)); w.set('Normal',w.bump(w.noise(300,4,.6),.10,.0004)); k=5200.; tint='#fff0b8'
    elif kind=='jus':
        w=Mt('jus',IOR=1.42,Roughness=.07,Coat_Weight=.6,Coat_Roughness=.03,Subsurface_Weight=.0); t=w.at('th'); w.set('Base Color',w.ramp(w.ma('MULTIPLY',t,480.),[(0,'#7a2c10'),(.35,'#44130a'),(1,'#1c0704')])); w.set('Normal',w.bump(w.noise(220,3,.5),.05,.0004)); k=1100.; tint='#d8733c'
    else:
        A=dict(pea=('#76853a','#87964a','#9aa75e'),carrot=('#c8690f','#d97f1f','#e39338'))[kind]
        w=Mt(kind,Subsurface_Weight=1.,Subsurface_Scale=.0021,Subsurface_Radius=(1,.62,.20) if kind=='carrot' else (.62,1,.22),IOR=1.40,Coat_Weight=.30,Coat_Roughness=.16); t=w.at('th'); c=w.ramp(w.noise(60,4,.5),[(.3,A[0]),(.52,A[1]),(.75,A[2])]); c=w.mix(.35,c,w.ramp(w.noise(1900,3,.6),[(.3,'#c8bfa0'),(.6,'#ffffff')]),'MULTIPLY'); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(500,4,.6),.26,.44)); w.set('Normal',w.bump(w.noise(1500,4,.65),.22,.00022)); k=2600.; tint='#ffffff'
    # where it thins out at the rim you see the plate through it
    tr=w.n('ShaderNodeBsdfTransparent'); tc=w.mix(w.ma('SUBTRACT',1,w.ma('EXPONENT',w.ma('MULTIPLY',t,-k))),hx('#ffffff'),hx(tint)); w.put(tr.inputs[0],tc); gl=w.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.08; f0=w.n('ShaderNodeFresnel'); f0.inputs[0].default_value=1.4; m1=w.n('ShaderNodeMixShader'); w.t.links.new(f0.outputs[0],m1.inputs[0]); w.t.links.new(tr.outputs[0],m1.inputs[1]); w.t.links.new(gl.outputs[0],m1.inputs[2]); mx=w.n('ShaderNodeMixShader'); w.put(mx.inputs[0],w.ma('SUBTRACT',1,w.ma('EXPONENT',w.ma('MULTIPLY',t,-k*1.6)))); w.t.links.new(m1.outputs[0],mx.inputs[1]); w.t.links.new(w.b.outputs[0],mx.inputs[2]); w.t.links.new(mx.outputs[0],w.t.nodes['Material Output'].inputs[0]); return w.m
def cream(name,cols,rim,speck,k=5200.,tint='#fff0b8',sss=(1,.80,.30),rough=(.24,.40),coat=.25,scale=.0022,pulp=0.):
    w=Mt(name,Subsurface_Weight=1.,Subsurface_Scale=scale,Subsurface_Radius=sss,IOR=1.42,Coat_Weight=coat,Coat_Roughness=.12); t=w.at('th'); c=w.ramp(w.noise(46,4,.55),[(.3,cols[0]),(.55,cols[1]),(.75,cols[2])]); c=w.mix(w.rng(t,.35,0,.0001,.0007),c,hx(rim))
    if speck: c=w.mix(w.rng(w.noise(speck[1],2,.5),0,speck[2],speck[3],speck[3]+.05),c,hx(speck[0]))
    w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(130,4,.6),*rough)); w.set('Normal',w.bump(w.noise(330,4,.6),.12+pulp,.0004+.0004*pulp,w.bump(w.noise(1300,3,.6),pulp*.6,.0002) if pulp else None)); tr=w.n('ShaderNodeBsdfTransparent'); w.put(tr.inputs[0],w.mix(w.ma('SUBTRACT',1,w.ma('EXPONENT',w.ma('MULTIPLY',t,-k))),hx('#ffffff'),hx(tint))); mx=w.n('ShaderNodeMixShader'); w.put(mx.inputs[0],w.ma('SUBTRACT',1,w.ma('EXPONENT',w.ma('MULTIPLY',t,-k*1.6)))); w.t.links.new(tr.outputs[0],mx.inputs[1]); w.t.links.new(w.b.outputs[0],mx.inputs[2]); w.t.links.new(mx.outputs[0],w.t.nodes['Material Output'].inputs[0]); return w.m
