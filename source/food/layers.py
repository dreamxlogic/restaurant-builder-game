'''every garnish as its own layer, on every main: python3 layers.py main pct spp [only,...]
   each layer is a crop rendered with the garnish in place (colour, contact, shadow) and a second pass that gives its exact edge'''
import sys; ARG=sys.argv[1:]; sys.argv=['x','50','4','x','x','x','white']
from new8b import *; import json
from bpy_extras.object_utils import world_to_camera_view as wcv
m,pct,spp=ARG[0],int(ARG[1]),int(ARG[2]); ONLY=ARG[3].split(',') if len(ARG)>3 else None; OUT='lay/'
BASE=dict(scallops='butter',beef='jus',wagyu='jus',duck='orange',salmon='pea',shrimp='saffron',pasta='tomato',risotto='parm',soup='pumpkin',lobster='butter',**DEF)
NEW8=('burrata','cauli','ravioli','chicken','lamb','octopus','cod','tuna')
SAUCES=dict(burrata=('pesto','tomato'),cauli=('romesco','brownbutter','saffron'),ravioli=('brownbutter','tomato','parm'),chicken=('peppercorn','brownbutter','romesco'),lamb=('jus','cherry','chimi'),octopus=('romesco','butter','chimi'),cod=('miso','dashi'),tuna=('dashi','butter','orange'),pasta=('tomato','pesto'),risotto=('parm','saffron'),soup=('pumpkin','pea','beet'),lobster=('butter','saffron','pea'))
P,cam=scene(); k=BASE[m]; P['stone'].hide_render=True
if m in('scallops','beef','wagyu'): focus(cam,'beef' if m=='wagyu' else m)
elif m in NEW8: cam.data.dof.focus_distance=(V(FOC8[m])-cam.location).length; cam.data.dof.aperture_fstop=FST8[m]
elif m=='lobster': cam.data.dof.focus_distance=(V((.004,-.014,.018))-cam.location).length; cam.data.dof.aperture_fstop=6.
else: focus2(cam,m)
def make(k):
    if m in('scallops','beef','wagyu'):
        A,L=(scallops if m=='scallops' else beef)(); o=sauce('beef' if m=='wagyu' else m,k,A,L)
        if m!='scallops': flakes(A[3],10,1); flakes(A[5],16,2)
        return A,o
    if m=='lobster': A,_=lobtail(); return A,sauce3(k,A)
    if m in NEW8: A,Lw=M8[m](); globals()['LOW']=Lw; return A,sauce8(m,k,Lw)
    A,o=build(m,k,P)
    if m=='soup': o=soup(k,'none'); P['stone'].hide_render=True
    return A,o
A,o=make(k); MAIN=set(x for q in A for x in [q]+list(q.children)); T0=top_of(A,o) if m!='soup' else hmap([o]); FOOD=set(sc.objects)
print('built',m,round(time.time()-T00) if 'T00' in globals() else round(time.time()-T0_ ) if 'T0_' in globals() else '',flush=True)
# where things go. top: three points on the food and the way it runs; side: middle and direction of the row beside it
def at(o_,p): q=o_.matrix_world@V(p); return (q.x,q.y)
TOP=dict(scallops=lambda:([at(A[-1],(0,-.001,.023)),at(A[-1],(.007,.004,.022)),at(A[-1],(-.007,.002,.022))],.55),beef=lambda:([(.004,-.004),(.017,-.012),(-.009,.004)],-.52),duck=lambda:([(-.018,.003),(-.004,-.001),(-.029,.009)],-.36),salmon=lambda:([at(A[0],(.002,.001,.009)),at(A[0],(.014,.002,.009)),at(A[0],(-.012,.0,.009))],-.62),
 shrimp=lambda:([(-.0095,-.0185),(.0185,-.0175),(-.0275,-.0010)],.02),pasta=lambda:([(-.001,.003),(.006,.007),(-.007,.000)],.5),risotto=lambda:([(-.014,.010),(-.003,.013),(-.020,.000)],.2),soup=lambda:([(.0,.002),(.009,-.003),(-.009,.004)],.3),lobster=lambda:([(-.012,.012),(-.001,.004),(.010,-.003)],-.62))
TOP.update(burrata=lambda:([(-.0115,.0095),(-.0015,.0130),(-.0205,.0020)],.12),cauli=lambda:([(-.004,.0040),(.0100,.0100),(-.0190,.0060)],-.42),ravioli=lambda:([(.0095,-.0030),(.0025,.0205),(-.0275,.0060)],.40))
exec(open('spots8.py').read())
TOP['wagyu']=TOP['beef']; pt,ax_=TOP[m]()
SIDE=dict(scallops=(.004,-.0455,.09),beef=(.0385,.0275,-.50),duck=(-.006,-.0445,-.02),salmon=(.011,-.0432,-.34),shrimp=(.009,.0335,.15),pasta=(.002,-.0420,.06),risotto=(.010,-.0230,-.10),lobster=(.012,-.0440,-.36),burrata=(.002,-.0470,.04),cauli=(.008,-.0465,-.06),ravioli=(.002,-.0445,.05),**globals().get('SIDE8',{})); SIDE['wagyu']=SIDE['beef']; sd=SIDE.get(m)
H=lambda T,n:np.maximum(T,hmap([q for q in sc.objects if q.name.startswith(n) and not q.hide_render]) if any(q.name.startswith(n) and not q.hide_render for q in sc.objects) else T)
def along(L,jit=.0,seed=1):
    q=np.random.RandomState(seed); c,s=math.cos(sd[2]),math.sin(sd[2]); return [(sd[0]+t*c-n*s+q.uniform(-jit,jit),sd[1]+t*s+n*c+q.uniform(-jit,jit)) for t,n in L]
def common():
    if m in('risotto','soup'): return None
    fs=[f for f in __import__('glob').glob(f"out/{'beef' if m=='wagyu' else m}.*.none.white_i.png")]
    if len(fs)<2: return None
    M=np.min([(cv2.imread(f,0)==2).astype(np.uint8) for f in fs],0); return cv2.distanceTransform(M,cv2.DIST_L2,5)
def spots(n,gap,seed,edge=.0045,clear=.0035):
    for f in(1.,.75,.5,.3): # where the sauce is tight, come a little closer to its edge and to the food
        L=spots_(n,gap*(.6+.4*f),seed,edge*f,clear*(.7+.3*f),f)
        if len(L)>=min(n,4 if f>.6 else 2): return L
    return L
def spots_(n,gap,seed,edge,clear,f):
    """places on the sauce you can see: clear of the food and of whatever sits beside it"""
    q=np.random.RandomState(seed); F=T0*0; S=hmap([o])
    if m in('risotto','soup'): food=np.zeros(S.shape,bool); 
    else: food=hmap(list(MAIN))>.0002
    ok=(S>.0004)
    if m=='risotto': ok=T0>max(.0022,float(np.percentile(T0[T0>.0004],25))) # anywhere on the rice
    d1=edt(ok)*(.15/900); d2=edt(~food)*(.15/900) if food.any() else d1*0+1
    good=(d1>edge)&(d2>clear); i,j=np.nonzero(good); X=(i+.5)/900*.15-.075; Y=(j+.5)/900*.15-.075
    if sd: c,s=math.cos(sd[2]),math.sin(sd[2]); u=(X-sd[0])*c+(Y-sd[1])*s; v=-(X-sd[0])*s+(Y-sd[1])*c; k_=~((np.abs(u)<.038)&(v>-.0085)&(v<.0175*(.45+.55*f))); 
    else: k_=np.ones(len(X),bool)
    t_=np.min([np.hypot(X-a,Y-b) for a,b in pt],0); 
    if m in('soup','risotto'): k_&=t_>.012
    X,Y=X[k_],Y[k_]; Q_=common()
    if Q_ is not None: Zs=S[i[k_],j[k_]]; c=[wcv(sc,cam,V((a,b,z))) for a,b,z in zip(X[::3],Y[::3],Zs[::3])]; ok2=np.array([Q_[min(Q_.shape[0]-1,max(0,int((1-v.y)*Q_.shape[0]))),min(Q_.shape[1]-1,max(0,int(v.x*Q_.shape[1])))]>edge*4200 for v in c]); X,Y=X[::3][ok2],Y[::3][ok2]
    if not len(X): return []
    w=np.exp(-Y/.030); w/=w.sum(); out=[]
    for _ in range(6000):
        r=q.choice(len(X),p=w) if len(out)<n else None
        if r is None: break
        if all(math.hypot(X[r]-a,Y[r]-b)>gap for a,b in out): out.append((X[r],Y[r]))
        elif q.rand()<.002: gap*=.9
    return out
a0=pt[0]; ca,sa=math.cos(ax_),math.sin(ax_)
# ---- on top
def t_caviar(T):
    q=quenelle(.027 if m not in('scallops','pasta','shrimp') else .022,5); put(q,(a0[0],a0[1],.09),(.05,.10,ax_+1.35 if m!='scallops' else .55)); settle([q],T,q=98.6 if m!='soup' else 80.,extra=.0010 if m!='soup' else .0); W=world(q)[0]; tp=W[W[:,2].argmax()]; an=q.rotation_euler[2]; spoonful(tp[0]+.0006,tp[1]+.0004,H(T,'quen'),170,.00082,.0025,4,(math.cos(an),math.sin(an),1.9))
import herbs as HB_
if m in('octopus','tuna'): HB_.CTOL[0]=2.4
def t_cress(T): cress(*pt[0],T,8,5,.0060,None,.62); cress(*pt[1],T,15,3,.0056,None,.55); cress(*pt[2],T,21,3,.0052,None,.55)
def t_basil(T):
    x,y=a0; basil(x-.004*ca,y-.004*sa,ax_-.4,T,3,.022,98.5,.45,-.9); G_=H(T,'leaf'); basil(x+.001,y+.002,ax_+1.5,G_,7,.018,98.,.7,-1.1); basil(x,y,ax_+3.2,H(T,'leaf'),12,.015,98.,.8,-1.)
def t_dill(T):
    for (x,y),a,s,l,h in zip((pt[0],pt[0],pt[1],pt[2]),(ax_+.5,ax_+2.6,ax_-.7,ax_+1.3),(3,8,5,11),(.021,.016,.017,.015),(.35,.45,.30,.30)): dill(x,y,a,T,s,l,h)
def t_thyme(T): thyme(a0[0]-.017*ca,a0[1]-.017*sa,ax_+.05,T,3,.036,.10); thyme(a0[0]+.004*ca+.003,a0[1]+.004*sa+.002,ax_+2.5,H(T,'leaf'),8,.024,.12)
def t_parm(T):
    for i,((x,y),dx,dy,s) in enumerate(((pt[0],0,0,.0104),(pt[1],0,0,.0094),(pt[2],0,0,.0090),(pt[0],.003,-.003,.0082))): shaving(x+dx,y+dy,H(T,'parm') if i else T,i*3+4,s)
def t_crouton(T):
    L=((0,0,.0050),(.0085,.0010,.0046),(-.0080,.0008,.0047),(.0010,.0010,.0043)) if m!='soup' else ((0,0,.0052),(.0105,.0010,.0048),(-.0100,.0020,.0050),(.004,-.0085,.0046),(.001,.001,.0045))
    for i,(u,v,s) in enumerate(L): crouton(a0[0]+u*ca-v*sa,a0[1]+u*sa+v*ca,H(T,'crouton') if i else T,i*3+2,s)
    chives([(a0[0]+u*ca-v*sa,a0[1]+u*sa+v*ca) for u,v in((.004,.004),(-.005,-.004),(.012,.002),(-.013,.001),(.0,-.005))],H(T,'crouton'),4)
def t_truffle(T):
    for i,(u,v,R) in enumerate(((0,0,.0096),(.0100,.0012,.0088),(-.0095,.0015,.0090),(.0040,-.0045,.0082),(-.0040,.0055,.0084))):
        f=.62 if m in('pasta','scallops') else .8 if m=='shrimp' else 1.; truffle(a0[0]+f*(u*ca-v*sa),a0[1]+f*(u*sa+v*ca),H(T,'truffle') if i else T,i*3+4,R*(.86 if f<1 else 1))
def t_gold(T): goldleaf(*a0,T,3,.0095); goldleaf(pt[1][0]*.75+a0[0]*.25,pt[1][1]*.75+a0[1]*.25,T,9,.0056)
def t_smoke(T): smoked(around(46,a0[0],a0[1],.0095,.0045,4,ax_)+around(16,pt[1][0],pt[1][1],.006,.004,7,ax_),T,4)
# ---- in the sauce
def a_currant(T): [currant(x,y,T,i+2,.0028+.0003*(i%3)) for i,(x,y) in enumerate(spots(6,.0085,4))]
def a_chili(T): S_=spots(7,.0070,5); sprinkle([p for i,s in enumerate(S_) for p in around(10,s[0],s[1],.0034,.0026,i+3)],T,CHI,.00042,.00086,3)
def a_seeds(T): [pepita(x,y,T,i*3+2) for i,(x,y) in enumerate(spots(6,.0095,6))]; sprinkle([p for i,s in enumerate(spots(5,.009,16)) for p in around(8,s[0],s[1],.0032,.0026,i+3)],T,SES,.00055,.0009,3,GRN)
def a_oil(T): q=np.random.RandomState(3); hoil([(x,y,r) for (x,y),r in zip(spots(10,.0052,8,.0032,.0028),(.0027,.0015,.0022,.0011,.0019,.0013,.0024,.0010,.0016,.0012))],T)
def a_garlic(T): [garlic(x,y,T,i+2,.0044+.0005*(i%3)) for i,(x,y) in enumerate(spots(5,.0100,9,.0055,.0045))]
def a_pearls(T): S_=spots(5,.0110,10,.0055,.0045); pearls([(x+dx,y+dy) for i,(x,y) in enumerate(S_) for dx,dy in((0,0),(.0030,.0006),(.0010,-.0028),(-.0020,.0022))[:2+(i%3)]],T,3)
def t_sage(T):
    L=((pt[0],-.3,3,.024),(pt[0],2.5,8,.021),(pt[1],.9,12,.020)) if m!='ravioli' else ((pt[0],-.5,3,.024),(pt[1],.6,8,.022),(pt[2],2.7,12,.021),(pt[0],2.3,5,.019))
    for (x,y),a,s,l in L: T=up(T,sage(x-.004*math.cos(ax_+a),y-.004*math.sin(ax_+a),ax_+a,T,s,l,l*.42)[1])
def t_shallots(T): shallots(*a0,T,3,24 if m!='scallops' else 16,.0062 if m not in('scallops','ravioli') else .0046,ax_)
def t_pancetta(T):
    f=.74 if m in('scallops','risotto','pasta','ravioli','burrata') else 1.; o_=pancetta(a0[0]+.002,a0[1],ax_+.25,T,3,.036*f,.0125*f); pancetta(pt[1][0]*.6+a0[0]*.4,pt[1][1]*.6+a0[1]*.4,ax_-.55,up(T,o_),8,.030*f,.0120*f,-.2)
def t_roe(T):
    # eggs roll until they touch: one loose layer, then a few that settle in the hollows
    q=np.random.RandomState(5); r_=.0021; ca_,sa_=math.cos(ax_),math.sin(ax_); L=[]
    for _ in range(900):
        k=q.rand(); c,s1,s2=((a0,.0054,.0031) if k<.74 else ((pt[1][0]*.75+a0[0]*.25,pt[1][1]*.75+a0[1]*.25),.0034,.0022) if k<.9 else ((pt[2][0]*.75+a0[0]*.25,pt[2][1]*.75+a0[1]*.25),.0026,.0018)); g=q.normal(size=2)*[s1,s2]; x,y=c[0]+g[0]*ca_-g[1]*sa_,c[1]+g[0]*sa_+g[1]*ca_
        if abs(bed(T,x,y,2)-bed(T,*a0,2))<.0042 and all(math.hypot(x-a,y-b)>r_*1.93 for a,b in L): L.append((x,y))
        if len(L)>=19: break
    O_=roe(L,T,3,r_,.10); H_=T
    for o_ in (O_ if isinstance(O_,list) else [O_]): H_=up(H_,o_)
    top=[]
    for (a,b) in sorted(L,key=lambda p:math.hypot(p[0]-a0[0],p[1]-a0[1]))[:9]: # hollows between three neighbours
        n_=sorted(L,key=lambda p:math.hypot(p[0]-a,p[1]-b))[:3]; x,y=np.mean([p[0] for p in n_]),np.mean([p[1] for p in n_])
        if max(math.hypot(p[0]-x,p[1]-y) for p in n_)<r_*1.5 and all(math.hypot(x-p[0],y-p[1])>r_*2 for p in top): top.append((x,y))
    if top: roe(top[:3],T+r_*1.32,9,r_*.97,.10)
def t_chives(T):
    q=np.random.RandomState(4)
    for i,(p_,a) in enumerate(((pt[0],.35),(pt[0],-.45),(pt[1],1.0),(pt[2],.1),(pt[0],1.25),(pt[1],-.2))): T=lay(baton(q.uniform(.018,.026),q.uniform(.00080,.00100),i+3),T,p_[0]*.85+a0[0]*.15+q.uniform(-.002,.002),p_[1]*.85+a0[1]*.15+q.uniform(-.0015,.0015),ax_+a,.02,q.uniform(0,6))
def t_horseradish(T): horseradish(a0[0],a0[1],T,3,210,.0105,.0052,ax_)
def t_crumbs(T): crumble(a0[0],a0[1],T,4,520,.0145 if m not in('pasta','scallops') else .0100,.0070,ax_)
def a_capers(T): [caper(x,y,T,i+2,.0020+.0003*(i%3)) for i,(x,y) in enumerate(spots(9,.0070,12))]
def a_hazel(T): S_=spots(6,.0095,13,.005,.0045); [hazel(x,y,T,i+2,.0040+.0004*(i%2)) for i,(x,y) in enumerate(S_)]; sprinkle([p for i,s in enumerate(S_) for p in around(6,s[0]+.003,s[1]-.001,.0036,.0026,i+3) if bed(T0,p[0],p[1],6)<.0045],T,HAZ,.0006,.0014,3,HZK)
def a_pom(T): [aril(x,y,T,i+2,.0024+.0003*(i%3)) for i,(x,y) in enumerate(spots(9,.0072,14))]
def a_bgarlic(T): [bgarlic(x,y,T,i+2,.0098+.0008*(i%2)) for i,(x,y) in enumerate(spots(4,.0125,15,.006,.0080))]
def s_lemon(T): (x,y),=along(((.004,.003),)); lemon(x,y,T,3,.0135,(.80 if sd[1]<0 else .38,.10,sd[2]+.35))
def s_potato(T):
    for i,((x,y),s) in enumerate(zip(along(((-.0235,.001),(-.0095,-.0015),(.0045,.0015),(.0180,-.001),(-.002,.0005))),(.0046,.0050,.0047,.0044,.0040))): T=up(T,potato(x,y,T,i*2+2,s))
def s_fig(T): [fig(x,y,T,s,r,(tx,ty,sd[2]+a)) for (x,y),s,r,tx,ty,a in zip(along(((-.018,.001),(.006,-.001),(.0265,.001))),(3,6,9),(.0098,.0104,.0092),(.55,.42,.62),(.12,-.10,.05),(.6,2.6,-.9))]
def s_radish(T):
    for i,((x,y),a) in enumerate(zip(along(((-.022,.001),(-.011,-.001),(.000,.0012),(.011,-.0008),(.0215,.001))),(.3,1.4,-.4,2.2,.8))): T=up(T,radish(x,y,T,i*3+2,.0080,1.25,(.55+.12*(i%3),.35*(1 if i%2 else -1),sd[2]+a),94.))
SES=cut_mat('sesame',[(.25,'#a8783c'),(.5,'#d8b478'),(.8,'#efdcb4')],sss=(1,.8,.5),rough=(.3,.5))
# ---- beside it
def s_asparagus(T):
    for (x,y),a,s,r in zip(along(((-.002,.0032),(.006,-.0036),(.0,.0))),(sd[2]-.04,sd[2]+.06,sd[2]+.02),(4,7,12),(1.,2.,.4)): T=lay(spear(.082 if m!='risotto' else .070,.0034,s),T,x,y,a,.04,r)
def s_carrots(T):
    for (x,y),a,s in zip(along(((-.002,.0040),(.003,-.0040),(.0,.0004))),(sd[2],sd[2]+3.05,sd[2]+.18),(3,8,5)): T=lay(whole(.075 if m!='risotto' else .064,.0055,s),T,x,y,a,.04,s*1.)
def s_mush(T): L=along(((-.0275,.0005),(-.0165,-.0018),(-.0055,.0018),(.0060,-.0016),(.0170,.0014),(.0275,-.0008)),.0006,4); mushrooms([(x,y,s,k_) for (x,y),s,k_ in zip(L,(.0076,.0088,.0084,.0090,.0084,.0072),'wsssws')],T,3)
def s_tomato(T): [tomato(x,y,T,s,r) for (x,y),s,r in zip(along(((-.022,.001),(-.001,-.002),(.020,.001))),(3,6,9),(.0100,.0106,.0098))]
def s_citrus(T):
    for (x,y),a,l,s in zip(along(((-.0165,.0),(.0165,-.0005))),(sd[2]+.35,sd[2]-.40),(.040,.043),(1,2)): c=put(supreme(l,.0170,.0088,s,.70),(x,y,.03),(0,0,a)); settle([c],T,q=99.2)
def s_kumquat(T): L=along(((-.024,.001),(-.008,-.002),(.008,.0015),(.023,-.001))); [kumquat(x,y,T,s,r) for (x,y),s,r in zip(L,(3,5,8,11),(.0080,.0084,.0078,.0076))]; T=H(T,'kum'); basil(*along(((-.017,.0),))[0],sd[2]+1.2,T,5,.014,92.,.5,-.9); basil(*along(((.0155,.0),))[0],sd[2]-1.3,T,8,.013,92.,.5,-.9)
def s_cucumber(T): q=np.random.RandomState(7); cucumber(along([(t+q.uniform(-.0006,.0006),(.0031 if i%2 else -.0029)+q.normal()*.0005) for i,t in enumerate(np.linspace(-.0285,.0285,13))]),T,3,.0031)
TOPS=dict(caviar=t_caviar,cress=t_cress,basil=t_basil,dill=t_dill,thyme=t_thyme,parm=t_parm,crouton=t_crouton,smoke=t_smoke,truffle=t_truffle,gold=t_gold,sage=t_sage,shallots=t_shallots,pancetta=t_pancetta,roe=t_roe,chives=t_chives,horseradish=t_horseradish,crumbs=t_crumbs); ACCS=dict(currant=a_currant,chili=a_chili,seeds=a_seeds,oil=a_oil,garlic=a_garlic,pearls=a_pearls,capers=a_capers,hazel=a_hazel,pom=a_pom,bgarlic=a_bgarlic); SIDES=dict(asparagus=s_asparagus,carrots=s_carrots,mush=s_mush,tomato=s_tomato,citrus=s_citrus,kumquat=s_kumquat,cucumber=s_cucumber,lemon=s_lemon,potato=s_potato,fig=s_fig,radish=s_radish)
NOT=dict(pasta=('citrus','kumquat','cucumber'),risotto=('citrus','kumquat','cucumber'),salmon=('tomato',))
W8=dict(burrata='basil cress truffle smoke gold crumbs pancetta|oil seeds chili pom hazel|fig citrus asparagus radish',cauli='shallots crumbs sage cress thyme parm truffle gold smoke|capers hazel pom chili seeds garlic|carrots mush tomato lemon',ravioli='sage crumbs parm basil truffle gold pancetta thyme|hazel garlic chili oil seeds|mush tomato asparagus',
 chicken='sage shallots pancetta thyme truffle gold cress smoke|capers garlic currant chili|lemon potato carrots mush asparagus fig',lamb='shallots thyme gold truffle cress crumbs|pom bgarlic garlic currant chili|potato fig carrots asparagus mush',octopus='crumbs dill smoke cress gold|capers chili garlic oil|lemon potato citrus tomato',cod='roe chives cress smoke gold caviar|bgarlic chili seeds oil pearls|radish lemon cucumber mush asparagus',tuna='roe chives cress smoke gold caviar horseradish|capers bgarlic chili seeds oil pearls|radish cucumber citrus asparagus lemon',
 pasta='sage pancetta crumbs||',risotto='sage pancetta||',soup='sage pancetta chives horseradish|hazel|',beef='shallots horseradish|bgarlic|potato radish',scallops='pancetta roe chives|hazel|lemon',salmon='roe chives horseradish|capers|lemon radish',shrimp='roe||lemon',lobster='chives||lemon',duck='|hazel pom|fig')
W8={q:[p+'_'+n for p,l in zip('tas',v.split('|')) for n in l.split()] for q,v in W8.items()}
r=sc.render; ims=r.image_settings; r.resolution_percentage=pct; sc.cycles.samples=spp; W_,H_=int(1600*pct/100),int(1003*pct/100); nat=json.load(open(OUT+f'{m}.json')) if os.path.exists(OUT+f'{m}.json') else {}
CP=[x for x in sc.objects if x.name.startswith('cloth')]+list(P.values())
def crop_of(objs,shadow=True):
    p=np.concatenate([(lambda w:np.concatenate([w[::max(1,len(w)//400)],w[w.argmin(0)],w[w.argmax(0)],w[(w@np.array([[1,1,0],[1,-1,0],[-1,1,0],[-1,-1,0],[.7,-.7,-1],[-.7,.7,1]]).T).argmax(0)]]))(world(x)[0]) if x.type=='MESH' else np.zeros((0,3)) for x in objs]); bpy.context.view_layer.update(); M=cam.matrix_world.inverted(); c=[wcv(sc,cam,V(q)) for q in p[::max(1,len(p)//60000)]]; x=[q.x for q in c]; y=[q.y for q in c]; e=(.030,.075,.075,.035) if shadow else (.014,.014,.02,.02); b=(max(0,min(x)-e[0]),min(1,max(x)+e[1]),max(0,min(y)-e[2]),min(1,max(y)+e[3])); return (math.floor(b[0]*W_)/W_,math.ceil(b[1]*W_)/W_,math.floor(b[2]*H_)/H_,math.ceil(b[3]*H_)/H_)
def snap(name,objs,shadow=True,key=None):
    """beauty crop, then the same crop with everything else cut away"""
    b=crop_of(objs,shadow); fn=os.path.abspath(OUT+f'{m}.{name}'); t=time.time(); r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=b; ims.file_format='PNG'; ims.color_depth='16'; ims.color_mode='RGB'; r.filepath=fn+'.png'; bpy.ops.render.render(write_still=True); im=cv2.imread(fn+'.png',-1); t1=time.time()
    keep=set(objs); oth=[x for x in sc.objects if x.type=='MESH' and x not in keep]; [setattr(x,'is_holdout',True) for x in oth]; r.film_transparent=True; c=sc.cycles; old=c.samples; c.samples=max(24,spp+10); ims.color_mode='RGBA'; r.filepath=fn+'_a.png'; bpy.ops.render.render(write_still=True); c.samples=old; r.film_transparent=False; [setattr(x,'is_holdout',False) for x in oth]; r.use_border=False
    nat[name]=[round(b[0]*W_),round((1-b[3])*H_),im.shape[1],im.shape[0]]; json.dump(nat,open(OUT+f'{m}.json','w')); print('LAYER',m,name,nat[name],round(t1-t),round(time.time()-t1),flush=True)
want=lambda n:(ONLY is None or n in ONLY or n[:2] in ONLY) and not os.path.exists(OUT+f'{m}.{n}_a.png')
def full(name,plate='white'):
    for q,x in P.items(): x.hide_render=q!=plate
    for x in sc.objects: x.pass_index=4 if x in CP else 2 if x is o else 1
    fn=os.path.abspath(f'out/{m}.{name}.none.{plate}'); t=time.time(); sc.view_layers[0].use_pass_object_index=True; ims.media_type='MULTI_LAYER_IMAGE'; ims.file_format='OPEN_EXR_MULTILAYER'; ims.color_depth='16'; r.filepath=fn+'.exr'; bpy.ops.render.render(write_still=True); ims.media_type='IMAGE'; ims.file_format='PNG'; ims.color_mode='RGB'; ims.color_depth='16'; bpy.data.images['Render Result'].save_render(fn+'.png'); import OpenEXR
    pp=[q for q in OpenEXR.File(fn+'.exr').parts if 'Object Index' in q.name() or 'IndexOB' in q.name()]; im=np.asarray(list(pp[0].channels.values())[0].pixels); cv2.imwrite(fn+'_i.png',np.round(im).astype(np.uint8)); os.remove(fn+'.exr'); print('PLATE',m,name,plate,round(time.time()-t),flush=True); P['white'].hide_render=False; P['stone'].hide_render=True
if __name__=='__main__' and pct<50: # a quick look at where everything lands
    tn,an_,sn=[[n[2:] for n in W8[m] if n[0]==p] or [None] for p in 'tas']; print('built',m,flush=True)
    for i in range(int(os.environ.get('N0','0')),max(len(tn),len(an_),len(sn))):
        b4=set(sc.objects)
        for pre,n,D in(('t',tn[i%len(tn)],TOPS),('a',an_[i%len(an_)],ACCS),('s',sn[i%len(sn)],SIDES)):
            if n is None: continue
            try: D[n](T0.copy())
            except Exception as e: print('Error',m,n,repr(e)[:200],flush=True)
        shoot(f't/pv_{m}_{i}.png',pct,spp); [bpy.data.objects.remove(x) for x in list(sc.objects) if x not in b4]
    sys.exit()
def every():
    for pl in('white','stone'):
        if m in SAUCES and not os.path.exists(f'out/{m}.{k}.none.{pl}_i.png') and (ONLY is None or 'base' in ONLY): full(k,pl)
    for pre,D in(('t',TOPS),('a',ACCS),('s',SIDES if sd else {})):
        for n,f in D.items():
            nm=pre+'_'+n
            if (m in NEW8 and nm not in W8[m]) or (m not in NEW8 and nm not in W8.get(m,()) and n in('sage','shallots','pancetta','roe','chives','horseradish','crumbs','capers','hazel','pom','bgarlic','lemon','potato','fig','radish')) or n in NOT.get(m,()) or not want(nm): continue
            b4=set(sc.objects)
            try: f(T0.copy()); new_=[x for x in sc.objects if x not in b4]; snap(nm,new_)
            except Exception as e: print('Error',m,nm,repr(e)[:200],flush=True)
            [bpy.data.objects.remove(x) for x in list(sc.objects) if x not in b4]
if __name__=='__main__': every(); print('DONE layers',m,flush=True)
