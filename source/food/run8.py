'''a new main from start to finish: python3 run8.py main pct spp [names]  plates first, then garnishes, then ways to cook'''
import cook as C
from cook import *
if m in L.NEW8:
    for kk in SAUCES[m]:
        for pl in('white','stone'):
            if os.path.exists(f'out/{m}.{kk}.none.{pl}_i.png'): continue
            if L.k!=kk: [bpy.data.objects.remove(x) for x in [L.o]+list(L.o.children)]; L.o=sauce8(m,kk,L.LOW); L.k=kk
            full(kk,pl)
    if L.k!=BASE[m]: [bpy.data.objects.remove(x) for x in [L.o]+list(L.o.children)]; L.o=sauce8(m,BASE[m],L.LOW); L.k=BASE[m]
    C.o=L.o
L.every(); L.k=BASE[m]
if m in L.NEW8: C.run()
print('DONE',m,flush=True)
