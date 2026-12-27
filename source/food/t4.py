import sys
from stage import *; from veg import *; from pool import *
P,cam=scene(); P['stone'].hide_render=True; z=.0002; k=sys.argv[3]
f=[put(scallop(.0205,.0180,.0185,3),(-.0215,-.004,z),(.02,-.03,.5)),put(scallop(.0170,.0190,.0245,8),(.0185,-.0130,z),(-.03,.05,2.2)),put(scallop(.0185,.0165,.0200,14),(.0150,.0265,z),(.0,.06,4.))]; D=put(scallop(.0192,.0168,.0225,21),(.0000,.0060,.0205),(.42,.16,1.1))
o,_=puree(f,ZP,-.002,-.002,.043,.0042,sauce_mat(k),5,(-.004,.010,.036,3.7,6.0,.0105),1.0,0.); T=hmap(f+[D,o]); print('sauce',round(time.time()-T0,1))
if k=='pea':
    T=lay(spear(.092,.0036,4),T,.004,-.034,.10,.04,1.); T=lay(spear(.086,.0033,7),T,.010,-.041,-.05,.04,2.); T=lay(spear(.090,.0038,12),T,-.006,-.036,.26,.04,.4)
else:
    T=lay(half(.085,.0066,3),T,.002,-.036,.13,.04); T=lay(half(.078,.0058,8),T,.006,-.041,2.85,.04); 
cress(-.020,-.004,T,8,4)
print('built',round(time.time()-T0,1)); shoot('t/a.png',int(sys.argv[1]),int(sys.argv[2]))
