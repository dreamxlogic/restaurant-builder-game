'''every plate in the game: mains, sauces, sides and garnishes'''
from stage import *; from beef import *; from veg import *; from pool import *
Z=.0002
def focus(cam,m): cam.data.dof.focus_distance=(V((.004,-.020,.021) if m=='scallops' else (.020,-.026,.020))-cam.location).length; cam.data.dof.aperture_fstop=5.0 if m=='scallops' else 6.5
def scallops():
    f=[put(scallop(.0232,.0186,.0172,3,.05),(-.0225,-.0045,Z),(.03,-.02,.35)),put(scallop(.0166,.0184,.0222,8,-.07),(.0185,-.0135,Z),(-.03,.04,2.2)),put(scallop(.0196,.0162,.0205,14,.06),(.0165,.0255,Z),(.0,.05,4.))]; D=put(scallop(.0202,.0162,.0238,21,.06),(-.0035,.0090,.060),(.50,.10,1.25)); settle([D],hmap(f),q=97.6); return f+[D],f
def beef(): O,_=fan(); return O,O
def sauce(m,k,all_,low):
    M=sauce_mat(k)
    if m=='scallops':
        if k=='butter': return thin(low,ZP,blob(-.001,-.006,.053,4,.13,1.05,.3),.0014,.0009,.0016,M,1)[0]
        if k=='jus': return thin(low,ZP,blob(.003,-.006,.047,12,.20,1.1,.1),.0011,.0009,.0016,M,1)[0]
        return puree(low,ZP,-.004,-.007,.046,.0040,M,5,(-.004,.006,.040,3.5,5.7,.0100),1.05,0.)[0]
    if k=='butter': return thin(low,ZP,blob(.004,-.013,.050,4,.17,1.3,-.35),.0013,.0008,.0016,M,1)[0]
    if k=='jus': glaze(all_); return thin(low,ZP,blob(.007,-.011,.050,9,.24,1.30,-.35),.0010,.0008,.0016,M,1)[0]
    return puree(low,ZP,.000,-.013,.044,.0042,M,5,(.004,.022,.050,3.75,5.05,.0100),1.25,-.4)[0]
def spears(m,T):
    L=[(.000,-.0500,.03,4,1.),(.008,-.0415,.09,7,2.),(.004,-.0458,.16,12,.4)] if m=='scallops' else [(.037,.0215,-.50,4,1.),(.043,.0275,-.36,7,2.),(.034,.0320,-.60,12,.4)]
    q=np.random.RandomState(3)
    for x,y,a,s,r in L: T=lay(spear(q.uniform(.080,.090),q.uniform(.0032,.0037),s),T,x,y,a,.04,r)
    return T
def carrots(m,T):
    L=[(.002,-.0510,.06,3),(.007,-.0385,3.02,8),(.004,-.0445,.30,5)] if m=='scallops' else [(.036,.0225,-.47,3),(.043,.0320,2.62,8),(.041,.0270,-.72,5)]
    q=np.random.RandomState(4)
    for x,y,a,s in L: T=lay(whole(q.uniform(.070,.082),q.uniform(.0050,.0062),s),T,x,y,a,.04,q.uniform(0,6.28))
    return T
def garnish(m,g,T,all_,pool):
    H=lambda n:np.maximum(T,hmap([o for o in sc.objects if o.name.startswith(n)]))
    if g=='citrus':
        for a,l,r,s in((.048,(-.052,.018),1.0,1),(.050,(.026,-.047),-2.75,2),(.044,(-.002,.052),.1,3)): c=put(supreme(a,.0190,.0094,s,.72),(l[0],l[1],.01),(0,0,r)); settle([c],T,q=99.5)
        tarragon(-.0035,-.0290,-2.55,T,3); tarragon(.0385,.007,.02,T,9,.022,7,.05); ovals(-.034,.022,T,4); ovals(.034,-.0445,H('fruit'),7,.0085,4); chives(scatter(9,.056,.068,0,0,5,T),T)
    elif g=='caviar':
        D=all_[-1]; c=D.matrix_world@V((0,-.001,.0238)); q=quenelle(.023); put(q,(c.x,c.y,.08),(.36,.16,.55)); settle([q],T,q=99,extra=.0014); W=world(q)[0]; tp=W[W[:,2].argmax()]; spoonful(tp[0]+.0016,tp[1]-.0012,H('quen'),150,.00080,.0030); spoonful(-.0205,-.0125,T,44,.00080,.0022,3); cress(-.027,.002,T,8,3,spread=.5); chives(scatter(16,.046,.068,0,0,5,T),T)
    elif g=='rosemary': T=spears(m,T); rosemary((-.020,.010),(.036,-.0205),T,1)
    elif g=='cress': T=carrots(m,T); cress(-.030,.012,T,3,6,.0062); cress(.004,-.004,T,11,5); cress(.038,-.022,T,21,3); chives(scatter(12,.046,.068,.004,-.004,5,T),T)
    elif g=='asparagus': T=spears(m,T); cress(*((-.0235,-.006) if m=='scallops' else (-.030,.012)),T,8,4,spread=.55)
    elif g=='carrots': T=carrots(m,T); cress(*((-.0235,-.006) if m=='scallops' else (-.030,.012)),T,9,4,spread=.55)
if __name__=='__main__': # python3 dishes.py pct spp main sauce garnish plate
    pct,spp,m,k,g,p=sys.argv[1:7]; P,cam=scene(); focus(cam,m); P['stone' if p=='white' else 'white'].hide_render=True; A,L=dict(scallops=scallops,beef=beef)[m](); o=sauce(m,k,A,L); T=hmap(A+[o]); print('sauce',round(time.time()-T0,1)); garnish(m,g,T,A,o)
    if m=='beef': flakes(A[3],10,1); flakes(A[5],16,2)
    print('built',round(time.time()-T0,1)); shoot('t/a.png',int(pct),int(spp))
