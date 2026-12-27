import sys
from stage import *; from herbs import *; from pool import *
P,cam=scene(); P['stone'].hide_render=True; z=.0002
f=[put(scallop(.0205,.0180,.0185,3),(-.0215,-.004,z),(.02,-.03,.5)),put(scallop(.0170,.0190,.0245,8),(.0185,-.0130,z),(-.03,.05,2.2)),put(scallop(.0185,.0165,.0200,14),(.0150,.0265,z),(.0,.06,4.))]; D=put(scallop(.0192,.0168,.0225,21),(.0000,.0060,.0205),(.42,.16,1.1))
o,_=thin(f,ZP,blob(.004,-.006,.050,4,.17,1.05,.3),.0014,.0009,.0016,sauce_mat('butter'),1); T=hmap(f+[D,o]); print('sauce',round(time.time()-T0,1))
if sys.argv[3]=='citrus':
    for a,l,r,s in((.048,(-.047,.013),1.0,1),(.052,(.026,-.048),-2.75,2),(.044,(-.002,.052),.1,3)): c=put(supreme(a,.0150,.0125,s),(l[0],l[1],.01),(0,0,r)); settle([c],T,q=99.5)
    tarragon(-.004,-.0245,-2.45,T,3); tarragon(.033,.004,.05,T,9,.022,7); ovals(-.034,.022,T,4); ovals(.034,-.0445,hmap([x for x in sc.objects if x.name.startswith('fruit')]+[o]),7,.0085,4); chives(scatter(9,.056,.068,0,0,5),T)
else:
    q=quenelle(.024); put(q,(.0005,.004,.06),(.05,.30,.5)); settle([q],T,q=97); H=np.maximum(T,hmap([q])); spoonful(.002,.0045,H,150,.00082,.0026); spoonful(-.0215,-.012,T,34,.00082,.0018,3); cress(-.028,.004,T,8,3); chives(scatter(16,.044,.068,0,0,5),T)
print('built',round(time.time()-T0,1)); shoot('t/a.png',int(sys.argv[1]),int(sys.argv[2]))
