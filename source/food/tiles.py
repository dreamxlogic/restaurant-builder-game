'''sharp close-ups for the ingredient buttons: python3 tiles.py scallops|beef'''
import sys; from dishes import *
os.makedirs('tiles',exist_ok=True); m=sys.argv[1]; P,cam=scene(); focus(cam,m); A,L=dict(scallops=scallops,beef=beef)[m]()
J=dict(scallops=[('m_scallops','butter','citrus','white',(.44,.52,.62)),('p_white','butter','citrus','white',(.36,.47,.98)),('p_charcoal','butter','citrus','stone',(.36,.47,.98)),('f_citrus','butter','citrus','white',(.49,.21,.34)),('f_caviar','butter','caviar','white',(.425,.86,.30)),('s_lemon','butter','none','white',(.36,.30,.42)),('d_asparagus','butter','asparagus','white',(.42,.20,.44)),('d_carrots','butter','carrots','white',(.42,.20,.44)),('s_pea','pea','none','white',(.33,.33,.42)),('s_carrot','carrot','none','white',(.33,.33,.42))],beef=[('m_beef','jus','rosemary','white',(.47,.50,.66)),('f_rosemary','jus','rosemary','white',(.45,.74,.34)),('f_cress','jus','cress','white',(.33,.74,.42)),('s_jus','jus','none','white',(.27,.27,.42))])[m]
cur=None; sets={}
for n,k,g,p,(cx,cy,h) in J:
    if os.path.exists(f'tiles/{n}.png'): continue
    if k!=cur:
        if cur: bpy.data.objects.remove(so)
        for s in sets.values(): [bpy.data.objects.remove(x) for x in s if x.name in bpy.data.objects]
        sets={}; so=sauce(m,k,A,L); T=hmap(A+[so]); cur=k
    if g not in sets: a=set(sc.objects); g!='none' and garnish(m,g,T.copy(),A,so); sets[g]=set(sc.objects)-a
    for q,s in sets.items(): [setattr(x,'hide_render',q!=g) for x in s]
    for q,x in P.items(): x.hide_render=q!=p
    w=h*1003/1600; x0=min(max(cx-w/2,0),1-w); y0=min(max(cy-h/2,0),1-h); shoot(f'tiles/{n}.png',int(min(200,max(60,58/h))),24,(x0,x0+w,y0,y0+h))
