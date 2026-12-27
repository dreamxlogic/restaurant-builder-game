'''denoise and develop: python3 lights5.py dir style -> dir/{style}{v}.npz ; prev() for a quick look'''
import OpenEXR,numpy as np,subprocess,os,sys,cv2
from lights import OB,pfm,rpfm,agx
LG=('win','pend','bar','small'); LG5=LG+('view',)
def raw(fn):
    L={}
    for p in OpenEXR.File(fn).parts:
        cs=[np.asarray(c.pixels,np.float32) for c in p.channels.values()]; L[p.name()]=cs[0] if len(cs)==1 else np.dstack(cs)
    g=lambda k:next(v for n,v in L.items() if n.endswith(k)); o={n:np.maximum(np.nan_to_num(g('Combined_'+n)[...,:3]),0) for n in LG5}; o['alb']=np.clip(g('Denoising Albedo')[...,:3],0,1); o['nrm']=g('Denoising Normal')[...,:3]
    for q in(1,2,3,4): o['k%d'%q]=np.clip(g('k%d'%q)[...,:3],0,1)
    z=g('Depth'); o['z']=z[...,0] if z.ndim==3 else z; return o
def grow(X,ok,s=2.2):
    """fill the pixels that were never rendered from their nearest neighbours"""
    w=ok.astype(np.float32); d=cv2.GaussianBlur(w,(0,0),s); return np.where(ok[...,None],X,cv2.GaussianBlur(X*w[...,None],(0,0),s)/np.maximum(d,1e-4)[...,None])
def load(fn,dn=True,base=None):
    """base: the first version of the room. pixels this version skipped are borrowed from it before cleaning, so no edge is left behind"""
    o=raw(fn); t='/tmp/d5_%d_'%os.getpid()
    if base is not None:
        lit=sum(o[n].sum(-1) for n in LG)+o['alb'].sum(-1); out=cv2.dilate((lit<=0).astype(np.uint8),np.ones((5,5),np.uint8))>0; mine=base['k3'].max(-1)>.004; far=cv2.dilate(mine.astype(np.uint8),np.ones((7,7),np.uint8))>0
        for n in LG5+('alb','nrm'): o[n]=np.where((out&~far)[...,None],base[n],o[n]); o[n]=grow(o[n],~(out&far))
        for q in('k1','k2'): o[q]=np.where((out&~far)[...,None],base[q],o[q]); o[q]=grow(o[q],~(out&far))
    if dn:
        pfm(t+'a.pfm',o['alb']); pfm(t+'n.pfm',o['nrm'])
        for n in LG:
            pfm(t+'c.pfm',o[n]); r=subprocess.run([OB,'--hdr',t+'c.pfm','--alb',t+'a.pfm','--nrm',t+'n.pfm','-o',t+'o.pfm','--threads','2'],capture_output=True,text=True,env={**os.environ,'LD_LIBRARY_PATH':os.path.dirname(OB)+'/../lib'})
            if not r.returncode: o[n]=np.maximum(rpfm(t+'o.pfm'),0)
    del o['alb'],o['nrm']; return o
