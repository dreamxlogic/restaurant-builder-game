'''turn the crops into transparent layers that sit on any sauce and either plate: from lift import lift'''
import cv2,numpy as np,json,os,sys
from grade import grade
BASE=dict(scallops='butter',beef='jus',wagyu='jus',duck='orange',salmon='pea',shrimp='saffron',pasta='tomato',risotto='parm',soup='pumpkin',lobster='butter',burrata='pesto',cauli='romesco',ravioli='brownbutter',chicken='peppercorn',lamb='jus',octopus='romesco',cod='miso',tuna='dashi')
_b={}
def base(m,k=None,p='white'):
    n=f"{'beef' if m=='wagyu' else m}.{k or BASE[m]}.none.{p}"
    if n not in _b: raw=cv2.imread(f'out/{n}.png',-1); _b[n]=(raw,grade(raw).astype(np.float32)/255)
    return _b[n]
G=cv2.GaussianBlur
def lift(m,name,b,main=False,k=None):
    raw,B=base(m,k); x,y,w,h=b; im=cv2.imread(f'lay/{m}.{name}.png',-1); ob=cv2.imread(f'lay/{m}.{name}_a.png',-1).astype(np.float32)/65535; a=ob[...,3]; o=ob[...,:3]
    # the object alone, its colour carried a little past its edge so grading meets no outline
    v=(a>.35).astype(np.float32); f=o.copy()
    for sg in(1.2,3,9): g=G(v,(0,0),sg)[...,None]; q=G(o*v[...,None],(0,0),sg)/np.maximum(g,1e-4); f=np.where((v[...,None]>0),f,np.where((g>.02)&(np.abs(f-o).sum(-1,keepdims=True)==0),q,f))
    e=raw.astype(np.float32)/65535; t=e.copy(); near=np.clip(G(v,(0,0),9)/.02,0,1)[...,None]; t[y:y+h,x:x+w]=f*near+e[y:y+h,x:x+w]*(1-near); col=grade((np.clip(t,0,1)*65535).astype(np.uint16)).astype(np.float32)[y:y+h,x:x+w]/255; a=np.where(a<.01,0,a)
    if main: return np.dstack([np.where(a[...,None]>0,col,0),a]).astype(np.float32),np.zeros((h,w),np.float32)
    full=raw.copy(); full[y:y+h,x:x+w]=im[...,:3]; F=grade(full).astype(np.float32)[y:y+h,x:x+w]/255; Bc=B[y:y+h,x:x+w]
    l=lambda q:q@np.array([.114,.587,.299],np.float32); rt=np.clip((l(F)+.03)/(l(Bc)+.03),.05,1.0); near=cv2.erode((a<=0).astype(np.float32),np.ones((3,3))); gs=G(near,(0,0),1.6); sm=G(rt*near,(0,0),1.6)/np.maximum(gs,1e-3); wide=G(rt*near,(0,0),7)/np.maximum(G(near,(0,0),7),1e-3); mx=np.clip(gs/.35,0,1); s=sm*mx+wide*(1-mx); d=1-s; d=np.maximum(d-.014,0)*(1+.014/np.maximum(d,.014)) # leave out what is only grain
    dist=cv2.distanceTransform((a<=.02).astype(np.uint8),cv2.DIST_L2,5); fade=np.clip(1-(dist-70)/60,0,1); ed=np.ones((h,w),np.float32); e_=max(12,min(34,h//7,w//7)); rmp=np.linspace(0,1,e_,dtype=np.float32)
    for i in range(e_): ed[i]*=rmp[i]; ed[-1-i]*=rmp[i]; ed[:,i]*=rmp[i]; ed[:,-1-i]*=rmp[i]
    return np.dstack([np.where(a[...,None]>0,col,0),a]).astype(np.float32),(d*fade*ed).astype(np.float32)
_t={}
def tint(m,k):
    """what shows when something blocks the shine on a sauce: its own colour"""
    m='beef' if m=='wagyu' else m
    if (m,k) not in _t: B=base(m,k)[1]; M=cv2.imread(f'out/{m}.{k}.none.white_i.png',0)==2; q=B[M]; sat=q.max(1)-q.min(1); q=q[sat>=np.percentile(sat,70)]; c=np.median(q,0); _t[m,k]=c*.62
    return _t[m,k]
def smask(m,k,p): M=(cv2.imread(f"out/{'beef' if m=='wagyu' else m}.{k}.none.{p}_i.png",0)==2).astype(np.float32); return G(M,(0,0),1.5)
def over(img,L,b,tn=None,M=None):
    x,y,w,h=b; O,S=L; r=img[y:y+h,x:x+w]; sh=S[...,None]
    t=np.zeros((h,w,3),np.float32) if M is None else M[y:y+h,x:x+w][...,None]*tn.astype(np.float32); r=r*(1-sh+sh*t); a=O[...,3:]; img[y:y+h,x:x+w]=O[...,:3]*a+r*(1-a); return img
if __name__=='__main__':
    m=sys.argv[1]; names=sys.argv[3].split(',') if sys.argv[3] else []; k,p=sys.argv[2].split(':'); J=json.load(open(f'lay/{m}.json')); im=base(m,k,p)[1].copy(); M=smask(m,k,p); tn=tint(m,k)
    for n in names: over(im,lift(m,n,J[n],n.startswith('c_')),J[n],tn,M)
    cv2.imwrite(sys.argv[4],(im*255+.5).astype(np.uint8))
