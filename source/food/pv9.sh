for x in "$@"; do set -- $x; timeout 280 python3 new8b.py $1 $2 ${3:-white} 60 8 t/n_$1.png 2>&1 | grep -v "^[0-9][0-9]:\|^Fra\|^$" | tail -4; L="$L $1"; done
python3 -c "
import cv2,numpy as np,sys,os; from grade import grade
v=[grade(cv2.imread(f't/n_{m}.png',-1)) for m in '$L'.split() if os.path.exists(f't/n_{m}.png')]; v=[x[40:560,:760] for x in v]
while len(v)%2: v.append(v[0]*0)
cv2.imwrite('/tmp/c1.jpg',np.vstack([np.hstack(v[i:i+2]) for i in range(0,len(v),2)]))"
