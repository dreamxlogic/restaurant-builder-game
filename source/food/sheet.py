import cv2,glob,numpy as np,sys
from grade import grade
f=sorted(glob.glob('out/*_i.png'),key=__import__('os').path.getmtime)[int(sys.argv[1]):int(sys.argv[2])]; W=int(sys.argv[3]); o=[cv2.resize(grade(cv2.imread(x[:-6]+'.png',-1)),(W,int(W*.627)),interpolation=cv2.INTER_AREA) for x in f]; c=int(sys.argv[4]); o+=[o[-1]*0]*(-len(o)%c); cv2.imwrite('../z.png',np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)])); print([x[4:-6] for x in f])
