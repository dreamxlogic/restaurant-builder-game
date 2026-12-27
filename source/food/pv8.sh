# pv8.sh "main sauce" ... -> /tmp/c1.jpg
for x in "$@"; do set -- $x; timeout 280 python3 new8.py $1 $2 ${3:-white} 70 10 t/n_$1.png 2>&1 | grep -v "^[0-9][0-9]:\|^Fra\|^$" | tail -4; L="$L $1"; done
python3 -c "
import cv2,numpy as np,sys; from grade import grade
v=[grade(cv2.imread(f't/n_{m}.png',-1)) for m in '$L'.split()]; cv2.imwrite('/tmp/c1.jpg',np.vstack([x[90:640,:860] for x in v]))"
