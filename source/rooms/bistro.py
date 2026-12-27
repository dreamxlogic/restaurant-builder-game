"""Loads objects from the Amazon Lumberyard Bistro (CC BY 4.0) into Blender."""
import re,os,bpy,numpy as np
from mathutils import Matrix
R='/home/claude/hc/assets/pbrt/bistro/'
def parse():
    out=[];cur=None;depth=0;mat=None;stack=[]
    T=None;name='';em=False
    for ln in open(R+'geometry.pbrt'):
        s=ln.strip()
        if s=='AttributeBegin': stack.append((T,mat,em)); em=False
        elif s=='AttributeEnd': T,mat,em=stack.pop()
        elif s.startswith('Transform'): T=[float(x) for x in re.findall(r'[-\d.e+]+',s[10:]) if x not in '[]']
        elif s.startswith('#'):
            m=re.search(r'Mesh: (.*)$',s); name=m.group(1) if m else s[2:]
        elif s.startswith('NamedMaterial'): mat=s.split('"')[1]
        elif s.startswith('AreaLightSource'): em=True
        elif 'plymesh' in s: out.append((name,mat,s.split('"')[-2],T,em))
    return out
def ply(fn):
    f=open(R+fn,'rb'); hdr=b''
    while not hdr.endswith(b'end_header\n'): hdr+=f.readline()
    h=hdr.decode().split('\n'); nv=nf=0; vp=[]; el=None; fp=None
    for l in h:
        w=l.split()
        if not w: continue
        if w[0]=='element': el=w[1]; nv,nf=(int(w[2]),nf) if el=='vertex' else (nv,int(w[2]))
        elif w[0]=='property' and el=='vertex': vp.append(w[2])
        elif w[0]=='property' and el=='face': fp=w
    v=np.frombuffer(f.read(nv*4*len(vp)),'<f4').reshape(nv,len(vp)); c={'uint8':1,'uchar':1,'int':4,'uint':4}[fp[2]]
    b=f.read(); 
    if c==1: a=np.frombuffer(b,np.dtype([('n','u1'),('i','<i4',(3,))]),nf)['i']
    else: a=np.frombuffer(b,'<i4').reshape(nf,4)[:,1:]
    ix={p:i for i,p in enumerate(vp)}; P=v[:,[ix['x'],ix['y'],ix['z']]]; uv=v[:,[ix.get('u',ix.get('s')),ix.get('v',ix.get('t'))]] if ('u' in ix or 's' in ix) else None
    no=v[:,[ix['nx'],ix['ny'],ix['nz']]] if 'nx' in ix else None
    return P,a,uv,no
_im={}
def img(n,data):
    p=R+f'textures/{n}.png'
    if not os.path.exists(p): return None
    k=(n,data)
    if k not in _im: i=bpy.data.images.load(p,check_existing=False); i.colorspace_settings.name='Non-Color' if data else 'sRGB'; _im[k]=i
    return _im[k]
MATS={}
def material(n,**ov):
    n=n.replace('.DoubleSided','')
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new('b_'+n); m.use_nodes=True; t=m.node_tree; p=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]; L=t.links.new
    bc=img(n+'_BaseColor',0); nm=img(n+'_Normal',1); sp=img(n+'_Specular',1); p.inputs['Roughness'].default_value=.5
    if bc:
        x=t.nodes.new('ShaderNodeTexImage'); x.image=bc; L(x.outputs[0],p.inputs['Base Color'])
        if any(k in n for k in('Foliage','plants','Label','Lantern','Grid','curtain','Glass')): L(x.outputs[1],p.inputs['Alpha'])
    if sp:
        y=t.nodes.new('ShaderNodeTexImage'); y.image=sp; q=t.nodes.new('ShaderNodeSeparateColor'); L(y.outputs[0],q.inputs[0]); L(q.outputs[1],p.inputs['Roughness']); L(q.outputs[2],p.inputs['Metallic'])
    if nm:
        z=t.nodes.new('ShaderNodeTexImage'); z.image=nm; s=t.nodes.new('ShaderNodeSeparateColor'); inv=t.nodes.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; c=t.nodes.new('ShaderNodeCombineColor'); nn=t.nodes.new('ShaderNodeNormalMap')
        L(z.outputs[0],s.inputs[0]); L(s.outputs[0],c.inputs[0]); L(s.outputs[1],inv.inputs[1]); L(inv.outputs[0],c.inputs[1]); L(s.outputs[2],c.inputs[2]); L(c.outputs[0],nn.inputs['Color']); L(nn.outputs[0],p.inputs['Normal'])
    MATS[n]=m; return m
UP=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def world_mat(T): return UP@Matrix([T[0:4],T[4:8],T[8:12],T[12:16]]).transposed()
_me={}
def meshof(fn,mat):
    if fn in _me: return _me[fn]
    P,a,uv,no=ply(fn); me=bpy.data.meshes.new(fn[-9:-4]); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(a.size); me.loops.foreach_set('vertex_index',a.ravel()); me.polygons.add(len(a)); me.polygons.foreach_set('loop_start',np.arange(0,a.size,3))
    if uv is not None: l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',uv[a.ravel()].ravel())
    me.update(); me.validate(); me.shade_smooth()
    if no is not None and len(me.vertices)==len(no): me.normals_split_custom_set_from_vertices(no.tolist())
    me.materials.append(material(mat)); _me[fn]=me; return me
def add(rec,M=None,parent=None):
    n,mat,fn,T,em=rec; o=bpy.data.objects.new(n,meshof(fn,mat)); bpy.context.scene.collection.objects.link(o); o.matrix_world=(M or Matrix())@world_mat(T); return o
