'''what the game's shader will do, in numpy, for judging a render: dev5.py style out key=val..'''
import sys,json,cv2,numpy as np,math
from lights5 import *
def lin(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(np.float32)
def rd(f): return cv2.imread(f,-1)
def s2l(i): c=i[...,:3][...,::-1].astype(np.float32)/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
FL=dict(check=(2.4,45),verde=(2.4,45),carrara=(2.4,0),terrazzo=(1.2,0),cement=(1.6,0),hex=(1.05,0),oakpale=(2.4,45),oakdark=(2.4,45),honey=(2.4,90),walnut=(2.4,0))
ROUGH=dict(check=.1,verde=.1,carrara=.05,terrazzo=.35,cement=1.,hex=.4,oakpale=.95,oakdark=.6,honey=.85,walnut=.5)
D0=dict(velvet=dict(wall='#64242e',chair='#935a35',banq='#84303b',linen='#f8f5ef',wood='#3d2b21',metal='#c99a4c',floor='check',rug='',paper='damask',day='night'),airy=dict(wall='#f3f0ea',chair='#9da78c',banq='#935a35',linen='#f8f5ef',wood='#cdb48e',metal='#c9a25e',floor='oakpale',rug='',paper='',day='day'),bistro=dict(wall='#e6d2ac',chair='#45614f',banq='#84303b',linen='#f8f5ef',wood='#6d4a33',metal='#c4924a',floor='cement',rug='',paper='',day='dusk'))
def rays(J,W,H):
    C,T,lens,sh=J['cam']; C=np.array(C); f=np.array(T)-C; f[2]=0; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); u=(np.arange(W)+.5)/W; v=(np.arange(H)+.5)/H; x=(u-.5+sh[0])*36/lens; y=((.5-v)*H/W+sh[1])*36/lens; D=f[None,None]+r[None,None]*x[None,:,None]+np.array([0,0,1.])[None,None]*y[:,None,None]; return C,D.astype(np.float32)
def samp(im,x,y,S): h,w=im.shape[:2]; return cv2.remap(im,((x/S)%1*w).astype(np.float32),((y/S)%1*h).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def fracs(A,c0,names):
    """share of each pixel's light that comes from the tinted thing, so edges tint cleanly"""
    p=c0.mean(-1); out=[]
    for m in names:
        full=(m>.985).astype(np.float32); s=max(2.,A['z'].shape[1]/700); num=cv2.GaussianBlur(p*full,(0,0),s); den=cv2.GaussianBlur(full,(0,0),s); w=np.where(den>.004,num/np.maximum(den,1e-4),p); out.append(np.where(m>.985,1,np.clip(m*w/np.maximum(p,1e-5),0,1))*(m>.004))
    return out
def comp(d,st,L,I=(1,1,1,1),ex=0.,**kw):
    c={**D0[st],**kw}; J=json.load(open(f'{d}/{st}.json')); A=L['A']; H,W=A['z'].shape; C,D=rays(J,W,H); warm=np.array(c.get('win',(1,1,1)),np.float32); I=[np.array([i,i,i],np.float32) if np.isscalar(i) else np.array(i,np.float32) for i in I]; I[0]=I[0]*warm
    tot=lambda X:sum(X[n]*i for n,i in zip(LG,I)); c0=tot(A); k1,k2,k4=A['k1'],A['k2'],A['k4']; g=c0; F=fracs(A,c0,[k1[...,0],k1[...,1],k1[...,2],k2[...,0],k2[...,1],k2[...,2],k4[...,0]]); k1=np.dstack(F[:3]); k2=np.dstack(F[3:6]); k4=np.dstack([F[6],k4[...,1],k4[...,2]])
    def tint(g,col,w,d): return g*(1-w[...,None])+g*(col/d)*w[...,None]
    P=C[None,None]+D*(-C[2]/np.where(D[...,2:]<-1e-4,D[...,2:],-1e-4)); S,an=FL[c['floor']]; a=math.radians(an); fx,fy=P[...,0]*math.cos(a)+P[...,1]*math.sin(a),-P[...,0]*math.sin(a)+P[...,1]*math.cos(a); al=samp(s2l(rd(f'game8/img/fl_{c["floor"]}.webp')),fx,fy,S); nr=samp(rd(f'game8/img/fn_{c["floor"]}.webp')[...,::-1].astype(np.float32)/255,fx,fy,S)
    f=k4[...,:1]; fl=c0*al/.5
    if 'B' in L: r=ROUGH[c['floor']]; fl=fl+(tot(L['B'])*(1-r)+tot(L['C'])*r)*nr[...,2:]*1.15
    wood,met=lin(c['wood']),lin(c['metal']); wl=lin(c['wall']); wl=wl*.8+wl.dot([.21,.72,.07])*.2
    # which wall, and where on it
    tb=(5.2-C[1])/D[...,1]; zb=C[2]+tb*D[...,2]; xb=C[0]+tb*D[...,0]; tl=(-4-C[0])/np.where(D[...,0]<-1e-4,D[...,0],-1e-4); zl=C[2]+tl*D[...,2]; yl=C[1]+tl*D[...,1]; left=(D[...,0]<-1e-4)&(yl<5.2); zz=np.where(left,zl,zb); uu=np.where(left,yl,xb); wm=wl[None,None]*np.ones_like(D)
    if c['paper']:
        pp=samp(rd(f'game8/img/wp_{c["paper"]}.webp').astype(np.float32)/255,uu,-zz,1.1); on=((zz>1.185)&(zz<3.52))[...,None]; fig=pp[...,2:]; sec=np.clip(wl*1.9+.05,0,1); wm=np.where(on,(wm*(1-fig)+sec*fig)*pp[...,1:2]*1.08,wm)
    g=tint(g,wm,k1[...,0],.62); g=tint(g,wood,k1[...,1],.30); g=tint(g,met,k1[...,2],.78); g=tint(g,lin(c['chair']),k2[...,0],.62); g=tint(g,lin(c['banq']),k2[...,1],.62); g=tint(g,lin(c['linen']),k2[...,2],.70); g=g*(1-f)+fl*f
    v=rd(f'g/view4_{dict(night="velvet",day="airy",dusk="bistro")[c["day"]]}.png'); tv=(10.5-C[0])/np.where(D[...,0]>1e-3,D[...,0],1e-3); vy,vz=C[1]+tv*D[...,1],C[2]+tv*D[...,2]; vh,vw=v.shape[:2]; vu=np.clip(1-(vy-1.2)/28.8,0,1)*(vw-1); vv=np.clip(1-(vz+2.6)/12.2,0,1)*(vh-1); vi=cv2.remap(s2l(v).astype(np.float32),vu.astype(np.float32),vv.astype(np.float32),cv2.INTER_CUBIC); g=g+L['A']['view']*vi*dict(night=1.4,day=3.4,dusk=2.2)[c['day']]
    g=g*2**ex*np.array(dict(velvet=(.86,1,1.30),airy=(.98,1,1.04),bistro=(.90,1,1.20))[st],np.float32); b=sum(cv2.GaussianBlur(np.minimum(np.maximum(g-1.2,0),12),(0,0),s*W/1920)*w for s,w in((6,.05),(22,.035),(70,.02))); return agx(g+b)
if __name__=='__main__':
    d,st,o=sys.argv[1:4]; kw={}; I=(1,1,1,1); ex=0
    for a in sys.argv[4:]:
        k,v=a.split('=')
        if k=='I': I=[float(x) for x in v.split(',')]
        elif k=='ex': ex=float(v)
        else: kw[k]=v
    import os; L={v:load(f'{d}/{st}{v}.exr') for v in 'ABC' if os.path.exists(f'{d}/{st}{v}.exr')}; im=comp(d,st,L,I,ex,**kw); cv2.imwrite(o,(im[...,::-1]*255).astype(np.uint8)); print({n:np.round(np.percentile(L['A'][n].mean(-1),[50,95]),3).tolist() for n in LG5})
