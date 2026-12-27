'''see the ways to cook: python3 ck8.py main -> t/pv_{main}_{i}.png'''
import sys; M_=sys.argv[1]; sys.argv=['x',M_,'45','6']
import cook as C
from cook import *
go,names=C.V_(); print(names)
for i,n in enumerate(names): go(n); shoot(f't/pk_{m}_{i}.png',45,6)
