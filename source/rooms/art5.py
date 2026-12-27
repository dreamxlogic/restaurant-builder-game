'''pictures for the dining room walls: landscapes in oils, soft botanical prints, bistro posters'''
import numpy as np,cv2,math
from tex5 import noise,ss,lin,srgb,ramp
import tex5
H,W=1024,768
def nz(b,s,ax=1.,ay=1.,lo=0,hi=1e9): return noise(H,b,s,ax,ay,lo,hi,m=W)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); Y/=H; X/=W
def mix(a,b,m): return a*(1-m[...,None])+b*m[...,None]
def strokes(im,s,L=17,amt=1.):
    """drag the paint along its own direction, then leave bristle marks"""
    n=nz(1.6,s); a=n*1.1; dx,dy=np.cos(a)*L*amt,np.sin(a)*L*.35*amt; o=np.zeros_like(im); q=nz(.35,s+1,1,1,lo=20)
    j=cv2.GaussianBlur(q,(0,0),3); j/=j.std(); g=(X*W+dx*j*.5).astype(np.float32),(Y*H+dy*j*.5).astype(np.float32); o=cv2.remap(im.astype(np.float32),g[0],g[1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); b=nz(.5,s+2,ax=1,ay=9,lo=30); return np.clip(o*(1+.055*b+.05*nz(.3,s+3,lo=60))[...,None],0,1)
def landscape(name,seed,sky,hills,sun=None,water=False):
    c=[lin(x) for x in sky]; im=ramp(np.clip(Y/.62+.05*nz(1.9,seed),0,1),[(i/(len(sky)-1),x) for i,x in enumerate(sky)]); cl=ss(nz(1.7,seed+1,3.2,1.),.1,1.8)*(1-ss(Y,.35,.6)); im=mix(im,np.ones(3)*c[-1]*1.15,cl*.55)
    if sun: d=np.hypot((X-sun[0])*W/H,Y-sun[1]); im=mix(im,lin(sun[2]),np.exp(-(d/.16)**1.4)*.75); im=mix(im,lin(sun[2])*1.2,1-ss(d,.030,.036))
    n=len(hills)
    for i,h in enumerate(hills):
        q=np.random.RandomState(seed*7+i); x=X[0]; y0=.50+.36*(i/(n-1))**1.2; r=y0+(.075-.03*i/n)*np.sin(x*q.uniform(3,7)+q.uniform(0,6))+.03*np.sin(x*q.uniform(9,15)+q.uniform(0,6))+.010*nz(1.4,seed+20+i)[0]; m=ss(Y-r[None],-.0015,.0025); col=lin(h)*(1+.16*nz(1.4,seed+30+i,3,1))[...,None]*(1+.35*(1-np.clip((Y-r[None])/.16,0,1)))[...,None]; im=mix(im,col,m)
        if i>=n-2:
            for k in range(26): # trees on the near ridges
                tx=q.uniform(0,1); ty=np.interp(tx,x,r); th=q.uniform(.02,.055)*(1+.6*(i==n-1)); w=th*.20; d=np.abs(X-tx)/w/(np.clip((Y-(ty-th))/th,0.02,1)); im=mix(im,lin(h)*.55,(1-ss(d,.8,1.1))*(Y>ty-th)*(Y<ty+.012))
    cv2.imwrite(f'g/art/{name}.png',(srgb(strokes(im,seed+50))*255).astype(np.uint8)[...,::-1])
def canvas(c,s,g=.035): return np.ones((H,W,3),np.float32)*lin(c)*(1+g*nz(.4,s,lo=40)+.03*nz(1.5,s+1))[...,None]
def leafpoly(x,y,a,L,w,b=.2): t=np.linspace(0,1,40); c=np.stack([x+L*t*np.cos(a+b*t),y+L*t*np.sin(a+b*t)],-1); n=np.stack([-np.sin(a+b*t),np.cos(a+b*t)],-1); r=w*np.sin(np.pi*t**.8)**.85; return np.r_[c+n*r[:,None],(c-n*r[:,None])[::-1]],c
def botanical(name,seed,paper,inks,kind):
    im=canvas(paper,seed); q=np.random.RandomState(seed); wash=nz(1.3,seed+3); 
    def put(p,c,al=.9): nonlocal im; m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],1.,cv2.LINE_AA,4); v=np.clip(.80+.22*wash,.35,1.1)*al; im=im*(1-m*v)[...,None]+lin(c)*(m*v)[...,None]
    def line(c,col,w): nonlocal im; m=np.zeros((H,W),np.float32); cv2.polylines(m,[np.round(c*16).astype(np.int32)],False,1.,w,cv2.LINE_AA,4); im=im*(1-m*.85)[...,None]+lin(col)*(m*.85)[...,None]
    t=np.linspace(0,1,60); cv_=q.uniform(-.25,.25); st=np.stack([W*.5+cv_*W*.5*np.sin(t*2.2),H*(.88-.72*t)],-1); line(st,inks[-1],5)
    if kind=='fern':
        for i in range(4,58,3):
            for sd in(-1,1): L=230*np.sin(np.pi*(.12+.86*t[i]))**.8*(1.1-.5*t[i]); p,c=leafpoly(*st[i],-math.pi/2+sd*(1.05-.35*t[i]),L,15*(1.1-.5*t[i]),sd*.25); put(p,inks[i%(len(inks)-1)]); line(c,inks[-1],1)
    elif kind=='olive':
        for i in range(5,58,4):
            for sd in(-1,1): p,c=leafpoly(*st[i],-math.pi/2+sd*q.uniform(.6,1.0),q.uniform(130,190),q.uniform(17,25),-sd*.3); put(p,inks[q.randint(len(inks)-1)]); line(c,inks[-1],1)
            if q.rand()<.45: o=st[i]+[q.uniform(-60,60),q.uniform(-10,30)]; a=np.linspace(0,6.28,40); put(np.stack([o[0]+17*np.cos(a),o[1]+23*np.sin(a)],-1),'#4b4636')
    else: # broad monstera-like leaf shapes, calm and flat
        for a,L,w,c_ in((-1.95,560,150,0),(-1.15,600,140,1),(-1.6,640,90,2)): p,c=leafpoly(W*.5,H*.86,a,L,w,.12*(1 if a>-1.5 else -1)); put(p,inks[c_%(len(inks)-1)],.82); line(c,paper,4); [line(np.stack([c[k],c[k]+[(w*.8)*math.cos(a+s*.9),(w*.8)*math.sin(a+s*.9)]]),paper,2) for k in range(6,36,4) for s in(-1,1)]
    e=np.minimum(np.minimum(X*W,W-X*W),np.minimum(Y*H,H-Y*H)); im=np.where((e<70)[...,None],lin('#f4efe6')*(1+.015*nz(.4,9,lo=40))[...,None],im); cv2.imwrite(f'g/art/{name}.png',(srgb(np.clip(im,0,1))*255).astype(np.uint8)[...,::-1])
def poster(name,seed,bg,fn,text,ink):
    from PIL import Image,ImageDraw,ImageFont
    S=2; im=Image.new('RGB',(W*S,H*S),bg); d=ImageDraw.Draw(im); fn(d,S); f=ImageFont.truetype('/tmp/f/fred.ttf',104*S); d.text((W*S/2,H*S*.905),text,font=f,fill=ink,anchor='mm'); a=np.asarray(im.resize((W,H),Image.LANCZOS),np.float32)[...]/255; a=a*(1+.04*nz(.4,seed,lo=40)+.035*nz(1.4,seed+1))[...,None]; w=ss(nz(1.3,seed+2),1.0,2.6)*.30; a=a*(1-w[...,None])+np.array([.93,.88,.78])*w[...,None]; e=np.minimum(np.minimum(X*W,W-X*W),np.minimum(Y*H,H-Y*H)); a=np.where((e<34)[...,None],np.array([.95,.91,.83]),a); cv2.imwrite(f'g/art/{name}.png',(np.clip(a,0,1)*255).astype(np.uint8)[...,::-1])
def bottle(d,S):
    c=W*S/2; g='#1f3b34'; d.ellipse((c-250*S,190*S,c+250*S,690*S),fill='#e3a93f'); d.rounded_rectangle((c-88*S,360*S,c+88*S,800*S),40*S,fill=g); d.polygon([(c-88*S,410*S),(c-34*S,285*S),(c+34*S,285*S),(c+88*S,410*S)],fill=g); d.rectangle((c-34*S,150*S,c+34*S,300*S),fill=g); d.rectangle((c-38*S,150*S,c+38*S,205*S),fill='#8c2f2b'); d.rectangle((c-88*S,520*S,c+88*S,690*S),fill='#f1e6d0'); d.rectangle((c-60*S,560*S,c+60*S,572*S),fill='#8c2f2b'); d.rectangle((c-60*S,596*S,c+60*S,604*S),fill=g); d.rectangle((c-60*S,622*S,c+60*S,630*S),fill=g); d.rectangle((c-70*S,370*S,c-56*S,500*S),fill='#5d8274')
def lemons(d,S):
    c=W*S/2; d.rectangle((0,640*S,W*S,H*S),fill='#2f5f66')
    for x,y,r in((-120,520,130),(120,540,138),(0,360,126)): d.ellipse((c+(x-r*1.18)*S,(y-r)*S,c+(x+r*1.18)*S,(y+r)*S),fill='#efc03a'); d.ellipse((c+(x+r*1.05)*S,(y-24)*S,c+(x+r*1.34)*S,(y+24)*S),fill='#efc03a'); d.ellipse((c+(x-r*.75)*S,(y-r*.72)*S,c+(x-r*.05)*S,(y-r*.30)*S),fill='#f7dd86')
    d.polygon([(c+20*S,240*S),(c+230*S,130*S),(c+150*S,300*S)],fill='#4f7a4a'); d.polygon([(c-10*S,245*S),(c-210*S,170*S),(c-110*S,310*S)],fill='#3f6540')
def cup(d,S):
    c=W*S/2; d.ellipse((c-300*S,640*S,c+300*S,730*S),fill='#f1e6d0'); d.pieslice((c-190*S,240*S,c+190*S,700*S),0,180,fill='#f1e6d0'); d.ellipse((c-190*S,425*S,c+190*S,515*S),fill='#e2d2b5'); d.ellipse((c-168*S,438*S,c+168*S,504*S),fill='#4a2a1b'); d.arc((c+140*S,470*S,c+290*S,600*S),-80,120,fill='#f1e6d0',width=26*S)
    for x in(-80,0,80): p=[(c+(x+22*math.sin(k*.5))*S,(400-k*13)*S) for k in range(16)]; d.line(p,fill='#f1e6d0',width=13*S,joint='curve')
if __name__=='__main__':
    landscape('oil0',3,('#2a3140','#5b5a63','#b98d63','#e0b57c'),('#5a5560','#46454f','#2f3438','#1f2622','#141a16'),(.66,.40,'#f3cf93')); landscape('oil1',11,('#39424a','#7a7f7c','#c4b392'),('#7b7f76','#5c6257','#3f4a3c','#2c3528','#1b2118')); landscape('oil2',19,('#1f2a3a','#3f4f63','#8d8a86','#caa98a'),('#54606e','#3b4654','#28323c','#1b2329')); landscape('oil3',27,('#4a2f2b','#96573d','#d9a062','#efcf97'),('#7d5240','#5a3a30','#3c2923','#241916'),(.35,.44,'#ffe0a6')); landscape('oil4',35,('#5f6b62','#a3a78f','#ded3b0'),('#98a184','#76835f','#566444','#3c4a30'))
    botanical('print0',4,'#efe6d6',('#8fa088','#a9b59c','#6f8370','#55604e'),'fern'); botanical('print1',9,'#ecdccb',('#7f8f74','#98a586','#5f6c55'),'olive'); botanical('print2',15,'#e8e2d4',('#c08f74','#a9b3a0','#d6b9a0','#7c6a58'),'broad'); botanical('print3',21,'#dfe3da',('#5f7a72','#86998f','#47564f'),'broad')
    poster('post0',5,'#c8553a',bottle,'Vin Rouge','#f1e6d0'); poster('post1',8,'#e9dcc0',lemons,'Citron','#f1e6d0'); poster('post2',12,'#35524c',cup,'Cafe','#f1e6d0'); poster('post3',17,'#d9b25c',bottle,'Le Bar','#1f3b34')
    n=['oil0','oil1','oil2','oil3','oil4','print0','print1','print2','print3','post0','post1','post2']; cv2.imwrite('z2.png',np.vstack([np.hstack([cv2.resize(cv2.imread(f'g/art/{x}.png'),(300,400),interpolation=cv2.INTER_AREA) for x in n[k:k+6]]) for k in(0,6)]))
