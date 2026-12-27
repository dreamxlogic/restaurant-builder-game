'''a clear broth lets the plate show through, so the mask missed it. draw the mask again with the broth opaque: python3 fixindex.py main 85 1'''
import layers as L
from layers import *
import shutil
k='dashi'
if L.k!=k: [bpy.data.objects.remove(x) for x in [L.o]+list(L.o.children)]; L.o=sauce8(m,k,L.LOW); L.k=k
L.o.data.materials[0]=Mt('opaque',Base_Color=hx('#b08030')).m
for x in sc.objects:
    if x.type=='MESH' and x is not L.o and x.name.startswith(('bit',)): x.pass_index=1
for pl in('white','stone'):
    a=f'out/{m}.{k}.none.{pl}'; shutil.copy(a+'.png','/tmp/keep.png'); 
    for x in sc.objects: x.pass_index=4 if x in CP else 2 if x is L.o else 1
    L.o=L.o; import builtins; g=vars(L); g['o']=L.o; full(k,pl); shutil.copy('/tmp/keep.png',a+'.png'); q=cv2.imread(a+'_i.png',0); print(m,pl,{int(v):int((q==v).sum()) for v in np.unique(q)},flush=True)
print('DONE fix',m,flush=True)
