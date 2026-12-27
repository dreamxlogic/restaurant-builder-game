import sys
from dishes import *
P,cam=scene(); P['stone'].hide_render=True; T=np.full((900,900),-1.); T2=carrots('scallops',T)
n=set(sc.objects); spears('scallops',T); 
for o in set(sc.objects)-n:
    if o.parent is None: o.location.y+=.045
shoot('t/a.png',int(sys.argv[1]),int(sys.argv[2]),(.05,.75,.02,.62))
