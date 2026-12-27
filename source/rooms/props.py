from kit import *
from kit import _m
W=lambda:fabric('#f6f3ee',.15,.9,500,.12)
def panel(x0,x1,z0,z1,m,p,y=0,t=.018,w=.035):
    """picture-frame moulding on a wall facing -y at y"""
    for a,b,c,d in((x0,x1,z0,z0+w),(x0,x1,z1-w,z1),(x0,x0+w,z0+w,z1-w),(x1-w,x1,z0+w,z1-w)): box(a,b,y-t,y,c,d,m,.008,p)
    k=w*1.7
    for a,b,c,d in((x0+k,x1-k,z0+k,z0+k+.012),(x0+k,x1-k,z1-k-.012,z1-k),(x0+k,x0+k+.012,z0+k,z1-k),(x1-k-.012,x1-k,z0+k,z1-k)): box(a,b,y-t*.5,y,c,d,m,.003,p)
def bed(p,head='#7a4526',throw='#9a4f27',accent='#1f3b57',hh=1.25):
    """foot at y=0, head at y=2.1, wall at 2.25"""
    wd=wood('#2c190f','#5b3820',1.,.35)
    box(-1.0,1.0,-.02,2.12,.12,.26,wd,.015,p)
    for x in(-.9,.9):
        for y in(.08,2.0): box(x-.03,x+.03,y-.03,y+.03,0,.12,brass(),.004,p)
    box(-.95,.95,0,2.1,.26,.6,W(),.07,p,5)
    lib('duvet_m',W(),(0,0,.0),p=p)
    # channel-tufted headboard
    hb=velvet(head) if head!='leather' else None; n=11; w=2.3/n
    for i in range(n):
        o=box(-1.15+i*w+.002,-1.15+(i+1)*w-.002,2.13,2.24,.15,hh,hb,.045,p,6)
    pl=W()
    for x in(-.47,.47):
        lib('pilB_m',pl,(x,1.86,.90),(math.radians(68),0,random.uniform(-.04,.04)),p=p)
        lib('pilB_m',pl,(x,1.66,.86),(math.radians(60),0,random.uniform(-.06,.06)),p=p)
    for x in(-.33,.33): lib('pilS_m',velvet(accent),(x,1.46,.83),(math.radians(58),0,random.uniform(-.1,.1)),(.92,.92,.85),p=p)
    lib('pilL_m',velvet(throw),(0,1.27,.76),(math.radians(52),0,.02),(.95,.9,.9),p=p)
    # throw blanket draped at the foot: follows duvet profile
    v=[];f=[];nx=90;ny=22;rnd=random.Random(3)
    for j in range(ny+1):
        for i in range(nx+1):
            s=-1.5+3*i/nx; y=.16+.56*j/ny; a=1.0; r=.07; top=.672
            if abs(s)<a: x,z=s,top
            else:
                d=abs(s)-a; q=min(d/(r*1.57),1); x=a+r*math.sin(q*1.57); z=top-r*(1-math.cos(q*1.57))-max(0,d-r*1.57); x=math.copysign(x,s)
            wv=noise.noise(Vector((x*2.2,y*5,z*2)))*.014+noise.noise(Vector((x*6,y*9,z*5)))*.005; hang=max(0,abs(s)-a)
            v.append((x+math.copysign(abs(wv)+.03*hang*math.sin(y*28)+.012,s) if abs(s)>a else x, y+noise.noise(Vector((s*2,j*.3,0)))*.03, z+abs(wv)))
    for j in range(ny):
        for i in range(nx): k=j*(nx+1)+i; f.append((k,k+1,k+nx+2,k+nx+1))
    o=mesh('throw',v,f,fabric(throw,.6,.9,240,.5),True,p); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.014; s.offset=1; sb=o.modifiers.new('b','SUBSURF'); sb.levels=sb.render_levels=1
def lamp(p,loc,shade='#efe3cf',e=22,s=1.,stem=True):
    g=empty(loc,0,s,p); cyl(.075,0,.018,brass(),p=g); 
    if stem: cyl(.009,.018,.36,brass(),p=g); sph(.05,(0,0,.07),marble('#2a2624','#8a7d70',4.,.15),g)
    m,w=_shade(shade); o=lathe([(.135,.30),(.105,.52)],m,p=g,n=64); light('POINT',(0,0,.41),e,'#ffc27d',.04,p=g); sph(.028,(0,0,.4),glow('#ffd9a3',12),g,16); return g
_sh={}
def _shade(col):
    if col not in _sh:
        m,w=base('shade',col,.8); t=w.t; out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; tl=w.n('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=hexc(col); mx=w.n('ShaderNodeMixShader',i_0=.55); w.l(w.p.outputs[0],mx.inputs[1]); w.l(tl.outputs[0],mx.inputs[2]); w.l(mx.outputs[0],out.inputs[0]); _sh[col]=(m,w)
    return _sh[col]
def nightstand(p,x,y,w=.5):
    g=empty((x,y,0),0,1,p); wd=wood('#2c190f','#5b3820',1.,.35); box(-w/2,w/2,-.2,.2,.16,.52,wd,.012,g); box(-w/2+.02,w/2-.02,-.207,-.2,.19,.335,wd,.004,g); box(-w/2+.02,w/2-.02,-.207,-.2,.345,.49,wd,.004,g)
    for z in(.262,.418): box(-.05,.05,-.222,-.214,z-.005,z+.005,brass(),.002,g)
    for a in(-1,1):
        for b in(-1,1): cyl(.012,0,.16,brass(),a*(w/2-.04),b*.16,g)
    box(-w/2-.005,w/2+.005,-.205,.205,.52,.54,marble(),.004,g); return g
def sofa(p,loc,rz,col='#1f3b57',s=1): 
    return put('GlamVelvetSofa',loc,rz,s,{'fabric':recolor('GlamVelvetSofa','fabric',col),'feet':brass(),'legs':brass()},p=p)
def chair(p,loc,rz,col='#9a4f27',s=1.):
    return put('SheenChair',loc,rz,s,{'fabric':recolor('SheenChair','fabric',col)},('label',),p)
def plant(p,loc,rz=0,s=1.,pot='#2a2725'):
    return put('DiffuseTransmissionPlant',loc,rz,s,None,(),p)
def sidetable(p,loc,r=.3,h=.45,top=None):
    g=empty(loc,0,1,p); cyl(r,h-.025,h,top or marble(),p=g,bev=.006,n=72); cyl(.02,.02,h-.025,brass(),p=g); cyl(r*.62,0,.02,brass(),p=g,n=64); return g
def flowers(p,loc,s=1.,rz=0): return put('GlassVaseFlowers',loc,rz,s,{'GlassTransmission':glass()},('Flowers1','GlassAlpha'),p) 
def teacup(p,loc,rz=0): return put('DiffuseTransmissionTeacup',loc,rz,1,p=p)
def book(p,loc,w,d,h,col,rz=0):
    g=empty(loc,rz,1,p); c=fabric(col,.1,.7,600,.2); box(-w/2,w/2,-d/2,d/2,0,.004,c,.001,g); box(-w/2,w/2,-d/2,d/2,h-.004,h,c,.001,g); box(-w/2,-w/2+.004,-d/2,d/2,0,h,c,.001,g); box(-w/2+.004,w/2-.004,-d/2+.004,d/2-.004,.004,h-.004,mat('pages','#efe9dc',.9),0,g)
def art(p,x0,x1,z0,z1,y,seed=1,cols=('#e8e0d4','#b4552d','#1f3b57','#d9a35c'),frame=None):
    fr=frame or brass(); t=.018
    for a,b,c,d in((x0,x1,z0,z0+t),(x0,x1,z1-t,z1),(x0,x0+t,z0,z1),(x1-t,x1,z0,z1)): box(a,b,y-.035,y,c,d,fr,.002,p)
    key=('art',seed)+cols
    if key not in _m:
        m,w=base('art',cols[0],.75); tc=w.n('ShaderNodeTexCoord'); mp=w.n('ShaderNodeMapping'); mp.inputs['Location'].default_value=(seed*3.1,0,seed*1.7); mp.inputs['Scale'].default_value=(.7,1,1.5); w.l(tc.outputs['Object'],mp.inputs[0]); n=w.n('ShaderNodeTexNoise',i_Scale=1.5,i_Detail=2.5,i_Distortion=.7); w.l(mp.outputs[0],n.inputs['Vector'])
        r=w.ramp(n.outputs[0],[(0,cols[2]),(.40,cols[2]),(.415,cols[0]),(.53,cols[0]),(.545,cols[3]),(.60,cols[3]),(.612,cols[1])]); w.l(r,w.p.inputs['Base Color']); n2=w.n('ShaderNodeTexNoise',i_Scale=60.,i_Detail=6.); w.l(tc.outputs['Object'],n2.inputs['Vector']); w.bump(n2.outputs[0],.35,.003); _m[key]=m
    box(x0+t,x1-t,y-.02,y,z0+t,z1-t,_m[key],0,p)
def rug(p,x0,x1,y0,y1,col='#cfc4b4',bord='#1f3b57',z=.0):
    b=fabric(bord,.5,.95,260,.9); c=fabric(col,.5,.95,260,.9); box(x0,x1,y0,y1,z,z+.012,b,.005,p); box(x0+.12,x1-.12,y0+.12,y1-.12,z+.003,z+.0135,c,.004,p); 
def globe(p,loc,r=.09,e=30,rod=None,col='#ffcf94',s=7):
    g=empty(loc,0,1,p); sph(r,(0,0,0),glow(col,s),g,40); cyl(.022,r*.92,r+.035,brass(),p=g)
    if rod: cyl(.005,r+.03,rod-loc[2],brass(),p=g,bev=.001,n=16)
    if e: l=light('POINT',(0,0,0),e,'#ffc27d',r*1.02,p=g,vis=False)
    return g
def wineglass(p,loc,fill=None,s=1.):
    g=empty(loc,0,s,p); prof=[(0,.002),(.034,.003),(.035,.005),(.012,.009),(.0045,.02),(.0038,.05),(.004,.085),(.012,.094),(.028,.108),(.038,.128),(.040,.148),(.036,.175),(.031,.205),(.0300,.206),(.0296,.205),(.0346,.175),(.0386,.148),(.0366,.129),(.027,.110),(.011,.097),(0,.095)]
    lathe(prof,glass(),p=g,n=56)
    if fill: lathe([(0,.0955),(.0108,.0975),(.0266,.1105),(.0362,.1293),(.0378,.139),(.0378,.140),(0,.140)],liquid(fill),p=g,n=56)
    return g
@cached
def liquid(c): return base('liq',c,0,Transmission_Weight=.85,IOR=1.33)[0]
def plate(p,loc,r=.14,m=None):
    k=r/.14; return lathe([(0,.004),(.07*k,.004),(.072*k,0),(.076*k,0),(.08*k,.004),(.12*k,.014),(.14*k,.019),(.141*k,.0205),(.139*k,.0215),(.12*k,.017),(.085*k,.0085),(.075*k,.007),(0,.007)],m or mat('china','#f7f5f1',.12,Coat_Weight=.5),loc,80,p)
def candle(p,loc,h=.07,r=.028,e=3):
    g=empty(loc,0,1,p); lathe([(0,.003),(r+.008,.003),(r+.012,.008),(r+.012,h+.03),(r+.0105,h+.03),(r+.0105,.009),(0,.008)],glass(),p=g); m=mat('wax','#fff1d8',.5,Subsurface_Weight=.6,Emission_Color=hexc('#ff9d45'),Emission_Strength=.6); cyl(r,.009,h*.72,m,p=g); sph(.0055,(0,0,h*.72+.014),glow('#ffb45e',60),g,16,(1,1,2.4)); light('POINT',(0,0,h*.72+.03),e,'#ff9d4d',.012,p=g,vis=False); return g
