# contact sheet of previews: sh8.sh main cols
python3 -c "
import cv2,numpy as np,glob,sys; from grade import grade
f=sorted(glob.glob('t/pv_$1_*.png')); v=[grade(cv2.imread(x,-1)) for x in f]; h,w=v[0].shape[:2]; v=[x[int(h*.08):int(h*.92),:int(w*.60)] for x in v]; c=${2:-3}
while len(v)%c: v.append(v[0]*0)
cv2.imwrite('/tmp/sh_$1.jpg',np.vstack([np.hstack(v[i:i+c]) for i in range(0,len(v),c)]))"
