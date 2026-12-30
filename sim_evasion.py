# Une bille enfermee dans des anneaux qui tournent : sortira-t-elle avant la fin du temps ?
import numpy as np, json, sys
from numba import njit
from multiprocessing import Pool
FPS,SUB,R,TH=30,40,.42,.11
@njit(cache=True,fastmath=True)
def jeu(seed,n,T,trou,g,nf,r0,ec):
    np.random.seed(seed); RA=r0+ec*np.arange(n); W=np.empty(n); A=np.random.uniform(0,6.28318,n)
    for i in range(n): W[i]=(1 if i%2 else -1)*np.random.uniform(.5,1.1)
    p=np.array([np.random.uniform(-.5,.5),.5]); v=np.array([np.random.uniform(-4,4),0.]); out=np.zeros((nf,2)); hits=np.zeros(nf); cas=-np.ones(n); dt=1/FPS/SUB; lib=-1.; dern=-1.
    for f in range(nf):
        for s in range(SUB):
            t=(f*SUB+s)*dt; v[1]-=g*dt; p+=v*dt; rad=np.sqrt(p[0]**2+p[1]**2)+1e-9
            if lib>=0: continue
            for i in range(n):
                if cas[i]>=0: continue
                if rad>RA[i]+.02: cas[i]=t; hits[f]=max(hits[f],2.); continue
                if rad<RA[i]-R-TH-.3: break
                a=np.arctan2(p[1],p[0])-(A[i]+W[i]*t); a=(a+np.pi)%(2*np.pi)-np.pi; nx=0.;ny=0.;pen=0.
                if abs(a)>trou/2:
                    pen=rad+R+TH-RA[i]; nx=-p[0]/rad; ny=-p[1]/rad
                else:
                    for q in(-1,1):
                        b=A[i]+W[i]*t+q*trou/2; ex=p[0]-RA[i]*np.cos(b); ey=p[1]-RA[i]*np.sin(b); l=np.sqrt(ex*ex+ey*ey)+1e-9
                        if R+TH-l>pen: pen=R+TH-l; nx=ex/l; ny=ey/l
                if pen>0:
                    p[0]+=nx*pen; p[1]+=ny*pen; vn=v[0]*nx+v[1]*ny
                    if vn<0:
                        v[0]-=2*vn*nx; v[1]-=2*vn*ny; sp=np.sqrt(v[0]**2+v[1]**2); k=min(max(sp,9.),13.)/sp; v*=k
                        if t-dern>.06: hits[f]=max(hits[f],1.); dern=t
            if cas[n-1]>=0: lib=t
        out[f]=p
        if lib>=0 and f/FPS>lib+3.2: return out[:f],hits[:f],cas,A,W,lib
    return out,hits,cas,A,W,lib
def note(z):
    s,a=z; o,h,c,_,_,l=jeu(s,*a); T=a[1]
    if l<0 or l>T-.15: return -99,s
    d=np.diff(np.r_[0,c]); return -abs(T-.7-l)*2-max(d.max()-9,0)-max(3-d[-1],0),s
def main(cle,n=11,T=45,trou=.95,g=11.,seed=0):
    a=(n,float(T),trou,g,int((T+5)*FPS),2.1,.62)
    with Pool(4) as p: b=max(p.map(note,[(seed*100000+i,a) for i in range(4000)],chunksize=50))
    o,h,c,A,W,l=jeu(b[1],*a); print(cle,b,'sortie',round(l,2),'rebonds',int((h==1).sum()),np.round(np.diff(np.r_[0,c]),1)); o.astype(np.float32).tofile(f'data/{cle}.bin')
    json.dump(dict(type='evasion',n=len(o),T=T,R=R,th=TH,trou=trou,ra=[2.1+.62*i for i in range(n)],A=A.tolist(),W=W.tolist(),cas=c.tolist(),hits=h.tolist(),lib=l,duree=len(o)/FPS),open(f'data/{cle}.json','w'))
if __name__=='__main__': note((0,(3,5.,.9,9.,30,2.1,.6))); main(sys.argv[1])
