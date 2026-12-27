'''the six new dishes'''
import sys
from dishes import *; from sea import *; from duck import *; from bowl import *
def rz(a): return Matrix.Rotation(a,3,'Z')
def salmon():
    o=put(fillet(),(.0135,.0035,.030),(.02,.01,-.62)); W=world(o)[0]; o.location.z-=W[:,2].min()-Z-.0008; bpy.context.view_layer.update(); return [o],[o]
def group(o): return [o]+list(o.children)
def shrimps():
    """four round a crescent, each face up to the light, tails lifted, just touching"""
    O=[]; q=np.random.RandomState(4); R=.0350; C=(.0045,.0125); B=[]
    for i,(ph,az,s,tl) in enumerate(((2.72,1.45,.82,.40),(3.52,2.05,.88,.46),(4.32,2.75,.84,.42),(5.12,3.45,.88,.48),(5.95,4.15,.83,.40))):
        o=shrimp(s,31+i*7,4.75+q.uniform(-.25,.2)); x,y=C[0]+R*math.cos(ph),C[1]+R*.92*math.sin(ph); o.matrix_world=(Matrix.Translation((x,y,.03))@Matrix.Rotation(tl,4,'X')@Matrix.Rotation(q.uniform(-.12,.12),4,'Y')@Matrix.Rotation(az,4,'Z')); bpy.context.view_layer.update(); W=np.concatenate([world(b)[0] for b in group(o)]); o.location.z-=np.percentile(W[:,2],.4)-Z; bpy.context.view_layer.update(); O.append(o); W=np.concatenate([world(b)[0] for b in group(o)]); B.append((W[:,:2].min(0).round(4),W[:,:2].max(0).round(4)))
    print(B); return O,O
def amber(): return cream('orange',('#9c560f','#b36a16','#c98327'),'#d28a22',('#6b2f08',1500,.5,.74),2600.,'#eeb050',(1,.55,.15),(.08,.18),.7,.0016)
def dots(L,T,k='jus'):
    """beads of sauce, held in a dome by their own surface tension"""
    M=sauce_mat(k) if k!='oil' else oil_mat(); O=[]
    for i,(x,y,r) in enumerate(L): n,m=60,22; a=np.linspace(0,2*np.pi,n,endpoint=False)[:,None]*np.ones((1,m)); t=np.linspace(1.06,0,m)[None]*np.ones((n,1)); h=min(.0011,r*.42)*np.where(t<=1,np.sqrt(np.clip(1-t**2,0,1))**.9,-(t-1)*4); R=r*(1+.05*n3(np.dstack([np.cos(a),np.sin(a),0*a]),1.4,i+3)); O.append(mesh('dot',np.dstack([x+t*R*np.cos(a),y+t*R*np.sin(a),bed(T,x,y,1)*0+ZP+h]),grid(n,m,True),M,dict(th=np.clip(h,0,1))))
    return O
def crescent(cx,cy,R,wd,a0,a1,seed):
    x,y=GX-cx,GY-cy; r=np.hypot(x,y); a=np.arctan2(y,x)%(2*np.pi); u=((a-a0)%(2*np.pi))/((a1-a0)%(2*np.pi)); n=n3(np.dstack([np.cos(a)*2,np.sin(a)*2,0*a]),1.,seed); w=wd*np.clip(4*u*(1-u),0,1)**.55*(1+.16*n); w=np.where(u<=1,w,0); return np.where((u<=1),w-np.abs(r-R*(1+.03*n)),-1)
def sauce2(m,k,all_,low):
    S=lambda:cream('saffron',('#dd9a18','#e8ac2a','#f0bf48'),'#e6a21a',('#a8320a',1700,.85,.745)) if k=='saffron' else sauce_mat(k)
    if m=='salmon':
        if k=='butter': return thin(low,ZP,blob(-.013,-.008,.041,7,.10,1.05,.4),.0015,.0009,.0016,S(),2,-1.)[0]
        return puree(low,ZP,-.013,-.009,.0385,.0034,S(),7,(-.016,.004,.030,3.7,5.3,.0095),1.04,.3,.7)[0]
    if m=='shrimp':
        sd=crescent(.0045,.0125,.0385,.0195,2.30,6.38,3); H=dict(saffron=.0021,pea=.0026,butter=.0016)[k]; return thin(low,ZP,sd,H,.0010,.0018,S(),3)[0]
    if m=='pasta':
        M=cream('tomatos',('#86180a','#a3260e','#bd421c'),'#bb3a12',('#5a1204',900,.6,.66),3000.,'#f2a070',(1,.22,.10),(.16,.36),.45,.0014,.55) if k=='tomato' else cream('pestos',('#4c5510','#636b1e','#828438'),'#8f8c30',('#2c3a0a',460,.95,.56),2400.,'#dfd880',(.8,1,.22),(.16,.42),.5,.0010,1.3); return thin(low,ZP,blob(.002,-.002,.0365,13,.24,1.05,.4),.0014,.0013,.0017,M,3,.0040)[0]
    if m=='duck':
        if k=='orange': return thin(low,ZP,blob(-.004,-.007,.050,21,.26,1.10,.2),.0011,.0008,.0016,amber(),5,.0032)[0]
        if k=='jus': return thin(low,ZP,blob(-.002,-.009,.048,9,.22,1.15,-.2),.0010,.0008,.0016,sauce_mat('jus'),1)[0]
        return puree(low,ZP,-.006,-.010,.044,.0038,sauce_mat('carrot'),5,(-.002,.012,.046,3.6,5.2,.0100),1.1,-.25)[0]
def soil(n,cx,cy,sx,sy,T,seed):
    q=np.random.RandomState(seed); pts=[p for p in around(n,cx,cy,sx,sy,seed) if max(abs(p[0]),abs(p[1]))<.071]; P_=np.array([(x,y,bed(T,x,y,1)) for x,y in pts]); s_=q.uniform(.00018,.00062,len(P_))**1.; P_[:,2]+=s_*.3; return many('soil',CB,P_,frames(np.tile([0,0,1.],(len(P_),1)),q,1.),s_,PEP)
def garnish2(m,g,T,all_,pool):
    H=lambda n:np.maximum(T,hmap([o for o in sc.objects if o.name.startswith(n)]))
    if m=='salmon':
        o=all_[0]; c=o.matrix_world@V((.004,.001,.0085))
        if g=='caviar':
            q=quenelle(.031,5); put(q,(c.x-.001,c.y+.002,.06),(.02,.10,.95)); settle([q],T,q=98.5,extra=.0010); W=world(q)[0]; tp=W[W[:,2].argmax()]; spoonful(tp[0]+.0014,tp[1]+.0022,H('quen'),230,.00082,.0026,4,(math.cos(.95),math.sin(.95),2.1)); Q=H('quen')
            for x,y,a,s,l,h in((-.030,-.012,2.4,3,.017,.2),(-.020,-.026,-.4,5,.019,.15),(-.040,.004,1.1,8,.013,.2),(c.x+.012,c.y-.009,-1.3,11,.016,.8),(c.x+.020,c.y-.010,.4,14,.013,.5),(c.x-.017,c.y+.012,1.9,17,.017,1.0)): dill(x,y,a,Q,s,l,h)
        elif g=='dill':
            P_=[(c.x+a,c.y+b) for a,b in((-.004,.001),(.001,.004),(.003,-.002),(-.001,-.004),(.007,.001),(-.008,.004),(.004,.006),(.0005,.0005),(-.004,.006),(.0085,-.004),(-.0065,-.001),(.002,.001),(.005,.003))]+[(-.012,-.028),(-.022,-.020),(.004,-.031),(-.034,-.004),(.047,-.004),(.040,.020)]
            cucumber(P_,T,3,.0026); Q=H('dice'); [dill(x,y,a,Q,s,l,h) for x,y,a,s,l,h in((c.x-.002,c.y+.001,.7,3,.019,.9),(c.x+.004,c.y-.002,-.9,5,.016,.7),(-.027,-.012,2.6,8,.015,.2),(-.014,-.030,.1,11,.013,.2))]; chives(scatter(5,.050,.066,0,0,15,T),T)
        elif g=='asparagus':
            for x,y,a,s,r in((.012,-.0385,-.40,4,1.),(.004,-.0455,-.28,7,2.),(.020,-.0445,-.34,12,.4)): T=lay(spear(.082,.0034,s),T,x,y,a,.04,r)
            [dill(x,y,a,T,s,l,h) for x,y,a,s,l,h in((c.x-.004,c.y+.001,.7,3,.019,.7),(c.x+.010,c.y-.004,-.6,5,.016,.5))]
        elif g=='carrots':
            for x,y,a,s in((.010,-.0400,-.36,3),(.002,-.0475,2.72,8),(.022,-.0460,-.24,5)): T=lay(whole(.074,.0054,s),T,x,y,a,.04,s*1.)
            [dill(x,y,a,T,s,l,h) for x,y,a,s,l,h in((c.x-.004,c.y+.001,.7,3,.019,.7),(c.x+.010,c.y-.004,-.6,5,.016,.5))]
    if m=='pasta':
        z=lambda x,y:bed(T,x,y,3)
        if g=='basil':
            for x,y,s,r,ro in ((-.0400,-.0150,3,.0100,(.55,.25,.4)),(.0350,.0165,6,.0098,(.30,-.35,2.)),(.0205,-.0385,9,.0104,(.42,-.12,1.1)),(-.0170,-.0400,14,.0092,(.35,.30,4.))): tomato(x,y,T,s,r,ro)
            G_=H('tomato'); basil(-.0050,.0020,-.60,G_,3,.022,99.7,.55,-.9); basil(.0010,.0050,.9,G_,7,.018,99.,.8,-1.2); basil(-.0010,.0040,2.5,G_,12,.016,99.,.9,-1.1); basil(-.0330,-.0330,3.6,G_,17,.015,90.); soil(9,-.038,-.024,.010,.009,T,8); soil(9,.034,-.028,.010,.008,T,9); dots(((.0420,-.0180,.0026),(.0465,-.0105,.0016),(-.0440,.0110,.0021)),T,'oil'); chives(scatter(5,.048,.062,0,-.004,25,T),T)
        elif g=='parm':
            for i,(x,y,s) in enumerate(((-.0030,.0020,.0105),(.0055,.0065,.0095),(.0010,-.0040,.0088),(-.0290,-.0270,.0092),(.0270,-.0290,.0100),(.0360,.0060,.0085))): shaving(x,y,H('parm') if i else T,i*3+4,s)
            G_=H('parm'); cress(-.0010,.0030,G_,8,4,.0062,None,.55); cress(.0060,.0010,G_,15,3,.0056,None,.5); soil(26,-.036,-.022,.009,.009,T,8); soil(22,.036,-.024,.009,.008,T,9); dots(((-.0420,-.0060,.0024),(.0420,-.0165,.0027),(-.0170,-.0405,.0019)),T,'oil')
    if m=='risotto':
        if g=='mush':
            _,H_=mushrooms(((-.0190,.0040,.0100,'s'),(-.0045,.0135,.0098,'s'),(.0110,.0085,.0082,'w'),(.0180,-.0050,.0100,'s'),(-.0080,-.0095,.0104,'s'),(.0055,-.0140,.0094,'s'),(-.0030,.0020,.0100,'s'),(-.0215,-.0115,.0076,'w'),(.0230,.0095,.0084,'s')),T,7); thyme(-.013,.004,.35,H_,3,.031,.14); thyme(.018,-.024,2.6,T,8,.022); chives(scatter(16,.006,.034,-.002,.001,9,None),T,4); soil(40,-.002,0,.022,.018,T,5)
        elif g=='parm':
            for i,(x,y,s) in enumerate(((-.0060,.0040,.0112),(.0065,-.0030,.0106),(-.0030,-.0090,.0096),(.0110,.0080,.0092),(-.0170,-.0040,.0090),(.0180,-.0140,.0084))): shaving(x,y,H('parm') if i else T,i*3+5,s)
            G_=H('parm'); cress(-.0020,.0,G_,8,5,.0064,None,.7); cress(.0110,-.0060,G_,15,3,.0058,None,.55); soil(110,-.002,0,.022,.018,T,5); dots(((-.0240,-.0210,.0021),(.0200,-.0250,.0017),(.0260,.0050,.0019)),T,'oil')
    if m=='soup':
        z=.0098
        if g=='seeds':
            [pepita(x,y,T,i*3+2) for i,(x,y) in enumerate(((.0085,.0255),(-.0075,.0130),(.0100,.0060),(-.0085,-.0080),(.0075,-.0170),(-.0060,-.0270),(.0320,.0130)))]; Q_=H('pepita'); thyme(-.0085,.0300,-1.18,Q_,3,.046,.05); thyme(.0070,.0060,-2.05,Q_,8,.034,.05); soil(26,0,-.004,.026,.026,T,8); oils(((-.0330,.0180,.0021),(-.0365,.0120,.0012),(.0350,-.0170,.0024),(.0310,-.0225,.0014),(.0010,-.0400,.0020),(-.0150,-.0385,.0013)),z)
        elif g=='croutons':
            [crouton(x,y,H('crouton') if i else T,i*3+2,s) for i,(x,y,s) in enumerate(((-.0060,.0060,.0052),(.0065,.0025,.0050),(-.0010,-.0070,.0054),(.0100,-.0095,.0044),(-.0140,-.0040,.0046),(.0010,.0025,.0048)))]; G_=H('crouton'); chives(scatter(20,.004,.040,0,-.002,9,None),G_,4); soil(30,0,-.004,.026,.026,T,8); oils(((-.0300,.0200,.0023),(-.0335,.0140,.0013),(.0330,-.0150,.0025),(.0290,-.0210,.0015),(-.0220,-.0290,.0022),(-.0170,-.0330,.0012)),z)
    if m=='duck':
        if g=='kumquat':
            [currant(x,y,T,i+2,.0029+.0002*(i%3)) for i,(x,y) in enumerate(((-.0400,-.0170),(-.0370,-.0205),(-.0165,-.0370),(.0330,-.0300),(.0100,.0360),(.0415,.0125)))]
            K_=[kumquat(x,y,T,s,r) for x,y,s,r in((-.0290,-.0290,3,.0082),(.0135,-.0350,5,.0078),(.0300,.0205,8,.0076))]+[kumquat(-.0125,-.0035,T,11,.0080)]; G_=np.maximum(T,hmap(K_)); basil(.0060,.0085,2.5,G_,3,.020); basil(-.0060,-.0350,.55,G_,7,.024,90.,.5,-.9); basil(-.0020,-.0360,1.35,G_,9,.017,90.,.6,-.9)
            soil(90,-.047,-.012,.006,.010,T,3); soil(70,.030,-.022,.010,.007,T,5); soil(60,.0,.0,.034,.030,T,8); dots(((.0260,-.0415,.0030),(-.0215,.0385,.0024),(-.0480,-.0040,.0017),(.0440,.0060,.0014)),T); chives(((.020,-.030),(-.034,-.012),(.012,.036)),T,3)
        elif g=='mush':
            O_,H_=mushrooms(((-.0310,-.0280,.0082,'w'),(-.0160,-.0350,.0102,'s'),(.0000,-.0330,.0096,'s'),(-.0410,-.0215,.0094,'s'),(.0150,-.0330,.0104,'s'),(-.0245,-.0390,.0082,'s'),(.0275,-.0275,.0072,'w'),(.0085,-.0410,.0078,'s')),T,3); thyme(-.024,.006,-.22,T,3,.036); thyme(.022,-.040,.5,H_,8,.024); soil(60,-.01,-.02,.030,.016,T,8)
        elif g=='asparagus':
            for x,y,a,s,r in((-.010,-.0400,-.10,4,1.),(-.002,-.0470,-.02,7,2.),(-.006,-.0435,.05,12,.4)): T=lay(spear(.084,.0034,s),T,x,y,a,.04,r)
            thyme(-.024,.006,-.22,T,3,.036)
        elif g=='carrots':
            for x,y,a,s in((-.008,-.0400,-.08,3),(-.003,-.0480,2.95,8),(-.006,-.0440,.14,5)): T=lay(whole(.076,.0055,s),T,x,y,a,.04,s*1.)
            thyme(-.024,.006,-.22,T,3,.036)
    if m=='shrimp':
        pos=[np.array(o.matrix_world.translation)[:2] for o in all_]
        if g=='chili':
            pts=[]; [pts.extend(around(6,p[0],p[1]-.003,.0062,.0052,i+3)) for i,p in enumerate(pos)]; sprinkle(pts+around(9,.004,-.034,.020,.004,40),T,CHI,.00055,.00105,3)
            for i,(x,y) in enumerate(((-.0190,-.0215),(.0075,-.0345),(.0300,-.0215),(-.0400,-.0060))): garlic(x,y,T,i+2,.0038+.0004*(i%3))
            for i,(x,y,a) in enumerate(((-.0420,.0110,2.6),(-.0330,-.0170,3.7),(-.0060,-.0300,4.4),(.0200,-.0270,5.2),(.0110,-.0130,1.0),(.0410,-.0040,.2),(-.0150,-.0010,1.6))): cilantro(x,y,a,T,i*3+2,.0070+.0006*(i%3))
        elif g=='citrus':
            for a,l,r,s in((.042,(.006,.0195),.15,1),(.040,(-.040,-.0300),-.75,2)): c=put(supreme(a,.0165,.0086,s,.72),(l[0],l[1],.02),(0,0,r)); settle([c],T,q=99.3)
            F=H('fruit'); ovals(.004,.0190,F,4,.0078); tarragon(.018,-.028,.55,T,3,.024,8); cress(-.030,-.002,T,5,3,.0055,None,.6); cress(.012,-.020,T,9,3,.0055,None,.6); chives(scatter(9,.050,.066,0,0,5,T),T)
        elif g in('asparagus','carrots'):
            L=((.012,.0300,.10,4),(.004,.0365,.20,7),(.010,.0330,.15,12)); 
            for x,y,a,s in L: T=lay(spear(.080,.0034,s) if g=='asparagus' else whole(.072,.0054,s),T,x,y,a,.04,s*.7)
            [cilantro(x,y,a,T,s,.0068) for x,y,a,s in((-.0370,-.0165,3.7,5),(-.0090,-.0330,4.4,8),(.0195,-.0285,5.2,11))]
def duck():
    o=leg(); o.matrix_world=Matrix.Translation((-.006,.004,.05))@Matrix.Rotation(-.40,4,'Z')@Matrix.Rotation(-.16,4,'X')@Matrix.Rotation(.02,4,'Y'); bpy.context.view_layer.update(); W=np.concatenate([world(b)[0] for b in group(o)]); o.location.z-=np.percentile(W[:,2],.5)-Z; bpy.context.view_layer.update(); return [o],[o]
M2=dict(duck=duck,salmon=salmon,shrimp=shrimps)
def build(m,k,P):
    """food, sauce and the height map everything else lands on"""
    if m=='soup':
        for n_,M in(('white',porcelain()),('stone',stoneware())): bpy.data.objects.remove(P[n_]); P[n_]=soupbowl(M)
        return [],None
    if m=='pasta': o=nest(k); A=[o]; return A,sauce2(m,k,A,A)
    if m=='risotto': o,s=risotto(k); return [o],s
    A,L=M2[m](); return A,(sauce2(m,k,A,L) if k!='none' else None)
def top_of(A,o): return hmap(A+[x for q in A for x in q.children]+([o] if o else []))
FOC=dict(salmon=(.008,-.014,.018),shrimp=(.0,-.018,.012),duck=(-.004,-.016,.020),pasta=(.0,-.018,.026),risotto=(.0,-.012,.012),soup=(.0,-.010,.014)); FST=dict(salmon=6.,shrimp=6.5,duck=6.,pasta=5.6,risotto=6.,soup=6.5)
def focus2(cam,m): cam.data.dof.focus_distance=(V(FOC[m])-cam.location).length; cam.data.dof.aperture_fstop=FST[m]
if __name__=='__main__':
    pct,spp,m,k,g,p=sys.argv[1:7]; P,cam=scene(); focus2(cam,m); A,o=build(m,k,P)
    if m=='soup': o=soup(k,g)
    P['stone' if p=='white' else 'white'].hide_render=True; T=top_of(A,o); garnish2(m,g,T,A,o); print('built',round(time.time()-T0,1)); shoot('t/a.png',int(pct),int(spp))
