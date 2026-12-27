import sys
from props import *
pct=int(sys.argv[1]); spp=int(sys.argv[2]); out=sys.argv[3]
sc=reset(); random.seed(8)
X0,X1,Y0,Y1,H=-4.0,4.0,-3.2,5.2,3.7
OX='#5a2226'; CAR='#6b4630'
wl=plaster('#542b33',.8); trim=mat('trimd','#5a3037',.45); wal=wood('#24140c','#4a2d1a',1.,.3,'z'); walx=wood('#24140c','#4a2d1a',1.,.28,'x')
# checker marble floor
A_=marble('#e4ded5','#d2c9be',2.1,.13,.05); B_=marble('#211f1e','#37322f',2.,.13,.03); t=.62
for i in range(int((X1-X0)/t)+1):
    for j in range(int((Y1-Y0)/t)+1):
        x=X0+i*t;y=Y0+j*t; box(x+.001,min(X1,x+t-.001),y+.001,min(Y1,y+t-.001),-.02,0,A_ if (i+j)%2 else B_,.0015,seg=1)
box(X0,X1,Y0,Y1,H,H+.1,plaster('#6b4a4a'),0)
box(X0,X1,Y1,Y1+.15,0,H,wl,0); box(X0,X1,Y0-.15,Y0,0,H,wl,0)
for i,(d,h) in enumerate(((.06,.16),(.11,.1),(.16,.05))):
    box(X0,X1,Y1-d,Y1,H-h,H,trim,.01); box(X0,X0+d,Y0,Y1,H-h,H,trim,.01); box(X1-d,X1,Y0,Y1,H-h,H,trim,.01)
# coffers
for x in(-2,0,2): box(x-.09,x+.09,Y0,Y1,H-.14,H,trim,.012)
for y in(-1.4,.9,3.2): box(X0,X1,y-.09,y+.09,H-.14,H,trim,.012)
# left wall: arched mirrors over a banquette
box(X0-.15,X0,Y0,Y1,0,H,wl,0)
L=empty((X0,0,0),math.pi/2)   # local x -> world y ; local -y -> world +x
mir=mat('mirror','#d9d3ca',.03,1)
def arch(cx,w,z0,zs,y,m,p,fr=None):
    n=28; pts=[(cx-w/2,z0)]+[(cx-w/2*math.cos(math.pi*i/n),zs+w/2*math.sin(math.pi*i/n)) for i in range(n+1)]+[(cx+w/2,z0)]
    mesh('arch',[(x,y,z) for x,z in pts],[tuple(range(len(pts)))],m,False,p)
    if fr: tube([(x,y-.01,z) for x,z in pts]+[(cx-w/2,y-.01,z0)],.018,fr,p,smooth=False)
for c in(-2.1,-.35,1.4,3.15): arch(c,1.25,1.35,2.45,-.012,mir,L,brass())
def sconce(p,x,z,e=16):
    g=empty((x,0,z),0,1,p); box(-.03,.03,-.02,0,-.11,.11,brass(),.006,g); tube([(0,-.02,0),(0,-.09,-.01),(0,-.11,.05)],.007,brass(),g); sph(.058,(0,-.11,.115),glow('#ffcf94',3.),g,24); light('POINT',(0,-.11,.115),e,'#ffb971',.06,p=g,vis=False)
for x in(-2.98,-1.22,.52,2.28,4.1): sconce(L,x,1.95)
# banquette, channel tufted
vl=velvet(OX); by0,by1=-2.9,4.2
box(by0,by1,-.62,-.02,0,.16,wal,.01,L); box(by0,by1,-.66,-.1,.16,.47,vl,.07,L,6)
n=44; w=(by1-by0)/n
for i in range(n): box(by0+i*w+.002,by0+(i+1)*w-.002,-.2,-.03,.42,1.1,vl,.055,L,6)
box(by0,by1,-.2,0,1.1,1.14,walx,.01,L); box(by0,by1,-.19,-.17,1.14,1.155,brass(),.003,L)
# window wall (right): blue hour street
box(X1,X1+.2,Y0,Y1,0,.75,wl,0); box(X1,X1+.2,Y0,Y1,3.1,H,wl,0)
Rr=empty((X1,0,0),-math.pi/2)
fr=mat('ironw','#17120f',.4,.5)
for y in(-3.2,-1.35,.5,2.35,4.2): box(X1,X1+.2,y-(.0 if y==-3.2 else .16),y+.16,.75,3.1,wl,0) if y<4 else box(X1,X1+.2,y-.16,Y1,.75,3.1,wl,0)
for a in(-3.04,-1.19,.66,2.51):
    b=a+1.53
    for k in(0,1/3,2/3,1): y=a+(b-a)*k; box(X1+.06,X1+.1,y-.015,y+.015,.75,3.1,fr,.003)
    for z in(.77,1.55,2.33,3.08): box(X1+.06,X1+.1,a,b,z-.015,z+.015,fr,.003)
    box(X1-.05,X1+.2,a-.02,b+.02,.72,.76,walx,.006)
rnd=random.Random(2)
for i in range(130): # city bokeh
    y=rnd.uniform(-6,26); z=rnd.uniform(-.5,7); x=rnd.uniform(11,18); sph(rnd.uniform(.05,.12),(x,y,z),glow(rnd.choice(['#ffc27a','#ffd9a6','#ffab5e','#fff0d8']),rnd.choice([12,24])),None,10)
box(19,19.5,-15,40,-1,9,mat('bld','#000000',.9,Emission_Color=hexc('#2c4a80'),Emission_Strength=.55),0)
# bar at the back
BY=Y1-1.55
box(-2.3,3.1,BY,BY+.6,0,1.02,wal,.01)
for i in range(18): x=-2.3+5.4*i/18; box(x+.02,x+.28,BY-.03,BY,.12,.95,wal,.03,seg=4)
box(-2.38,3.18,BY-.1,BY+.66,1.02,1.07,B_,.01); tube([(-2.3,BY-.14,.22),(3.1,BY-.14,.22)],.018,brass(),smooth=False)
box(-2.3,3.1,BY-.035,BY-.028,1.0,1.012,glow('#ffb56b',5),0)
# back bar shelving
box(-2.35,3.15,Y1-.36,Y1,0,.95,wal,.01); box(-2.35,3.15,Y1-.05,Y1-.02,.95,3.05,mat('bm','#b9a78f',.12,1),0)
for x in(-2.35,-.52,1.31,3.11): box(x-.0,x+.05,Y1-.36,Y1,.95,3.1,wal,.008)
box(-2.38,3.18,Y1-.38,Y1,3.05,3.14,wal,.01)
bcols=['#6b3a12','#1d3a24','#d9b36a','#8a2f1c','#c9d2cc','#3a1d10','#b8772a','#27465a','#e8dcc0']
def bottle(x,y,z,s,k):
    c=bcols[k%len(bcols)]; r=.036+.006*(k%3); h=.2+.03*(k%4)
    m=glass(c,.02); lathe([(0,0),(r,0),(r,.004),(r,h*.62),(r*.92,h*.7),(r*.42,h*.8),(r*.34,h*.86),(r*.34,h),(0,h)],m,(x,y,z),20)
    if k%2: lathe([(r+.0006,h*.15),(r+.0006,h*.48)],mat('lab%d'%(k%4),['#efe6d2','#1f1a17','#e0c48a','#f5f1e8'][k%4],.7),(x,y,z),20)
    cyl(r*.4,h,h+.028,mat('cap','#1a1512',.4) if k%3 else brass(),x,y,bev=.002,n=14).location.z=z
for zi,z in enumerate((.95,1.62,2.29)):
    if zi: box(-2.3,3.1,Y1-.32,Y1-.05,z-.012,z+.006,glass('#f4efe6'),.002); box(-2.3,3.1,Y1-.075,Y1-.065,z+.006,z+.014,glow('#ffbe78',9),0)
    x=-2.2
    while x<3.05:
        if min(abs(x-q) for q in(-2.33,-.5,1.33,3.13))>.06: bottle(x,Y1-.2+rnd.uniform(-.05,.04),z+.006,1,rnd.randrange(99))
        x+=rnd.uniform(.095,.15)
light('AREA',(.4,Y1-.55,2.98),55,'#ffbd7c',5,(.4,Y1-.1,1.4),.1,vis=False)
# bar stools
for i in range(6):
    x=-1.85+i*.87; g=empty((x,BY-.42,0),rnd.uniform(-.2,.2)); cyl(.19,0,.02,brass(),p=g); cyl(.022,.02,.68,brass(),p=g); cyl(.2,.68,.76,vl,p=g,bev=.03); tube([(.13*math.cos(a),.13*math.sin(a),.28) for a in [k*math.pi/6 for k in range(12)]],.008,brass(),g,True)
# globes over bar
for i in range(5): globe(None,(-1.7+i*1.1,BY+.25,2.25),.11,34,H,s=2.6)
# tables
linen=fabric('#f4f0e9',.12,.9,480,.15); ch='#4c5a4b'
def setting(g,a,r=.27,food=0,wine=None):
    s=empty((r*math.cos(a),r*math.sin(a),.757),a+math.pi/2,1,g)   # local -y is toward the table centre? (a+90: local +y -> inward)
    plate(s,(0,0,0),.135);
    if food: dish(s,food)
    else:
        o=lib('pilL_m',linen,(0,0,.026),(0,0,math.pi/2),(.21,.18,.1),s)
    st=mat('steel','#cfc9c0',.18,1)
    for x in(-.17,.17,.19): box(x-.006,x+.006,-.09,.02,.001,.004,st,.0015,s); box(x-.0105,x+.0105,.02,.085,.001,.004,st,.0018,s)
    wineglass(s,(.15,.17,0),wine)
def dish(s,k):
    if k==1:
        lathe([(0,.0095),(.05,.0095),(.056,.0085)],mat('pur','#7a8a3a',.35,Subsurface_Weight=.2),p=s)
        for i in range(3): a=i*2.1; cyl(.019,.01,.03,mat('scal','#d9a05c',.4,Subsurface_Weight=.3),.026*math.cos(a),.026*math.sin(a),s,.006,24)
        for i in range(9): a=i*.7; sph(.004,(.045*math.cos(a),.045*math.sin(a),.012),mat('roe','#e2591a',.1,Subsurface_Weight=.5),s,10)
    else:
        lathe([(0,.0095),(.062,.0095),(.066,.0085)],mat('jus','#3a130a',.08),p=s); box(-.035,.035,-.022,.022,.012,.036,mat('meat','#4a2015',.3),.01,s,4)
        for i in range(5): sph(.009,(-.03+i*.015,.036,.017),mat('veg%d'%(i%2),['#6d7f33','#b5541e'][i%2],.35),s,12,(1,1.5,.8))
def table(x,y,seats,laid=1,cloth=True,col=CAR,big=1.):
    g=empty((x,y,0),rnd.uniform(-.05,.05),1)
    cyl(.24,0,.03,mat('ti','#1a1512',.4,.6),p=g); cyl(.035,.03,.72,mat('ti'),p=g); cyl(.45,.70,.738,walx,p=g)
    lib('cloth_m',linen,(0,0,0),(0,0,rnd.uniform(0,1.5)),p=g)
    for k,a in enumerate(seats):
        setting(g,a,food=[0,1,2][laid if laid<2 else 1+k%2] if laid else 0,wine='#5a0d18' if laid and k%2==0 else ('#e8cf7e' if laid else None))
    candle(g,(0.02,.03,.757),.08,.026,2.6)
    if laid: flowers(g,(-.09,-.05,.757),.8,rnd.uniform(0,6))
    return g
def dchair(x,y,to,col=CAR):
    d=math.atan2(to[1]-y,to[0]-x); return chair(None,(x,y,0),d+math.pi/2,col,1.0)
xb=X0+1.05
for y,l in((-1.55,2),(.15,1),(1.85,0),(3.4,1)):
    table(xb,y,(math.pi,0),l); dchair(xb+.82,y+rnd.uniform(-.05,.05),(xb,y))
for (x,y,l,seats) in((.35,.25,2,(math.pi/2+.5,-math.pi/2+.5)),(2.75,-.6,0,(1.2,1.2+math.pi)),(2.75,1.75,1,(.9,.9+math.pi))):
    table(x,y,seats,l)
    for a in seats: dchair(x+.84*math.cos(a),y+.84*math.sin(a),(x,y))
# pendants over room
for x,y in((.35,.25),(2.75,-.6),(2.75,1.75)): globe(None,(x,y,2.3),.15,75,H,s=2.4)
plant(None,(3.55,3.05,0),.5,1.5); plant(None,(-3.55,4.65,0),2,1.4)
light('AREA',(X1+.6,.8,2),60,'#7fa6e8',7,(0,.8,1),2.4,vis=False)
light('AREA',(-.3,-2.6,3.4),85,'#ffe6cf',4,(0,1.5,.6),1.5,vis=False)
light('AREA',(0,BY-1.2,H-.2),70,'#ffe0c2',6,(0,Y1,2.6),.6,vis=False)
for x in(-3.1,3.5): light('SPOT',(x,Y1-1.2,H-.2),120,'#ffe0c2',.1,(x,Y1,1.4),vis=False,spot=80)
world(col='#1b3157',s=1.0)
camera((.15,-3.12,1.5),(.3,3.0,1.18),20,f=7,focus=(.35,.25,.9),shift=(0,-.05),level=True)
render(out,spp=spp,pct=pct,exp=.72)
