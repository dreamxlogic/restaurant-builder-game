import sys
from stage import *; from beef import *; from pool import *
P,cam=scene(); P['stone'].hide_render=True
O,T=fan(); print('built',round(time.time()-T0,1)); glaze(O); o,_=thin(O,ZP,blob(.007,-.011,.050,9,.24,1.30,-.35),.0010,.0008,.0016,sauce_mat('jus'),1); flakes(O[3],14,1); print('sauce',round(time.time()-T0,1))
shoot('t/a.png',int(sys.argv[1]),int(sys.argv[2]))
