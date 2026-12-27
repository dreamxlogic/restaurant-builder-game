import cv2,numpy as np,os,glob,sys
from tint import hx
D='game/img/'; os.makedirs(D,exist_ok=True); sz=(1920,1080); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
def src(s,v):
    f=f'g/r_{s}{v}.png'; q=os.path.exists(f); return cv2.imread(f if q else f'g/q_{s}{v}.png'),q
PAL=dict(velvet=dict(wall='#7a3038',chair='#935a35',banq='#84303b',linen='#f8f5ef'),airy=dict(wall='#f3f0ea',chair='#9da78c',banq='#935a35',linen='#f8f5ef'),bistro=dict(wall='#e6d2ac',chair='#45614f',banq='#84303b',linen='#f8f5ef'))
for s in('velvet','airy','bistro'):
    if not os.path.exists(f'g/m_{s}A_swap.png'): continue
    M={v+p:cv2.imread(f'g/m_{s}{v}_{p}.png') for v in'AB' for p in('swap','swap2','tint1','tint2')}
    for v in'AB':
        im,q=src(s,v); print(s,v,'final' if q else 'preview')
        if im is None: continue
        im=cv2.resize(im,sz,interpolation=cv2.INTER_CUBIC); cv2.imwrite(D+f'{s}_{v.lower()}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,91,cv2.IMWRITE_JPEG_OPTIMIZE,1])
    un=lambda p,c,d=1:(lambda x:cv2.GaussianBlur(cv2.dilate(x,k),(0,0),1.6) if d else x)(np.maximum(M['A'+p][...,c],M['B'+p][...,c]))
    m=np.dstack([un('swap',0),un('swap',1),un('swap',2,0)]); n=np.dstack([M['Btint2'][...,2],M['Atint2'][...,2],un('swap2',2)])
    for nm,a in(('m',m),('n',n),('s',M['Atint1']),('t',M['Btint1'])): cv2.imwrite(D+f'{s}_{nm}.png',(a//16*17).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,9])
    A=cv2.imread(D+f'{s}_a.jpg').astype(np.float32)/255; p=A**2.2; w=M['Atint1'].astype(np.float32)/255; l=M['Atint2'].astype(np.float32)/255; P=PAL[s]
    for c,x in((P['wall'],w[...,2]),(P['chair'],w[...,1]),(P['banq'],w[...,0]),(P['linen'],l[...,2])): x=x[...,None]; p=p*(1-x)+x*p*hx(c)/max(.92 if s=='airy' else .62,hx(c).max())
    o=(np.clip(p,0,1)**(1/2.2)*255).astype(np.uint8); cv2.imwrite(D+f'card_{s}.jpg',cv2.resize(o[60:1040,130:1530],(980,686),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
# dish layers
def dsrc(n): 
    f=f'g/d/{n}.png'; return f if os.path.exists(f) else f'g/t/{n}.png'
pl=None
for n in('p_white','p_charcoal','p_sea'):
    im=cv2.resize(cv2.imread(dsrc(n)),(1300,930),interpolation=cv2.INTER_CUBIC); cv2.imwrite(D+n+'.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,92]); pl=im if n=='p_white' else pl
    cv2.imwrite(D+f'tile_{n}.jpg',cv2.resize(im[140:875,282:1017],(300,300),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
for f in sorted(glob.glob('g/t/[smdf]_*.png')):
    n=os.path.basename(f)[:-4]
    if n.endswith('_a'): continue
    fo=f'g/o/{n}.png'
    if not os.path.exists(fo): print('no final',n); continue
    im=cv2.imread(fo,-1).astype(np.float32); c,ob=im[...,:3],im[...,3]/255
    lo=cv2.imread(f'g/t/{n}.png',-1)[...,3]; hh,ww=lo.shape; small=cv2.resize(ob,(ww,hh),interpolation=cv2.INTER_AREA); bad=cv2.dilate((small>.01).astype(np.uint8),np.ones((5,5)))
    sh=cv2.inpaint(lo,bad,4,cv2.INPAINT_TELEA); sh=cv2.GaussianBlur(sh.astype(np.float32),(0,0),1.6); sh=cv2.resize(sh,(1300,930),interpolation=cv2.INTER_CUBIC)/255
    near=cv2.GaussianBlur(cv2.dilate((ob>.3).astype(np.uint8),np.ones((3,3)),iterations=45).astype(np.float32),(0,0),25); sh=np.clip(sh-.02,0,1)*.62*near
    oa=ob+(1-ob)*sh; w=(ob/np.maximum(oa,1e-4))[...,None]; cc=np.where(ob[...,None]>0,c,0)*w+np.array([26,34,46],np.float32)*(1-w)
    out=np.dstack([np.clip(cc,0,255),oa*255]).astype(np.uint8); cv2.imwrite(D+n+'.webp',out,[cv2.IMWRITE_WEBP_QUALITY,92])
    ys,xs=np.where(ob>.5); 
    if len(xs):
        h={'s':210,'m':205,'d':105,'f':92}[n[0]]
        if n[0] in'df':
            bx=cv2.blur((ob>.5).astype(np.float32),(150,150)); bx[:470 if n[0]=='f' else 0]=0; cy,cx=np.unravel_index(bx.argmax(),bx.shape)
        else: cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2
        x0,y0=int(np.clip(cx-h,0,1300-2*h)),int(np.clip(cy-h,0,930-2*h)); H=int(2*h); al=(out[...,3:]/255.); comp=pl*(1-al)+out[...,:3]*al
        cv2.imwrite(D+f'tile_{n}.jpg',cv2.resize(comp[y0:y0+H,x0:x0+H].astype(np.uint8),(300,300),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
print(sum(os.path.getsize(x) for x in glob.glob(D+'*'))//1024,'KB')
