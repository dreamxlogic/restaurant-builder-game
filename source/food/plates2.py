'''python3 plates2.py pct spp main sauce garnish:plate ...'''
import sys; ARG=sys.argv[1:]; sys.argv=['x','50','4','x','x','x','white']
from dishes2 import *; import OpenEXR
pct,spp,m,k=int(ARG[0]),int(ARG[1]),ARG[2],ARG[3]; WANT=[w.split(':') for w in ARG[4:]]; WANT=[w for w in WANT if not os.path.exists(f'out/{m}.{k}.{w[0]}.{w[1]}_i.png')]
if not WANT: sys.exit()
P,cam=scene(); focus2(cam,m); A,o=build(m,k,P); plates=set(P.values())
for x in sc.objects: x.pass_index=4 if x.name.startswith('cloth') or x in plates else 1
if o: o.pass_index=2
T=None if m=='soup' else top_of(A,o); base=set(sc.objects)
sc.view_layers[0].use_pass_object_index=True; r=sc.render; ims=r.image_settings; r.resolution_percentage=pct; sc.cycles.samples=spp; sets={}
for g,p in WANT:
    if g not in sets:
        n=set(sc.objects); [setattr(x,'hide_render',True) for s in sets.values() for x in s]; S=o
        if m=='soup': S=soup(k,g); S.pass_index=2; T=top_of(A,S)
        # the height map must not see garnishes that belong to other versions
        if g!='none': garnish2(m,g,T.copy(),A,S)
        sets[g]=set(sc.objects)-n; [setattr(x,'pass_index',3) for x in sets[g] if x is not S]
        for x in sets[g]: x.name='z_'+x.name
    for q,s in sets.items(): [setattr(x,'hide_render',q!=g) for x in s]
    for q,x in P.items(): x.hide_render=q!=p
    fn=os.path.abspath(f'out/{m}.{k}.{g}.{p}'); t=time.time(); ims.media_type='MULTI_LAYER_IMAGE'; ims.file_format='OPEN_EXR_MULTILAYER'; ims.color_depth='16'; r.filepath=fn+'.exr'; bpy.ops.render.render(write_still=True); ims.media_type='IMAGE'; ims.file_format='PNG'; ims.color_mode='RGB'; ims.color_depth='16'; bpy.data.images['Render Result'].save_render(fn+'.png')
    pp=[q for q in OpenEXR.File(fn+'.exr').parts if 'Object Index' in q.name() or 'IndexOB' in q.name()]; im=np.asarray(list(pp[0].channels.values())[0].pixels); cv2.imwrite(fn+'_i.png',np.round(im).astype(np.uint8)); os.remove(fn+'.exr'); print('RENDERED',fn,round(time.time()-t),flush=True)
