import sys; M=sys.argv[1]; sys.argv=['x',M,'42','8']
from cook import *
go,names=V_()
for k in names:
    go(k); print(k,[(rd(x,'ck').mean().round(2),rd(x,'ch').mean().round(2)) for x in A]); shoot(f't/{M}.{k}.png',42,8)
