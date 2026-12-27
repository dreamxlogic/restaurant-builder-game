'''the other plates, photographed empty in the same light: python3 plates12.py pct spp [names]'''
import sys; ARG=sys.argv[1:]; sys.argv=['x','50','4','x','x','x','white']
from more import *
pct,spp=int(ARG[0]),int(ARG[1]); ONLY=ARG[2].split(',') if len(ARG)>2 else None
P,cam=scene(); [setattr(x,'hide_render',True) for x in P.values()]; cam.data.dof.focus_distance=(V((.004,-.016,.014))-cam.location).length; cam.data.dof.aperture_fstop=6.
def rad(w): tc=w.n('ShaderNodeTexCoord'); se=w.n('ShaderNodeSeparateXYZ'); w.put(se.inputs[0],tc.outputs['Object']); return w.ma('SQRT',w.ma('ADD',w.ma('POWER',se.outputs[0],2),w.ma('POWER',se.outputs[1],2)))
def clay():
    w=Mt('clay',Roughness=.62,Coat_Weight=.10,Coat_Roughness=.35); rr=rad(w); c=w.ramp(w.noise(34,6,.64),[(.28,'#8f6a48'),(.5,'#a57f5a'),(.72,'#b99470')]); c=w.mix(w.rng(w.noise(900,2,.5),0,.85,.68,.72),c,hx('#5a3a26')); c=w.mix(w.rng(w.noise(340,2,.5),0,.8,.735,.765),c,hx('#40281a')); c=w.mix(w.rng(rr,0,1,.1175,.1255),c,w.ramp(w.noise(60,4),[(.3,'#7a4a30'),(.7,'#96603f')])); w.set('Base Color',c); ri=w.ma('SINE',w.ma('ADD',w.ma('MULTIPLY',rr,720.),w.ma('MULTIPLY',w.noise(12,3),16.))); w.set('Normal',w.bump(ri,.085,.0004,w.bump(w.noise(220,6,.7),.55,.0005))); return w.m
def celadon():
    w=Mt('celadon',Roughness=.14,Coat_Weight=.7,Coat_Roughness=.05,Subsurface_Weight=.2,Subsurface_Scale=.002); rr=rad(w); c=w.ramp(w.noise(18,4,.6),[(.3,'#aab7a6'),(.7,'#bcc7b6')]); c=w.mix(w.rng(rr,0,1,.084,.090),c,hx('#8a7a5c')); c=w.mix(w.rng(w.noise(700,2,.5),0,.4,.72,.76),c,hx('#7c8272')); w.set('Base Color',c); w.set('Normal',w.bump(w.noise(30,3),.18,.0016)); return w.m
def goldrim(bands):
    w=Mt('goldr',Roughness=.12,Subsurface_Weight=.2,Subsurface_Scale=.003,Coat_Weight=.4,Coat_Roughness=.04); rr=rad(w); f=None
    for a,b in bands: q=w.ma('MULTIPLY',w.rng(rr,0,1,a-.0002,a+.0001),w.rng(rr,1,0,b-.0001,b+.0002)); f=q if f is None else w.ma('MAXIMUM',f,q)
    w.set('Base Color',w.mix(f,hx('#f1eee8'),w.ramp(w.noise(120,4),[(.3,'#c08a30'),(.7,'#e0b45c')]))); w.set('Metallic',f); w.set('Roughness',w.rng(f,.12,.24)); w.set('Subsurface Weight',w.rng(f,.2,0)); w.set('Normal',w.bump(w.noise(26,3),.10,.0018)); return w.m
def ice(): # thick recycled glass: pale in the middle, sea green where it is deep, tiny bubbles, a breath of frost
    w=Mt('ice',Roughness=.10,IOR=1.45,Coat_Weight=.5,Coat_Roughness=.03,Subsurface_Weight=.9,Subsurface_Scale=.012,Subsurface_Radius=(.75,1,1)); rr=rad(w); c=w.ramp(w.ma('ADD',w.rng(rr,0,1,0,.142),w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(24,4,.6),.5),.16)),[(0,'#c3dcd9'),(.55,'#b4d3d0'),(.80,'#8dbab8'),(.93,'#5d9a9a'),(1,'#3f7f82')]); fr=w.ma('ADD',w.ma('MULTIPLY',w.noise(46,6,.72),.6),w.ma('MULTIPLY',w.noise(520,4,.7),.4)); k=w.rng(fr,0,1,.50,.66); c=w.mix(w.ma('MULTIPLY',k,.45),c,hx('#eef6f5')); v=w.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=300; tc=w.n('ShaderNodeTexCoord'); w.put(v.inputs['Vector'],tc.outputs['Object']); bu=w.ma('MULTIPLY',w.rng(v.outputs[0],1,0,.05,.16),w.rng(w.noise(120,3),0,1,.56,.62)); c=w.mix(w.ma('MULTIPLY',bu,.6),c,hx('#ffffff')); w.set('Base Color',c); w.set('Roughness',w.rng(k,.06,.40)); w.set('Normal',w.bump(bu,.4,.0004,w.bump(w.noise(30,3),.14,.002))); return w.m
def copper():
    w=Mt('copper',Metallic=1.); rr=rad(w); c=w.ramp(w.noise(40,6,.66),[(.28,'#8a5a42'),(.5,'#ab765a'),(.74,'#c99a80')]); c=w.mix(w.rng(w.noise(22,5,.7),0,.55,.56,.74),c,hx('#5e3a2a')); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(160,5,.68),.16,.40)); ri=w.ma('SINE',w.ma('ADD',w.ma('MULTIPLY',rr,2600.),w.ma('MULTIPLY',w.noise(20,3),6.))); w.set('Normal',w.bump(ri,.05,.0002,w.bump(w.noise(60,3,.6),.16,.0012))); return w.m
BR=Mt('brass',Metallic=1.,Base_Color=hx('#c79a4c'),Roughness=.26); BR.set('Normal',BR.bump(BR.noise(300,5,.7),.2,.0003)); BR=BR.m
def wob(o,a,seed):
    p=loc_(o); r=np.hypot(p[:,0],p[:,1]); t=np.arctan2(p[:,1],p[:,0]); C=np.stack([np.cos(t),np.sin(t),0*t],-1); k=ss(r,.07,.13); p[:,2]+=a*k*n3(C,1.4,seed); s=1+a*4*k*n3(C,1.8,seed+1); p[:,0]*=s; p[:,1]*=s; o.data.vertices.foreach_set('co',p.astype(np.float32).ravel()); o.data.update(); return o
def loc_(o): n=len(o.data.vertices); v=np.zeros(n*3,np.float32); o.data.vertices.foreach_get('co',v); return v.reshape(-1,3).astype(float)
WHITE=[(0,0),(.05,0),(.092,.0002),(.098,.0022),(.1025,.0062),(.108,.0080),(.128,.0106),(.146,.0144),(.1495,.0152),(.1510,.0145),(.1495,.0125),(.120,.0060),(.09,-.005),(.06,-.0085),(.0,-.0085)]
STONE=[(0,0),(.05,0),(.092,.0006),(.108,.0030),(.120,.0085),(.1265,.0140),(.1290,.0155),(.1310,.0145),(.1300,.0110),(.118,.0020),(.10,-.006),(.06,-.0085),(.0,-.0085)]
def pan():
    A=[lathe([(0,0),(.05,0),(.0755,.0002),(.0800,.0018),(.0825,.0062),(.0840,.0180),(.0850,.0235),(.0868,.0240),(.0868,.0215),(.0856,.0100),(.0845,.0010),(.0815,-.0050),(.070,-.0085),(.0,-.0085)],900,copper())]
    for a in(2.55,-.42):
        c,s=math.cos(a),math.sin(a); pts=[]
        for t in np.linspace(-1,1,9): u=t*.022; r_=.0862+.0235*(1-abs(t)**2.6); pts.append((c*r_-s*u,s*r_+c*u,.0165+.0060*(1-t*t)))
        A.append(tube(pts,[.0036,.0030,.0028,.0027,.0028,.0030,.0036],BR,24)); 
        for t in(-1,1): u=t*.022; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0042,location=(c*.0862-s*u,s*.0862+c*u,.0165),segments=40,ring_count=24); q=bpy.context.object; q.scale=(1,1,.8); q.data.materials.append(BR); bpy.ops.object.shade_smooth(); A.append(q)
    return A
MK=dict(clay=lambda:[wob(lathe(STONE,720,clay()),.0011,3)],bowl=lambda:[lathe([(0,0),(.05,0),(.0625,.0004),(.0720,.0040),(.0800,.0125),(.0865,.0250),(.0895,.0330),(.0912,.0342),(.0926,.0330),(.0905,.0230),(.0840,.0080),(.0740,-.0040),(.0560,-.0085),(.0,-.0085)],720,celadon())],gold=lambda:[lathe(WHITE,900,goldrim([(.0985,.1003),(.1440,.1500)]))],glass=lambda:[lathe([(0,0),(.05,0),(.094,.0004),(.108,.0036),(.122,.0082),(.134,.0125),(.1395,.0135),(.1420,.0112),(.1380,.0070),(.120,.0025),(.10,-.0035),(.06,-.0060),(.0,-.0060)],720,ice())],copper=pan)
def soupy(M): return lambda:[soupbowl(M()),soup('pumpkin','none')]
MK.update(white=lambda:[lathe(WHITE,720,porcelain())],soup_white=soupy(porcelain),soup_clay=soupy(clay),soup_gold=soupy(lambda:goldrim([(.0565,.0580),(.1065,.1115)])),soup_copper=soupy(copper),soup_glass=soupy(ice))
if __name__=='__main__':
    for n,f in MK.items():
        fn=f'out/pl_{n}.png' if pct>60 else f't/pl_{n}.png'
        if (ONLY and n not in ONLY) or (pct>60 and os.path.exists(fn)): continue
        b4=set(sc.objects); f(); shoot(fn,pct,spp); [bpy.data.objects.remove(x) for x in list(sc.objects) if x not in b4]
