'''layers for the browser: python3 pack10.py   object on top, its shadow at half size underneath'''
import os,sys,json,glob,base64,cv2,numpy as np
os.chdir('/home/claude/hc/v2'); sys.path.insert(0,'.'); from lift import *; from PIL import Image
G_='../game11/'; os.makedirs(G_+'lay',exist_ok=True); LAY={}; TINT={}; MAPS={}; J=[cv2.IMWRITE_JPEG_QUALITY,90,cv2.IMWRITE_JPEG_OPTIMIZE,1,cv2.IMWRITE_JPEG_PROGRESSIVE,1]
S=dict(scallops=('butter','pea','carrot','jus'),beef=('jus','butter','carrot','pea'),duck=('orange','jus','carrot'),salmon=('pea','butter','carrot'),shrimp=('saffron','butter','pea'),pasta=('tomato','pesto'),risotto=('parm','saffron'),soup=('pumpkin','pea','beet'),lobster=('butter','saffron','pea'))
keep=set(); PK={}
for m,ks in S.items():
    for k in ks:
        n=f'{m}.{k}.none'
        if not all(os.path.exists(f'out/{n}.{p}_i.png') for p in('white','stone')): print('no plate',n); continue
        for p in('white','stone'):
            src=f'out/{n}.{p}.png'; dst=f'{G_}plates/{m}.{k}.{p}.jpg'; keep.add(os.path.basename(dst))
            if not os.path.exists(dst) or os.path.getmtime(dst)<os.path.getmtime(src): cv2.imwrite(dst,grade(cv2.imread(src,-1)),J)
        raw=cv2.imread(f'out/{n}.white_i.png',0); q=cv2.resize(cv2.medianBlur(raw,3),(340,213),interpolation=cv2.INTER_NEAREST); q[q>4]=0; MAPS[f'{m}.{k}']='data:image/png;base64,'+base64.b64encode(cv2.imencode('.png',q*50,[cv2.IMWRITE_PNG_COMPRESSION,9])[1]).decode()
        TINT[f'{m}.{k}']=[int(v*255) for v in tint(m,k)[::-1]]
    if not os.path.exists(f'out/{m}.{BASE[m]}.none.white_i.png'): continue
    b=base(m,None)[1]; M=cv2.imread(f'out/{m}.{BASE[m]}.none.white_i.png',0)==1
    if M.any(): c=np.median(b[M],0)*.42; TINT[m]=[int(v*255) for v in c[::-1]]
TINT['wagyu']=TINT.get('beef')
for f in sorted(glob.glob('lay/*.json')):
    m=os.path.basename(f)[:-5]; D=json.load(open(f)); LAY[m]={}
    if not os.path.exists(f"out/{'beef' if m=='wagyu' else m}.{BASE[m]}.none.white_i.png"): continue
    for n,b in D.items():
        a=f'lay/{m}.{n}_a.png'
        if not os.path.exists(a) or not os.path.exists(f'lay/{m}.{n}.png'): continue
        dst=f'lay/webp/{m}.{n}.webp'; main=n.startswith('c_'); LAY[m][n]=b; PK.setdefault(m,{})[n]=dst
        if os.path.exists(dst) and os.path.getmtime(dst)>os.path.getmtime(a): continue
        k=n.split('.')[1] if main and '.' in n else None; o,s=lift(m,n,b,main,k); w,h=b[2:]
        if n=='a_garlic': q=o[...,3]>.8; c=o[q][:,:3].mean(0); o[...,:3]=np.clip(o[...,:3]*np.clip(np.array([126,192,236] if m in ('lobster','risotto') else [100,166,214])/255/c,.45,1.7),0,1) # the same golden garlic on every sauce
        if main: q=o[...,3]; o[...,3]=np.clip((q-.22)/.66,0,1); A=o
        else: hh=(h+1)//2; sh=cv2.resize(s,((w+1)//2,hh),interpolation=cv2.INTER_AREA); A=np.zeros((h+hh,w,4),np.float32); A[:h]=o; A[h:h+hh,:sh.shape[1],3]=sh
        A[...,:3]=A[...,2::-1]; Image.fromarray((A*255+.5).astype(np.uint8),'RGBA').save(dst,quality=88,method=5,alpha_quality=92)
for m,v in PK.items(): # one file per main: the browser fetches a main's garnishes and cooking styles together
    t='LAYERS('+json.dumps(m)+','+json.dumps({n:base64.b64encode(open(f,'rb').read()).decode() for n,f in v.items()},separators=(',',':'))+');\n'; p=f'{G_}lay/{m}.js'; keep.add(m+'.js')
    if not os.path.exists(p) or open(p).read()!=t: open(p,'w').write(t)
for d in('plates','lay'):
    for f in glob.glob(f'{G_}{d}/*'):
        if os.path.basename(f) not in keep: os.remove(f)
open(G_+'layers.js','w').write('// where every garnish and cooking style sits on its plate, and which part of a plate is sauce or food\nconst LAY='+json.dumps(LAY,separators=(',',':'))+';\nconst TINT='+json.dumps(TINT,separators=(',',':'))+';\nconst MAPS='+json.dumps(MAPS,separators=(',',':'))+';\n')
print({m:len(v) for m,v in LAY.items()},len(MAPS),'maps',sum(os.path.getsize(x) for x in glob.glob(G_+'lay/*'))//1024,'KB layers',sum(os.path.getsize(x) for x in glob.glob(G_+'plates/*'))//1024,'KB plates')
