from dishes import *
P,cam=scene(); focus(cam,'scallops'); P['stone'].hide_render=True; A,L=scallops(); T=hmap(A); garnish('scallops','caviar',T,A,None); shoot('t/a.png',130,24,(.25,.55,.45,1.))
