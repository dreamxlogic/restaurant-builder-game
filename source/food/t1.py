import sys
from stage import *; from scal import *; from pool import *
P,cam=scene(); P['stone'].hide_render=True
z=ZP+.0003
A=put(scallop(.0205,.0182,.0185,3),(-.0215,-.004,z),(.02,-.03,.5)); B=put(scallop(.0172,.0190,.0245,8),(.0185,-.0130,z),(-.03,.05,2.2)); C=put(scallop(.0185,.0170,.0200,14),(.0150,.0265,z),(.0,.06,4.)); D=scallop(.0190,.0172,.0225,21)
print('built',round(time.time()-T0,1))
put(D,(.0000,.0060,.0205),(.42,.16,1.1)); f=[A,B,C]
o,_=thin(f,ZP,blob(.004,-.004,.050,4,.20,1.05,.3),.0014,.0009,.0016,sauce_mat('butter'),1); print('sauce',round(time.time()-T0,1))
shoot('t/a.png',int(sys.argv[1]),int(sys.argv[2]))
