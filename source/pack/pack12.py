'''layers for the browser. object on top, its shadow at half size underneath. also lifts the food off its plate so it can sit on others, and lays out the pantry pictures'''
import re
s=open('/home/claude/hc/pack11.py').read()
s=s.replace("G_='../game11/'","G_='../game12/'")
s=s.replace("scallops=('butter','pea','carrot','jus'),beef=('jus','butter','carrot','pea'),duck=('orange','jus','carrot'),salmon=('pea','butter','carrot'),shrimp=('saffron','butter','pea')","scallops=('butter','pea','carrot','jus','brownbutter'),beef=('jus','butter','carrot','pea','peppercorn','chimi'),duck=('orange','jus','carrot','cherry'),salmon=('pea','butter','carrot','miso'),shrimp=('saffron','butter','pea','romesco','chimi')")
s=s.replace("lobster=('butter','saffron','pea'))","lobster=('butter','saffron','pea'),burrata=('pesto','tomato'),cauli=('romesco','brownbutter','saffron'),ravioli=('brownbutter','tomato','parm'),chicken=('peppercorn','brownbutter','romesco'),lamb=('jus','cherry','chimi'),octopus=('romesco','butter','chimi'),cod=('miso','dashi'),tuna=('dashi','butter','orange'))")
# new mains only go in once everything they need is there
s=s.replace("for m,ks in S.items():\n","NEW={'burrata':('c_classic','c_hard'),'cauli':('c_gentle','c_hard'),'ravioli':('c_classic','c_hard'),'chicken':('c_gentle','c_hard'),'lamb':('c_gentle','c_hard'),'octopus':('c_gentle','c_hard'),'cod':('c_gentle','c_hard'),'tuna':('c_classic','c_hard')}\nS={m:ks for m,ks in S.items() if m not in NEW or all(os.path.exists(f'lay/{m}.{c}_a.png') for c in NEW[m])}\nfor m,ks in S.items():\n",1)
s=s.replace("for f in sorted(glob.glob('lay/*.json')):\n    m=os.path.basename(f)[:-5];","for f in sorted(glob.glob('lay/*.json')):\n    m=os.path.basename(f)[:-5]\n    if m not in S and m!='wagyu': continue\n   ")
s=s.replace("for m,v in PK.items(): # one file per main","""# the food and its sauce, lifted off the white plate. the shadow is how much darker the plate got compared with an empty one
def lifted(m,k):
    n=f'{m}.{k}.none.white'; dst=f'lay/webp/{m}.p_{k}.webp'; box=f'lay/webp/{m}.p_{k}.json'
    if os.path.exists(dst) and os.path.getmtime(dst)>os.path.getmtime(f'out/{n}.png'): return json.load(open(box)),dst
    im=base(m,k)[1]; e=grade(cv2.imread('out/pl_white.png' if m!='soup' else 'out/pl_soup_white.png',-1)).astype(np.float32)/255; I=cv2.imread(f'out/{n}_i.png',0); M=((I==2) if m=='soup' else (I==1)|(I==2)).astype(np.uint8); M=cv2.medianBlur(cv2.medianBlur(M*255,7),5)//255; ma=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.9); al=np.clip((ma-.34)/.52,0,1)
    l=lambda q:q@np.array([.114,.587,.299],np.float32); near=(cv2.dilate(M,np.ones((5,5)))==0).astype(np.float32); rt=np.clip((l(im)+.02)/(l(e)+.02),.05,1.); g=cv2.GaussianBlur(near,(0,0),3); sm=cv2.GaussianBlur(rt*near,(0,0),3)/np.maximum(g,1e-3); wide=cv2.GaussianBlur(rt*near,(0,0),14)/np.maximum(cv2.GaussianBlur(near,(0,0),14),1e-3); mx=np.clip(g/.3,0,1); sh=1-(sm*mx+wide*(1-mx)); sh=np.maximum(sh-.02,0)
    if m=='soup': sh*=0
    dist=cv2.distanceTransform((M==0).astype(np.uint8),cv2.DIST_L2,5); sh*=np.clip(1-(dist-90)/90,0,1)
    # colour carried past the edge so no white line is left
    v=(cv2.erode(M,np.ones((5,5)))>0).astype(np.float32)[...,None]; f=im.copy(); 
    for sg in(1.5,4,10): g=cv2.GaussianBlur(v[...,0],(0,0),sg)[...,None]; q=cv2.GaussianBlur(im*v,(0,0),sg)/np.maximum(g,1e-4); f=np.where(v>0,f,np.where((g>.03)&(np.abs(f-im).sum(-1,keepdims=True)==0),q,f))
    ys,xs=np.nonzero((al>.02)|(sh>.012)); x0,x1,y0,y1=max(0,xs.min()-2)//2*2,min(1360,xs.max()+3),max(0,ys.min()-2)//2*2,min(852,ys.max()+3); w,h=x1-x0,y1-y0; o=np.dstack([f,al])[y0:y1,x0:x1]; s_=sh[y0:y1,x0:x1]; hh=(h+1)//2; q=cv2.resize(s_,((w+1)//2,hh),interpolation=cv2.INTER_AREA); A=np.zeros((h+hh,w,4),np.float32); A[:h]=o; A[h:h+hh,:q.shape[1],3]=q; A[...,:3]=A[...,2::-1]; Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8),'RGBA').save(dst,quality=88,method=5,alpha_quality=92); b=[int(x0),int(y0),int(w),int(h)]; json.dump(b,open(box,'w')); return b,dst
PLATED=[]
if os.path.exists('out/pl_white.png'):
    for m,ks in S.items():
        if m=='soup' and not os.path.exists('out/pl_soup_white.png'): continue
        for k in ks:
            if f'{m}.{k}' in MAPS: LAY[m][f'p_{k}'],PK.setdefault(m,{})[f'p_{k}']=lifted(m,k)
    for f in sorted(glob.glob('out/pl_*.png')):
        n=os.path.basename(f)[3:-4]
        if n in('white','soup_white'): continue
        dst=f'{G_}img/pl_{n}.jpg'; PLATED.append(n)
        if not os.path.exists(dst) or os.path.getmtime(dst)<os.path.getmtime(f): cv2.imwrite(dst,grade(cv2.imread(f,-1)),J)
# pantry pictures: one sheet, each thing cut out on nothing
CW,CH=168,126; cells_=[]; PAN={}
def cell(name,rgba):
    a=rgba[...,3]; ys,xs=np.nonzero(a>.06)
    if len(ys)<40 or name in PAN: return
    r=rgba[ys.min():ys.max()+1,xs.min():xs.max()+1].copy(); r[...,:3]*=r[...,3:]; k=min((CW-14)/r.shape[1],(CH-12)/r.shape[0]); r=cv2.resize(r,(max(2,int(r.shape[1]*k)),max(2,int(r.shape[0]*k))),interpolation=cv2.INTER_AREA); C=np.zeros((CH,CW,4),np.float32); y,x=(CH-r.shape[0])//2,(CW-r.shape[1])//2; C[y:y+r.shape[0],x:x+r.shape[1]]=r; C[...,:3]=np.where(C[...,3:]>0,C[...,:3]/np.maximum(C[...,3:],1e-3),0); PAN[name]=len(cells_); cells_.append(np.clip(C,0,1))
rgba=lambda im,mk:np.dstack([im,cv2.GaussianBlur(mk.astype(np.float32),(0,0),1.2)])
for m in S:
    I=cv2.imread(f'out/{m}.{BASE[m]}.none.white_i.png',0); mk=((I==1) if m!='soup' else (I==2)).astype(np.uint8); c_,l_,st_,_=cv2.connectedComponentsWithStats(mk); keep_=np.flatnonzero(st_[:,4]>1500); mk=np.isin(l_,keep_[keep_>0]); cell(m,rgba(base(m)[1],mk))
PREF=dict(t='beef salmon duck chicken cod lamb tuna ravioli pasta scallops risotto soup'.split(),a='cod beef duck salmon chicken lamb tuna cauli scallops risotto pasta'.split(),s='scallops salmon duck chicken cod cauli shrimp lamb beef'.split())
names=sorted({n for m in LAY for n in LAY[m] if n[:2] in('t_','a_','s_')})
for n in names:
    m=next((q for q in PREF[n[0]] if n in LAY.get(q,{}) and q in S),None) or next(q for q in LAY if n in LAY[q])
    im=np.asarray(Image.open(PK[m][n]).convert('RGBA')).astype(np.float32)/255; h=LAY[m][n][3]; o=im[:h][...,[2,1,0,3]].copy()
    if n[0]=='a': # one cluster is enough
        q=(o[...,3]>.3).astype(np.uint8); q=cv2.dilate(q,np.ones((13,13))); c,l,st,_=cv2.connectedComponentsWithStats(q); j=1+int(st[1:,4].argmax()); o[...,3]*=(l==j)
    cell(n,o)
rs=np.random.RandomState(3)
for k in sorted({k for ks in S.values() for k in ks}): # a spoonful of each sauce, cut from the photograph
    m=next((q for q in('duck','salmon','scallops','beef','cauli','ravioli','chicken','lamb','octopus','cod','tuna','burrata','lobster','pasta','risotto','soup') if q in S and k in S[q] and f'{q}.{k}' in MAPS),None)
    if not m: continue
    I=cv2.imread(f'out/{m}.{k}.none.white_i.png',0); M=(I==2).astype(np.uint8); M[:, :2]=0; d=cv2.distanceTransform(M,cv2.DIST_L2,5); _,rr,_,(cx,cy)=cv2.minMaxLoc(d); r=min(rr*.96,90); y,x=np.mgrid[:852,:1360].astype(np.float32); t=np.arctan2(y-cy,x-cx); R=r*(.86+.09*np.sin(2*t+rs.rand()*6)+.05*np.sin(3*t+rs.rand()*6)); al=np.clip((R-np.hypot(x-cx,(y-cy)))/2+.5,0,1); cell(k,np.dstack([base(m,k)[1],al]))
for n,src in [('p_white','out/pl_white.png'),('p_charcoal',None)]+[(f'p_{n}',f'out/pl_{n}.png') for n in PLATED if not n.startswith('soup_')]:
    if src is None: g=grade(cv2.imread('out/salmon.pea.none.stone.png',-1)).astype(np.float32)/255
    elif os.path.exists(src): g=grade(cv2.imread(src,-1)).astype(np.float32)/255
    else: continue
    q=g[40:640,480:1280] if src else g[0:330,900:1340]; q=cv2.resize(q,(CW-14,CH-12),interpolation=cv2.INTER_AREA); C=np.zeros((CH,CW,4),np.float32); y,x=np.mgrid[:CH-12,:CW-14]; r=12; dx=np.maximum(np.maximum(r-x,x-(CW-15-r)),0); dy=np.maximum(np.maximum(r-y,y-(CH-13-r)),0); C[6:-6,7:-7]=np.dstack([q,np.clip(r-np.hypot(dx,dy)+.5,0,1)]); PAN[n]=len(cells_); cells_.append(C)
rows=-(-len(cells_)//8); sh=np.zeros((rows*CH,8*CW,4),np.float32)
for i,c in enumerate(cells_): sh[i//8*CH:i//8*CH+CH,i%8*CW:i%8*CW+CW]=c
sh[...,:3]=sh[...,2::-1]; Image.fromarray((np.clip(sh,0,1)*255+.5).astype(np.uint8),'RGBA').save(G_+'img/pantry.webp',quality=86,method=5)
for m,v in PK.items(): # one file per main""")
s=s.replace("json.dumps(MAPS,separators=(',',':'))+';\\n')","json.dumps(MAPS,separators=(',',':'))+';\\nconst PLATED='+json.dumps(PLATED)+',PANTRY='+json.dumps(PAN,separators=(',',':'))+f',PANTRY_ROWS={rows};\\n')")
open('/tmp/pack12_run.py','w').write(s); exec(compile(s,'pack12','exec'))
