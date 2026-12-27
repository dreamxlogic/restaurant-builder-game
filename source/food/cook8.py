DARK=lambda w:w.ramp(w.noise(520,6,.68),[(.30,'#080403'),(.52,'#1c0d06'),(.70,'#40200e'),(.86,'#74441e')])
def V8():
    X=[x for x in A]
    if m=='chicken':
        over_col(CHK,'ch',DARK,'MIX',rough=.42,coat=.45,sss=.0); S={x.name:(rd(x,'br'),rd(x,'skin'),rd(x,'crust')) for x in X}
        def go(k):
            for x in X: b,s,c=S[x.name]; p=loc(x); wr(x,'br',b-.26 if k=='gentle' else b+.22); wr(x,'ch',0*b if k=='gentle' else np.clip(ss(fbm(p,120,5,5,.64)+.25*s-.08,.0,.42),0,1)*c*(.35+.65*s)*.95)
        return go,('gentle','hard')
    if m=='lamb':
        over_col(LAM,'ch','#8a6450','MIX'); over_col(HCR,'ch',DARK,'MIX',coat=.3); S={x.name:rd(x,'edge') for x in X}
        def go(k):
            for x in X:
                e=S[x.name]; q=1-rd(x,'crust'); wr(x,'edge',e*(2.8 if k=='gentle' else .34)); wr(x,'ch',0*e if k=='gentle' else q*(.55+.18*n3(loc(x),60,3)))
                for c in x.children:
                    if c.name.startswith(('hcr','hcl')): wr(c,'ch',np.full(len(c.data.vertices),0. if k=='gentle' else 1.)*(1 if k=='gentle' else np.clip(.80+.5*n3(loc(c),110,4),0,1)))
        return go,('gentle','hard')
    if m=='octopus':
        G=[y for x in X for y in [x]+list(x.children) if y.name.startswith('octo')]; S={x.name:(rd(x,'char'),rd(x,'pale')) for x in G}
        def go(k):
            for x in G: c,p=S[x.name]; wr(x,'char',c*0-.35 if k=='gentle' else np.clip(c*1.15+.22,0,1.3)); wr(x,'pale',np.clip(p*1.05+.10,0,1) if k=='gentle' else p*.80)
        return go,('gentle','hard')
    if m=='cod':
        x=X[0]; g,b=rd(x,'glz'),rd(x,'blis'); p=loc(x)
        def go(k): wr(x,'glz',g*0 if k=='gentle' else g); wr(x,'blis',b if k=='gentle' else np.clip(b+.10+.75*ss(fbm(p,150,5,7,.64),.02,.40),0,1.2))
        return go,('gentle','hard')
    if m=='tuna':
        over_col(TUN,'ck',lambda w:w.ramp(w.noise(300,5,.65,0,(.2,1,1)),[(.3,'#8a6250'),(.55,'#a88270'),(.8,'#c4a28e')]),'MIX',rough=.44,coat=.2,sss=.35); over_col(TUN,'ch',lambda w:w.ramp(w.noise(420,6,.68),[(.3,'#2c1408'),(.5,'#5a2f16'),(.7,'#8a5530'),(.86,'#b07c4c')]),'MIX',rough=.44,coat=.3,sss=.1)
        def go(k):
            for i,x in enumerate(X):
                p=loc(x); u=np.abs(p[:,0])/np.abs(p[:,0]).max(); v=np.abs(p[:,1])/np.abs(p[:,1]).max(); e=np.maximum(u*1.0,v); ed=np.minimum((1-u)*np.abs(p[:,0]).max(),(1-v)*np.abs(p[:,1]).max())+.0004*n3(p,300,i)
                if k=='classic': wr(x,'ck',ss(ed,.0030,.0012)*.95); wr(x,'ch',ss(ed,.0012,.0003)*(.75+.25*n3(p,200,i+4)))
                else: wr(x,'ck',np.clip(.96+.1*n3(p,80,i),0,1)); wr(x,'ch',np.clip(ss(fbm(p,150,5,i+7,.62)+.6*ss(ed,.0025,.0),.12,.6),0,1)*.75)
        return go,('classic','hard')
