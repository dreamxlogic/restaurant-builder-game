"""python3 room5.py style pct spp outdir [variants]   one build, every variant"""
import sys
from food import *
import props
from props import _shade
from food import _oil
import phys as PH, dish2 as D, numpy as np
from phys import M as MM
from dish2 import once
PH.S=100.
ST,pct,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; VS=sys.argv[5] if len(sys.argv)>5 else 'ABC'
sc=reset(); LGN=('win','pend','bar','small','view')
for n_ in LGN: l_=bpy.context.view_layer.lightgroups.add(); l_.name=n_
random.seed(8); rnd=random.Random(2); sc.cycles.adaptive_threshold=.025
NW=('#48423d','#a49b91')
S=dict(
 velvet=dict(trim='#7d736a',ceil='#6a5f57',top=('#211f1e','#37322f'),pend=('globe','dome','ring'),decor=('arch','art','gilt'),warm='#ffd2a0',avg='#6d655c'),
 airy=dict(trim='#efeae2',ceil='#f4f1ec',top=('#efece7','#c9c2ba'),pend=('paper','cone','rattan'),decor=('round','art2','plates'),warm='#ffe6cc',avg='#a8957a'),
 bistro=dict(trim='#e6d9c4',ceil='#e9dcc6',top=('#d8cdbd','#b3a593'),pend=('dome','cluster','school'),decor=('frames','slate','arch'),warm='#ffca92',avg='#8d7a62'))[ST]
for v_ in S.values(): pass
S['wood']=NW
X0,X1,Y0,Y1,H=-4.0,4.0,-3.2,5.2,3.7
VAR=[None]
_lk0=kit.link if 'kit' in globals() else None
LG=['pend']
def lg(n): LG[0]=n
import kit; kit.LGH[0]=LG
_link=link
import kit
_l0=kit.link
def _l1(o,p=None):
    if VAR[0]: o['var']=VAR[0]
    return _l0(o,p)
kit.link=_l1; props.link=_l1; link=_l1
import food as _fd; _fd.link=_l1; D.link=_l1
T_='/home/claude/hc/assets/bt512/../pbrt/bistro/textures/'
def imgnode(w,p,data=False,vec=None,alpha=False):
    x=w.n('ShaderNodeTexImage'); x.image=bpy.data.images.load(p,check_existing=True); x.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; vec and w.l(vec,x.inputs['Vector']); return x.outputs[0]
def flat(w,axis,sc):
    """photograph laid along the grain, offset per object"""
    s_=w.sep(w.obj); i='xyz'.index(axis); o=[s_[k] for k in range(3) if k!=i]; oi=w.n('ShaderNodeObjectInfo').outputs['Random']; c=w.n('ShaderNodeCombineXYZ'); w.l(w.math('MULTIPLY_ADD',s_[i],sc,w.math('MULTIPLY',oi,7.3)),c.inputs[0]); w.l(w.math('MULTIPLY_ADD',w.math('ADD',o[0],o[1]),sc,w.math('MULTIPLY',oi,3.7)),c.inputs[1]); return c.outputs[0]
@cached
def rwood(c1,c2,scale=1.,r=.32,axis='x',coat=.35):
    w=MM('rwood',c1,r,Coat_Weight=coat,Coat_Roughness=.12); t=imgnode(w,T_+'MASTER_Wood_Polished_BaseColor.png',False,flat(w,axis,1.15*scale)); bw=w.n('ShaderNodeRGBToBW'); w.l(t,bw.inputs[0]); big=w.noise(2.2,3); fv=flat(w,axis,1.); mp=w.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.3,15.,15.); w.l(fv,mp.inputs[0]); gn=w.n('ShaderNodeTexNoise',i_Scale=1.,i_Detail=7.,i_Roughness=.62,i_Distortion=1.1); w.l(mp.outputs[0],gn.inputs['Vector']); mp2=w.n('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(3.,95.,95.); w.l(fv,mp2.inputs[0]); gf=w.n('ShaderNodeTexNoise',i_Scale=1.,i_Detail=4.,i_Roughness=.7); w.l(mp2.outputs[0],gf.inputs['Vector'])
    g=w.math('ADD',w.math('ADD',w.math('MULTIPLY',gn.outputs[0],.62),w.math('MULTIPLY',gf.outputs[0],.26)),w.math('MULTIPLY',big,.12)); w.col(w.ramp(g,[(.33,c1),(.50,c2),(.68,'#d8d0c6')])); sm=w.noise(6.,5,.7); w.set('Roughness',w.rng(sm,r-.10,r+.16)); w.bumps((g,.30,.0010)); return w.m
def wood(c1='#4a2c1a',c2='#7a4d2e',scale=1.,r=.38,axis='x'): return rwood(c1,c2,scale,r,axis)
@cached
def plankmat(c1,c2,r=.3):
    w=MM('plank',c1,r,Coat_Weight=.3,Coat_Roughness=.14); at=w.n('ShaderNodeAttribute',attribute_name='rnd'); uv=w.n('ShaderNodeUVMap'); mp=w.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.25,1.25,1); w.l(uv.outputs[0],mp.inputs[0]); t=imgnode(w,T_+'MASTER_Wood_Polished_BaseColor.png',False,mp.outputs[0]); bw=w.n('ShaderNodeRGBToBW'); w.l(t,bw.inputs[0]); g=w.math('ADD',bw.outputs[0],w.math('MULTIPLY_ADD',at.outputs['Fac'],.20,-.10)); w.col(w.ramp(g,[(.04,c1),(.36,c2)])); sm=w.noise(3.2,6,.72); w.set('Roughness',w.rng(sm,r-.12,r+.20)); w.bumps((bw.outputs[0],.4,.0010),(w.noise(1.5,2),.05,.004)); return w.m
@cached
def marble(c='#f1efec',v='#8d8a87',scale=1.6,r=.12,amt=.055):
    dark=hexc(c)[0]<.2; w=MM('marble',c,r,Coat_Weight=.4,Coat_Roughness=.03); d=w.noise(1.1,4,.55,1.2); vec=w.n('ShaderNodeVectorMath',operation='ADD'); cc=w.n('ShaderNodeCombineXYZ'); w.l(w.math('MULTIPLY',d,1.6),cc.inputs[0]); w.l(w.math('MULTIPLY',w.noise(1.7,4),1.3),cc.inputs[1]); w.l(w.rob,vec.inputs[0]); w.l(cc.outputs[0],vec.inputs[1])
    def vein(sc,wd): n=w.noise(sc,7,.56,.35,vec.outputs[0]); return w.math('SUBTRACT',1.,w.math('MINIMUM',w.math('DIVIDE',w.math('ABSOLUTE',w.math('SUBTRACT',n,.5)),wd),1.))
    v1=w.math('POWER',vein(1.05,.030 if not dark else .012),1.6); v2=w.math('MULTIPLY',vein(2.7,.013 if not dark else .006),.55); mask=w.noise(.9,3); vv=w.math('MULTIPLY',w.math('MAXIMUM',v1,v2),w.rng(mask,.15,1.)); cloud=w.ramp(w.noise(1.4,5,.6,.8),[(.3,'#dcd8d2' if not dark else '#1a1817'),(.7,'#ffffff' if not dark else '#2a2725')]); bs=w.mix(1. if not dark else 0.,c,cloud,'MULTIPLY') if not dark else cloud; w.col(w.mix(vv,bs,v)); w.set('Roughness',w.rng(w.noise(5,6,.7),.05,.20)); return w.m
@cached
def plaster(col,r=.9):
    w=MM('plaster',col,r); n=imgnode(w,T_+'MASTER_Interior_01_Plaster_Normal.png',True); im=[q for q in w.t.nodes if q.type=='TEX_IMAGE'][-1]; im.projection='BOX'; im.projection_blend=.2; mp=w.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.8,.8,.8); w.l(w.obj,mp.inputs[0]); w.l(mp.outputs[0],im.inputs['Vector']); nm=w.n('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.22; w.l(im.outputs[0],nm.inputs['Color']); w.l(nm.outputs[0],w.p.inputs['Normal']); b=w.noise(1.3,5,.6); w.col(w.mix(.5,col,w.ramp(b,[(.3,'#e9e5e0'),(.7,'#ffffff')]),'MULTIPLY')); return w.m
@cached
def brass(r=.22):
    w=MM('metal','#d6d4d0',r,Metallic=1.); a=w.noise(8,6,.7); w.set('Roughness',w.rng(a,max(.06,r-.10),r+.04)); w.col(w.ramp(w.noise(5,5),[(.3,'#cdcbc6'),(.7,'#dedcd8')])); return w.m
props.brass=brass; props.marble=marble
@cached
def opal(col,s_):
    """blown glass globe: brighter toward the bulb, softer at the rim"""
    w=MM('opal','#fff4e4',.06,Coat_Weight=1.,Coat_Roughness=.02); lw=w.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; f=w.ramp(lw.outputs['Facing'],[(0,'#ffffff'),(.55,'#b9b9b9'),(1,'#4a4a4a')]); w.l(w.mix(1.,col,f,'MULTIPLY'),w.p.inputs['Emission Color']); w.p.inputs['Emission Strength'].default_value=s_; return w.m
br=brass(); 
NEU='#cfcac3'
wl=plaster('#cbc6c0',.8); trim=mat('trimd',S['trim'],.45); wal=wood(*S['wood'],1.,.3,'z'); walx=wood(*S['wood'],1.,.28,'x'); topm=marble(S['top'][0],S['top'][1],2.,.13,.03)
# ---------------- floor
cat('floor'); fm=bpy.data.materials.new('floor'); fm.use_nodes=True; t_=fm.node_tree; t_.nodes.clear(); fn=t_.nodes.new
MODE=fn('ShaderNodeValue'); MODE.outputs[0].default_value=0; df=fn('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(.5,.5,.5,1); fr_=fn('ShaderNodeFresnel'); fr_.inputs[0].default_value=1.5; g1=fn('ShaderNodeBsdfGlossy'); g1.inputs['Roughness'].default_value=.045; g2=fn('ShaderNodeBsdfGlossy'); g2.inputs['Roughness'].default_value=.27; bk=fn('ShaderNodeEmission'); bk.inputs[1].default_value=0
def mm_(op,a,b=None):
    x=fn('ShaderNodeMath'); x.operation=op
    for i,v in enumerate((a,b)):
        if v is None: continue
        if hasattr(v,'links'): t_.links.new(v,x.inputs[i])
        else: x.inputs[i].default_value=v
    return x.outputs[0]
def mix_(f,a,b): x=fn('ShaderNodeMixShader'); (t_.links.new(f,x.inputs[0]) if hasattr(f,'links') else setattr(x.inputs[0],'default_value',f)); t_.links.new(a,x.inputs[1]); t_.links.new(b,x.inputs[2]); return x.outputs[0]
gl_=mix_(mm_('GREATER_THAN',MODE.outputs[0],1.5),g1.outputs[0],g2.outputs[0]); gl_=mix_(fr_.outputs[0],bk.outputs[0],gl_); cam_=mix_(mm_('GREATER_THAN',MODE.outputs[0],.5),df.outputs[0],gl_)
da=fn('ShaderNodeBsdfDiffuse'); da.inputs[0].default_value=hexc(S['avg']); g3=fn('ShaderNodeBsdfGlossy'); g3.inputs['Roughness'].default_value=.2; oth=mix_(.05,da.outputs[0],g3.outputs[0]); lp_=fn('ShaderNodeLightPath'); o_=fn('ShaderNodeOutputMaterial'); t_.links.new(mix_(lp_.outputs['Is Camera Ray'],oth,cam_),o_.inputs[0]); box(X0,X1,Y0,Y1,-.03,0,fm,0)
def reeded(x0,x1,y,z0,z1,m,pitch=.05,r=.024):
    n=max(1,round((x1-x0)/pitch)); k=10; P_=[]
    for i in range(n):
        for j in range(k): a=math.pi*j/k; P_.append((x0+(i+.5-.5*math.cos(a))*(x1-x0)/n,y-r*math.sin(a)**.8))
    P_.append((x1,y)); q=len(P_); return mesh('reed',[(a,b,z0) for a,b in P_]+[(a,b,z1) for a,b in P_],[(i,i+1,q+i+1,q+i) for i in range(q-1)],m)
def tilewall(x0,x1,z0,z1,y,tw,th,m,seed=1,gap=.0022,run=False,tilt=.007,t=.009):
    q=random.Random(seed); v=[];f=[];rn=[]; nx=round((x1-x0)/tw); nz=max(1,round((z1-z0)/th)); tw=(x1-x0)/nx; th=(z1-z0)/nz
    for j in range(nz):
        for i in range(-1 if run and j%2 else 0,nx):
            a=x0+(i+(.5 if run and j%2 else 0))*tw; b=min(x1,a+tw); a=max(x0,a)
            if b-a<.01: continue
            c=z0+j*th; d=c+th; a+=gap/2;b-=gap/2;c+=gap/2;d-=gap/2; sx,sz=q.gauss(0,tilt),q.gauss(0,tilt); r=q.random(); e=.0035; k=len(v); cx,cz=(a+b)/2,(c+d)/2; Y=lambda x,z:y-t+(x-cx)*sx+(z-cz)*sz+q.gauss(0,.00025)
            v+=[(a,y,c),(b,y,c),(b,y,d),(a,y,d),(a+e*.2,Y(a,c)+e*.7,c+e*.2),(b-e*.2,Y(b,c)+e*.7,c+e*.2),(b-e*.2,Y(b,d)+e*.7,d-e*.2),(a+e*.2,Y(a,d)+e*.7,d-e*.2),(a+e,Y(a,c),c+e),(b-e,Y(b,c),c+e),(b-e,Y(b,d),d-e),(a+e,Y(a,d),d-e)]; rn+=[r]*12
            for u in(0,4): f+=[(k+u+w,k+u+(w+1)%4,k+u+4+(w+1)%4,k+u+4+w) for w in range(4)]
            f.append((k+8,k+9,k+10,k+11))
    o=mesh('tiles',v,f,m,True); at=o.data.attributes.new('rnd','FLOAT','POINT'); at.data.foreach_set('value',rn); box(x0,x1,y-.002,y+.004,z0,z1,mat('grout_'+ST,{'velvet':'#1a1614','airy':'#d8d0c2','bistro':'#6b6258'}[ST],.95),0); return o
@cached
def glaze(c1,c2,r=.08):
    w=MM('glaze',c1,r,Coat_Weight=.6,Coat_Roughness=.03); at=w.n('ShaderNodeAttribute',attribute_name='rnd'); n=w.noise(9,5,.6); w.col(w.ramp(w.math('ADD',w.math('MULTIPLY',at.outputs['Fac'],.7),w.math('MULTIPLY',n,.3)),[(.1,c1),(.5,c2),(.95,c1)])); w.set('Roughness',w.rng(w.noise(14,5,.7),.04,.20)); w.bumps((w.noise(26,4,.6),.22,.0016)); return w.m
def archbay(x0,x1,zs,z1,y,th,m,edge=None,rise=None):
    n=36; r=(x1-x0)/2; h=rise or min(r,z1-.10-zs); cx=(x0+x1)/2; C=[(cx-r*math.cos(math.pi*i/n),zs+h*math.sin(math.pi*i/n)) for i in range(n+1)]; v=[];f=[]
    for x,z in C: v+=[(x,y,z),(x,y,z1),(x,y+th,z)]
    for i in range(n): a=3*i; f+=[(a,a+3,a+4,a+1),(a+3,a,a+2,a+5)]
    o=mesh('archbay',v,f,m,True); o.data.set_sharp_from_angle(angle=math.radians(40)); 
    if edge: tube([(x,y-.004,z) for x,z in C],.010,edge,smooth=False)
def tinceil(z,m,t=.62):
    n=22; nx,ny=round((X1-X0)/t),round((Y1-Y0)/t); u=np.linspace(0,1,n,endpoint=False); gx=np.concatenate([X0+(i+u)*(X1-X0)/nx for i in range(nx)]+[[X1]]); gy=np.concatenate([Y0+(j+u)*(Y1-Y0)/ny for j in range(ny)]+[[Y1]]); a,b=np.meshgrid(((gx-X0)/(X1-X0)*nx)%1-.5,((gy-Y0)/(Y1-Y0)*ny)%1-.5,indexing='ij'); s_=lambda v,p,q: np.clip((v-p)/(q-p),0,1)**2*(3-2*np.clip((v-p)/(q-p),0,1)); mx=np.maximum(np.abs(a),np.abs(b)); r=np.hypot(a,b); hh=.012*s_(mx,.44,.49)-.010*(s_(mx,.36,.39)-s_(mx,.41,.44))+.016*(1-s_(r,.20,.30))-.012*(1-s_(r,.10,.14))+.006*(1-s_(r,.02,.06)); A_,B_=np.meshgrid(gx,gy,indexing='ij'); v=np.stack([A_,B_,z-hh*2.],-1).reshape(-1,3); q=len(gy); f=[(i*q+j,i*q+j+1,(i+1)*q+j+1,(i+1)*q+j) for i in range(len(gx)-1) for j in range(q-1)]; mesh('tin',v.tolist(),f,m,True)
# ---------------- shell
cat('none'); box(X0,X1,Y0,Y1,H,H+.1,plaster(S['ceil']),0)
if ST=='bistro': tinceil(H-.004,mat('tinp','#dccdb2',.24,Coat_Weight=.3,Coat_Roughness=.2))
for i,(d,h) in enumerate(((.06,.16),(.11,.1),(.16,.05))): box(X0,X1,Y1-d,Y1,H-h,H,trim,.01); box(X0,X0+d,Y0,Y1,H-h,H,trim,.01); box(X1-d,X1,Y0,Y1,H-h,H,trim,.01)
if ST!='bistro':
    bm_=walx if ST=='airy' else trim
    for x in(-2.65,-1.33,0,1.33,2.65) if ST=='airy' else (-2,0,2): box(x-.08,x+.08,Y0,Y1,H-.19 if ST=='airy' else H-.14,H,bm_,.012)
    if ST=='velvet':
        for y in(-1.4,.9,3.2): box(X0,X1,y-.075,y+.075,H-.125,H,bm_,.012)
        for x0_,x1_ in((-4,-2),(-2,0),(0,2),(2,4)):
            for y0_,y1_ in((-3.2,-1.4),(-1.4,.9),(.9,3.2),(3.2,5.2)): e_=.16; [box(a,b,c,d,H-.03,H,br,.004) for a,b,c,d in((x0_+e_,x1_-e_,y0_+e_,y0_+e_+.014),(x0_+e_,x1_-e_,y1_-e_-.014,y1_-e_),(x0_+e_,x0_+e_+.014,y0_+e_,y1_-e_),(x1_-e_-.014,x1_-e_,y0_+e_,y1_-e_))]
cat('wall'); box(X0,X1,Y1,Y1+.15,0,H,wl,0); box(X0-.15,X0,Y0,Y1,0,H,wl,0)
box(X1,X1+.2,Y0,Y1,0,.75,wl,0); box(X1,X1+.2,Y0,Y1,3.1,H,wl,0)
for y in(-3.2,-1.35,.5,2.35,4.2): box(X1,X1+.2,y-(.0 if y==-3.2 else .16),(Y1 if y>4 else y+.16),.75,3.1,wl,0)
cat('none'); box(X0,X1,Y0-.15,Y0,0,H,plaster('#8b857e'),0)
L=empty((X0,0,0),math.pi/2)
if ST=='bistro':   # wainscot on back wall
    box(X0,-2.5,Y1-.03,Y1,0,1.12,walx,.004); box(X0,-2.5,Y1-.05,Y1,1.12,1.17,walx,.01); box(3.3,X1,Y1-.03,Y1,0,1.12,walx,.004)
    for i in range(9): x=X0+.08+i*.17; box(x,x+.14,Y1-.045,Y1-.03,.12,1.05,wal,.008)
else:
    cat('wall'); panel(X0+.25,-2.65,.2,1.0,wl,None,Y1); box(X0,-2.42,Y1-.035,Y1,1.10,1.16,wl,.012); box(X0,-2.42,Y1-.022,Y1,1.16,1.185,wl,.006); cat('none'); box(X0,-2.4,Y1-.03,Y1,0,.13,trim,.006)
# ---------------- wall decor (left wall)
cat('decor'); mir=mat('mirror','#d9d3ca',.03,1)
def arch(cx,w,z0,zs,y,m,p,fr=None):
    n=28; pts=[(cx-w/2,z0)]+[(cx-w/2*math.cos(math.pi*i/n),zs+w/2*math.sin(math.pi*i/n)) for i in range(n+1)]+[(cx+w/2,z0)]
    mesh('arch',[(x,y,z) for x,z in pts],[tuple(range(len(pts)))],m,False,p)
    if fr: tube([(x,y-.01,z) for x,z in pts]+[(cx-w/2,y-.01,z0)],.018,fr,p,smooth=False)
cs=(-2.1,-.35,1.4,3.15); _m=kit._m
def art5(p,x0,x1,z0,z1,y,name,frame,fw=.028,mount=0.):
    """a real picture: moulded frame, mount, and a sheet of old glass or varnish"""
    for k_,(d_,w_) in enumerate(((.042,fw),(.030,fw*1.45))):
        for a,b,c,d in((x0,x1,z0,z0+w_),(x0,x1,z1-w_,z1),(x0,x0+w_,z0+w_,z1-w_),(x1-w_,x1,z0+w_,z1-w_)): box(a,b,y-d_,y,c,d,frame,.006 if k_==0 else .003,p)
    f_=fw*1.4; X_0,X_1,Z_0,Z_1=x0+f_,x1-f_,z0+f_,z1-f_; key='art_'+name
    if key not in _m: w=MM(key,'#ffffff',.42,Coat_Weight=.5,Coat_Roughness=.10); uv_=w.n('ShaderNodeUVMap'); w.col(imgnode(w,f'/home/claude/hc/g/art/{name}.png',False,uv_.outputs[0])); w.bumps((w.noise(90,4,.6),.10,.0006)); _m[key]=w.m
    asp=(X_1-X_0)/(Z_1-Z_0); u=min(1.,asp/.75)/2; v=min(1.,.75/asp)/2; q_=mesh('pic',[(X_0,y-.018,Z_0),(X_1,y-.018,Z_0),(X_1,y-.018,Z_1),(X_0,y-.018,Z_1)],[(0,1,2,3)],_m[key],False,p); ul=q_.data.uv_layers.new(name='UVMap'); [setattr(ul.data[k_],'uv',t_) for k_,t_ in enumerate(((.5-u,.5-v),(.5+u,.5-v),(.5+u,.5+v),(.5-u,.5+v)))]
def hang(dk):
  if dk=='arch':
      for c in cs: arch(c,1.25,1.35,2.45,-.012,mir,L,br)
  elif dk=='round':
      for c in cs: o=lathe([(0,0),(.52,0)],mir,(c,-.014,2.12),64,L); o.rotation_euler=(math.pi/2,0,0); tube([(c+.53*math.cos(a),-.02,2.12+.53*math.sin(a)) for a in [k*math.pi/16 for k in range(32)]],.02,walx,L,True)
  elif dk in('art','art2'):
      pal=(('#e8e0d4','#6e2f2c','#22384f','#b98f4f'),('#d9cfc0','#22384f','#6e2f2c','#caa56a')) if dk=='art' else (('#f3efe8','#a9b39c','#7d8f8a','#d9b99a'),('#efe9df','#d3a98c','#8fa3a0','#c9bfae'))
      for k,c in enumerate(cs): art5(L,c-.50,c+.50,1.42,2.75,-.004,(('oil3','oil0','oil2','oil3') if dk=='art' else ('print2','print0','print3','print1'))[k],br if dk=='art' else walx,.030 if dk=='art' else .022)
  elif dk=='frames':
      q=random.Random(5)
      for k,c in enumerate(cs):
          for dx,z0,w,h in((-.42,1.45,.5,.62),(.18,1.45,.42,.42),(.18,1.97,.52,.66),(-.36,2.17,.4,.46)): art5(L,c+dx-.05,c+dx-.05+w,z0,z0+h,-.004,'post%d'%((k*2+int(dx>0)+2*int(z0>1.9))%4),walx if q.random()<.6 else br,.016)
  elif dk=='slate':
      sl_=MM('slate','#23282a',.72); uv_=sl_.n('ShaderNodeUVMap'); sl_.col(imgnode(sl_,'/home/claude/hc/g/slate.png',False,uv_.outputs[0]))
      for c in cs:
          for a_,b_,c_,d_ in((c-.64,c+.64,1.40,1.47),(c-.64,c+.64,2.80,2.87),(c-.64,c-.57,1.47,2.80),(c+.57,c+.64,1.47,2.80)): box(a_,b_,-.045,0,c_,d_,walx if d_-c_<.1 else wal,.010,L)
          q_=mesh('slate',[(c-.575,-.018,1.465),(c+.575,-.018,1.465),(c+.575,-.018,2.805),(c-.575,-.018,2.805)],[(0,1,2,3)],sl_.m,False,L); u_=q_.data.uv_layers.new(name='UVMap'); [setattr(u_.data[k_],'uv',v_) for k_,v_ in enumerate(((0,0),(1,0),(1,1),(0,1)))]; box(c-.4,c+.4,-.075,-.045,1.385,1.40,walx,.004,L)
      
  elif dk=='gilt':
    q=random.Random(9)
    for k,c in enumerate(cs):
        for dx,z0,w,h in((-.50,1.50,.62,.84),(.20,1.50,.36,.46),(.20,2.04,.36,.30),(-.42,2.42,.44,.34),(.10,2.42,.42,.42)): art5(L,c+dx,c+dx+w,z0,z0+h,-.004,'oil%d'%q.randrange(5),br,.026)
  elif dk=='plates':
    q=random.Random(4)
    for c in cs:
        for dx,dz,r in((-.38,1.72,.15),(-.02,1.62,.11),(.30,1.80,.17),(-.20,2.08,.19),(.16,2.24,.13),(-.50,2.36,.11),(.46,2.22,.10),(-.10,2.52,.15),(.30,2.56,.12)): o=lathe([(0,.010),(r*.55,.010),(r*.62,.014),(r*.97,.034),(r,.036),(r*.98,.030),(r*.60,.004),(0,.0)],glaze(*q.choice((('#e9e2d2','#f6f1e6'),('#a9b5a4','#c0cab8'),('#c98f6e','#dba98a'),('#7f94a0','#9db0b8'))),.12),(c+dx,-.006,dz),64,L); o.rotation_euler=(math.pi/2,0,0)
for v_,dk in zip('ABC',S['decor']): VAR[0]=v_; cat('decor'); hang(dk)
VAR[0]=None
cat('none')
def sconce(p,x,z,e=16):
    lg('small'); cat('small');    g=empty((x,0,z),0,1,p); box(-.03,.03,-.02,0,-.11,.11,br,.006,g); tube([(0,-.02,0),(0,-.09,-.01),(0,-.11,.05)],.007,br,g); sph(.058,(0,-.11,.115),opal(S['warm'],4.2),g,28); light('POINT',(0,-.11,.115),e*(.35 if ST=='airy' else 1),'#ffb971',.06,p=g,vis=False); lg('pend'); cat('none')
for x in(-2.98,-1.22,.52,2.28,4.1): sconce(L,x,1.95)
# ---------------- banquette
vl=velvet(NEU) if ST!='bistro' else fabric(NEU,.1,.45,200,.15); by0,by1=-2.9,4.2
box(by0,by1,-.62,-.02,0,.16,wal,.01,L); cat('banq'); n_=5; [box(by0+k*(by1-by0)/n_+.004,by0+(k+1)*(by1-by0)/n_-.004,-.66,-.12,.16,.485,vl,.075,L,8) for k in range(n_)]
n=44; w=(by1-by0)/n
for i in range(n): box(by0+i*w+.001,by0+(i+1)*w-.001,-.215,-.03,.42,1.1,vl,.076,L,8)
cat('chair'); [lib('pilS_m',velvet(NEU) if ST!='bistro' else fabric(NEU,.1,.45,200,.15),(x,-.36,.70),(math.radians(66),0,random.uniform(-.25,.25)),(.80,.80,.75),p=L) for x in(-2.35,-.95,1.0,2.62,3.85)]
cat('none'); box(by0,by1,-.2,0,1.1,1.14,walx,.01,L); box(by0,by1,-.19,-.17,1.14,1.155,br,.003,L)
# ---------------- windows
fr=mat('ironw','#17120f' if ST!='airy' else '#efeae2',.4)
for a in(-3.04,-1.19,.66,2.51):
    b=a+1.53
    for k in(0,1/3,2/3,1): y=a+(b-a)*k; box(X1+.06,X1+.1,y-.015,y+.015,.75,3.1,fr,.003)
    for z in(.77,1.55,2.33,3.08): box(X1+.06,X1+.1,a,b,z-.015,z+.015,fr,.003)
    box(X1-.05,X1+.2,a-.02,b+.02,.72,.76,walx,.006)
m,w_=base('view','#000000',1); m.node_tree.nodes.clear(); t_=m.node_tree; e=t_.nodes.new('ShaderNodeEmission'); o_=t_.nodes.new('ShaderNodeOutputMaterial'); t_.links.new(e.outputs[0],o_.inputs[0])
lg('view'); cat('view'); vw=mesh('view',[(10.5,1.2,-2.6),(10.5,30,-2.6),(10.5,30,9.6),(10.5,1.2,9.6)],[(0,1,2,3)],m,False); vw.visible_shadow=False; vw.visible_diffuse=False; vw.visible_glossy=False; cat('none')
pg=bpy.data.materials.new('glasspane'); pg.use_nodes=True; pn=N(pg) if False else None; t_=pg.node_tree; t_.nodes.clear(); tr=t_.nodes.new('ShaderNodeBsdfTransparent'); gl_=t_.nodes.new('ShaderNodeBsdfGlossy'); gl_.inputs['Roughness'].default_value=.015; fz=t_.nodes.new('ShaderNodeFresnel'); fz.inputs[0].default_value=1.5; lp=t_.nodes.new('ShaderNodeLightPath'); mu=t_.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mx=t_.nodes.new('ShaderNodeMixShader'); o_=t_.nodes.new('ShaderNodeOutputMaterial'); t_.links.new(fz.outputs[0],mu.inputs[0]); t_.links.new(lp.outputs['Is Camera Ray'],mu.inputs[1]); m5=t_.nodes.new('ShaderNodeMath'); m5.operation='MULTIPLY'; m5.inputs[1].default_value=.42; t_.links.new(mu.outputs[0],m5.inputs[0]); t_.links.new(m5.outputs[0],mx.inputs[0]); t_.links.new(tr.outputs[0],mx.inputs[1]); t_.links.new(gl_.outputs[0],mx.inputs[2]); t_.links.new(mx.outputs[0],o_.inputs[0])
for a in(-3.04,-1.19,.66,2.51): mesh('pane',[(X1+.08,a,.77),(X1+.08,a+1.53,.77),(X1+.08,a+1.53,3.09),(X1+.08,a,3.09)],[(0,1,2,3)],pg,False)
dr={'velvet':velvet(NEU),'airy':sheer('#fbf6ec',.30),'bistro':fabric('#c9b48e',.2,.9,300,.4)}[ST]; e=empty((X1-.10,0,0),math.pi/2)
for a in(-3.04,-1.19,.66,2.51):
    if ST=='velvet': cat('banq')
    for c_,d_,sd in((a-.20,a+.12,1),(a+1.41,a+1.73,2)): curtain(c_,d_,.03,3.28,dr,7,.045,e,sd+int(a*10))
cat('none')
tube([(X1-.10,-3.2,3.32),(X1-.10,4.25,3.32)],.016,br,smooth=False); lg('pend')
# ---------------- bar
BY=Y1-1.55; box(-2.3,3.1,BY,BY+.6,0,1.02,wal,.01)
if ST=='velvet': reeded(-2.28,3.08,BY-.002,.13,.97,wal,.052,.025); box(-2.3,3.1,BY-.04,BY,0,.13,wal,.01); box(-2.3,3.1,BY-.034,BY,.97,1.0,br,.004)
elif ST=='airy': tilewall(-2.3,3.1,.10,.98,BY,.066,.22,glaze('#c9cfbd','#dfe3d3'),3); box(-2.3,3.1,BY-.012,BY,0,.10,walx,.004); box(-2.3,-2.27,BY-.014,BY,0,1.0,wal,.003); box(3.07,3.1,BY-.014,BY,0,1.0,wal,.003)
else:
    for i in range(9): x=-2.3+5.4*i/9; box(x+.03,x+.57,BY-.014,BY,.16,.93,wal,.006); [box(a,b,BY-.03,BY-.012,c,d,wal,.007) for a,b,c,d in((x+.05,x+.55,.18,.215),(x+.05,x+.55,.875,.91),(x+.05,x+.085,.215,.875),(x+.515,x+.55,.215,.875))]
    box(-2.3,3.1,BY-.035,BY,0,.13,wal,.01)
box(-2.38,3.18,BY-.1,BY+.66,1.02,1.075,topm,.014,seg=4); tube([(-2.3,BY-.14,.22),(3.1,BY-.14,.22)],.02,br,smooth=False); [tube([(x,BY-.02,.22),(x,BY-.14,.22)],.012,br,smooth=False) for x in(-2.1,-.8,.5,1.8,2.9)]
lg('bar'); cat('barl'); box(-2.3,3.1,BY-.035,BY-.028,1.0,1.012,glow('#ffb56b',5 if ST!='airy' else 1),0); lg('pend'); cat('none')
box(-2.35,3.15,Y1-.36,Y1,0,.95,wal,.01); COLX=(-2.35,-.52,1.31,3.11)
def amirror():
    w=MM('amir','#cbb79a',.05,Metallic=1.); n=w.noise(3.2,7,.72,.6); n2=w.noise(22,5,.7); w.col(w.ramp(w.math('ADD',w.math('MULTIPLY',n,.75),w.math('MULTIPLY',n2,.25)),[(.33,'#4d4030'),(.44,'#a08a6a'),(.60,'#cbb798')])); w.set('Roughness',w.rng(n,.03,.22)); return w.m
if ST=='velvet':
    box(-2.35,3.15,Y1-.05,Y1-.02,.95,3.35,amirror(),0)
    for x in(-.52,1.31): box(x+.022,x+.028,Y1-.054,Y1-.05,.95,3.3,br,0)
    for x in(-1.44,.42,2.21): [box(x-.002,x+.002,Y1-.0515,Y1-.05,.95,3.3,mat('seam','#1a140e',.5),0)]
    for x0_,x1_ in zip(COLX[:-1],COLX[1:]): archbay(x0_+.05,x1_,2.42,3.36,Y1-.345,.30,wal,br,.72)
    for x in COLX:
        box(x-.03,x+.08,Y1-.40,Y1-.02,.95,3.36,wal,.008); [cyl(.0085,1.12,3.12,wal,x-.012+k*.0185,Y1-.402,n=14) for k in range(5)]; box(x-.05,x+.10,Y1-.425,Y1-.02,.95,1.09,wal,.01); box(x-.05,x+.10,Y1-.425,Y1-.02,3.14,3.20,wal,.01); box(x-.04,x+.09,Y1-.415,Y1-.02,1.09,1.10,br,.003); box(x-.04,x+.09,Y1-.415,Y1-.02,3.125,3.14,br,.003)
    for d,z,h in((.42,3.36,.06),(.46,3.42,.04),(.50,3.46,.05)): box(-2.42-(d-.42),3.22+(d-.42),Y1-d,Y1,z,z+h,wal,.012)
elif ST=='airy':
    tilewall(-2.35,3.15,.95,1.62,Y1-.03,.066,.20,glaze('#d3d8c8','#e8ebde'),8); box(-2.35,3.15,Y1-.03,Y1-.02,1.62,3.35,plaster('#f1ebe0'),0); pw=plaster('#f3eee5')
    for x0_,x1_ in zip(COLX[:-1],COLX[1:]): archbay(x0_+.06,x1_-.01,2.35,3.40,Y1-.36,.34,pw,None,.80)
    for x in COLX: box(x-.05,x+.10,Y1-.38,Y1,.95,3.40,pw,.02)
    box(-2.40,3.21,Y1-.38,Y1,3.38,H-.10,pw,.02)
else:
    tilewall(-2.35,3.15,.95,3.05,Y1-.02,.155,.077,glaze('#e4dcc9','#f0eadb'),5,.003,True,.004,.012)
    for x in COLX: box(x-.02,x+.07,Y1-.36,Y1,.95,3.1,wal,.008)
    box(-2.42,3.22,Y1-.40,Y1,3.05,3.13,wal,.012); box(-2.46,3.26,Y1-.44,Y1,3.13,3.18,wal,.012)
    for x0_,x1_ in zip(COLX[:-1],COLX[1:]): tube([(x0_+.07,Y1-.335,z) if k==0 else (x1_-.02,Y1-.335,z) for k in(0,1)] if (z:=1.72) else None,.006,br,smooth=False); tube([(x0_+.07,Y1-.335,2.39),(x1_-.02,Y1-.335,2.39)],.006,br,smooth=False)
bcols=['#7a4312','#1d3a24','#d9b36a','#8a2f1c','#c9d2cc','#3a1d10','#b8772a','#27465a','#e8dcc0'] if ST!='airy' else ['#dfe8e2','#c9d9cf','#efe2c0','#e8d3b8','#cfdde2','#b9c9b0']
@once
def labm(): w=MM('labels','#ffffff',.62); u=w.n('ShaderNodeUVMap'); w.col(imgnode(w,'/home/claude/hc/g/labels.png',False,u.outputs[0])); return w.m
def bottle(x,y,z,k):
    c=bcols[k%len(bcols)]; r=.036+.006*(k%3); h=.2+.03*(k%4); lathe([(0,0),(r,0),(r,.004),(r,h*.62),(r*.94,h*.68),(r*.70,h*.74),(r*.44,h*.80),(r*.35,h*.87),(r*.34,h*.97),(r*.38,h*.975),(r*.38,h),(0,h)],glass(c,.01),(x,y,z),28)
    if ST!='airy' or k%2:
        lb=k%16; n_=14; h0,h1=h*.12,h*.12+min(h*.42,r*2.7); a0=rnd.uniform(-.5,.5)-math.pi/2; vs=[((r+.0007)*math.cos(a0-.95+1.9*q/n_),(r+.0007)*math.sin(a0-.95+1.9*q/n_),zz) for zz in(h0,h1) for q in range(n_+1)]; o=mesh('lab',vs,[(q,q+1,q+n_+2,q+n_+1) for q in range(n_)],labm()); o.location=(x,y,z); ul=o.data.uv_layers.new(name='UVMap')
        for l_ in o.data.loops: v_=l_.vertex_index; ul.data[l_.index].uv=((lb%4+(v_%(n_+1))/n_)/4,1-(lb//4+1-(v_//(n_+1)))/4)
    cyl(r*.4,h,h+.028,mat('cap','#1a1512',.4) if k%3 else br,x,y,bev=.002,n=14).location.z=z
for zi,z in enumerate((.95,1.62,2.29) if ST!='velvet' else (.95,1.56,2.10,2.62)):
    if zi: box(-2.3,3.1,Y1-.32,Y1-.05,z-.012,z+.006,walx,.002); lg('bar'); cat('barl'); box(-2.3,3.1,Y1-.075,Y1-.065,z+.006,z+.014,glow('#ffbe78',9 if ST!='airy' else 2.5),0); lg('pend'); cat('none')
    x=-2.2 if zi else -.40
    while x<3.05:
        if min(abs(x-q) for q in(-2.33,-.5,1.33,3.13))>(.10 if zi<3 else .34): 
            if ST=='airy' and rnd.random()<.45: # stacked plates and bowls
                r=rnd.uniform(.05,.075); [cyl(r-.003*k,k*.011,k*.011+.009,mat('cer%d'%rnd.randrange(3),rnd.choice(['#f5f2ec','#d8cbb8','#b9c4bb']),.3),x+.03,Y1-.2,bev=.003,n=24).__setattr__('location',(x+.03,Y1-.2,z+.006)) for k in range(rnd.randrange(3,9))]; x+=.09
            else: bottle(x,Y1-.2+rnd.uniform(-.05,.04),z+.006,rnd.randrange(99))
        x+=rnd.uniform(.095,.15)
lg('bar'); light('AREA',(.4,Y1-.55,2.98),55 if ST!='airy' else 25,'#ffbd7c' if ST!='airy' else '#fff0dc',5,(.4,Y1-.1,1.4),.1,vis=False); lg('pend')
for i in range(6):
    x=-1.85+i*.87; g=empty((x,BY-.42,0),rnd.uniform(-.2,.2)); cyl(.19,0,.02,br,p=g); cyl(.022,.02,.68,br,p=g); cat('banq'); cyl(.2,.68,.76,vl,p=g,bev=.03); cat('none'); tube([(.13*math.cos(a),.13*math.sin(a),.28) for a in [k*math.pi/6 for k in range(12)]],.008,br,g,True)
for i,x in enumerate((-1.62,2.35)): lg('small'); cat('small'); lamp(None,(x,BY+.40,1.07),{'velvet':'#c9a37a','airy':'#f3ead8','bistro':'#d8b27e'}[ST],15 if ST!='airy' else 5,.92); lg('pend'); cat('none')
for i in range(7): o=empty((-.55+i*.115,BY+.44+.01*(i%2),1.07+.207)); wineglass(o,(0,0,0),None); o.rotation_euler=(math.pi,0,i)
lathe([(0,.0),(.07,.0),(.075,.012),(.125,.062),(.122,.064),(.07,.016),(0,.012)],topm,(.62,BY+.36,1.07),56)
for i in range(9): a=i*2.4; r=.066*(i%5>0)*(.55+.45*(i%2)); D.blob(None,(.62+r*math.cos(a),BY+.36+r*math.sin(a),1.07+.055+.032*(i>5)),(.037,.031,.030),mat('lemon%d'%(i%2),['#efc530','#e88a2a'][i%2],.38,Subsurface_Weight=.2,Subsurface_Scale=.01),i,.06,25,(i,i*.7,a),36,.02)
box(1.02,1.42,BY+.24,BY+.52,1.07,1.085,brass(),.012)
for i in range(3): lathe([(0,0),(.036,0),(.038,.004),(.040,.11),(.028,.135),(.020,.145),(.020,.175),(0,.178)],mat('chrome','#d8d6d2',.08,1),(1.10+i*.11,BY+.36+.03*(i%2),1.085),36)
for i in range(5): box(1.62+.003*i,1.80+.003*(i%2),BY+.26,BY+.50,1.07+i*.006,1.0755+i*.006,mat('menu','#2a2321',.6) if i<4 else mat('menu2','#efe7d8',.8),.001)
for i in range(16): wineglass(None,(-2.18+i*.095,Y1-.27+.03*(i%2),.956),None,.92)
# ---------------- pendants
PE={'velvet':75,'airy':10,'bistro':60}[ST]
def pend(x,y,z,big):
    for v_,pk in zip('ABC',S['pend']): VAR[0]=v_; pend1(x,y,z,big,pk)
    VAR[0]=None; cat('none'); light('POINT',(x,y,z-.30),PE*(1 if big else .45),{'velvet':'#ffc27d','airy':'#ffe2c0','bistro':'#ffd0a0'}[ST],.12,vis=False)
    if big: light('SPOT',(x,y,z-.12),PE*(2.6 if ST!='airy' else 1.),{'velvet':'#ffc07a','airy':'#ffe2c0','bistro':'#ffcf9c'}[ST],.05,(x,y,0),vis=False,spot=58)
def pend1(x,y,z,big,pk):
    cat('pend'); g=empty((x,y,z)); k=1. if big else .74; gl=opal(S['warm'],3.6 if ST!='airy' else 2.2)
    if pk=='globe': sph(.15*k,(0,0,0),gl,g,40); cyl(.022,.14*k,.19*k,br,p=g); top=.17*k
    elif pk in('dome','cone'):
        prof=[(.03+.0,.172)]+[(.205*math.sin(a_),-.05+.215*math.cos(a_)) for a_ in [.16+(math.pi/2-.16)*q_/22 for q_ in range(23)]]+[(.207,-.056)] if pk=='dome' else [(.028,.2),(.032,.19),(.036,.172)]+[(.036+.134*(q_/14),.17-.22*(q_/14)) for q_ in range(1,15)]
        mm=br if ST!='airy' else mat('cone','#f6f2ea',.35)
        lathe([(a*k,b*k) for a,b in prof],mm,p=g,n=56).modifiers.new('s','SOLIDIFY').thickness=.004; sph(.055*k,(0,0,-.02*k),glow(S['warm'],9 if ST!='airy' else 4),g,24); top=.18*k
    elif pk=='paper':
        mp,_=_shade('#fbf6ec'); R=.27*k; o=lathe([(R*math.sin(math.pi*j/26)*(1+.012*(j%2)),-R*.86*math.cos(math.pi*j/26)) for j in range(2,25)],mp,p=g,n=64); sph(.05,(0,0,0),glow(S['warm'],6),g,16); top=R*.8
    elif pk=='cluster':
        for j,(a,b,c) in enumerate(((-.1,.02,.0),(.11,.05,.1),(.0,-.09,-.13))): sph(.085*k,(a*k,b*k,c*k),gl,g,28); tube([(a*k,b*k,c*k+.08*k),(a*k*.3,b*k*.3,.45)],.004,br,g,smooth=False)
        top=.42
    elif pk=='ring':
        R_=.30*k if big else .15; n_=8 if big else 4; tube([(R_*math.cos(a),R_*math.sin(a),0) for a in [q*math.pi/12 for q in range(24)]],.008*k,br,g,True)
        for q in range(n_): a=2*math.pi*q/n_; X_,Y_=R_*math.cos(a),R_*math.sin(a); cyl(.012*k,.0,.045*k,br,X_,Y_,g,n=20); sph(.042*k,(X_,Y_,.082*k),gl,g,28); tube([(X_,Y_,0),(X_*.45,Y_*.45,.18*k),(0,0,.32*k)],.0035,br,g)
        sph(.022*k,(0,0,.32*k),br,g,20); top=.33*k
    elif pk=='rattan':
        R0=.25*k; wv=base('rattan','#b58a55',.62)[0]; prof=lambda t:(R0*(.30+.70*math.sin(min(1.,t*1.12)*math.pi*.5)**.8),.24*k-.40*k*t)
        for q in range(14): r_,z_=prof(q/13); tube([(r_*math.cos(a),r_*math.sin(a),z_) for a in [w_*math.pi/16 for w_ in range(32)]],.0042*k,wv,g,True)
        for q in range(44):
            for sd in(-1,1): tube([(prof(t)[0]*math.cos(2*math.pi*q/44+sd*t*.9),prof(t)[0]*math.sin(2*math.pi*q/44+sd*t*.9),prof(t)[1]) for t in(0,.12,.25,.4,.55,.7,.85,1)],.0026*k,wv,g)
        sph(.055*k,(0,0,-.02*k),glow(S['warm'],7),g,24); cyl(.03*k,.20*k,.27*k,br,p=g); top=.26*k
    elif pk=='school':
        lathe([(.045*k,.10*k),(.075*k,.075*k),(.135*k,.02*k),(.155*k,-.04*k),(.150*k,-.09*k),(.10*k,-.125*k),(.0,-.135*k)],gl,p=g,n=64); lathe([(.0,.17*k),(.03*k,.165*k),(.05*k,.13*k),(.055*k,.095*k),(.048*k,.09*k)],br,p=g,n=48); [tube([(.1555*k*math.cos(a),.1555*k*math.sin(a),-.035*k) for a in [q*math.pi/16 for q in range(32)]],.0022,br,g,True)]; top=.165*k
    cyl(.005,top,H-z,br,p=g,bev=.001,n=16); cyl(.05,H-z-.028,H-z,br,p=g,n=32)
# ---------------- tables
linen=fabric('#d6d2cb',.12,.9,480,.15); wd2=wood(*S['wood'],1.,.4,'z')
lin2=fabric({'velvet':'#d9cdbb','airy':'#b9c2b0','bistro':'#a8563c'}[ST],.15,.9,600,.4)
_tm={}
DC=[]
for n_ in('duck','pasta','shrimp','salmon'):
    with bpy.data.libraries.load(f'/home/claude/hc/g/dish_{n_}.blend',link=False) as(a_,b_): b_.collections=['dish_'+n_]
    DC.append(b_.collections[0])
def setting(g,a,r=.27,food=0,wine=None):
    s=empty((r*math.cos(a),r*math.sin(a),.757),a+math.pi/2,1,g); cat('none'); bpy.context.view_layer.update()
    if food>=0:
        o=link(bpy.data.objects.new('f',None),s); o.instance_type='COLLECTION'; o.instance_collection=DC[food]; o.scale=(.93,)*3; o.location=(0,0,.001); o.rotation_euler[2]=rnd.uniform(-.5,.5)
    else:
        plate(s,(0,0,0),.13); o=lib('pilL_m',lin2,(0,0,.020),(0,0,math.pi/2+.1),(.24,.20,.10),s)
    st=brass() if ST!='airy' else mat('steel','#cfc9c0',.16,1)
    for x,k in((-.165,1),(-.185,1),(.165,0)):
        o=lathe([(0,-.10),(.0036,-.098),(.0030,-.05),(.0020,.0),(.0024,.035)],st,p=s,n=14); o.rotation_euler=(-math.pi/2,0,0); o.scale=(1,.5,1); o.location=(x,-.01,.004)
        if k: sph(.0085,(x,.035,.005),st,s,16,(1,1.5,.2)); [tube([(x+q*.0026,.040,.005),(x+q*.004,.055,.004),(x+q*.004,.082,.006)],.0010,st,s) for q in(-1.5,-.5,.5,1.5)]
        else: box(x-.004,x+.006,.02,.10,.003,.0045,st,.002,s)
    wineglass(s,(.13,.16,0),wine); 
    lathe([(0,.003),(.028,.003),(.031,.006),(.034,.085),(.0328,.085),(.0298,.007),(0,.007)],glass(),(-.10,.17,0),36,s); lathe([(0,.0075),(.0295,.0075),(.0318,.062),(0,.062)],liquid('#f4f8f8'),(-.10,.17,0),36,s)
    if food>=0: o=lib('pilL_m',lin2,(-.235,-.01,.006),(0,0,math.pi/2),(.26,.16,.06),s)
def bread(g,x,y):
    e=empty((x,y,.757),rnd.uniform(0,6),1,g); plate(e,(0,0,0),.085); w=D.once(lambda:(lambda w:(w.col(w.ramp(w.math('ADD',w.math('MULTIPLY',w.sep(w.gen)[2],.7),w.math('MULTIPLY',w.noise(30,6,.7),.4)),[(.25,'#e9c98f'),(.55,'#b8712c'),(.85,'#7a3e12')])),w.bumps((w.noise(45,7,.7),.7,.004)),w.m)[-1])(MM('crust','#b8712c',.5,Coat_Weight=.15)))()
    D.blob(e,(-.018,.004,.028),(.034,.028,.022),w,3,.10,18,(0,0,.4),48,.03); D.blob(e,(.030,-.012,.025),(.030,.026,.020),w,7,.12,18,(0,0,1.4),48,.03); D.blob(e,(.018,.036,.014),(.011,.010,.007),mat('butter','#f3df9c',.35,Subsurface_Weight=.4,Subsurface_Scale=.004),5,.1,60)
def bchair(g):  # bentwood bistro chair, facing -y
    f=wood(*NW,1.,.3,'z'); lathe([(0,.445),(.19,.445),(.205,.45),(.205,.47),(.19,.475),(0,.475)],f,p=g,n=48); cat('chair'); lathe([(0,.476),(.17,.476),(.185,.482),(.18,.496),(.12,.506),(0,.508)],fabric(NEU,.1,.5,200,.15),p=g,n=48); cat('none')
    for a in(-.15,.15): tube([(a,-.14,.45),(a*1.15,-.17,.2),(a*1.25,-.19,0)],.0145,f,g)
    tube([(-.225,.23,0),(-.195,.2,.25),(-.185,.19,.47),(-.19,.23,.72),(-.15,.27,.88),(0,.285,.93),(.15,.27,.88),(.19,.23,.72),(.185,.19,.47),(.195,.2,.25),(.225,.23,0)],.0145,f,g)
    tube([(-.11,.185,.47),(-.12,.23,.68),(-.07,.262,.8),(0,.27,.83),(.07,.262,.8),(.12,.23,.68),(.11,.185,.47)],.011,f,g); tube([(.17*math.cos(a),.17*math.sin(a),.24) for a in [k*math.pi/6 for k in range(12)]],.009,f,g,True)
_tub=[]
def tub(g):
    """velvet tub chair, channel back, slim metal legs"""
    if not _tub:
        c=bpy.data.collections.new('tub'); 
    f=velvet(NEU); cat('chair'); lathe([(0,.27),(.25,.27),(.285,.285),(.30,.32),(.30,.40),(.285,.445),(.24,.468),(0,.475)],f,p=g,n=72).scale=(1,.96,1)
    n=17
    for i in range(n):
        a=math.radians(-12+204*i/(n-1)); e=empty((.292*math.cos(a),.292*math.sin(a),0),a-math.pi/2,1,g); t=math.sin(math.pi*i/(n-1)); box(-.037,.037,-.035,.035,.29,.60+.16*t**.7,f,.034,e,8)
    cat('none')
    for a in(45,135,225,315): x_,y_=.21*math.cos(math.radians(a)),.21*math.sin(math.radians(a)); tube([(x_,y_,.28),(x_*1.22,y_*1.22,0)],.0105,br,g,smooth=False)
    lathe([(.262,.262),(.272,.262),(.272,.274),(.262,.274)],br,p=g,n=64)
LEAF={}
def grown(p,loc,kind,h,seed,pot=True,k=1.):
    """olive trees and blossom branches, grown twig by twig into one mesh"""
    q=random.Random(seed); g=empty(loc,q.uniform(0,6),1,p); z0=0
    if pot:
        r=.17*k*(h/1.3)**.5; z0=r*1.75; pm=glaze(*(('#5b5f55','#767a6e') if kind=='olive' else ('#e6dccb','#f3ecdf')),.3); lathe([(0,0),(r*.62,0),(r*.70,.01),(r*.98,r*.8),(r,r*1.55),(r*.93,r*1.80),(r*.88,r*1.80),(r*.90,r*1.55),(0,r*1.5)] if kind=='olive' else [(0,0),(r*.55,0),(r*.80,r*.35),(r*.92,r*.9),(r*.62,r*1.75),(r*.42,r*2.1),(r*.50,r*2.35),(r*.46,r*2.35),(r*.38,r*2.1),(0,r*2.0)],pm,p=g,n=64); z0=r*1.5 if kind=='olive' else r*1.9
        if kind=='olive': D.blob(g,(0,0,r*1.46),(r*.86,r*.86,.02),mat('soil','#2b1f16',.95),3,.1,30)
    bk=base('bark','#6d6152' if kind=='olive' else '#4a3a2e',.8)[0] if 'bark' not in LEAF else LEAF['bark']; LEAF['bark']=bk; V_=[];F_=[];VP=[];FP=[]
    def leafm():
        if kind not in LEAF:
            w=MM('leaf_'+kind,'#66734d',.42,Coat_Weight=.15); gm=w.n('ShaderNodeNewGeometry'); at=w.n('ShaderNodeAttribute',attribute_name='rnd'); top=w.ramp(at.outputs['Fac'],[(0,'#435230'),(.5,'#64744a'),(1,'#8b9868')]); w.l(w.mix(gm.outputs['Backfacing'],top,'#a5ad8f'),w.p.inputs['Base Color']); tl=w.n('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=hexc('#7f9148'); mx=w.n('ShaderNodeMixShader',i_0=.22); o_=[n for n in w.t.nodes if n.type=='OUTPUT_MATERIAL'][0]; w.l(w.p.outputs[0],mx.inputs[1]); w.l(tl.outputs[0],mx.inputs[2]); w.l(mx.outputs[0],o_.inputs[0]); LEAF[kind]=w.m
        return LEAF[kind]
    def petm():
        if 'pet' not in LEAF:
            w=MM('petal','#f2dcd8',.55,Subsurface_Weight=.0); at=w.n('ShaderNodeAttribute',attribute_name='rnd'); w.l(w.ramp(at.outputs['Fac'],[(0,'#e9c1bd'),(.5,'#f5e2dc'),(1,'#fbf3ea')]),w.p.inputs['Base Color']); LEAF['pet']=w.m
        return LEAF['pet']
    rl=[];rp=[]
    def leaf1(P,d,L_,w_):
        d=d.normalized(); s_=d.cross(Vector((q.uniform(-.4,.4),q.uniform(-.4,.4),1))).normalized(); u=s_.cross(d); i=len(V_); dr=-.18*L_; V_.extend([tuple(P),tuple(P+d*L_*.45+s_*w_+u*.10*w_),tuple(P+d*L_*.45-s_*w_+u*.10*w_),tuple(P+d*L_*.45),tuple(P+d*L_+Vector((0,0,dr)))]); F_.extend([(i,i+1,i+3),(i,i+3,i+2),(i+3,i+1,i+4),(i+3,i+4,i+2)]); rl.extend([q.random()]*5)
    def bloom(P,R_):
        ax=Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(.4,1))).normalized(); a_=ax.orthogonal().normalized(); b_=ax.cross(a_); r_=q.random()
        for k_ in range(5):
            t=2*math.pi*k_/5; c_=a_*math.cos(t)+b_*math.sin(t); s_=ax.cross(c_); i=len(VP); VP.extend([tuple(P),tuple(P+c_*R_*.6+s_*R_*.42+ax*R_*.22),tuple(P+c_*R_*1.05+s_*R_*.2+ax*R_*.40),tuple(P+c_*R_*1.05-s_*R_*.2+ax*R_*.40),tuple(P+c_*R_*.6-s_*R_*.42+ax*R_*.22)]); FP.append((i,i+1,i+2,i+3,i+4)); rp.extend([r_]*5)
    def br_(P,d,L_,rad,dep):
        n_=6; pts=[P.copy()]; dd=d.normalized()
        for i in range(n_): dd=(dd+Vector((q.gauss(0,.16),q.gauss(0,.16),q.gauss(.05 if dep<2 else -.02,.12)))).normalized(); pts.append(pts[-1]+dd*L_/n_)
        tube([tuple(x) for x in pts],rad,bk,g)
        if dep<2:
            for i in range((9 if kind=='olive' else 5) if dep else (17 if kind=='olive' else 9)):
                t=q.uniform(.35 if dep else (.38 if kind=='olive' else .12),1.); a=pts[min(n_,int(t*n_))]; o_=Vector((q.gauss(0,1),q.gauss(0,1),q.uniform(.1,1.1))).normalized(); br_(a,(dd*.55+o_).normalized(),L_*q.uniform(.30,.48),rad*.45,dep+1)
        if dep or kind!='olive':
            m_=17 if kind=='olive' else 7
            for i in range(m_):
                t=(i+q.random())/m_; j_=min(n_-1,int(t*n_)); a=pts[j_].lerp(pts[j_+1],t*n_-j_)
                if kind=='olive':
                    for sd in(-1,1): leaf1(a,(pts[j_+1]-pts[j_]).normalized()*.7+Vector((q.gauss(0,.7),q.gauss(0,.7),q.gauss(.1,.5))),q.uniform(.046,.074)*k,q.uniform(.0060,.0088)*k)
                elif q.random()<.85: bloom(a+Vector((q.gauss(0,.006),q.gauss(0,.006),q.gauss(0,.006))),q.uniform(.011,.019)*k)
    if kind=='olive': br_(Vector((0,0,z0)),Vector((q.uniform(-.1,.1),q.uniform(-.1,.1),1)),h*.72,.016*k,0)
    else: [br_(Vector((0,0,z0)),Vector((math.cos(a),math.sin(a),2.1)),h*q.uniform(.75,1.),.0055*k,1) for a in [q.uniform(0,6.28) for _ in range(9 if pot else 5)]]
    for V2,F2,m_,r2 in((V_,F_,leafm,rl),(VP,FP,petm,rp)):
        if F2: o=mesh('foliage',V2,F2,m_(),True,g); at=o.data.attributes.new('rnd','FLOAT','POINT'); at.data.foreach_set('value',r2)
    return g
def dchair(x,y,to):
    d=math.atan2(to[1]-y,to[0]-x)+math.pi/2; 
    if ST=='bistro': g=empty((x,y,0),d,1.02); bchair(g)
    elif ST=='velvet': g=empty((x,y,0),d,1.); tub(g)
    else:
        e=empty((x,y,0),d); 
        for n_,me in gltf('SheenChair'):
            if 'label' in n_: continue
            cat('chair' if 'fabric' in n_ else 'none'); o=link(bpy.data.objects.new(n_,me),e)
            if 'fabric' in n_: o.material_slots[0].link='OBJECT'; o.material_slots[0].material=recolor('SheenChair','fabric',NEU)
            if 'wood' in n_: o.material_slots[0].link='OBJECT'; o.material_slots[0].material=wood(*NW,1.,.4,'z')
        cat('none')
fc=[0]
def fd(k,l): fc[0]+=1; return [0,1,-1,2,3,-1,1,0,2,3,1,2,3,0][fc[0]%14]
def table(x,y,seats,laid):
    g=empty((x,y,0),rnd.uniform(-.05,.05)); ti=mat('ti','#1a1512',.4); cyl(.24,0,.03,ti,p=g); cyl(.035,.03,.72,ti,p=g); cyl(.45,.70,.738,walx,p=g)
    cat('linen'); lib('cloth_m',linen,(0,0,0),(0,0,rnd.uniform(0,1.5)),p=g); cat('none')
    for k,a in enumerate(seats): setting(g,a,food=(FOOD:=globals().get('FOOD',-1)+1)%5-1 if False else fd(k,laid),wine='#5a0d18' if (k+laid)%2 else '#e8cf7e')
    lg('small'); cat('small'); candle(g,(0.03,.03,.757),.08,.026,3.4 if ST!='airy' else .8); lg('pend'); cat('none')
    bread(g,.10,-.09) if fc[0]%4<2 else None
    cat('extra'); VAR[0]='A'; flowers(g,(-.09,-.05,.757),.95,rnd.uniform(0,6))
    for v_,kd in(('B','olive'),('C','bloom')): VAR[0]=v_; lathe([(0,0),(.022,0),(.026,.02),(.022,.055),(.011,.085),(.013,.105),(.011,.105),(.009,.085),(0,.08)],glaze('#d9d2c4','#ece6d8',.25),(-.09,-.05,.757),40,g); grown(g,(-.09,-.05,.757+.08),kd,.24,rnd.randrange(99),False,.62)
    VAR[0]=None; cat('none')
xb=X0+1.05
for y,l in((-1.55,0),(.15,1),(1.85,0),(3.4,1)): table(xb,y,(math.pi,0),l); dchair(xb+.82,y+rnd.uniform(-.05,.05),(xb,y))
for (x,y,l,seats) in((.35,.25,1,(math.pi/2+.5,-math.pi/2+.5)),(2.75,-.6,0,(1.2,1.2+math.pi)),(2.75,1.75,1,(.9,.9+math.pi))):
    table(x,y,seats,l); [dchair(x+.84*math.cos(a),y+.84*math.sin(a),(x,y)) for a in seats]
for x,y in((.35,.25),(2.75,-.6),(2.75,1.75)): pend(x,y,2.36,True)
for i in range(5): pend(-1.7+i*1.1,BY+.25,2.3,False)
cat('extra'); VAR[0]='A'; plant(None,(3.5,3.35,0),.5,1.75); plant(None,(-3.3,4.75,0),2,1.75); plant(None,(3.0,BY+.3,1.07),1.2,.75); plant(None,(-2.15,BY+.3,1.07),2.6,.7)
VAR[0]='B'; grown(None,(3.5,3.35,0),'olive',2.05,5); grown(None,(-3.3,4.75,0),'olive',2.15,8); grown(None,(3.0,BY+.3,1.075),'olive',.62,11,True,.62); grown(None,(-2.15,BY+.3,1.075),'olive',.62,14,True,.62)
VAR[0]='C'; grown(None,(3.5,3.35,0),'bloom',1.25,6,True,1.35); grown(None,(-3.3,4.75,0),'bloom',1.35,9,True,1.35); grown(None,(3.0,BY+.3,1.075),'bloom',.50,12,True,.75); grown(None,(-2.15,BY+.3,1.075),'bloom',.50,15,True,.75)
VAR[0]=None; cat('none')
# ---------------- light
if ST=='velvet':
    lg('win'); light('AREA',(X1+.45,.8,2.2),95,'#6f9bea',7,(0,.8,.6),2.4,vis=False); world(col='#1b3157',s=.55); lg('pend'); light('AREA',(-.3,-2.6,3.4),30,'#ffe0c4',4,(0,1.5,.6),1.5,vis=False); lg('bar')
    for x in(-3.1,3.5): light('SPOT',(x,Y1-1.1,H-.2),95,'#ffd9b0',.05,(x,Y1,1.3),vis=False,spot=62)
    EX=.75
elif ST=='airy':
    lg('win'); s_=light('SUN',(0,0,0),17,'#ffecd0',math.radians(.6)); s_.rotation_euler=Vector((-1,.34,-.62)).to_track_quat('-Z','Y').to_euler()
    for a in(-3.04,-1.19,.66,2.51): light('AREA',(X1+.35,a+.76,1.95),92,'#eaf2ff',1.5,(0,a+.76,1.2),2.3,vis=False)
    light('AREA',(-.3,-2.8,3.2),45,'#f6f7ff',5,(0,1.5,.8),2,vis=False); world(col='#dfe9f5',s=.9); lg('bar'); light('AREA',(.4,BY-.9,H-.2),30,'#fff0dc',5,(.4,Y1,1.6),.4,vis=False); EX=0.
else:
    lg('win'); s_=light('SUN',(0,0,0),17,'#ffb673',math.radians(.7)); s_.rotation_euler=Vector((-1,.5,-.36)).to_track_quat('-Z','Y').to_euler(); light('AREA',(X1+.45,.8,2.2),120,'#ffd2b0',7,(0,.8,.6),2.4,vis=False); world(col='#b69a98',s=.45); lg('pend'); light('AREA',(-.3,-2.6,3.4),20,'#ffe9d2',4,(0,1.5,.6),1.5,vis=False); lg('bar')
    for x in(-3.1,3.5): light('SPOT',(x,Y1-1.1,H-.2),70,'#ffdcb4',.05,(x,Y1,1.3),vis=False,spot=62)
    EX=.45
# lamps that graze the pictures and the wall behind the bench
lg('pend')
for c in cs: light('SPOT',(X0+.95,c,H-.22),{'velvet':46,'airy':9,'bistro':34}[ST],{'velvet':'#ffc98f','airy':'#fff0dc','bistro':'#ffd2a2'}[ST],.03,(X0,c,1.75),vis=False,spot=46)
lg('pend')
CAMP=((.1,-3.12,1.50),(.25,3.0,1.18),20,(.042,-.062))
camera(CAMP[0],CAMP[1],CAMP[2],f=20.,focus=(.35,1.2,.9),shift=CAMP[3],level=True)
KM=dict(wall=(1,(1,0,0)),chair=(2,(1,0,0)),banq=(2,(0,1,0)),linen=(2,(0,0,1)),pend=(3,(1,0,0)),decor=(3,(0,1,0)),extra=(3,(0,0,1)),floor=(4,(1,0,0)),small=(4,(0,1,0)),barl=(4,(0,0,1)))
for o in sc.objects:
    if 'lgrp' in o: o.lightgroup=o['lgrp']
    k=KM.get(o['cat'] if 'cat' in o else 'none')
    for q in(1,2,3,4): o['k%d'%q]=[float(x) for x in (k[1] if k and k[0]==q else (0,0,0))]
sc.world.lightgroup='win'; vl=bpy.context.view_layer; vl.cycles.denoising_store_passes=True; vl.use_pass_z=True; sc.cycles.use_denoising=False
for q in(1,2,3,4): a=vl.aovs.add(); a.name='k%d'%q; a.type='COLOR'
r_=sc.render; r_.resolution_x,r_.resolution_y=2560,1440; r_.resolution_percentage=pct; RW,RH=2560*pct//100,1440*pct//100
reg=bpy.data.images.new('region',RW,RH,float_buffer=True,is_data=True); reg.pixels.foreach_set(np.ones(RW*RH*4,np.float32)); reg.update()
for m in list(bpy.data.materials):
    if not m.use_nodes or not m.users: continue
    t=m.node_tree; o_=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL']
    if not o_ or not o_[0].inputs[0].is_linked: continue
    o_=o_[0]; new=t.nodes.new; src=o_.inputs[0].links[0].from_socket; tc=new('ShaderNodeTexCoord'); im=new('ShaderNodeTexImage'); im.image=reg; im.interpolation='Closest'; im.extension='EXTEND'; t.links.new(tc.outputs['Window'],im.inputs[0]); lp=new('ShaderNodeLightPath'); s1=new('ShaderNodeMath'); s1.operation='SUBTRACT'; s1.inputs[0].default_value=1; t.links.new(im.outputs[0],s1.inputs[1]); s2=new('ShaderNodeMath'); s2.operation='MULTIPLY'; t.links.new(lp.outputs['Is Camera Ray'],s2.inputs[0]); t.links.new(s1.outputs[0],s2.inputs[1]); bl=new('ShaderNodeEmission'); bl.inputs[1].default_value=0; mx=new('ShaderNodeMixShader'); t.links.new(s2.outputs[0],mx.inputs[0]); t.links.new(src,mx.inputs[1]); t.links.new(bl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o_.inputs[0])
    fix={'rwood':(0,1,0),'metal':(0,0,1)}.get(m.name.split('.')[0])
    for q in(1,2,3,4):
        a=new('ShaderNodeOutputAOV'); a.aov_name='k%d'%q
        if q==1 and fix: a.inputs[0].default_value=(*fix,1)
        else: at=new('ShaderNodeAttribute'); at.attribute_type='OBJECT'; at.attribute_name='k%d'%q; t.links.new(at.outputs['Color'],a.inputs[0])
try: r_.image_settings.media_type='MULTI_LAYER_IMAGE'
except Exception as e: print(e)
r_.image_settings.file_format='OPEN_EXR_MULTILAYER'; r_.image_settings.color_depth='16'
import OpenEXR,cv2,time,json
def aov(fn):
    L={}
    for p in OpenEXR.File(fn).parts:
        n=p.name()
        for q in(1,2,3,4):
            if n.endswith('k%d'%q): c=list(p.channels.values()); L[q]=np.asarray(c[0].pixels,np.float32)[...,:3] if len(c)==1 else np.dstack([np.asarray(x.pixels,np.float32) for x in c])[...,:3]
    return L
def pose(v): [setattr(o,'hide_render',o['var']!=v) for o in sc.objects if 'var' in o]
C_=sc.cycles; os.makedirs(out,exist_ok=True); json.dump(dict(cam=CAMP,EX=EX),open(f'{out}/{ST}.json','w')); print('BUILT',flush=True)
if set(VS)-{'A'}:
    U=0; F_=None; b0=(C_.max_bounces,C_.samples); C_.max_bounces=0; C_.samples=6; C_.use_adaptive_sampling=False
    for v in 'ABC': pose(v); r_.filepath='/tmp/pre_%s.exr'%ST; bpy.ops.render.render(write_still=True); L=aov('/tmp/pre_%s.exr'%ST); U=np.maximum(U,L[3].max(-1)); F_=L[4][...,0] if F_ is None else np.maximum(F_,L[4][...,0])
    k=max(3,int(9*pct/100)); R_=cv2.dilate((np.maximum(U,F_)>.01).astype(np.uint8),np.ones((k,k),np.uint8)).astype(np.float32); print('REGION',round(float(R_.mean()),3),'floor under pieces',round(float(((U>.5)&(F_>.5)).mean()),4),flush=True); C_.max_bounces=b0[0]; C_.use_adaptive_sampling=True
CR=[a[7:] for a in sys.argv if a.startswith('--crop=')]
if CR: r_.use_border=r_.use_crop_to_border=True; r_.border_min_x,r_.border_max_y,r_.border_max_x,r_.border_min_y=[float(x) if i%2==0 else 1-float(x) for i,x in enumerate(CR[0].split(','))]
C_.use_auto_tile=True; C_.tile_size=1024; C_.samples=spp; C_.adaptive_threshold=.018; C_.adaptive_min_samples=max(8,spp//4); C_.sample_clamp_indirect=6
for v in VS:
    pose(v); MODE.outputs[0].default_value='ABC'.index(v); px=np.ones((RH,RW,4),np.float32)
    if v!='A': px[...,:3]=R_[::-1,:,None]
    reg.pixels.foreach_set(px.ravel()); reg.update(); t=time.time(); r_.filepath=os.path.abspath(f'{out}/{ST}{v}.exr'); bpy.ops.render.render(write_still=True); print('RENDERED',ST+v,round(time.time()-t),'EX',EX,flush=True)
