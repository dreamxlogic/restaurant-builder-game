# pair.sh pct spp "main sauce top plate" ... -> stacked in ../z.png
cd /home/claude/hc/v2; p=$1; s=$2; shift 2; rm -f t/p_*.png; i=0; for j in "$@"; do i=$((i+1)); bash go.sh dishes2.py $p $s $j; [ -f ../z.png ] && cp ../z.png t/p_$i.png; done
python3 -c "
import cv2,numpy as np,glob
a=[cv2.imread(f) for f in sorted(glob.glob('t/p_*.png'))]
if len(a)>2: a=a+[a[0]*0]*(len(a)%2); a=[np.hstack(a[k:k+2]) for k in range(0,len(a),2)]
if a: cv2.imwrite('../z.png',np.vstack(a))"
