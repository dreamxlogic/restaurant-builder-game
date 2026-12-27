# g.sh in.png out.jpg [width]
python3 -c "
import cv2,sys; from grade import grade; a=grade(cv2.imread('$1',-1)); w=int('${3:-0}') or a.shape[1]; cv2.imwrite('$2',cv2.resize(a,(w,int(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA)); print(a.shape)"
