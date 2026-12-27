'''new sauces under the mains that were already there: python3 sauces12.py main pct spp'''
import layers as L
from layers import *
from dishes2 import crescent
NS=dict(scallops=('brownbutter',),beef=('peppercorn','chimi'),duck=('cherry',),salmon=('miso',),shrimp=('romesco','chimi'))[m]
if m=='beef': [wr(x,'jus',np.zeros(len(x.data.vertices))) for x in A if 'jus' in x.data.attributes]
SD=dict(scallops=lambda:blob(-.001,-.006,.052,4,.13,1.05,.3),beef=lambda:blob(.004,-.013,.050,4,.17,1.3,-.35),duck=lambda:blob(-.002,-.009,.048,9,.22,1.15,-.2),salmon=lambda:blob(-.013,-.008,.041,7,.10,1.05,.4),shrimp=lambda:crescent(.0045,.0125,.0385,.0195,2.30,6.38,3))[m]
for k in NS:
    if all(os.path.exists(f'out/{m}.{k}.none.{p}_i.png') for p in('white','stone')): continue
    [bpy.data.objects.remove(x) for x in [L.o]+list(L.o.children)]; low=[x for x in A]; s=thin(low,ZP,SD(),*(THK[k] or (.0022,.0010,.0018)),smat_all(k),3,dict(salmon=-1.,duck=.0032).get(m,.0025))[0]; trim(s,k); L.o=s
    if pct<50: shoot(f't/ns_{m}_{k}.png',pct,spp); continue
    for pl in('white','stone'):
        if not os.path.exists(f'out/{m}.{k}.none.{pl}_i.png'): full(k,pl)
print('DONE sauces',m,flush=True)
