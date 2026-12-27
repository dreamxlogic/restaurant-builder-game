'''room layers for the game: python3 assets_room.py [style ...]'''
import cv2,numpy as np,os,sys,json
from lights import *
D='game4/img/'; EX=dict(velvet=.75,airy=0.,bistro=.45); W,H=1600,900; MF='g/rooms.json'
META=json.load(open(MF)) if os.path.exists(MF) else {}
k5=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)); k9=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)); J=lambda q:[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_OPTIMIZE,1,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111]
enc=lambda x:np.sqrt(np.maximum(x,0)/(1+np.maximum(x,0)))
def four(L): return np.vstack([np.hstack(L[:2]),np.hstack(L[2:])])
u8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
def get(s,v):
    f=f'g/r4/{s}{v}.npz'; e=f'g/r4/{s}{v}.exr'
    if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(e): L=load(e); np.savez(f,**{k:np.minimum(x,60000).astype(np.float16) for k,x in L.items()})
    return {k:x.astype(np.float32) for k,x in np.load(f).items()}
for s in sys.argv[1:] or('velvet','airy','bistro'):
    vs=[v for v in'AB' if os.path.exists(f'g/r4/{s}{v}_tint2.png')]
    if not vs: print('waiting',s); continue
    if len(vs)<2: print('only A for now',s); vs=['A','A']
    R=[get(s,v) for v in vs]; gain=2**EX[s]; sc=[float(1.4/max(np.percentile(np.concatenate([r[n][::4,::4].ravel()*gain for r in R]),99),.02)) for n in LGN]
    glow=[]
    for v,r in zip('ab',R):
        fr=[cv2.resize(r[n],(W,H),interpolation=cv2.INTER_AREA)*gain for n in LGN]; cv2.imwrite(D+f'r_{s}_{v}.jpg',u8(four([enc(f*k) for f,k in zip(fr,sc)]))[...,::-1],J(91))
        g=[]
        for f,k in zip(fr,sc):
            hot=np.minimum(np.maximum(f-1.1,0),14); q=cv2.resize(hot,(400,225),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(q,(0,0),1.6)*.05+cv2.GaussianBlur(q,(0,0),5.5)*.04+cv2.GaussianBlur(q,(0,0),18)*.035; g.append(enc(b*8))
        glow.append(four(g))
    cv2.imwrite(D+f'r_{s}_g.jpg',u8(np.vstack(glow))[...,::-1],J(92))
    M=[{p:cv2.resize(cv2.imread(f'g/r4/{s}{v}_{p}.png'),(W,H),interpolation=cv2.INTER_AREA) for p in('swap','swap2','tint1','tint2')} for v in vs]
    un=lambda p,c,d=1:(lambda x:cv2.GaussianBlur(cv2.dilate(((x>14)*255).astype(np.uint8),k9 if d<2 else k5),(0,0),1.2) if d else x)(np.maximum(M[0][p][...,c],M[1][p][...,c]))
    # RGB order: m=(floor,lamps,art) n=(greenery,cloth A,cloth B) s,t=(wall,chair,bench)
    rgb=lambda r,g,b:np.dstack([b,g,r]); m=rgb(un('swap',2),cv2.GaussianBlur(un('swap',1),(0,0),3.2),un('swap',0,1)); n=rgb(un('swap2',2),M[0]['tint2'][...,2],M[1]['tint2'][...,2])
    T=[]
    for q in M: # grow each dyed area by a hair so no pale rim is left, then share the overlap
        w=np.dstack([q['tint1'],q['tint2'][...,2]]).astype(np.float32); free=np.clip(255-w.sum(-1,keepdims=True),0,255)/255; g=np.dstack([cv2.dilate(w[...,i],np.ones((3,3))) for i in range(4)]); g=g*255/np.maximum(g.sum(-1,keepdims=True),255); w=np.clip(w+g*free,0,255); T.append(w.astype(np.uint8))
    n=rgb(n[...,2],T[0][...,3],T[1][...,3]); a=four([m,n,T[0][...,:3],T[1][...,:3]]); cv2.imwrite(D+f'r_{s}_m.png',(np.round(a/255.*15)*17).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,9])
    z=cv2.resize(np.minimum(np.where(np.isfinite(R[0]['z']),R[0]['z'],30),30),(W,H),interpolation=cv2.INTER_AREA); zz=np.clip(1/np.maximum(z,.8)/.9,0,1); zz=cv2.GaussianBlur(cv2.dilate(cv2.resize(zz,(400,225),interpolation=cv2.INTER_AREA),np.ones((3,3))),(0,0),2.2)
    pick=[cv2.resize(x,(400,225),interpolation=cv2.INTER_AREA) for x in(un('swap2',1,0),un('swap2',0,0),np.maximum(M[0]['tint2'][...,1],M[1]['tint2'][...,1]))]
    cv2.imwrite(D+f'r_{s}_z.png',np.vstack([np.dstack([u8(zz)]*3),np.dstack(pick[::-1])]))  # top: depth, bottom: small lamps, bar strips, window
    META[s]=dict(k=[round(x,4) for x in sc]); json.dump(META,open(MF,'w')); open('game4/rooms.js','w').write('// how bright each light layer was stored\nconst ROOMS='+json.dumps(META,separators=(',',':'))+';\n')
    for f in(f'r_{s}_a.jpg',f'r_{s}_b.jpg',f'r_{s}_g.jpg',f'r_{s}_m.png',f'r_{s}_z.png'): print(f,os.path.getsize(D+f)//1024,'KB')
