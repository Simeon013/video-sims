# Blocs de gelee : treillis de particules (XPBD), pavage parfait 6x10, puis le fond s'ouvre (boucle)
import numpy as np, json, random
from numba import njit
LX,LY=6,10; h=.25; R=.121; FPS=30; SUB=24
FORMES=[[(0,0),(1,0),(2,0),(3,0)],[(0,0),(1,0),(0,1),(1,1)],[(0,0),(1,0),(2,0),(1,1)],[(0,0),(1,0),(1,1),(2,1)],[(0,1),(1,1),(1,0),(2,0)],[(0,0),(1,0),(2,0),(0,1)],[(0,0),(1,0),(2,0),(2,1)]]
def rots(f):
    o=set()
    for _ in range(4):
        f=[(-y,x) for x,y in f]; mx=min(x for x,y in f); my=min(y for x,y in f); f=[(x-mx,y-my) for x,y in f]; o.add(tuple(sorted(f)))
    return sorted(o)
ALL=[(k,r) for k,f in enumerate(FORMES) for r in rots(f)]
def pave(rng):
    g=np.zeros((LY,LX),int); res=[]; cpt=[0]
    def rec():
        cpt[0]+=1
        if cpt[0]>60000: return False
        q=np.argwhere(g==0)
        if not len(q): return True
        y,x=q[0]; c=ALL[:]; rng.shuffle(c); us=[k for k,_ in res]; c.sort(key=lambda z:us.count(z[0])+rng.random())
        for k,r in c:
            ox=min(a for a,b in r if b==0); cel=[(x+a-ox,y+b) for a,b in r]
            if all(0<=a<LX and b<LY and g[b,a]==0 for a,b in cel):
                for a,b in cel: g[b,a]=1
                res.append((k,cel))
                if rec(): return True
                res.pop()
                for a,b in cel: g[b,a]=0
        return False
    return res if rec() else None
def ordre(res):
    # une piece ne tombe que si rien de deja pose ne bloque sa colonne
    n=len(res); av={i:set() for i in range(n)}
    for i in range(n):
        for j in range(n):
            if i!=j and any(a==c and b<d for a,b in res[i][1] for c,d in res[j][1]): av[j].add(i)
    o=[]
    while len(o)<n:
        l=[i for i in range(n) if i not in o and av[i]<=set(o)]
        if not l: return None
        l.sort(key=lambda i:min(b for a,b in res[i][1])); o.append(l[0])
    return [res[i] for i in o]
@njit(cache=True,fastmath=True)
def pas(p,v,act,cor,E,L,comp,Q,A0,corE,corQ,ouvert,dt,sub,imp,X0):
    n=len(p); G=60; gs=.26
    for _ in range(sub):
        q=p.copy()
        for i in range(n):
            if act[i]:
                v[i,1]-=26*dt
                if not ouvert: v[i,0]+=(150*(X0[i]-p[i,0])-9*v[i,0])*dt
                p[i]+=v[i]*dt
        for it in range(2):
            for e in range(len(E)):
                a,b=E[e]
                if not act[a]: continue
                d=p[b]-p[a]; l=np.sqrt(d[0]**2+d[1]**2)+1e-9; s=(l-L[e])/l/(2+comp/dt/dt); p[a]+=d*s; p[b]-=d*s
            for k in range(len(Q)):
                a,b,c,d=Q[k]
                if not act[a]: continue
                ar=.5*((p[c,0]-p[a,0])*(p[d,1]-p[b,1])-(p[d,0]-p[b,0])*(p[c,1]-p[a,1])); C=ar-A0
                g=np.empty((4,2)); g[0,0]=.5*(p[b,1]-p[d,1]);g[0,1]=.5*(p[d,0]-p[b,0]);g[1,0]=.5*(p[c,1]-p[a,1]);g[1,1]=.5*(p[a,0]-p[c,0]);g[2]=-g[0];g[3]=-g[1]
                w=(g**2).sum(); s=C/(w+2e-7/dt/dt*.02)*.6; p[a]-=g[0]*s;p[b]-=g[1]*s;p[c]-=g[2]*s;p[d]-=g[3]*s
            head=-np.ones((100,40),np.int64); nx=-np.ones(n,np.int64)
            for i in range(n):
                if act[i]:
                    cx=min(max(int(p[i,0]/gs)+4,0),39); cy=min(max(int(p[i,1]/gs)+20,0),99); nx[i]=head[cy,cx]; head[cy,cx]=i
            for i in range(n):
                if not act[i]: continue
                cx=min(max(int(p[i,0]/gs)+4,0),39); cy=min(max(int(p[i,1]/gs)+20,0),99)
                for yy in range(max(cy-1,0),min(cy+2,100)):
                    for xx in range(max(cx-1,0),min(cx+2,40)):
                        j=head[yy,xx]
                        while j>=0:
                            if j>i and cor[j]!=cor[i]:
                                d=p[j]-p[i]; l2=d[0]**2+d[1]**2
                                if l2<(2*R)**2:
                                    l=np.sqrt(l2)+1e-9; s=(2*R-l)/l*.5; p[i]-=d*s; p[j]+=d*s
                                    rv=abs(v[i,1]-v[j,1])
                                    if rv>imp[cor[i]]: imp[cor[i]]=rv
                                    if rv>imp[cor[j]]: imp[cor[j]]=rv
                            j=nx[j]
                if p[i,0]<R: p[i,0]=R
                if p[i,0]>LX-R: p[i,0]=LX-R
                if not ouvert and p[i,1]<R:
                    if -v[i,1]>imp[cor[i]]: imp[cor[i]]=-v[i,1]
                    p[i,1]=R; p[i,0]+=(q[i,0]-p[i,0])*.4
        for i in range(n):
            if act[i]: v[i]=(p[i]-q[i])/dt*.9994
        # amortissement interne
        for e in range(len(E)):
            a,b=E[e]
            if act[a]: d=(v[b]-v[a])*.005; v[a]+=d; v[b]-=d
def main(seed=5):
    rng=random.Random(seed)
    while 1:
        r=pave(rng)
        if r and len({k for k,_ in r})>=6:
            r=ordre(r)
            if r: break
    P=[];cor=[];E=[];Q=[];bords=[]
    for c,(k,cel) in enumerate(r):
        idx={}
        for a,b in cel:
            for i in range(4):
                for j in range(4): idx[(a*4+i,b*4+j)]=len(P); P.append(((a+(i+.5)*h),(b+(j+.5)*h))); cor.append(c)
        for (x,y),i in idx.items():
            for dx,dy in((1,0),(0,1),(1,1),(1,-1),(2,0),(0,2)):
                if (x+dx,y+dy) in idx: E.append((i,idx[(x+dx,y+dy)]))
            if all((x+a,y+b) in idx for a,b in((1,0),(1,1),(0,1))): Q.append((i,idx[(x+1,y)],idx[(x+1,y+1)],idx[(x,y+1)]))
        # contour trie (parcours du bord, interieur a gauche)
        s=min(idx,key=lambda z:(z[1],z[0])); cur=s; d=(1,0); b=[]
        while 1:
            b.append(idx[cur])
            for dd in((d[1],-d[0]),d,(-d[1],d[0]),(-d[0],-d[1])):
                nx_=(cur[0]+dd[0],cur[1]+dd[1])
                if nx_ in idx: cur=nx_; d=dd; break
            if cur==s: break
        bords.append(b)
    P=np.array(P,float); cor=np.array(cor); E=np.array(E); Q=np.array(Q); L=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)
    n=len(r); it=np.linspace(1.12,.62,n); T0=.15+np.concatenate([[0],np.cumsum(it)[:-1]]); FIN=T0[-1]+2.3; TOT=FIN+1.75
    p=P.copy(); v=np.zeros_like(p); act=np.zeros(len(p),bool); fr=[]; ev=[]; vu=np.zeros(n)
    for f in range(round(TOT*FPS)):
        t=f/FPS
        for c in range(n):
            if T0[c]<=t and not act[cor==c][0]:
                m=cor==c; act[m]=True; p[m,1]=P[m,1]-P[m,1].min()+13.4; v[m,1]=-9; v[m,0]=0; p[m,0]=np.clip(P[m,0],R,LX-R)
        imp=np.zeros(n); pas(p,v,act,cor,E,L,3.5e-4,Q,h*h,None,None,t>=FIN,1/FPS/SUB,SUB,imp,P[:,0])
        for c in range(n):
            if imp[c]>5 and t-vu[c]>.35 and t<FIN: ev.append((t,float(imp[c]),float(p[cor==c,0].mean()),c)); 
            if imp[c]>5: vu[c]=t
        q=p.copy(); q[~act]=(0,-50); fr.append(q.astype(np.float32))
    np.array(fr).tofile('data/gelee.bin'); json.dump(dict(n=len(fr),np=len(p),bords=bords,types=[k for k,_ in r],LX=LX,LY=LY,fin=float(FIN),ev=ev,duree=len(fr)/FPS),open('data/gelee.json','w'))
    print('gelee',len(fr)/FPS,'s pieces',n,'nan',np.isnan(fr).any(),'haut final',fr[int(FIN*FPS)-1][:,1].max(),'evts',len(ev))
main()
