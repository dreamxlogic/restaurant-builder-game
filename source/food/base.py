'''One hero plate, sculpted at sub-millimetre detail: python3 hero.py out.png size spp'''
import bpy,numpy as np,math,sys,time
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
hx=lambda h:[(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)]+[1]
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---- noise
def n3(p,f,seed=0):
    r=np.random.RandomState(seed).rand(64,64,64).astype(np.float32); q=np.asarray(p,np.float64)*f+seed*7.31+1000; i=np.floor(q).astype(int); t=q-i; t=t*t*(3-2*t); i&=63; j=(i+1)&63
    x0,y0,z0=i[...,0],i[...,1],i[...,2]; x1,y1,z1=j[...,0],j[...,1],j[...,2]; a,b,c=t[...,0],t[...,1],t[...,2]; L=lambda u,v,w:u+(v-u)*w
    return L(L(L(r[x0,y0,z0],r[x1,y0,z0],a),L(r[x0,y1,z0],r[x1,y1,z0],a),b),L(L(r[x0,y0,z1],r[x1,y0,z1],a),L(r[x0,y1,z1],r[x1,y1,z1],a),b),c)*2-1
def fbm(p,f,o=4,seed=0,g=.5): return sum(n3(p,f*2.03**k,seed+k)*g**k for k in range(o))/sum(g**k for k in range(o))
def cells(p,pts): d,i=cKDTree(pts).query(p,k=2,workers=2); return d[...,0],d[...,1]-d[...,0],i[...,0]
# ---- mesh and materials
def mesh(n,V,F,mat,at={},smooth=True):
    me=bpy.data.meshes.new(n); V=np.asarray(V,np.float32).reshape(-1,3); F=np.asarray(F,np.int32).reshape(-1,4); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    for k,v in at.items(): a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,np.float32).ravel())
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(mat); return o
def grid(nu,nv,wrap=False):
    idx=np.arange(nu*nv).reshape(nu,nv); a=np.concatenate([idx,idx[:1]]) if wrap else idx; return np.stack([a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]],-1).reshape(-1,4)
class Mt:
    def __init__(s,n,**k): s.m=bpy.data.materials.new(n); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']; [s.set(a.replace('_',' '),v) for a,v in k.items()]
    def n(s,t,**k): x=s.t.nodes.new(t); [setattr(x,a,v) for a,v in k.items()]; return x
    def put(s,sock,v):
        if hasattr(v,'is_output'): s.t.links.new(v,sock)
        else: sock.default_value=v
    def set(s,k,v): s.put(s.b.inputs[k],v)
    def at(s,k): return s.n('ShaderNodeAttribute',attribute_name=k).outputs['Fac']
    def ramp(s,f,st):
        r=s.n('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[0].color=st[0][0],hx(st[0][1]); e[1].position,e[1].color=st[-1][0],hx(st[-1][1])
        for p,c in st[1:-1]: x=e.new(p); x.color=hx(c)
        s.put(r.inputs[0],f); return r.outputs[0]
    def noise(s,sc_,d=4,r=.55,dist=0,sca=(1,1,1)): c=s.n('ShaderNodeTexCoord'); m=s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value=sca; s.put(m.inputs[0],c.outputs['Object']); x=s.n('ShaderNodeTexNoise'); s.put(x.inputs['Vector'],m.outputs[0]); x.inputs['Scale'].default_value=sc_; x.inputs['Detail'].default_value=d; x.inputs['Roughness'].default_value=r; x.inputs['Distortion'].default_value=dist; return x.outputs[0]
    def ma(s,op,a,b=0,c=0): x=s.n('ShaderNodeMath',operation=op); s.put(x.inputs[0],a); s.put(x.inputs[1],b); s.put(x.inputs[2],c); return x.outputs[0]
    def mix(s,f,a,b,bl='MIX'): x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=bl); s.put(x.inputs[0],f); s.put(x.inputs[6],a); s.put(x.inputs[7],b); return x.outputs[2]
    def rng(s,f,a,b,c=0,d=1): x=s.n('ShaderNodeMapRange'); s.put(x.inputs[0],f); [s.put(x.inputs[i+1],v) for i,v in enumerate((c,d,a,b))]; return x.outputs[0]
    def bump(s,h,st,d,prev=None): x=s.n('ShaderNodeBump'); x.inputs['Strength'].default_value=st; x.inputs['Distance'].default_value=d; s.put(x.inputs['Height'],h); prev and s.put(x.inputs['Normal'],prev); return x.outputs[0]

def world(o,step=1):
    me=o.data; n=len(me.vertices); v=np.zeros(n*3,np.float32); q=np.zeros(n*3,np.float32); me.vertices.foreach_get('co',v); me.vertices.foreach_get('normal',q); bpy.context.view_layer.update(); M=np.array(o.matrix_world); return (v.reshape(-1,3)@M[:3,:3].T+M[:3,3])[::step].astype(float),(q.reshape(-1,3)@M[:3,:3].T)[::step].astype(float)
def topmap(Ws,n=900,L=.075):
    T=np.full((n,n),-1.); 
    for W in Ws: i=((W[:,0]+L)/(2*L)*n).astype(int); j=((W[:,1]+L)/(2*L)*n).astype(int); k=(i>=0)&(j>=0)&(i<n)&(j<n); np.maximum.at(T,(i[k],j[k]),W[k,2])
    return T
def lathe(pr,n,mat):
    pr=np.array(pr); d=np.cumsum(np.r_[0,np.hypot(*np.diff(pr,axis=0).T)]); from scipy.interpolate import PchipInterpolator as Pc; t=np.linspace(0,d[-1],500); r,z=Pc(d,pr[:,0])(t),Pc(d,pr[:,1])(t); a=np.linspace(0,2*np.pi,n,endpoint=False)[:,None]; return mesh('plate',np.dstack([r*np.cos(a),r*np.sin(a),z*np.ones_like(a)]),grid(n,500,True),mat)
def area(p,to,sx,sy,W,col):
    from mathutils import Vector as V; l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=sx,sy; l.energy=W; l.color=col; o=bpy.data.objects.new('a',l); o.location=p; o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
