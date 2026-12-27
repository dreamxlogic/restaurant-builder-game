'''three ways to cook each main. the shape stays, the surface changes: python3 cook.py main pct spp'''
import layers as L
from layers import *
class Wm(Mt): # an existing material, opened up again
    def __init__(s,m): s.m=m; s.t=m.node_tree; s.b=[n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'][0]
def over_col(mat,attr,col,bl='MIX',rough=None,coat=None,sss=None):
    """lay a new colour over a material wherever attr says so"""
    w=Wm(mat); b=w.b.inputs['Base Color']; src=b.links[0].from_socket if b.links else tuple(b.default_value); f=w.at(attr); c=col(w) if callable(col) else hx(col); w.set('Base Color',w.mix(f,src,c,bl))
    for nm,v in(('Roughness',rough),('Coat Weight',coat),('Subsurface Weight',sss)):
        if v is None: continue
        i=w.b.inputs[nm]; s_=i.links[0].from_socket if i.links else i.default_value; w.set(nm,w.ma('ADD',w.ma('MULTIPLY',s_,w.ma('SUBTRACT',1,f)),w.ma('MULTIPLY',f,v)))
CHAR=lambda w:w.ramp(w.noise(520,6,.68),[(.30,'#0e0704'),(.50,'#2e160a'),(.68,'#5e3214'),(.84,'#93602c')])
GOLD=lambda w:w.ramp(w.noise(420,6,.66),[(.28,'#6b3410'),(.48,'#9a5a1e'),(.66,'#c08536'),(.84,'#ddb062')])
def loc(o_): n=len(o_.data.vertices); v=np.zeros(n*3,np.float32); o_.data.vertices.foreach_get('co',v); return v.reshape(-1,3).astype(float)
_SG={}
def sg(o_):
    # some sculpts were built inside out; find out so 'facing up' really means up
    if o_.name not in _SG:
        me=o_.data; me.calc_loop_triangles(); n=len(me.loop_triangles); t=np.zeros(n*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3); v=loc(o_); v=v-v.mean(0); _SG[o_.name]=1. if np.einsum('ij,ij->i',v[t[:,0]],np.cross(v[t[:,1]],v[t[:,2]])).sum()>=0 else -1.
    return _SG[o_.name]
def nup(o_): return world(o_)[1][:,2]*sg(o_)
A,o,m=L.A,L.o,L.m; big=[x for x in A]; mats={}
def attr0(names):
    for x in L.MAIN|({o} if m in('soup','risotto') else set()):
        for n in names: wr(x,n,np.zeros(len(x.data.vertices)))
attr0(['ck','ch','mb'])
def grill(o_,ang,gap=.0085,w_=.0014,seed=2):
    W,N=world(o_); u=W[:,0]*math.cos(ang)+W[:,1]*math.sin(ang)+.0006*n3(W,120,seed); d=np.abs((u/gap)%1.-.5)*gap; return ss(w_+.0009*n3(W,190,seed+1)-(gap/2-d)*0-np.abs(d-0),-.0005,.0006)*ss(N[:,2]*sg(o_),.05,.55)
def V_(): # name -> settings
    if m=='scallops':
        S={x.name:(rd(x,'sear'),rd(x,'gold'),rd(x,'hh')) for x in A}
        def go(k):
            for x in A:
                s,g,h=S[x.name]; N=nup(x)
                if k=='gentle': wr(x,'sear',s*0); wr(x,'gold',np.clip(g*.0+s*.34*ss(n3(loc(x),130,3),-.4,.5),0,1))
                elif k=='classic': wr(x,'sear',s*.86); wr(x,'hh',h*.55+.62); wr(x,'gold',g)
                for c in x.children: c.hide_render=(k=='gentle' and c.name.startswith(('husk','crumb')))
        return go,('gentle','classic')
    if m in('beef','wagyu'):
        over_col(BF,'ck','#8e1f1c','MIX'); over_col(BF,'ch','#7d5a48','MIX'); over_col(BF,'mb',lambda w:w.ramp(w.noise(300,4,.6),[(.3,'#e9cdb8'),(.7,'#f7e8d8')]),'MIX',rough=.26)
        S={x.name:(rd(x,'edge'),rd(x,'crust')) for x in A}
        def go(k):
            for x in A:
                e,c=S[x.name]; p=loc(x); q=1-c; dp=ss(e,.0012,.0060)
                wr(x,'edge',e*(2.6 if k=='gentle' else .30 if k=='hard' else 1)); wr(x,'ck',q*(ss(e,.0008,.0030)*.52 if k=='gentle' else 0*e)); wr(x,'ch',q*(.62+.16*n3(p,60,3)) if k=='hard' else 0*e)
                if m=='wagyu':
                    s_=np.array([1,1,.25]); pp=p*s_; w1=pp+.0032*np.stack([n3(pp,70,5),n3(pp,70,6),0*e],-1); r1=np.abs(n3(w1,105,21)); r2=np.abs(n3(w1+.02,210,22)); r3=np.abs(n3(w1+.05,420,23)); am=ss(n3(p,70,24),-.7,.2); mb=np.clip(np.exp(-(r1/.075)**2)*.95+np.exp(-(r2/.095)**2)*.80*am+np.exp(-(r3/.12)**2)*.50*am,0,1); wr(x,'mb',q*mb*ss(e,.0003,.0012)*(.86 if k!='hard' else .55)*(0 if x is A[0] else 1))
        return go,(('gentle','classic','hard') if m=='wagyu' else ('gentle','hard'))
    if m=='duck':
        x=A[0]; b,pa=rd(x,'brown'),rd(x,'pale')
        def go(k): 
            if k=='gentle': wr(x,'brown',np.clip(b*.52-.10,0,1)); wr(x,'pale',np.clip(pa+.28,0,1))
            else: wr(x,'brown',np.clip(b*.95+.30,0,1)); wr(x,'pale',pa*.3)
        return go,('gentle','hard')
    if m=='salmon':
        x=A[0]; over_col(SAL,'ck','#b04a12','MULTIPLY',rough=.16,coat=1.); over_col(SAL,'ch',lambda w:w.ramp(w.noise(420,6,.70),[(.30,'#120805'),(.46,'#3a1a0a'),(.60,'#8a4a1c'),(.78,'#d09048')]),'MIX',rough=.40,coat=.35,sss=.2); p=loc(x); N=nup(x); W=world(x)[0]
        def go(k):
            wr(x,'ck',(.74+.24*n3(p,70,4)+.20*ss(-N,-.3,.5)) if k=='classic' else 0*N+.10); wr(x,'ch',0*N if k=='classic' else np.clip(ss(fbm(p,120,5,6,.62)+.62*ss(N,.25,.9)-.30*ss(-N,-.2,.4),.10,.62)*.95,0,1)*ss(N,-.25,.35))
        return go,('classic','hard')
    if m in('shrimp','lobster'):
        mt=SHR if m=='shrimp' else LOB; over_col(mt,'ck',GOLD,'MIX',rough=.34,sss=.45); over_col(mt,'ch',CHAR,'MIX',rough=.42,coat=.3,sss=.1); X=[x for x in A]
        def go(k):
            for i,x in enumerate(X):
                p=loc(x); N=nup(x); sh=rd(x,'shell'); g=np.clip(ss(fbm(p,130 if m=='shrimp' else 90,5,7+i,.62)+.34*ss(N,-.35,.75),-.06,.46),0,1)*(1-sh*.6)
                wr(x,'ck',g*(.98 if k=='classic' else .86)); wr(x,'ch',0*g if k=='classic' else np.clip(grill(x,.9,.0105 if m=='lobster' else .0082,.0017 if m=='lobster' else .0012)*.95+.35*g*ss(n3(p,60,3),.1,.5),0,1))
        return go,('classic','hard')
    if m=='pasta':
        x=A[0]; mt=x.data.materials[0]; s=rd(x,'sauce'); over_col(mt,'ch',lambda w:w.ramp(w.noise(330,6,.68),[(.30,'#3a1806'),(.48,'#7a3e10'),(.66,'#b87a2a'),(.84,'#dcae5c')]),'MIX',rough=.42,coat=.25,sss=.3); W=world(x)[0]
        def go(k): wr(x,'sauce',np.clip(s+(.52 if k=='classic' else 0),0,1.2)); wr(x,'ch',0*s if k=='classic' else np.clip(ss(fbm(W*[1,1,.6],85,4,4,.6)+.55*ss(W[:,2],.012,.040)-.08,.10,.60),0,1)*.9)
        return go,('classic','hard')
    if m=='risotto':
        x=A[0]; mt=x.data.materials[0]; over_col(mt,'ch',GOLD,'MIX',rough=.40,coat=.35); W=world(x)[0]; z0=o.location.z
        def go(k): o.location.z=z0+(.0011 if k=='gentle' else -.0006); wr(x,'ch',0*W[:,0] if k=='gentle' else np.clip(ss(fbm(W,70,4,4,.6)+.35*n3(W,420,9)+.16,-.05,.50),0,1)*.88)
        return go,('gentle','hard')
    if m=='soup':
        mt=o.data.materials[0]; over_col(mt,'ck','#fff3dc','MIX'); over_col(mt,'mb',lambda w:hx('#a8683a'),'MULTIPLY'); over_col(mt,'ch',lambda w:hx('#2a1206'),'MIX'); W=world(o)[0]; ed_=1-ss(np.hypot(W[:,0],W[:,1]),.040,.049)
        def go(k):
            fr=ss(n3(W,330,5)+.5*n3(W,700,6),.05,.6); wr(o,'ck',np.clip(.20+.10*n3(W,46,5)+.05*n3(W,170,6),0,1) if k=='gentle' else 0*fr); wr(o,'mb',0*fr if k=='gentle' else .62+.25*n3(W,40,7)); wr(o,'ch',0*fr if k=='gentle' else ss(n3(W,620,8)+.4*n3(W,150,9),.62,.82)*.8)
        return go,('gentle','hard')
    if m=='burrata':
        x=A[0]; over_col(BUR,'ck',lambda w:w.ramp(w.noise(70,5,.6),[(.3,'#8a4e10'),(.55,'#b67a22'),(.8,'#d2a248')]),'MIX',rough=.34,coat=.5,sss=.12); over_col(BUR,'ch',CHAR,'MIX',rough=.42,coat=.3,sss=.1); p=loc(x); N=nup(x); cu=rd(x,'curd')
        def go(k): wr(x,'ck',np.clip(.62+.30*n3(p,60,4)+.25*ss(N,-.2,.9),0,.95)*(1-cu) if k=='classic' else np.clip(ss(fbm(p,100,5,6,.6)+.5*ss(N,.0,.9)-.25,.0,.5),0,1)*.85*(1-.4*cu)*ss(N,-.1,.4)); wr(x,'ch',0*N if k=='classic' else np.clip(ss(fbm(p,150,5,9,.66)+.55*ss(N,.3,1.)-.36,.05,.40),0,1)*ss(N,.0,.5)*.95)
        return go,('classic','hard')
    if m=='cauli':
        X=[x for x in A]; S={x.name:rd(x,'toast') for x in X}; over_col(CAU,'ch',lambda w:w.ramp(w.noise(520,6,.68),[(.30,'#080403'),(.52,'#1a0c06'),(.70,'#3a1e0e'),(.86,'#6a4020')]),'MIX',rough=.55,coat=.05,sss=.0)
        def go(k):
            for i,x in enumerate(X): t=S[x.name]; wr(x,'toast',np.clip(t*.30-.02,0,1) if k=='gentle' else np.clip(t*.80+.08,0,1.1)); wr(x,'ch',0*t if k=='gentle' else np.clip(grill(x,1.15,.0098,.0017)*(1.3 if i==0 else .6)*(.80+.25*n3(loc(x),150,3)),0,1))
        return go,('gentle','hard')
    if m=='ravioli':
        X=[x for x in A]; over_col(RAV,'ck',GOLD,'MIX',rough=.36,sss=.35); over_col(RAV,'ch',lambda w:w.ramp(w.noise(520,6,.7),[(.30,'#7a3a0c'),(.50,'#a86420'),(.68,'#c98c3c'),(.84,'#e0b468')]),'MIX',rough=.44,coat=.3,sss=.2)
        def go(k):
            for i,x in enumerate(X): p=loc(x); hm=rd(x,'hump'); ri=rd(x,'rim'); g=ss(fbm(p,120,5,5+i,.62)+.55*hm-.22,.0,.42); wr(x,'ck',g*.90 if k=='classic' else 0*g); wr(x,'ch',0*g if k=='classic' else np.clip(.62+.30*fbm(p,150,5,9+i,.66)+.35*ri+.12*g,0,1))
        return go,('classic','hard')
    if os.path.exists('cook8.py'): env=dict(globals()); exec(open('cook8.py').read(),env); return env['V8']()
def run():
    objs=list(L.MAIN) if m!='soup' else [o]
    if m=='risotto': objs=objs+[o]
    ks=SAUCES[m] if m in('pasta','risotto','soup') else (k,)
    for kk in ks:
        if kk!=L.k: # another sauce changes the food itself here, so build it again
            for x in list(FOOD): 
                if x.type=='MESH' and x not in P.values() and not x.name.startswith('cloth'): bpy.data.objects.remove(x)
            for q in list(P): 
                if m!='soup': break
            A,o=make(kk); L.A,L.o,L.k=A,o,kk; L.MAIN=set(x for q in A for x in [q]+list(q.children)); FOOD=set(sc.objects); attr0(['ck','ch','mb']); objs=[o] if m=='soup' else list(L.MAIN)+([o] if m=='risotto' else [])
        for pl in('white','stone'):
            if m in SAUCES and not os.path.exists(f'out/{m}.{kk}.none.{pl}_i.png'): L.k=kk; full(kk,pl)
        go,names=V_(); suf='' if len(ks)==1 else '.'+kk
        for n in names:
            nm='c_'+n+suf
            if os.path.exists(OUT+f'{m}.{nm}_a.png'): continue
            go(n); bpy.context.view_layer.update(); snap(nm,objs,False)
    if m=='lobster' or m in L.NEW8: attr0(['ck','ch','mb']) # back to plain poached before the plain plates
    for kk in SAUCES.get(m,()): # sauces that only change the plate
        for pl in('white','stone'):
            if not os.path.exists(f'out/{m}.{kk}.none.{pl}_i.png'):
                [bpy.data.objects.remove(x) for x in [L.o]]; L.o=sauce3(kk,L.A); L.o.pass_index=2; o=L.o
                for q in('white','stone'):
                    if not os.path.exists(f'out/{m}.{kk}.none.{q}_i.png'): full(kk,q)
if __name__=='__main__': run()
