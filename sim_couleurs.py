# Quatre couleurs, une bille chacune au depart. Chaque bille prend la case adverse qu'elle touche ; bonus et malus ; la plus petite saute a chaque echeance
import numpy as np, json, sys
from numba import njit
from multiprocessing import Pool
FPS,SUB,NX,NY,R,M=30,14,14,20,.42,4 # M : billes au plus par couleur
DEB=2.6; ECH=17. # presentation, puis une elimination toutes les ECH secondes
BONUS=['bille','bombe','geant','gel','crane'] # +1 bille, prend tout autour, grosse bille 7 s, gele 4 s, rend des cases
@njit(cache=True,fastmath=True)
def jeu(seed,nf,v0,v1):
    np.random.seed(seed); G=np.empty((NX,NY),np.int64); n=4*M; p=np.zeros((n,2)); v=np.zeros((n,2)); act=np.zeros(n); P=np.full((nf,n,4),-99.); N=np.zeros((nf,5)); cnt=np.zeros(5); mort=-np.ones(4); ev=np.zeros((20000,4),np.int32); ne=0; it=np.full((60,6),-1.); ni=0; gros=np.zeros(4); gel=np.zeros(4); fin=-1.; et=0; dt=1/FPS/SUB; proch=DEB+3.5; der=-np.ones(n)
    for x in range(NX):
        for y in range(NY): k=(x>=NX//2)+2*(y>=NY//2); G[x,y]=k; cnt[k]+=1
    for k in range(4):
        i=k*M; act[i]=1; p[i,0]=NX*(.25+.5*(k%2)); p[i,1]=NY*(.25+.5*(k//2)); a=np.random.uniform(.5,1.07)+np.random.randint(4)*np.pi/2; v[i,0]=np.cos(a); v[i,1]=np.sin(a)
    def_=0
    for f in range(nf):
        t=f/FPS
        if et<3 and t>=DEB+ECH*(et+1):
            et+=1; k=-1
            for j in range(4):
                if mort[j]<0 and (k<0 or cnt[j]<cnt[k]): k=j
            mort[k]=f; cnt[4]+=cnt[k]; cnt[k]=0
            for x in range(NX):
                for y in range(NY):
                    if G[x,y]==k: G[x,y]=4
            for i in range(k*M,k*M+M): act[i]=0
            if et==3: fin=f
        if t>=proch and fin<0 and ni<60:
            # un objet apparait pres d'une frontiere, jamais juste avant une echeance
            proch=t+np.random.uniform(3.2,4.6)
            for _ in range(300):
                x=np.random.randint(1,NX-1); y=np.random.randint(1,NY-1); d=False; libre=True
                for q in range(ni):
                    if it[q,3]<0 and abs(it[q,0]-x)+abs(it[q,1]-y)<4: libre=False
                for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                    if G[x+a,y+b]!=G[x,y]: d=True
                if d and libre: u=np.random.random(); it[ni,0]=x; it[ni,1]=y; it[ni,2]=0 if u<.26 else 1 if u<.5 else 2 if u<.7 else 3 if u<.85 else 4; it[ni,4]=f; ni+=1; break
        u=min(max((t-DEB)/45,0.),1.); sp=(v0+(v1-v0)*u)*min(max((t-DEB)/1.2,0.),1.)
        if fin>=0: sp*=.5
        for s in range(SUB):
            for i in range(n):
                if act[i]==0: continue
                k=i//M
                if gel[k]>t: continue
                r=R*(2.1 if gros[k]>t else 1.)
                for ax in range(2):
                    L=NX if ax==0 else NY; w=p[i,ax]+v[i,ax]*sp*dt; b=w+(r if v[i,ax]>0 else -r)
                    if b<=0 or b>=L: v[i,ax]=-v[i,ax]; p[i,ax]=min(max(p[i,ax],r+.01),L-r-.01); continue
                    LO=NY if ax==0 else NX; tape=False; peint=t+s*dt-der[i]>.1 and ne<19000 # au plus un coup de peinture par dixieme de seconde
                    for o in(-.75,0.,.75):
                        z=min(max(p[i,1-ax]+o*r,0.),LO-.01); cx=int(b) if ax==0 else int(z); cy=int(z) if ax==0 else int(b)
                        if G[cx,cy]!=k:
                            tape=True
                            # un choc prend la case touchee et ses voisines
                            if not peint: continue
                            der[i]=t+s*dt
                            for x in range(max(cx-1,0),min(cx+2,NX)):
                                for y in range(max(cy-1,0),min(cy+2,NY)):
                                    if abs(x-cx)+abs(y-cy)<2 and G[x,y]!=k and (fin<0 or G[x,y]==4): cnt[G[x,y]]-=1; cnt[k]+=1; G[x,y]=k; ev[ne]=np.array([f,x,y,k]); ne+=1
                    if tape:
                        v[i,ax]=-v[i,ax]; a=np.random.normal(0,.13); q=v[i,0]*np.cos(a)-v[i,1]*np.sin(a); v[i,1]=v[i,0]*np.sin(a)+v[i,1]*np.cos(a); v[i,0]=q
                        for z in range(2):
                            if abs(v[i,z])<.3: v[i,z]=.4*(1. if v[i,z]>0 else -1.)
                        h=np.sqrt(v[i,0]**2+v[i,1]**2); v[i]/=h
                    else: p[i,ax]=w
                for q in range(ni):
                    if it[q,3]>=0 or f-it[q,4]<12: continue
                    if abs(p[i,0]-it[q,0]-.5)<r+.5 and abs(p[i,1]-it[q,1]-.5)<r+.5:
                        it[q,3]=f; it[q,5]=k; b=int(it[q,2])
                        if b==0:
                            for j in range(k*M,k*M+M):
                                if act[j]==0: act[j]=1; p[j]=p[i]; v[j,0]=-v[i,0]; v[j,1]=v[i,1]; break
                        if b==2: gros[k]=t+7
                        if b==3: gel[k]=t+4
                        if b==1 or b==4:
                            c=k if b==1 else 4
                            for x in range(NX):
                                for y in range(NY):
                                    if (x-it[q,0])**2+(y-it[q,1])**2<(7.5 if b==1 else 6.) and G[x,y]!=c and (b==1 or G[x,y]==k) and ne<19900: cnt[G[x,y]]-=1; cnt[c]+=1; G[x,y]=c; ev[ne]=np.array([f,x,y,c]); ne+=1
        for i in range(n):
            if act[i]>0: k=i//M; P[f,i,0]=p[i,0]; P[f,i,1]=p[i,1]; P[f,i,2]=2.1 if gros[k]>t else 1.; P[f,i,3]=1. if gel[k]>t else 0.
        N[f]=cnt
        if fin>=0 and f>fin+4*FPS: return P[:f],N[:f],ev[:ne],mort,fin,it[:ni]
    return P,N,ev[:ne],mort,fin,it[:ni]
def note(z):
    P,N,ev,m,fin,it=jeu(z[0],70*FPS,*z[1:]); g=int(m.argmin()); q=N[:int(fin)]; ld=(np.diff(q[90::15,:4].argmax(1))!=0).sum(); se=0.
    for t in np.sort(m)[1:]: a=np.sort(N[int(t)-1,:4]); a=a[a>0]; se+=1/(1+(a[1]-a[0])*.2) # echeances serrees
    pris=len({int(b) for b,o in zip(it[:,2],it[:,3]) if o>=0}); return se*3+(1-q[:,g].min()/70)*5+min(ld,7)*.5+pris*.6,z[0],round(q[:,g].min()/2.8)
def main(cle,v0=7.,v1=13.):
    # chaque episode cherche parmi ses propres parties : jamais deux fois la meme
    ep=json.load(open('episodes.json')).get(cle,{}); dec=ep.get('graine',0)
    with Pool(4) as p: b=max(p.map(note,[(dec*3000+i,v0,v1) for i in range(3000)],chunksize=30))
    P,N,ev,m,fin,it=jeu(b[1],70*FPS,v0,v1); print(cle,b,'fin',fin/FPS,'elimines',np.round(m/FPS,1),'cases',len(ev),'objets',[(BONUS[int(z[2])],int(z[5])) for z in it]); P.astype(np.float32).tofile(f'data/{cle}.bin')
    json.dump(dict(type='couleurs',n=len(P),nx=NX,ny=NY,m=P.shape[1],R=R,deb=DEB,ev=ev.tolist(),part=N.astype(int).tolist(),mort=m.tolist(),objets=it.tolist(),fin=fin,duree=len(P)/FPS,victoires=ep.get('victoires')),open(f'data/{cle}.json','w'))
if __name__=='__main__': note((0,7.,13.)); main(sys.argv[1])
