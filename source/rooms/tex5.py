'''floors, rugs and wallpapers for the dining rooms. every texture tiles'''
import numpy as np,cv2,math,sys,os
N=2048; OUT='game8/img/'
def lin(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(np.float32)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def noise(n,beta,seed,ax=1.,ay=1.,lo=0.,hi=1e9,m=None):
    """periodic noise; ax, ay stretch it"""
    m=m or n; q=np.random.RandomState(seed); w=np.fft.rfft2(q.standard_normal((n,m)).astype(np.float32)); fy=np.fft.fftfreq(n)[:,None]*n*ay; fx=np.fft.rfftfreq(m)[None]*m*ax; f=np.hypot(fx,fy); f[0,0]=1; a=f**-beta; a[(f<lo)|(f>hi)]=0; a[0,0]=0; r=np.fft.irfft2(w*a,(n,m)); return (r/r.std()).astype(np.float32)
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ramp(t,st):
    P=[s[0] for s in st]; C=np.array([lin(s[1]) for s in st]); return np.dstack([np.interp(t,P,C[:,k]) for k in range(3)]).astype(np.float32)
Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N
def save(name,alb,h,gloss,S,hs=1.):
    """h is height in millimetres over the tile S metres wide"""
    px=S*1000/N; gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px); gy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px); nz=1/np.sqrt(1+(gx*hs)**2+(gy*hs)**2)
    shade=np.clip(1-(gx*.35+gy*.6)*hs*.55,.55,1.35)[...,None]; a=(srgb(alb*shade)*255+np.random.rand(N,N,1)*.9).astype(np.uint8); cv2.imwrite(OUT+f'fl_{name}.webp',a[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86])
    g=np.dstack([np.clip(gloss,0,1),np.clip(.5-gy*hs*nz*.5,0,1),np.clip(.5-gx*hs*nz*.5,0,1)]); g=cv2.resize(g.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+f'fn_{name}.webp',(g*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite(f'tex/{name}.jpg',cv2.resize(a[...,::-1],(700,700),interpolation=cv2.INTER_AREA)); print(name,(alb.mean((0,1))).round(3),os.path.getsize(OUT+f'fl_{name}.webp')//1024,'KB',flush=True)
# ---------------- wood
def timber(seed,H=1024,W=4096):
    """a run of sawn boards, 0.72 m by 2.9 m: growth rings, fibre and open pores. returns tone 0..1 and pore depth"""
    v=np.linspace(0,1,H,endpoint=False,dtype=np.float32)[:,None]; w1=noise(H,1.9,seed,ax=.9*4,ay=1.,m=W); w2=noise(H,1.5,seed+1,ax=6*4,ay=1.,lo=2,m=W); r=v*26+w1*1.7+w2*.55; ring=r-np.floor(r); ring=ss(ring,0,.75)*(1-ss(ring,.88,1.)); wide=noise(H,1.3,seed+2,ax=16*4,ay=1.,lo=3,hi=90,m=W); fib=noise(H,.35,seed+3,ax=60,ay=1.,lo=40,m=W); por=noise(H,.2,seed+4,ax=34,ay=1.,lo=120,m=W); pore=ss(por,1.05,2.2)*(.35+.65*(1-ring)); t=.50+.20*(ring-.5)*(.6+.5*ss(w2,-1,1))+.085*wide+.055*fib; return np.clip(t,0,1),pore
TIM=None
def boards(rects,st,S,seed,tone=.10,gap=.0011,bev=.0016,gloss=.55,relief=.10):
    """rects: x,y,w,h in metres (grain runs along the long side), wrapping round the tile"""
    global TIM
    TIM=TIM or [timber(s) for s in(11,47)]
    q=np.random.RandomState(seed); T=np.zeros((N,N),np.float32); D=np.zeros((N,N),np.float32); G=np.zeros((N,N),np.float32); K=N/S; ppm=1024/.72
    for x,y,w,h in rects:
        W,H=int(round(w*K)),int(round(h*K)); L=max(W,H); B=min(W,H); t,p=TIM[q.randint(2)]; k=ppm/K; oy=q.randint(0,max(1,1024-int(B*k)-2)); ox=q.randint(0,max(1,4096-int(L*k)-2)); fl=q.randint(2)*2-1; f2=q.randint(2)*2-1
        a=cv2.resize(t[oy:oy+int(B*k)+1,ox:ox+int(L*k)+1],(L,B),interpolation=cv2.INTER_AREA)[::fl,::f2]; b=cv2.resize(p[oy:oy+int(B*k)+1,ox:ox+int(L*k)+1],(L,B),interpolation=cv2.INTER_AREA)[::fl,::f2]
        a=a+q.normal(0,tone)+q.normal(0,.02)*np.linspace(-1,1,L)[None]
        yy,xx=np.mgrid[0:B,0:L]; e=np.minimum(np.minimum(xx,L-1-xx),np.minimum(yy,B-1-yy))/K; g=ss(e,gap*.35,gap); hh=-1.2*(1-g)-.35*(1-ss(e,gap,gap+bev))
        if H>W: a,b,g,hh=a.T,b.T,g.T,hh.T
        iy=(int(round(y*K))+np.arange(a.shape[0]))%N; ix=(int(round(x*K))+np.arange(a.shape[1]))%N; T[np.ix_(iy,ix)]=a; D[np.ix_(iy,ix)]=hh-relief*b; G[np.ix_(iy,ix)]=g*(1-.55*b)
    alb=ramp(T,st)*(1-.42*np.clip(-D/relief*.0+0,0,1))[...,None]; por=np.clip((-D)*8*(D>-.12),0,1); alb=alb*(1-.38*por)[...,None]*(.10+.90*np.clip(G*1.6,0,1))[...,None]; wear=1+.10*noise(N,1.6,seed+5); return alb,D,np.clip(G*gloss*wear,0,1)
def herring(w,n,reps):
    m=2*n*reps; R=[]
    for j in range(m):
        for i in range(m):
            d=(i-j)%(2*n)
            if d==0: R.append((i*w,j*w,n*w,w))
            if d==n: # the top of an upright board
                R.append((i*w,(j-n+1)*w,w,n*w))
    return R,m*w
def F_oak():
    R,S=herring(.10,6,2); save('oakpale',*boards(R,[(.15,'#8d6d47'),(.42,'#b8946a'),(.62,'#cdac82'),(.85,'#dec39c')],S,3,.075),S)
def F_dark():
    R,S=herring(.10,6,2); save('oakdark',*boards(R,[(.15,'#1f120a'),(.42,'#40271a'),(.62,'#5b3a26'),(.85,'#7a5438')],S,5,.085,gloss=.75),S)
def F_honey():
    S=2.4; R=[]; q=np.random.RandomState(4)
    for j in range(15):
        x=q.uniform(0,1.2)
        while True:
            ls=[1.3,1.1] if j%3 else [.9,1.5]; [R.append((x+(0 if k==0 else ls[0]),j*.16,l,.16)) for k,l in enumerate(ls)]; break
    save('honey',*boards(R,[(.12,'#654529'),(.42,'#8f6b47'),(.62,'#ab8660'),(.88,'#c9a880')],S,9,.09,.0015,.0022),S)
def F_walnut():
    S=2.4; R=[]; a=.60; b=.075; w=(a-2*b)/5
    for i in range(4):
        for j in range(4):
            x,y=i*a,j*a; R+=[(x,y,a-b,b),(x+a-b,y,b,a-b),(x+b,y+a-b,a-b,b),(x,y+b,b,a-b)]
            for k in range(5): R.append((x+b,y+b+k*w,a-2*b,w) if (i+j)%2 else (x+b+k*w,y+b,w,a-2*b))
    save('walnut',*boards(R,[(.12,'#2a180e'),(.42,'#55351f'),(.62,'#754c2f'),(.88,'#9a6c46')],S,12,.07,.0009,.0012,gloss=.8),S)
# ---------------- stone
def ridge(seed,b,wx,wy,wd): n=noise(N,b,seed); return np.clip(1-np.abs(np.roll(n,(int(wx),int(wy)),(0,1)))/wd,0,1)
def warp(a,seed,amt): dx=noise(N,1.9,seed)*amt; dy=noise(N,1.9,seed+1)*amt; return cv2.remap(np.pad(a,64,mode='wrap'),(X*N+dx+64).astype(np.float32),(Y*N+dy+64).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
_C={}
def white(seed,base='#e9e5dd',vein='#8f8d8a',warm='#cdbfa6'):
    k=('w',seed,base)
    if k not in _C:
        v=warp(ridge(seed,2.35,0,0,.060)**1.5,seed+20,16); v2=warp(ridge(seed+3,2.1,0,0,.045)**1.4,seed+22,10); m=ss(noise(N,1.8,seed+5),-.5,1.3); c=noise(N,1.5,seed+7); a=lin(base)*(1+.055*c)[...,None]; vv=np.clip(v*m*.85+v2*.32,0,1)[...,None]; a=a*(1-vv)+lin(vein)*vv; w=(ss(noise(N,1.9,seed+9),.7,1.9)*.35)[...,None]; _C[k]=(a*(1-w)+lin(warm)*w).astype(np.float32)
    return _C[k]
def black(seed,base='#171615',vein='#cfc8bd'):
    k=('b',seed,base)
    if k not in _C: v=np.maximum(warp(ridge(seed,2.35,0,0,.016)**1.2,seed+20,18),.6*warp(ridge(seed+3,2.1,0,0,.012)**1.2,seed+22,12)); m=ss(noise(N,1.8,seed+5),-.1,1.1); c=noise(N,1.3,seed+7); a=lin(base)*(1+.28*c)[...,None]; vv=np.clip(v*m*.8,0,1)[...,None]; _C[k]=(np.clip(a,0,1)*(1-vv)+lin(vein)*vv).astype(np.float32)
    return _C[k]
def tiles(nx,ny,S,pick,seed,gap=.0011,bev=.0012,grout='#6f675c',gl=.9,lip=.0):
    """cut squares of stone from slabs and set them; every cut is different"""
    q=np.random.RandomState(seed); A=np.zeros((N,N,3),np.float32); Dm=np.zeros((N,N),np.float32); G=np.zeros((N,N),np.float32); K=N/S; ex=[int(round(i*N/nx)) for i in range(nx+1)]; ey=[int(round(j*N/ny)) for j in range(ny+1)]
    for i in range(nx):
        for j in range(ny):
            src=pick(i,j); h,w=ey[j+1]-ey[j],ex[i+1]-ex[i]; oy,ox=q.randint(0,N,2); s=np.take(np.take(src,(oy+np.arange(h))%N,0),(ox+np.arange(w))%N,1); s=np.rot90(s,q.randint(4)).copy() if h==w else s[::q.randint(2)*2-1]; yy,xx=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(xx+.5,w-xx-.5),np.minimum(yy+.5,h-yy-.5))/K; g=ss(e,gap*.4,gap); A[ey[j]:ey[j+1],ex[i]:ex[i+1]]=s*(1+q.normal(0,.035))*g[...,None]+lin(grout)*(1-g[...,None]); t=q.normal(0,.22,2); Dm[ey[j]:ey[j+1],ex[i]:ex[i+1]]=-.6*(1-g)-.25*(1-ss(e,gap,gap+bev))+t[0]*(xx/w-.5)+t[1]*(yy/h-.5); G[ey[j]:ey[j+1],ex[i]:ex[i+1]]=g*gl
    return A,Dm,G
def F_check():
    W,B=white(3),black(5); A,D,G=tiles(4,4,2.4,lambda i,j:B if (i+j)%2 else W,1); save('check',A,D+.02*noise(N,1.2,8),G*(1-.10*ss(noise(N,1.4,9),0,2)),2.4)
def F_verde():
    W,B=white(3,'#e6dcc6','#a08f74','#cbb48c'),black(15,'#1f3a2c','#a9bda4'); A,D,G=tiles(4,4,2.4,lambda i,j:B if (i+j)%2 else W,7); save('verde',A,D+.02*noise(N,1.2,8),G,2.4)
def F_carrara():
    W=white(31,'#efece7','#7d7c7b','#d8cdb9'); A,D,G=tiles(2,4,2.4,lambda i,j:W,3,.0008,.0008,'#b8b0a4'); K=N/2.4
    d=np.minimum(np.abs((X*2)%1-.0),1-(X*2)%1)*1.2; e=np.minimum((Y*4)%1,1-(Y*4)%1)*.6; m=1-ss(np.minimum(d,e),.0024,.0032); br=lin('#b98a45')*(1+.10*noise(N,.4,2,ax=8))[...,None]; A=A*(1-m[...,None])+br*m[...,None]; save('carrara',A,D*(1-m)+.02*noise(N,1.2,8),np.clip(G+m,0,1),2.4)
def F_terrazzo():
    S=1.2; q=np.random.RandomState(6); A=np.ones((N,N,3),np.float32)*lin('#ddd5c8')*(1+.05*noise(N,.7,3))[...,None]; H=np.zeros((N,N),np.float32); cols=[lin(c) for c in('#a98f72','#c98f6b','#77827c','#f3eee4','#5b544d','#b9ab98','#8d5f48','#d8c39d','#9aa59f')]; K=N/S
    for sz,n in((.0021,9000),(.0045,3300),(.009,900),(.016,230)):
        for k in range(n):
            c=q.uniform(0,N,2); m=q.randint(5,9); a=np.sort(q.uniform(0,6.283,m)); r=sz*K*q.uniform(.55,1.15,m); p=np.stack([c[0]+r*np.cos(a)*q.uniform(.7,1.2),c[1]+r*np.sin(a)],-1); col=cols[q.randint(len(cols))]*q.uniform(.82,1.12)
            for ox in(0,-N,N):
                for oy in(0,-N,N):
                    pp=p+[ox,oy]
                    if pp.max()<0 or pp.min(0).max()>N or pp.min(0)[0]>N or pp.min(0)[1]>N or pp.max(0)[0]<0 or pp.max(0)[1]<0: continue
                    cv2.fillPoly(A,[np.round(pp*16).astype(np.int32)],tuple(float(v) for v in col),cv2.LINE_AA,4)
    A=np.clip(A*(1+.05*noise(N,1.,4)+.03*noise(N,.2,5))[...,None],0,1); save('terrazzo',A,.012*noise(N,1.2,8),np.full((N,N),.85,np.float32),S)
def F_cement():
    """encaustic cement tiles, 20 cm: an eight-petal star, soft with wear"""
    S=1.6; n=8; u=(X*n)%1-.5; v=(Y*n)%1-.5; r=np.hypot(u,v); a=np.arctan2(v,u); wob=.004*noise(N,1.2,3); star=r-(.20+.115*np.cos(a*8))+wob; pet=r-.115+wob; ring=np.abs(r-.405+wob)-.022; cu,cv_=np.abs(u)-.5,np.abs(v)-.5; c=np.hypot(cu,cv_); cor=c-.17+wob; dia=np.abs(cu)+np.abs(cv_)-.085+wob; k=.004; cr,te,ink,sa=[lin(c) for c in('#e4d7bf','#a9553a','#31464a','#c79c5e')]; A=np.ones((N,N,3),np.float32)*cr
    def put(d,c): nonlocal A; m=(1-ss(d,-k,k))[...,None]; A=A*(1-m)+c*m
    put(ring,ink); put(star,te); put(pet,cr); put(r-.05+wob,ink); put(cor,ink); put(c-.125+wob,cr); put(dia,sa)
    A=A*(1+.055*noise(N,1.1,5)+.04*noise(N,.4,6))[...,None]; w=ss(noise(N,1.5,7),.4,2.4)[...,None]*.30; A=A*(1-w)+lin('#cfc2ab')*w; e=np.minimum(.5-np.abs(u),.5-np.abs(v))*S/n; g=ss(e,.0006,.0016); q=np.random.RandomState(2).normal(0,1,(n,n)); tn=q[(Y*n).astype(int)%n,(X*n).astype(int)%n]; A=np.clip(A*(1+.045*tn)[...,None],0,1)*g[...,None]+lin('#8d8069')*(1-g[...,None]); save('cement',A,-.5*(1-g)+.12*tn+.03*noise(N,.9,9),g*(.42+.07*noise(N,1.3,11)),S)
def F_hex():
    """white penny hexagons with black flowers"""
    S=1.05; nx=21; ny=int(round(nx/(math.sqrt(3)/2)/2))*2; gx,gy=X*nx,Y*ny; best=np.full((N,N),9.,np.float32); idx=np.zeros((N,N),np.int32); asp=(S/ny)/(S/nx)
    for dj in(-1,0,1):
        j=np.floor(gy)+dj; off=(j%2)*.5
        for di in(-1,0,1):
            i=np.floor(gx-off)+di; cx,cy=i+off+.5,j+.5; d=np.hypot(gx-cx,(gy-cy)*asp); m=d<best; best[m]=d[m]; idx[m]=((j%ny)*1000+(i%nx))[m]
    d2=np.full((N,N),9.,np.float32)
    for dj in(-1,0,1):
        j=np.floor(gy)+dj; off=(j%2)*.5
        for di in(-1,0,1): i=np.floor(gx-off)+di; cx,cy=i+off+.5,j+.5; d=np.hypot(gx-cx,(gy-cy)*asp); o=((j%ny)*1000+(i%nx)).astype(np.int32)!=idx; d2=np.where(o,np.minimum(d2,d),d2)
    e=(d2-best)/2*S/nx; g=ss(e,.0010,.0019); dome=ss(e,.0012,.010); q=np.random.RandomState(4); J,I_=idx//1000,idx%1000; blk=np.zeros((ny,nx),bool); P=7; Q=6
    for j in range(ny):
        for i in range(nx):
            jj,ii=j%(2*Q) if ny%(2*Q)==0 else j%Q,i
            for cj,ci in((2,2),(2+Q,2+P//2)):
                y=j%(2*Q)-cj if ny%(2*Q)==0 else (j%Q)-2; x=(i+(j%2)*.5)-(ci+(cj%2)*.5); x=(x+P/2)%P-P/2
                if y==0 and x==0: blk[j,i]=False
                elif abs(abs(x)-1)<.01 and y==0 or abs(y)==1 and abs(abs(x)-.5)<.01: blk[j,i]=True
    t=q.normal(0,1,(ny,nx))[J,I_]; b=blk[J,I_][...,None]; A=np.where(b,lin('#1d1c1b')*(1+.18*t)[...,None],lin('#ece8de')*(1+.045*t)[...,None])*(1+.02*noise(N,.6,3))[...,None]; A=np.clip(A,0,1)*g[...,None]+lin('#8f887c')*(1-g[...,None]); save('hex',A.astype(np.float32),(-.6*(1-g)+.35*dome+.05*t).astype(np.float32),(g*.86).astype(np.float32),S)
# ---------------- rugs: colour with a fringe in the alpha
def rug(name,W,H,field,cols,seed,jute=False):
    h,w=1536,int(1536*W/H); w=w//2*2; y,x=np.mgrid[0:h,0:w].astype(np.float32); u=x/w*2-1; v=y/h*2-1; mx,my=(1-np.abs(u))*W/2,(1-np.abs(v))*H/2; e=np.minimum(mx,my); q=np.random.RandomState(seed); C=[lin(c) for c in cols]
    if jute: t=.5+.5*np.sin(y/h*H/.014*6.283+.6*np.sin(x/w*W/.02*6.283)); A=C[0]*(.62+.5*t+.10*np.random.RandomState(1).randn(h,w))[...,None]; m=((e>.10)&(e<.13))[...,None]; A=np.where(m,C[1]*(.7+.4*t)[...,None],A)
    else:
        def mot(s,b,lo,hi,fold=4):
            n=noise(1024,b,s,lo=lo,hi=hi); a=np.abs(u)*W/2/1.0; c=np.abs(v)*H/2/1.0; return cv2.remap(n,(a*760%1023).astype(np.float32),(c*760%1023).astype(np.float32),cv2.INTER_LINEAR)
        g1=mot(seed,.9,6,30); g2=mot(seed+1,.6,16,60); g3=mot(seed+2,.4,30,90); A=np.ones((h,w,3),np.float32)*C[0]
        def lay(m,c): nonlocal A; m=np.clip(m,0,1)[...,None]; A=A*(1-m)+c*m
        lay(ss(g2,.55,.75),C[1]); lay(ss(np.abs(g1),.0,.10)*0+(1-ss(np.abs(g1),.05,.11)),C[2]); lay(ss(g3,1.1,1.3),C[3])
        med=np.sqrt((u*W/2/.62)**2+(v*H/2/.92)**2); med=med+.05*np.cos(np.arctan2(v*H,u*W)*16); lay(1-ss(med,.98,1.0),C[2]); lay(1-ss(med,.93,.95),C[1]); lay((1-ss(med,.93,.95))*ss(g2,.2,.4),C[0]); lay((1-ss(med,.93,.95))*(1-ss(np.abs(g1),.05,.12)),C[3]); lay(1-ss(med,.40,.42),C[3]); lay(1-ss(med,.36,.38),C[0]); lay((1-ss(med,.36,.38))*ss(g3,.4,.6),C[2])
        def band(a,b,c): lay(ss(e,a-.002,a+.002)*(1-ss(e,b-.002,b+.002)),c)
        band(-1,.30,C[2]); band(.045,.285,C[1]); s=np.where(mx<my,y/h*H,x/w*W); t=np.abs(((s/.20)%1)-.5)*2; k=np.abs(e-.165)/.085; lay(ss(e,.05,.06)*(1-ss(e,.27,.28))*(1-ss(t+k,.80,.86)),C[2]); lay(ss(e,.05,.06)*(1-ss(e,.27,.28))*(1-ss(t*1.1+k*1.1,.48,.54)),C[3]); lay(ss(e,.05,.06)*(1-ss(e,.27,.28))*(1-ss(t+k,.20,.26)),C[0]); band(.0,.03,C[0]); band(.045,.055,C[3]); band(.275,.285,C[3]); band(.30,.312,C[3])
        wr=noise(1536,1.5,seed+8)[:h,:w]; f=(ss(wr,.2,2.0)*.45+.10)[...,None]; A=A*(1-f)+C[4]*f
    kn=.86+.12*np.sin(y*2.1)+.07*np.random.RandomState(3).randn(h,w)+.05*noise(1536,.9,seed+9)[:h,:w]; A=np.clip(A*kn[...,None],0,1); al=np.ones((h,w),np.float32); fr=np.random.RandomState(5).rand(1,w//3+1).repeat(3,1)[:,:w]; al[my<.045]=((fr>.35)*(my>.045*(.2*np.random.RandomState(6).rand(1,w)))).astype(np.float32)[my<.045]; A[my<.045]=lin(cols[4])*.9 if not jute else lin(cols[0])*.8
    im=np.dstack([(srgb(A)*255)[...,::-1],al*255]).astype(np.uint8); im=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+f'rug_{name}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite(f'tex/rug_{name}.jpg',cv2.resize(im[...,:3],(int(700*W/H),700))); print('rug',name,flush=True)
def R_all():
    rug('red',2.0,3.0,0,('#6e2019','#1f2f42','#c9a56a','#b8472e','#b79a7c'),3); rug('blue',2.0,3.0,0,('#2f4a63','#8d3f33','#cdbb98','#6d8aa0','#b9b3a4'),8); rug('sage',2.0,3.0,0,('#7d8a72','#cdbfa3','#e3d9c3','#a8674a','#d3cbb8'),14); rug('jute',2.0,3.0,0,('#b08d5c','#6d5236'),4,True)
# ---------------- wall papers: red = printed figure, green = paper shade, blue = sheen
def paper(name,fig,shade,sheen=None):
    a=np.dstack([np.zeros_like(fig) if sheen is None else sheen,shade,fig]); a=cv2.resize(np.clip(a,0,1).astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+f'wp_{name}.webp',(a*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); cv2.imwrite(f'tex/wp_{name}.jpg',(cv2.resize(a,(700,700))[...,2]*200*cv2.resize(a,(700,700))[...,1]+30).astype(np.uint8)); print('paper',name,flush=True)
def wrapdraw(f):
    m=np.zeros((N*3,N*3),np.float32); f(m); return np.maximum.reduce([m[i*N:(i+1)*N,j*N:(j+1)*N] for i in range(3) for j in range(3)])
def leaf(m,x,y,a,L,w,val=1.,bend=.2):
    t=np.linspace(0,1,24); c=np.stack([x+L*t*np.cos(a+bend*t),y+L*t*np.sin(a+bend*t)],-1); n=np.stack([-np.sin(a+bend*t),np.cos(a+bend*t)],-1); r=w*np.sin(np.pi*t**.8)**.9; p=np.r_[c+n*r[:,None],(c-n*r[:,None])[::-1]]; cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],val,cv2.LINE_AA,4); cv2.polylines(m,[np.round(c*16).astype(np.int32)],False,val*.35,3,cv2.LINE_AA,4)
def P_all():
    base=1+.035*noise(N,.5,1)+.03*noise(N,1.4,2); weave=.92+.05*np.sin(X*N*np.pi/3)*np.sin(Y*N*np.pi/3)
    q=np.random.RandomState(5)
    def bot(m):
        for k in range(20):
            x,y=N+((k*.618)%1)*N,N+(k+.5)/20*N; a=q.uniform(-2.3,-.8); L=q.uniform(560,820); t=np.linspace(0,1,40); cv=q.uniform(-1.4,1.4); px=x+np.cumsum(np.cos(a+cv*t))*L/40; py=y+np.cumsum(np.sin(a+cv*t))*L/40; cv2.polylines(m,[np.round(np.stack([px,py],-1)*16).astype(np.int32)],False,.8,5,cv2.LINE_AA,4); br=k%3
            for i in range(3,40,(4,3,5)[br]):
                for sd in(-1,1): leaf(m,px[i],py[i],a+cv*t[i]+sd*q.uniform(.7,1.05),(105,80,150)[br]*(1.15-.6*t[i])*q.uniform(.85,1.1),(20,9,36)[br]*(1.1-.5*t[i]),q.uniform(.45,1.),-sd*.35)
    paper('botanic',wrapdraw(bot),base*.94)
    n=8; u,v=(X*n)%1,(Y*n*2)%1; F=np.zeros((N,N),np.float32)
    for r in range(3): # overlapping fans
        for ox in(0,.5,1.): cy=1.-r*.5+0; d=np.hypot(((X*n+(.5 if (r%2) else 0))%1)-ox*1.,((Y*n)%1-cy)*1.); pass
    a=X*6; b=Y*12; F[:]=0; top=np.full((N,N),-1.)
    for j in range(-1,3):
        jj=np.floor(b)+j; cx=np.floor(a+(jj%2)*.5)-(jj%2)*.5+.5; d=np.hypot(a-cx,(b-jj)/2+0); m=(d<.5)&(b>=jj-0)&(top<0); f=np.maximum.reduce([1-ss(np.abs(d-r),.010,.020) for r in(.49,.40,.31,.22)]+[(1-ss(d,.07,.085))]); F=np.where((d<.5)&(b>=jj),f,F)
    paper('deco',F,base*weave,F)
    S_=(((X*16)%1)<.5).astype(np.float32); S_=cv2.GaussianBlur(S_,(0,0),1.2); paper('stripe',S_*.75,base*weave,S_*.5)
    g=noise(N,.55,21,ax=1.,ay=46,lo=30)*0+noise(N,.6,22,ax=40,ay=1.,lo=30); paper('grass',np.clip(.25+.16*g,0,1),np.clip(.93+.075*g+.04*noise(N,.5,23,ax=1,ay=30,lo=60),.6,1.2)*.94)
    c=noise(N,1.7,31); c2=noise(N,1.1,32,lo=3); paper('lime',np.clip(.30+.20*c+.08*c2,0,1),np.clip(.93+.055*c2+.03*noise(N,.6,33),.6,1.1))
    def dam(m):
        for cx,cy in((.25,.25),(.75,.75),(1.25,.25),(.25,1.25),(1.25,1.25),(.75,-.25),(-.25,.75)):
            X0,Y0=N+cx*N,N+cy*N
            for sd in(-1,1):
                for a,L,w,dx,dy in((-1.35,300,52,0,120),(-.75,250,40,10,130),(-.1,210,34,10,150),(.6,190,30,10,160),(1.25,230,34,0,170),(-1.5,250,30,60,-60),(-1.1,190,26,110,20)): leaf(m,X0+sd*dx,Y0+dy,a if sd>0 else math.pi-a,L,w,1.,-.7*sd)
            cv2.circle(m,(int(X0),int(Y0+140)),36,1.,-1,cv2.LINE_AA); leaf(m,X0,Y0+90,-math.pi/2,330,46,1.,0)
    M=wrapdraw(dam); M=np.maximum(M,np.roll(cv2.flip(M,1),(N//4,N//2),(0,1))*0); M=cv2.resize(M,(N//2,N//2),interpolation=cv2.INTER_AREA); M=np.tile(M,(2,2)); og=np.abs(((X*4+.16*np.sin(Y*4*2*np.pi)*2)%1)-.5); og2=np.abs(((X*4-.16*np.sin(Y*4*2*np.pi)*2)%1)-.5); L=np.maximum(1-ss(og,.018,.030),1-ss(og2,.018,.030)); paper('damask',np.maximum(M,L*.7),base*weave,np.maximum(M,L*.7))
if __name__=='__main__':
    w=sys.argv[1:] or ['F_oak','F_dark','F_honey','F_walnut','F_check','F_verde','F_carrara','F_terrazzo','F_cement','F_hex','R_all','P_all']
    for f in w: globals()[f]()
