'''save finished dishes so the dining room can set them on its tables: python3 export.py main sauce garnish plate'''
import sys; ARG=sys.argv[1:]; sys.argv=['x','50','4','x','x','x','white']; m,k,g,p=ARG
from dishes2 import *
P,cam=scene(); A,o=build(m,k,P)
if m=='soup': o=soup(k,g)
T=top_of(A,o); garnish2(m,g,T,A,o); keep=P[p]
for x in list(sc.objects):
    if x.type in('LIGHT','CAMERA') or x.name.startswith('cloth') or (x in P.values() and x is not keep): bpy.data.objects.remove(x)
bpy.context.view_layer.update(); c=bpy.data.collections.new('dish_'+m); n=0; dg=bpy.context.evaluated_depsgraph_get()
for x in list(sc.objects):
    if x.type!='MESH' or x.hide_render: continue
    e=x.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
    if len(me.polygons)>14000:
        t=bpy.data.objects.new('t',me); sc.collection.objects.link(t); d=t.modifiers.new('d','DECIMATE'); d.ratio=14000/len(me.polygons); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); bpy.data.objects.remove(t); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    me.shade_smooth(); q=bpy.data.objects.new('d_'+x.name,me); q.matrix_world=x.matrix_world; c.objects.link(q); n+=len(me.polygons)
c.use_fake_user=True; bpy.data.libraries.write(f'/home/claude/hc/g/dish_{m}.blend',{c},fake_user=True,compress=False); print('EXPORTED',m,n,keep.dimensions)
