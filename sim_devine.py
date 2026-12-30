# 5 devinettes de plus en plus dures. Quand les billes tombent, leur couleur vient de leur position FINALE dans l'image
import numpy as np, json, sys
from numba import njit
from multiprocessing import Pool
from banque import NOMS
from PIL import Image, ImageDraw
BX,BY,R,FPS,SUB=10.,13.,.128,30,14
def eiffel():
    im=Image.new('RGB',(600,780)); d=ImageDraw.Draw(im)
    for y in range(780):
        k=y/780; d.line((0,y,600,y),fill=tuple(int(p+(q-p)*k) for p,q in zip((58,60,150),(255,150,96))))
    d.ellipse((395,150,515,270),fill=(255,226,130)); d.rectangle((0,690,600,780),fill=(38,120,84))
    F=(74,44,48); f2=(122,74,66)
    def w(y): return 8+150*((y-95)/600)**2.1 if y>95 else 5
    for y in range(40,700): d.line((300-w(y),y,300+w(y),y),fill=F)
    d.pieslice((205,585,395,800),180,360,fill=(255,160,104)); d.rectangle((205,690,395,780),fill=(38,120,84))
    d.rectangle((262,480,338,560),fill=(250,146,100)); d.polygon([(286,330),(314,330),(322,440),(278,440)],fill=(214,122,108))
    for y,l in((570,112),(455,62),(225,26)): d.rectangle((300-l,y-11,300+l,y+11),fill=f2)
    return im
def sujet(nom,fond):
    fond=tuple(fond)
    if nom=='eiffel': return eiffel()
    im=Image.new('RGB',(600,780),fond); s=Image.open(f'sujets/{nom}.png').convert('RGBA'); s=s.crop(s.getbbox()); k=min(540/s.width,600/s.height); s=s.resize((int(s.width*k),int(s.height*k)),Image.LANCZOS)
    d=ImageDraw.Draw(im); c2=tuple(int(c*.84) for c in fond)
    for i in range(6): d.polygon([(300,360),(300+900*np.cos(i*np.pi/3),360+900*np.sin(i*np.pi/3)),(300+900*np.cos(i*np.pi/3+.52),360+900*np.sin(i*np.pi/3+.52))],fill=c2)
    im.paste(s,(300-s.width//2,385-s.height//2),s); return im
@njit(cache=True,fastmath=True)
def pas(p,q,v,n,peg,rp,ouv,dt,sub,tic):
    gs=2*R
    for _ in range(sub):
        for i in range(n): v[i,1]-=22*dt; q[i]=p[i]; p[i]+=v[i]*dt
        for it in range(3):
            head=-np.ones((140,44),np.int64); nx=-np.ones(n,np.int64)
            for i in range(n):
                cx=min(max(int(p[i,0]/gs)+1,0),43); cy=min(max(int(p[i,1]/gs)+20,0),139); nx[i]=head[cy,cx]; head[cy,cx]=i
            for i in range(n):
                cx=min(max(int(p[i,0]/gs)+1,0),43); cy=min(max(int(p[i,1]/gs)+20,0),139)
                for yy in range(max(cy-1,0),min(cy+2,140)):
                    for xx in range(max(cx-1,0),min(cx+2,44)):
                        j=head[yy,xx]
                        while j>=0:
                            if j>i:
                                d=p[j]-p[i]; l2=d[0]**2+d[1]**2
                                if l2<gs*gs:
                                    l=np.sqrt(l2)+1e-9; s=(gs-l)/l*.5; p[i]-=d*s; p[j]+=d*s
                            j=nx[j]
                if p[i,0]<R: p[i,0]=R
                if p[i,0]>BX-R: p[i,0]=BX-R
                if not ouv and p[i,1]<R: p[i,1]=R
                if p[i,1]>BY+.2:
                    for k in range(len(peg)):
                        d=p[i]-peg[k]; l=np.sqrt((d**2).sum())
                        if l<R+rp: p[i]+=d/l*(R+rp-l); tic[0]+=1
        for i in range(n):
            v[i]=(p[i]-q[i])/dt*.9985; s=np.sqrt((v[i]**2).sum())
            if s>16: v[i]*=16/s
# Apres la reponse les portes s'ouvrent et TOUTES les billes tombent ; les suivantes arrivent dans la meme boite (ENT)
T=11.; REV=2.2; SORT=2.1; ENT=dict(chute=0.,gris=0.,retourne=1.2,melange=1.2,zoom=2.2)
def grille():
    d=2*R*1.02; h=d*.866; return np.array([(R+.06+i*d+(d/2 if j%2 else 0),R+j*h) for j in range(int((BY-.1)/h)) for i in range(int((BX-.3)/d))])
def couleurs(p,im):
    a=np.asarray(im); haut=np.percentile(p[:,1],99); return a[np.clip((1-p[:,1]/haut)*780,0,779).astype(int),np.clip(p[:,0]/BX*600,0,599).astype(int)]
def manche(z):
    """Une devinette : chute (les billes tombent), gris (pareil sans couleurs), retourne (cases retournees), melange (l'image se range), zoom (de tres pres)"""
    nom,mode,fond,mur,s,prem=z; rng=np.random.default_rng(s); im=sujet(nom,fond); nf=int((T+REV+SORT)*FPS); fz=int((T+REV)*FPS); cam=[]; tics=np.zeros(nf); tc=None; ent=ENT[mode]; ne=int(ent*FPS)
    if mode in('chute','gris'):
        peg=PEG; N=int(BX*BY*.93*.875/(np.pi*R*R)); PRE=1. if prem else 0.; p=np.zeros((N,2)); q=p.copy(); v=p.copy(); fr=[]; n=0; tt=[]
        for f in range(int(PRE*FPS)+nf):
            t=f/FPS; cible=min(N,int(N*(.012*min(t/.5,1)+.988*min(t/(T+PRE-1.),1)**1.3)))
            while n<cible: p[n]=(rng.uniform(.4,BX-.4),BY+5.2+rng.uniform(0,.6)); v[n]=(rng.uniform(-1,1),-7); n+=1
            tic=np.zeros(1); pas(p,q,v,n,peg,.17,f>=int(PRE*FPS)+fz,1/FPS/SUB,SUB,tic); o=np.full((N,3),-60.); o[:n,:2]=p[:n]; o[:n,2]=0; fr.append(o.astype(np.float32)); tt.append(tic[0])
        fr=np.array(fr[int(PRE*FPS):]); tics=np.array(tt[int(PRE*FPS):]); col=couleurs(fr[fz-1],im); pct=(fr[:,:,1]>-50).mean(1)
    else:
        g=grille(); N=len(g); col=couleurs(g,im); fr=np.zeros((nf,N,3),np.float32); fr[:,:,:2]=g; t=np.arange(nf)/FPS
        if mode=='retourne':
            # paquets de cases au hasard, les bords d'abord pour garder le suspense
            c=np.floor(g/1.05).astype(int); k=c[:,0]*100+c[:,1]; u,inv=np.unique(k,return_inverse=True); d=np.array([np.hypot(*(g[inv==i].mean(0)-(BX/2,BY/2))/(BX/2,BY/2)) for i in range(len(u))]); o=np.argsort(np.argsort(-d*.5+rng.uniform(0,1,len(u)))); h=.8+(o/len(u))**.8*(T-1); tc=h[inv]; pct=np.array([(tc<=x).mean() for x in t]); tics=np.array([(h<=x).sum() for x in t]); tics=np.diff(tics,prepend=0.); fr[:,:,2]=np.clip(1-np.abs(t[:,None]-tc[None]-.1)/.16,0,1)*.55
        if mode=='melange':
            o=rng.permutation(N); de=rng.permutation(N); t0=.9+(np.argsort(np.argsort(rng.uniform(0,1,N)))/N)**.85*(T-2.1); k=np.clip((t[:,None]-t0[None])/1.2,0,1); e=k*k*(3-2*k); D=g[de]; fr[:,:,:2]=(D[None]+(g-D)[None]*e[:,:,None]); fr[:,:,2]=np.sin(np.pi*e)*1.1; pct=(k>=1).mean(1); tics=np.diff(pct,prepend=0.)*60
        if mode=='zoom':
            A=np.asarray(Image.open(f'sujets/{nom}.png').convert('RGBA').resize((60,60))).astype(float); best=max(((A[y-5:y+6,x-5:x+6,:3].std((0,1)).sum()*(A[y-5:y+6,x-5:x+6,3].min()>200)+rng.uniform(0,9),x,y) for x in range(6,54) for y in range(6,54))); q=np.clip((t-.8)/(T-.8),0,1); cx=BX*(.05+.9*best[1]/60); cy=BY*(1-(.11+.77*best[2]/60)); k=q**1.5; cam=[[cx+(5-cx)*a**.8,cy+(7.7-cy)*a**.8,9*(57.5/9)**a] for a in k]; pct=q; tics=(np.arange(nf)%4==0)*1.*(t<T)
        # la boite se vide avec la vraie physique
        p=fr[fz-1,:,:2].astype(float); q=p.copy(); v=rng.normal(0,.3,(N,2)); tic=np.zeros(1)
        for f in range(fz,nf): pas(p,q,v,N,PEG[:0],.17,True,1/FPS/SUB,SUB,tic); fr[f,:,:2]=p; fr[f,:,2]=0
        # et elle s'est remplie en pluie, billes blanches ou melangees
        g0=fr[0,:,:2]; u=np.arange(ne)/FPS; d0=g0[:,1]/BY*.42+rng.uniform(0,.12,N); h=np.maximum(BY+7-g0[:,1],0); k=np.clip((u[:,None]-d0[None])/.55,0,1); e=np.zeros((ne,N,3),np.float32); e[:,:,0]=g0[None,:,0]; e[:,:,1]=g0[None,:,1]+h[None]*(1-k**2); fr=np.concatenate([e,fr])
        pct=np.r_[np.zeros(ne),pct]; tics=np.r_[np.diff((k>=1).mean(1),prepend=0.)*40,tics]
        if mode=='zoom':
            tc=rng.uniform(-.1,.6,N); a=np.clip((u-1.15)/(ent-1.2),0,1); a=a*a*(3-2*a); c0=np.array([5,7.7,57.5]); c1=np.array(cam[0]); cam=[[*(c0[:2]+(c1[:2]-c0[:2])*x**.6),57.5*(c1[2]/57.5)**x] for x in a]+cam
    if mode=='gris': tc=np.full(N,T+.15)
    nf+=ne; pct=np.where(np.arange(nf)>=ne+int(T*FPS),1.,np.minimum(pct,.99)); print(nom,mode,N,flush=True)
    return fr.astype(np.float32),dict(nom=nom,mode=mode,mur=mur,nb=N,nf=nf,ent=ent,col=col.tolist(),tc=None if tc is None else np.round(tc,3).tolist(),pct=np.round(pct,3).tolist(),tics=tics.tolist(),cam=np.round(cam,3).tolist())
PEG=np.array([(x+(.62 if j%2 else 0),BY+1.5+j*1.0) for j in range(3) for x in np.arange(.62,BX,1.24)]); PEG=PEG[PEG[:,0]<BX-.3]
def main(cle,manches,titre,seed=1):
    """manches : liste de [dessin, mode, couleur du fond, couleur du mur]"""
    with Pool(4) as p: L=p.map(manche,[(*m[:4],seed*10+i,i==0) for i,m in enumerate(manches)],chunksize=1)
    M=[]; deb=0; f0=0
    with open(f'data/{cle}.bin','wb') as h:
        for (fr,m),z in zip(L,manches): fr.tofile(h); M.append(dict(m,deb=deb,f0=f0,rep=NOMS.get(m['nom'],m['nom']).upper())); deb+=fr.size; f0+=m['nf']
    n=f0+int(3.2*FPS); json.dump(dict(type='quiz',n=n,manches=M,titre=titre,R=R,BX=BX,BY=BY,peg=PEG.tolist(),rp=.17,T=T,rev=REV,sort=SORT,fin=f0/FPS,duree=n/FPS),open(f'data/{cle}.json','w')); print(cle,round(n/FPS,1),'s')
if __name__=='__main__': main(sys.argv[1],**json.load(open('episodes.json'))[sys.argv[1]])
