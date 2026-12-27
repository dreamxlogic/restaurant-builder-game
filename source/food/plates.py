'''python3 plates.py pct spp main sauce garnish:plate ...  finished plates plus a map of what is what'''
import sys; from dishes import *; import OpenEXR
pct,spp,m,k=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; WANT=[w.split(':') for w in sys.argv[5:]]; WANT=[w for w in WANT if not os.path.exists(f'out/{m}.{k}.{w[0]}.{w[1]}_i.png')]
if not WANT: sys.exit()
P,cam=scene(); focus(cam,m); A,L=dict(scallops=scallops,beef=beef)[m](); n0=set(sc.objects)|set(P.values()); o=sauce(m,k,A,L); T=hmap(A+[o])
if m=='beef': flakes(A[3],10,1); flakes(A[5],16,2)
for x in sc.objects: x.pass_index=1
o.pass_index=2; [setattr(p,'pass_index',4) for p in P.values()]
for x in sc.objects:
    if x.name.startswith('cloth'): x.pass_index=4
sc.view_layers[0].use_pass_object_index=True; r=sc.render; ims=r.image_settings; r.resolution_percentage=pct; sc.cycles.samples=spp; sets={}
for g,p in WANT:
    if g not in sets:
        n=set(sc.objects); 
        if g!='none': [setattr(x,'hide_render',True) for s in sets.values() for x in s]; garnish(m,g,T.copy(),A,o)
        sets[g]=set(sc.objects)-n; [setattr(x,'pass_index',3) for x in sets[g]]
    for q,s in sets.items(): [setattr(x,'hide_render',q!=g) for x in s]
    for q,x in P.items(): x.hide_render=q!=p
    fn=os.path.abspath(f'out/{m}.{k}.{g}.{p}'); t=time.time(); ims.media_type='MULTI_LAYER_IMAGE'; ims.file_format='OPEN_EXR_MULTILAYER'; ims.color_depth='16'; r.filepath=fn+'.exr'; bpy.ops.render.render(write_still=True); ims.media_type='IMAGE'; ims.file_format='PNG'; ims.color_mode='RGB'; ims.color_depth='16'; bpy.data.images['Render Result'].save_render(fn+'.png')
    pp=[q for q in OpenEXR.File(fn+'.exr').parts if 'Object Index' in q.name() or 'IndexOB' in q.name()]; im=np.asarray(list(pp[0].channels.values())[0].pixels); cv2.imwrite(fn+'_i.png',np.round(im).astype(np.uint8)); os.remove(fn+'.exr'); print('RENDERED',fn,round(time.time()-t),flush=True)
