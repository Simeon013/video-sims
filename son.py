import numpy as np, json, wave, sys
SR=44100
def note(f,d=.5,k=7,h=(1,.3,.1)):
    t=np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*f*(i*1.0+1)*t)*np.exp(-t*k*(1+i)) for i,a in enumerate(h))*np.minimum(t/.003,1)
def marimba(f): 
    t=np.arange(int(.4*SR))/SR; return (np.sin(2*np.pi*f*t)*np.exp(-t*13)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*38))*np.minimum(t/.002,1)
def blop(f,d=.2):
    t=np.arange(int(d*SR))/SR; ph=2*np.pi*np.cumsum(f*(1+1.5*np.exp(-t*34)))/SR; return np.sin(ph)*np.exp(-t*17)*np.minimum(t/.003,1)
def squish(d,g):
    t=np.arange(int(d*SR))/SR; x=g.normal(size=len(t)); x=np.convolve(x,np.ones(14)/14,'same'); return x*np.sin(np.pi*t/d)*(.6+.4*np.sin(2*np.pi*(31*t+40*t*t)))*2
def tamb(f=60,d=.3): t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*t+f*.08*(1-np.exp(-t*32))))*np.exp(-t*13)
def clic(g): t=np.arange(int(.03*SR))/SR; return g.normal(size=len(t))*np.exp(-t*230)
def souffle(d,g): n=int(d*SR); x=np.convolve(g.normal(size=n),np.ones(24)/24,'same'); return x*np.sin(np.pi*np.arange(n)/n)**2*3
GAM=[0,2,4,7,9]; deg=lambda i,b:b*2**((GAM[i%5]+12*(i//5))/12)
def main(nom):
    D=json.load(open(f'data/{nom}.json')); g=np.random.default_rng(2); ty=D.get('type',nom); n=int(D['duree']*SR); b=np.zeros((n+5*SR,2))
    def add(t,x,v=1.,p=0.):
        i=int(max(t,0)*SR); b[i:i+len(x),0]+=x*v*(1-max(p,0)*.7); b[i:i+len(x),1]+=x*v*(1+min(p,0)*.7)
    if ty=='gelee':
        for t,im,x,c in D['ev']:
            v=min(im/16,1)*.9; p=(x-3)/3; add(t,blop(95+c*6+g.uniform(-8,8),.26),v,p); add(t+.01,squish(.2,g),v*.5,p); add(t,marimba(deg(c%10,330)),v*.13,p)
        add(D['fin'],souffle(1.1,g),.5); [add(D['fin']+i*.075,blop(330-i*17,.16),.35) for i in range(15)]
    def rythme(t,fin,p0=.25,p1=.18,v=1.):
        """Batterie qui accelere jusqu'a la fin"""
        t1=t; k=0
        while t<fin:
            if k%4==0: add(t,tamb(56),.42*v)
            if k%4==2: add(t,clic(g),.2*v); add(t,tamb(170,.1),.14*v)
            if k%2: add(t,clic(g),.06*v)
            if k%8 in(0,3,6): add(t,note(deg((0,0,3,2)[k//16%4],98),.3,9),.2*v)
            t+=p0-(p0-p1)*(t-t1)/(fin-t1); k+=1
    if ty=='quiz':
        T=D['T']
        for i,m in enumerate(D['manches']):
            t0=m['f0']/30+m['ent']; add(t0,note(deg(i*2,392),.6,7),.3); add(t0,souffle(.35,g),.35); rythme(t0+.1,t0+T,.32,.2,.6); z=np.array(m['tics']); mx=max(z.max(),1e-9)
            for f,q in enumerate(z):
                t=t0-m['ent']+f/30
                if t<t0 and q>0:
                    for _ in range(3): add(t+g.uniform(0,.033),marimba(deg(g.integers(0,6),294)),.09,g.uniform(-.9,.9)); add(t,clic(g),.08,g.uniform(-.9,.9))
                    continue
                if t-t0>T+.1 or q<=0: continue
                if m['mode'] in('chute','gris'):
                    for _ in range(int(min(q/mx*5,3)+g.random())): k=int(9*m['pct'][f])+g.integers(0,4); add(t+g.uniform(0,.033),marimba(deg(k,392 if m['mode']=='chute' else 294)),.11,g.uniform(-.9,.9)); add(t+g.uniform(0,.033),clic(g),.05,g.uniform(-.9,.9))
                elif m['mode']=='zoom': add(t,marimba(deg(int(10*m['pct'][f]),294)),.2)
                else: add(t,marimba(deg(int(9*m['pct'][f])+g.integers(0,4),392)),.17,g.uniform(-.8,.8)); add(t,blop(300+300*m['pct'][f],.1),.12)
            for k in range(3): add(t0+T-1.2+k*.4,note(784,.12,18),.25)
            [add(t0+T+k*.08,note(deg(q,392+20*i),1.2,4),.3) for k,q in enumerate((0,2,3,5))]; add(t0+T,tamb(52,.5),.6); ts=t0+T+D['rev']; add(ts,tamb(62,.35),.6); add(ts,souffle(1.5,g),.75); [add(ts+.1+z,clic(g),.16*(1-z/1.5),g.uniform(-.9,.9)) for z in g.uniform(0,1.5,170)]; [add(ts+z*.09,blop(420-z*20,.14),.2,g.uniform(-.6,.6)) for z in range(14)]
        [add(D['fin']+.25+i*.16,note(deg(z,392),1.2,4),.3) for i,z in enumerate((7,5,3,2))]; add(D['fin']+1,note(784,1.3,3),.35)
    if ty=='evasion':
        # chaque rebond joue la note suivante de "Dans l'antre du roi de la montagne" (Grieg, domaine public)
        A=[0,2,3,5,7,3,7,6,2,6,5,1,5,0,2,3,5,7,3,7,12,10,7,3,7,10]; k=0; av=-1; rythme(.1,D['T'] if D['lib']<0 else D['lib'],.42,.17,.55)
        for f,h in enumerate(D['hits']):
            t=f/30
            if h>=1 and (D['lib']<0 or t<=D['lib']+.05):
                fr=246.9*2**(A[k%26]/12)*(1 if (k//26)%2==0 else 2); add(t,marimba(fr),.6); add(t,note(fr,.5,8),.3); add(t,note(fr/2,.4,9),.15); k+=1
            if h>1: add(t,souffle(.4,g),.6); add(t,tamb(56,.4),.8); [add(t+g.uniform(0,.35),note(g.uniform(1400,3200),.2,20),.07,g.uniform(-.8,.8)) for _ in range(14)]
        for i in range(10):
            z=D['T']-i
            if D['lib']<0 or z<D['lib']: add(z,note(988,.09,30),.2)
        if D['lib']>=0: [add(D['lib']+i*.1,note(deg(z,392),1.5,3),.34) for i,z in enumerate((0,2,3,5,7,8))]
    if ty=='chateaux':
        rythme(D['deb'],D['fin']/30,.36,.22,.5)
        for i in range(4): add(.35+i*.5,note(deg(i,392),.5,7),.25)
        for f0,ft,k,c,ty_ in D['tirs']:
            t=ft/30; nc=6
            for i in range(nc): add(f0/30+(ft-f0)/30*(i/nc)**.8,clic(g),.16); add(f0/30+(ft-f0)/30*(i/nc)**.8,note(520+i*45,.06,40),.07)
            if ty_: [add(f0/30+.1+i*.07,note(deg(z,523) if ty_<4 else 370-60*i,.3,9),.2) for i,z in enumerate((0,2,4))]
            add(t,tamb(48,.45),1.); add(t,souffle(.28,g),.8); add(t,blop(170,.2),.4)
        vu={}
        for f,typ,d,X,k in D['ch']:
            if typ==2: add(f/30,tamb(40,.9),1.3); add(f/30,souffle(.8,g),1.3); continue
            if vu.get(f,0)>=4: continue
            vu[f]=vu.get(f,0)+1; v=min(d/12,1); t=f/30+g.uniform(0,.03)
            if typ: add(t,tamb(85,.25),.7*v); add(t,clic(g),.3*v,X/8)
            else: add(t,marimba(g.choice((147,165,196,220,247))),.3*v,X/8); add(t,clic(g),.22*v,X/8)
        for m in D['mort']:
            if m>=0: [add(m/30+i*.13,note(z,.4,6),.3) for i,z in enumerate((392,330,262,196))]
        [add(D['fin']/30+.7+i*.1,note(deg(z,392),1.5,3),.34) for i,z in enumerate((0,2,3,5,7,8))]
    if ty=='plateau':
        rythme(D['deb'],D['fin']/30,.36,.2,.55)
        for i in range(4): add(.35+i*.5,note(deg(i,392),.5,7),.25)
        vu={}
        for f,typ,d,X,k in D['hits']:
            t=f/30+g.uniform(0,.03); p=X/9
            if typ==2: add(t,tamb(46,.8),1.1); add(t,souffle(.5,g),.9)
            if typ==3: add(t,tamb(38,1.),1.3); add(t,souffle(.9,g),1.); [add(t+i*.05,clic(g),.35,g.uniform(-.8,.8)) for i in range(8)]
            if typ==0: add(t,blop(260,.3),.7,p); add(t+.02,souffle(.35,g),.9,p); [add(t+.05+g.uniform(0,.25),blop(g.uniform(500,1100),.08),.12,p) for _ in range(5)]
            if typ==1:
                if vu.get(f,0)>=3: continue
                vu[f]=vu.get(f,0)+1; v=min(d/7,1); add(t,marimba((262,294,330,392)[k]*(1 if d<4 else 2)),.4*v,p); add(t,clic(g),.25*v,p)
        for f0,X,Z,b_,pr,k in D['obj']:
            add(f0/30,note(1319,.25,14),.13)
            if pr<0: continue
            t=pr/30
            if b_ in(0,2): [add(t+i*.06,note(deg(z,523),.3,9),.24) for i,z in enumerate((0,2,4,5))]
            if b_==3: [add(t+i*.05,note(2400-i*170,.3,10),.12) for i in range(6)]
        for T in D['chutes']: [add(T-3+i,note(784,.14,16),.32) for i in range(3)]
        for m in D['mort']:
            if m>=0: [add(m/30+.25+i*.13,note(z,.4,6),.3) for i,z in enumerate((392,330,262,196))]
        [add(D['fin']/30+.7+i*.1,note(deg(z,392),1.5,3),.34) for i,z in enumerate((0,2,3,5,7,8))]
    if ty=='couleurs':
        der=-1; ec=sorted(z for z in D['mort'] if z>=0); t1=D['deb']
        for z in ec: rythme(t1,z/30,.31,.2,.8); t1=z/30+.6; add(z/30,tamb(42,.9),1.1); add(z/30,souffle(.7,g),1.); [add(z/30-3+i,note(784+110*i,.12,18),.3) for i in range(3)]
        for f,X,Y,k in D['ev']:
            if k>3: continue
            if g.random()<.75: add(f/30+g.uniform(0,.033),marimba(deg(int(Y*13/D['ny']),(262,294,330,349)[k])),.11,(X/D['nx']-.5)*1.6)
        for x,y,ty_,pris,f,k in D['objets']:
            add(f/30,note(1319,.25,14),.14)
            if pris<0: continue
            t=pris/30; z_=int(ty_)
            if z_ in(0,2): [add(t+i*.06,note(deg(z,523),.3,9),.24) for i,z in enumerate((0,2,4,5))]
            if z_==1: add(t,tamb(46,.8),1.1); add(t,souffle(.5,g),.8)
            if z_==3: [add(t+i*.05,note(2400-i*170,.3,10),.12) for i in range(6)]
            if z_==4: [add(t+i*.12,note(z,.35,7),.24) for i,z in enumerate((330,294,247))]
        [add(D['fin']/30+.3+i*.1,note(deg(z,392),1.5,3),.36) for i,z in enumerate((0,2,3,5,7,8))]
    if ty=='labo':
        MM=D['manches']
        for k,m in enumerate(MM):
            t0=m['f0']/30; nf=m['nf']; DI=D['intro']/30; F=np.array(m['force']); F=F/max(F.max(),1e-9); Y=np.array(m['outil']); mat=m['mat']; act=m['act']; add(t0,note(deg(k,392),.6,7),.3); add(t0,souffle(.35,g),.35)
            if m['casse']>0: # la presse force, grince, puis casse
                c=m['casse']; [add(t0+z,tamb(40+z*14,.14),.12+.2*z/c) for z in np.arange(DI,c,.07)]; [add(t0+z,note(g.uniform(900,2200),.25,14,(1,.6,.5)),.12*z/c,g.uniform(-.6,.6)) for z in np.arange(c-1.8,c,.09)]
                add(t0+c,tamb(42,.9),1.3); add(t0+c,souffle(.5,g),1.); [add(t0+c+g.uniform(0,1.1),note(g.uniform(700,3000),.4,11,(1,.7,.5)),.2,g.uniform(-.9,.9)) for _ in range(34)]; [add(t0+c+.45+i*.1,note(deg(z,392),1.5,3),.34) for i,z in enumerate((0,2,3,5,7))]; continue
            for f in range(1,nf):
                a=F[f]; t=t0+f/30; mv=np.abs(Y[f]-Y[f-1]).max()>.0004
                if act in(0,2,4,5) and mv and f%2==0: add(t,tamb(44 if act!=5 else 78,.12),.09)
                if a<.02 or not (mv or act in(1,3)): continue
                a=a**.45
                if mat in('JELLY','RUBBER','FOAM'):
                    if f%4==0: add(t,blop(110+130*(f/nf)+g.uniform(-18,18),.2),.4*a); add(t,squish(.16,g),.35*a)
                elif mat in('HONEY','CLAY','BUTTER','SLIME','LAVA','WAX','GOLD','WATER'):
                    if f%5==0: add(t,squish(.3,g),.75*a); add(t,blop((160 if mat in('SLIME','WATER') else 80)+g.uniform(0,50),.24),.3*a)
                else:
                    for _ in range(int(g.poisson(9*a))): add(t+g.uniform(0,.033),clic(g),g.uniform(.05,.3)*a*(1.6 if mat in('ICE','GLASS') else 1),g.uniform(-.8,.8))
                    if mat in('ICE','GLASS') and g.random()<.4: add(t,marimba(g.uniform(1500,3600)),.16*a,g.uniform(-.8,.8))
                    if mat in('SAND','SNOW'): add(t,squish(.08,g),.3*a)
            i=int(F.argmax()); add(t0+i/30,tamb(52,.5),.9 if act in(1,3) else .45)
        z=MM[-1]; rythme(.2,(z['f0'])/30+max(z['casse'],2.)-.2,.34,.25,.45); [add(n/SR-2+i*.1,note(deg(z,392),1.2,4),.26) for i,z in enumerate((0,2,4))]
    if ty=='survie':
        z=D['fs']/30; D.update({k:D[k]*z for k in('tg','fin')},ev=[(e[0]*z,*e[1:]) for e in D['ev']],tel=[(e[0]*z,*e[1:]) for e in D['tel']],cas=[c*z for c in D['cas']],el=[c*z for c in D['el']]); [d.update(fin=d['fin']*z) for d in D.get('duels',[])]
        for t,im,x,i,y in D['ev']:
            pr=min(im/9,1)**1.4; add(t,marimba(deg(i,294)),pr*.3,x/5); add(t,clic(g),pr*.22,x/5)
        for t,i,bon in D['tel']: [add(t+k*.05,note(deg(z,523),.25,12),.2) for k,z in enumerate((0,2,4) if bon else (4,2,0))]
        for i,c in enumerate(D['cas']):
            if c>=0: add(c,marimba(deg(i%9,784)),.2,g.uniform(-.7,.7)); add(c,clic(g),.12)
        [add(t0,note(587,.15,16),.28) for t0 in(.15,.6)]; add(D['tg'],note(1175,.5,7),.35); add(D['tg'],tamb(70),.8)
        if D['mode']=='duel':
            for d in D['duels']:
                rythme(d['f0']/30+D['tg'],d['fin'],.29,.2,.9); add(d['f0']/30,souffle(.4,g),.4)
                [add(d['fin']+k*.09,note(deg(z,392),1.,5),.3) for k,z in enumerate((0,2,3,5))]
        elif D['mode']=='survie':
            t=D['tg']
            for e in sorted(z for z in D['el'] if z>=0):
                rythme(t,e,.29,.2,.9); t=min(e+1.3,D['fin'])
        else: rythme(D['tg'],D['fin'],.29,.19)
        for e in D['el']:
            if e>=0: add(e,tamb(42,.8),1.1); add(e,souffle(.45,g),.8); [add(e+k*.12,note(z,.4,7),.22) for k,z in enumerate((330,262,196))] if D['mode']=='survie' else None
        ta=D['fin']; [add(ta+i*.11,note(deg(z,392),1.5,3),.36) for i,z in enumerate((0,2,3,5,7,8))]; add(ta,tamb(48,.6),1.)
    r=g.normal(size=(int(1.1*SR),2))*np.exp(-np.arange(int(1.1*SR))/SR*6)[:,None]; r/=np.sqrt((r**2).sum(0)); N=len(b)+len(r)
    b+=.16*np.fft.irfft(np.fft.rfft(b,N,axis=0)*np.fft.rfft(r,N,axis=0),N,axis=0)[:len(b)]
    b=b[:n]; b=np.tanh(b/np.percentile(np.abs(b),99.7)*.8)*.85; b[-800:]*=np.linspace(1,0,800)[:,None]
    w=wave.open(f'data/{nom}.wav','wb'); w.setparams((2,2,SR,0,'NONE','')); w.writeframes((b*32767).astype('<i2').tobytes()); w.close(); print(nom,'rms',round(float(np.sqrt((b**2).mean())),3),'s',n/SR)
main(sys.argv[1])
