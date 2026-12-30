# Quatre couleurs se disputent un mur de cubes : chaque bille prend la case adverse qu'elle touche
import numpy as np, json, sys
from numba import njit
from multiprocessing import Pool
FPS,SUB,NX,NY,R=30,12,20,28,.36; ECH=15
@njit(cache=True,fastmath=True)
def jeu(seed,nf,par,vit):
    np.random.seed(seed); G=np.empty((NX,NY),np.int64); M=48; p=np.zeros((M,2)); v=np.zeros((M,2)); c=-np.ones(M,np.int64); ev=np.zeros((60000,4),np.int32); ne=0; P=np.full((nf,M,3),-99.); N=np.zeros((nf,4)); cnt=np.zeros(5,np.int64); et=0; mort=-np.ones(4); dt=1/FPS/SUB
    for x in range(NX):
        for y in range(NY): k=(x>=NX//2)+2*(y>=NY//2); G[x,y]=k; cnt[k]+=1
    def_pop=np.zeros(4,np.int64)
    fin=-1.
    for f in range(nf):
        if fin<0:
            for k in range(4):
                nb=0; der=-1; vide=-1
                for i in range(M):
                    if c[i]==k: nb+=1; der=i
                    if c[i]<0: vide=i
                veut=0 if mort[k]>=0 else 2+cnt[k]//par
                if nb>veut and (cnt[k]==0 or f%20==0) and der>=0:
                    for i in range(M):
                        if c[i]==k and (cnt[k]==0 or i==der): c[i]=-1
                elif nb<veut and vide>=0 and f%10==0:
                    for _ in range(400):
                        x=np.random.randint(NX); y=np.random.randint(NY)
                        if G[x,y]==k: p[vide,0]=x+.5; p[vide,1]=y+.5; a=np.random.uniform(0,6.2832); v[vide,0]=np.cos(a); v[vide,1]=np.sin(a); c[vide]=k; break
            # a chaque echeance la plus petite couleur saute, ses cases redeviennent libres (4)
            if et<3 and f>=int((1.5+ECH*(et+1))*FPS):
                et+=1; k=-1
                for j in range(4):
                    if mort[j]<0 and (k<0 or cnt[j]<cnt[k]): k=j
                mort[k]=f; cnt[4]+=cnt[k]; cnt[k]=0
                for x in range(NX):
                    for y in range(NY):
                        if G[x,y]==k: G[x,y]=4
                for i in range(M):
                    if c[i]==k: c[i]=-1
                if et==3: fin=f
        sp=vit*(1+.7*min(f/FPS/40,1.)) if f>FPS*1.5 else 0.
        for s in range(SUB):
            for i in range(M):
                k=c[i]
                if k<0: continue
                for ax in range(2):
                    L=NX if ax==0 else NY; w=p[i,ax]+v[i,ax]*sp*dt; b=w+(R if v[i,ax]>0 else -R)
                    if b<=0 or b>=L: v[i,ax]*=-1; continue
                    cx=int(b) if ax==0 else int(p[i,0]); cy=int(b) if ax==1 else int(p[i,1])
                    if G[cx,cy]!=k:
                        cnt[G[cx,cy]]-=1; cnt[k]+=1; G[cx,cy]=k; v[i,ax]*=-1
                        if ne<60000: ev[ne,0]=f; ev[ne,1]=cx; ev[ne,2]=cy; ev[ne,3]=k; ne+=1
                        a=np.random.normal(0,.12); q=v[i,0]*np.cos(a)-v[i,1]*np.sin(a); v[i,1]=v[i,0]*np.sin(a)+v[i,1]*np.cos(a); v[i,0]=q
                        if abs(v[i,ax])<.25: v[i,ax]=.35*np.sign(v[i,ax]); h=np.sqrt(v[i,0]**2+v[i,1]**2); v[i]/=h
                    else: p[i,ax]=w
        for i in range(M): P[f,i,0]=p[i,0]; P[f,i,1]=p[i,1]; P[f,i,2]=c[i]
        for k in range(4): N[f,k]=cnt[k]
        if fin>=0 and f>fin+3*FPS: return P[:f],N[:f],ev[:ne],mort,fin
    return P,N,ev[:ne],mort,fin
def note(z):
    P,N,ev,m,fin=jeu(z[0],70*FPS,*z[1:])
    if fin<0: return -99,z[0],0
    g=int(m.argmin()); mi=N[:int(fin),g].min()/140; ld=(np.diff(N[45:int(fin):15].argmax(1))!=0).sum(); se=0.
    for t in np.sort(m)[1:]: q=np.sort(N[int(t)-1][N[int(t)-1]>0]); se+=1/(1+(q[1]-q[0])*.15) # echeances serrees
    return se*3+(1-mi)*5+min(ld,8)*.4,z[0],mi
def main(cle,par=22,vit=15.):
    with Pool(4) as p: L=p.map(note,[(i,par,vit) for i in range(1200)],chunksize=20)
    b=max(L); P,N,ev,m,fin=jeu(b[1],70*FPS,par,vit); print(cle,sum(z[0]>-99 for z in L),'finies',b,'fin',fin/FPS,'elimines',np.round(m/FPS,1),'cases',len(ev)); P.astype(np.float32).tofile(f'data/{cle}.bin')
    json.dump(dict(type='couleurs',n=len(P),nx=NX,ny=NY,m=P.shape[1],R=R,ev=ev.tolist(),part=N.astype(int).tolist(),mort=m.tolist(),fin=fin,duree=len(P)/FPS),open(f'data/{cle}.json','w'))
if __name__=='__main__': note((0,22,15.)); main(sys.argv[1])
