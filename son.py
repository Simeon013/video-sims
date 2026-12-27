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
    if ty=='devine':
        tot=sum(D['tics']); cum=0; m=max(D['tics'])
        for f,z in enumerate(D['tics']):
            cum+=z
            if D['fin']<f/30: break
            for _ in range(int(min(z/m*5,3)+g.random()*(z>0))):
                k=int(9*cum/tot)+g.integers(0,4); add(f/30+g.uniform(0,.033),marimba(deg(k,392)),.11,g.uniform(-.9,.9)); add(f/30+g.uniform(0,.033),clic(g),.05,g.uniform(-.9,.9))
        [add(D['tf']+.95+i*.09,note(deg(k,392),1.3,4),.3) for i,k in enumerate((0,2,3,5))]; add(D['fin'],souffle(1.3,g),.7); [add(D['fin']+.1+i*.03,marimba(deg(14-i//3,392)),.12,g.uniform(-1,1)) for i in range(40)]
    if ty=='matiere':
        nf=D['nf']; fm=max(max(z) for z in D['force'])+1e-9
        for k,m in enumerate(D['mat']):
            t0=k*nf/30; F=np.array(D['force'][k])/fm; F=F/max(F.max(),1e-9); Y=np.array(D['outil'][k]); add(t0,note(deg(k*2,392),.6,7),.3); add(t0,souffle(.35,g),.35)
            for f in range(1,nf):
                a=F[f]; t=t0+f/30; mv=abs(Y[f]-Y[f-1])>.0004
                if D['act']!=1 and mv and f%2==0: add(t,tamb(44,.12),.09) # moteur
                if a<.02 or not (mv or D['act']==1): continue
                a=a**.45
                if m in('JELLY','RUBBER'):
                    if f%4==0: add(t,blop(110+130*(f/nf)+g.uniform(-18,18),.2),.4*a); add(t,squish(.16,g),.35*a)
                elif m in('HONEY','CLAY','BUTTER'):
                    if f%5==0: add(t,squish(.3,g),.75*a); add(t,blop(80+g.uniform(0,50),.24),.3*a)
                else:
                    for _ in range(int(g.poisson(9*a))): add(t+g.uniform(0,.033),clic(g),g.uniform(.05,.3)*a*(1.6 if m=='ICE' else 1),g.uniform(-.8,.8))
                    if m=='ICE' and g.random()<.35: add(t,marimba(g.uniform(1500,3200)),.14*a,g.uniform(-.8,.8))
                    if m=='SAND': add(t,squish(.08,g),.3*a)
            i=int(F.argmax()); add(t0+i/30,tamb(52,.5),.9 if D['act']==1 else .45)
        [add(n/SR-1.5+i*.1,note(deg(z,392),1.2,4),.26) for i,z in enumerate((0,2,4))]
    if ty=='course':
        for t,im,x,i,y in D['ev']:
            pr=min(im/9,1)**1.4; add(t,marimba(deg(i,294)),pr*.4,x/5); add(t,clic(g),pr*.3,x/5)
        ta=D['t'][D['gag']]; [add(t0,note(587,.15,16),.28) for t0 in(.15,.65)]; add(D['tg'],note(1175,.5,7),.35); add(D['tg'],tamb(70),.8)
        t=D['tg']; k=0
        while t<ta: # le rythme accelere jusqu'a l'arrivee
            pas=.25-.07*(t/ta); 
            if k%4==0: add(t,tamb(56),.5)
            if k%4==2: add(t,clic(g),.22); add(t,tamb(170,.1),.16)
            if k%2: add(t,clic(g),.07)
            t+=pas; k+=1
        [add(ta+i*.11,note(deg(z,392),1.5,3),.36) for i,z in enumerate((0,2,3,5,7,8))]; add(ta,tamb(48,.6),1.)
    r=g.normal(size=(int(1.1*SR),2))*np.exp(-np.arange(int(1.1*SR))/SR*6)[:,None]; r/=np.sqrt((r**2).sum(0)); N=len(b)+len(r)
    b+=.16*np.fft.irfft(np.fft.rfft(b,N,axis=0)*np.fft.rfft(r,N,axis=0),N,axis=0)[:len(b)]
    b=b[:n]; b=np.tanh(b/np.percentile(np.abs(b),99.7)*.8)*.85; b[-800:]*=np.linspace(1,0,800)[:,None]
    w=wave.open(f'data/{nom}.wav','wb'); w.setparams((2,2,SR,0,'NONE','')); w.writeframes((b*32767).astype('<i2').tobytes()); w.close(); print(nom,'rms',round(float(np.sqrt((b**2).mean())),3),'s',n/SR)
main(sys.argv[1])
