'''plate, window light, camera'''
from base import *
from mathutils import Vector as V, Matrix, Euler
import os,cv2
ZP=0.
def porcelain():
    w=Mt('porcelain',Roughness=.12,Subsurface_Weight=.25,Subsurface_Scale=.003,Coat_Weight=.45,Coat_Roughness=.04,IOR=1.5); w.set('Base Color',w.ramp(w.noise(9,3),[(.3,'#efece6'),(.7,'#f3f0ea')])); w.set('Normal',w.bump(w.noise(26,3),.10,.0018)); return w.m
def stoneware():
    w=Mt('stone',Roughness=.46,Coat_Weight=.30,Coat_Roughness=.24); tc=w.n('ShaderNodeTexCoord'); se=w.n('ShaderNodeSeparateXYZ'); w.put(se.inputs[0],tc.outputs['Object']); rr=w.ma('SQRT',w.ma('ADD',w.ma('POWER',se.outputs[0],2),w.ma('POWER',se.outputs[1],2)))
    c=w.ramp(w.ma('ADD',w.ma('MULTIPLY',rr,6.6),w.ma('MULTIPLY',w.ma('SUBTRACT',w.noise(26,6,.65),.5),.16)),[(0,'#26292b'),(.5,'#1f2123'),(.74,'#2d3032'),(.93,'#3b3a37'),(.985,'#7b5a3a'),(1,'#9a7148')]); c=w.mix(.75,c,w.ramp(w.noise(75,7,.72),[(.3,'#7d7d7b'),(.7,'#ffffff')]),'MULTIPLY'); c=w.mix(w.rng(w.noise(620,2,.5),0,.85,.715,.75),c,hx('#b9ad97')); c=w.mix(w.rng(w.noise(260,2,.5),0,.9,.755,.775),c,hx('#16130f')); w.set('Base Color',c); w.set('Roughness',w.rng(w.noise(90,5,.7),.30,.62))
    ri=w.ma('SINE',w.ma('ADD',w.ma('MULTIPLY',rr,1250.),w.ma('MULTIPLY',w.noise(14,3),7.))); w.set('Normal',w.bump(ri,.055,.0003,w.bump(w.noise(170,5,.65),.30,.0006))); return w.m
def scene():
    P=dict(white=lathe([(0,0),(.05,0),(.092,.0002),(.098,.0022),(.1025,.0062),(.108,.0080),(.128,.0106),(.146,.0144),(.1495,.0152),(.1510,.0145),(.1495,.0125),(.120,.0060),(.09,-.005),(.06,-.0085),(.0,-.0085)],720,porcelain()),stone=lathe([(0,0),(.05,0),(.092,.0006),(.108,.0030),(.120,.0085),(.1265,.0140),(.1290,.0155),(.1310,.0145),(.1300,.0110),(.118,.0020),(.10,-.006),(.06,-.0085),(.0,-.0085)],720,stoneware()))
    CL=Mt('cloth',Base_Color=hx('#d9d6d0'),Roughness=.9,Sheen_Weight=.25); g=np.linspace(-1.,1.,520); X,Y=np.meshgrid(g,g,indexing='ij'); fo=.0035*n3(np.dstack([X,Y,0*X]),4.2,3)+.004*np.exp(-np.abs((X*.5+Y*.85-.16+.03*np.sin(X*7))/.02)**1.6); mesh('cloth',np.dstack([X,Y,-.0088+fo*ss(np.hypot(X,Y),.13,.22)]),grid(520,520),CL.m); wv=CL.n('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=420; tc=CL.n('ShaderNodeTexCoord'); CL.put(wv.inputs[0],tc.outputs['Object']); CL.set('Normal',CL.bump(wv.outputs[1],.2,.0004))
    # a tall window back left, broken by its frame, and a white card to the right
    for dx,W in((-.29,9.),(.27,10.5)): area((-.62+dx*.75,.78+dx*.55,.70),(0,0,.01),.44,.95,W,(1,.96,.90))
    area((.70,-.05,.42),(0,0,.01),.7,.6,1.5,(.95,.975,1)); area((-.15,-.75,.95),(0,0,0),.8,.5,1.1,(1,.99,.97))
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(1,.985,.96,1); b.inputs[1].default_value=.22
    cd=bpy.data.cameras.new('c'); cd.lens=100; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); cam.location=(.035,-.372,.345); tg=V((0.0,-.003,.008)); cam.rotation_euler=(tg-cam.location).to_track_quat('-Z','Y').to_euler(); cd.dof.use_dof=True; cd.dof.focus_distance=(V((.004,-.018,.022))-cam.location).length; cd.dof.aperture_fstop=4.5; cd.clip_start=.01; cd.shift_x=.125; sc.camera=cam
    r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=1600,1003; c=sc.cycles; c.use_denoising=True; c.adaptive_threshold=.012; c.max_bounces=10; c.transparent_max_bounces=12; c.sample_clamp_indirect=6; c.caustics_refractive=False; c.caustics_reflective=False
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=1.0; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16'; r.use_persistent_data=True; return P,cam
def shoot(fn,pct,spp,crop=None):
    r=sc.render; r.resolution_percentage=pct; sc.cycles.samples=spp; r.use_border=crop is not None; r.use_crop_to_border=crop is not None
    if crop: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=crop
    r.filepath=os.path.abspath(fn); t=time.time(); bpy.ops.render.render(write_still=True); print('RENDERED',fn,round(time.time()-t),flush=True)
def put(o,loc,rot=(0,0,0)): o.location=loc; o.rotation_euler=rot; bpy.context.view_layer.update(); return o
def hmap(objs): return topmap([world(o)[0] for o in objs])
