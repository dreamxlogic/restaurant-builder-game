import cv2,numpy as np,sys
def grade(i,hi=1.0):
    x=i.astype(np.float32)/(65535 if i.dtype==np.uint16 else 255); x=x[...,:3]; x=x/hi; l=(x*[.0722,.7152,.2126]).sum(-1,keepdims=True).astype(np.float32); sat=x.max(-1,keepdims=True)-x.min(-1,keepdims=True)
    x=l+(x-l)*(1.34-.30*np.clip(sat,0,1)); m=np.clip(x,0,1); c=m*m*(3-2*m); m=m*.52+c*.48; hl=np.clip(x-1,0,.2)*.2; x=np.clip(m**1.04+hl,0,1)
    g=cv2.GaussianBlur(np.clip(x-.9,0,1),(0,0),x.shape[1]/80); x=1-(1-x)*(1-g*.25); s=cv2.GaussianBlur(x,(0,0),1.0); x=x+(x-s)*.38; s=cv2.GaussianBlur(x,(0,0),x.shape[1]/60); x=x+(x-s)*.07
    n=cv2.GaussianBlur(np.random.RandomState(1).normal(0,1,x.shape[:2]).astype(np.float32),(0,0),.7); x+=n[...,None]*.008*(1.2-x); return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__': cv2.imwrite(sys.argv[2],grade(cv2.imread(sys.argv[1],-1),float(sys.argv[3]) if len(sys.argv)>3 else 1.0))
