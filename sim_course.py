from banque import PAYS
import numpy as np, json, sys
from numba import njit
from multiprocessing import Pool
R=.44; FPS=30; SUB=20; X=5.
def piste(graine,nmod):
    """Circuit aleatoire : suite de modules, jamais deux fois le meme d'affilee"""
    r=np.random.default_rng(graine); S=[];C=[];M=[]; y=-2.9; prec=None; sac=[]
    for _ in range(nmod):
        if not sac: sac=list(r.permutation(['zig','plots','duo','goulot','rebonds','grand']))
        k=sac.pop() if sac[-1]!=prec else sac.pop(0); prec=k; c=int(r.choice([-1,1])); w=r.uniform(2.4,3.4)
        if k=='zig':
            for i in range(int(r.integers(2,4))): S.append((-X*c,y,(-X+6.8)*c,y-1.55)); c=-c; y-=2.9
            y-=.5
        if k=='plots':
            n=int(r.integers(3,5))
            for j in range(n):
                for x in np.arange(-4 if j%2==0 else -5,5.1,2.): C.append((x,y-.4-j*1.75,.27,.55))
            y-=n*1.75+.9
        if k=='duo': y-=1.7; M.extend([(-2.6,y,1.75,w*c,0),(2.6,y,1.75,-w*c,.7)]); y-=2.7
        if k=='goulot': S.extend([(-X,y,-1.1,y-2.7),(X,y,1.1,y-2.7)]); y-=5.; M.append((0,y,1.6,w*c,0)); y-=2.6
        if k=='rebonds':
            for a,b in((-3,0),(0,-.9),(3,0),(-1.5,-2.4),(1.5,-2.4),(-3.5,-3.6),(3.5,-3.6),(0,-4.3)): C.append((a,y-.6+b,.55,1.2))
            y-=6.1
        if k=='grand': y-=2.7; M.append((0,y,2.5,w*.8*c,.3)); C.extend([(-4.15,y+.4,.4,1.15),(4.15,y+.4,.4,1.15)]); y-=3.4
    return np.array(S or [(99.,99.,99.,98.)],float),np.array(C or [(99.,99.,.1,0.)],float),np.array(M or [(99.,99.,1.,0.,0.)],float),y-.8
EP=json.load(open('episodes.json'))[sys.argv[1]]; SEG,PLO,MOU,ARR=piste(EP['piste'],EP['modules']); NF=int((EP['cible']*1.5+4)*FPS); TG=1.15
@njit(cache=True,fastmath=True)
def contact(p,v,w,i,qx,qy,rr,vx,vy,e,imp):
    dx=p[i,0]-qx; dy=p[i,1]-qy; l=np.sqrt(dx*dx+dy*dy)+1e-9
    if l<R+rr:
        nx=dx/l; ny=dy/l; p[i,0]+=nx*(R+rr-l); p[i,1]+=ny*(R+rr-l); rx=v[i,0]-vx; ry=v[i,1]-vy; vn=rx*nx+ry*ny
        if vn<0:
            k=e if vn<-1.2 or e>1 else 0.; v[i,0]-=(1+k)*vn*nx; v[i,1]-=(1+k)*vn*ny
            if -vn>imp[i]: imp[i]=-vn
        tx=-ny; ty=nx; vt=rx*tx+ry*ty; w[i]+=(vt/R-w[i])*.06
@njit(cache=True,fastmath=True)
def course(p,v,SEG,PLO,MOU,ARR,nf,tg,arr,imps):
    n=len(p); out=np.zeros((nf,n,3),np.float32); w=np.zeros(n); a=np.zeros(n); lent=np.zeros(n); dt=1/FPS/SUB
    for f in range(nf):
        imp=np.zeros(n)
        for s in range(SUB):
            t=(f*SUB+s)*dt; tete=p[:,1].min()
            for i in range(n):
                ec=min(p[i,1]-tete,14.); v[i,1]-=(11+.9*ec)*dt; vm=8.6+.55*ec; sp=np.sqrt(v[i,0]**2+v[i,1]**2)
                if sp>vm: v[i]*=vm/sp
                p[i]+=v[i]*dt; a[i]+=w[i]*dt
                if p[i,0]<-X+R: p[i,0]=-X+R; v[i,0]=abs(v[i,0])*.5
                if p[i,0]>X-R: p[i,0]=X-R; v[i,0]=-abs(v[i,0])*.5
                if t<tg and p[i,1]<-1.6+R: p[i,1]=-1.6+R; v[i,1]=abs(v[i,1])*.3
                if p[i,1]<ARR-5+R: p[i,1]=ARR-5+R; v[i,1]=abs(v[i,1])*.35; v[i,0]*=.995
                if arr[i]<0 and p[i,1]<ARR: arr[i]=t
                for k in range(len(SEG)):
                    x1,y1,x2,y2=SEG[k]
                    if p[i,1]>max(y1,y2)+1 or p[i,1]<min(y1,y2)-1: continue
                    ux=x2-x1;uy=y2-y1;h=min(max(((p[i,0]-x1)*ux+(p[i,1]-y1)*uy)/(ux*ux+uy*uy),0),1); contact(p,v,w,i,x1+h*ux,y1+h*uy,.13,0.,0.,.35,imp)
                for k in range(len(PLO)):
                    if abs(p[i,1]-PLO[k,1])<1.2: contact(p,v,w,i,PLO[k,0],PLO[k,1],PLO[k,2],0.,0.,PLO[k,3],imp)
                for k in range(len(MOU)):
                    mx,my,L,om,ph=MOU[k]
                    if abs(p[i,1]-my)>L+1: continue
                    for z in range(2):
                        an=ph+om*t+z*np.pi/2; ux=np.cos(an);uy=np.sin(an); h=min(max((p[i,0]-mx)*ux+(p[i,1]-my)*uy,-L),L); contact(p,v,w,i,mx+h*ux,my+h*uy,.15,-om*h*uy,om*h*ux,.3,imp)
            for i in range(n):
                for j in range(i+1,n):
                    dx=p[j,0]-p[i,0];dy=p[j,1]-p[i,1];l=np.sqrt(dx*dx+dy*dy)+1e-9
                    if l<2*R:
                        nx=dx/l;ny=dy/l;s=(2*R-l)/2;p[i,0]-=nx*s;p[i,1]-=ny*s;p[j,0]+=nx*s;p[j,1]+=ny*s;vn=(v[j,0]-v[i,0])*nx+(v[j,1]-v[i,1])*ny
                        if vn<0:
                            q=vn*.8; v[i,0]+=q*nx;v[i,1]+=q*ny;v[j,0]-=q*nx;v[j,1]-=q*ny
                            if -vn>imp[i]: imp[i]=-vn
        for i in range(n): # coup de pouce si une bille reste coincee
            lent[i]=lent[i]+1 if v[i,0]**2+v[i,1]**2<.5 and f/FPS>tg+.5 and arr[i]<0 else 0
            if lent[i]>14: v[i,0]+=3.5*np.sin(f*1.7+i*2.1); v[i,1]+=3.5; lent[i]=0
        for i in range(n): out[f,i,0]=p[i,0];out[f,i,1]=p[i,1];out[f,i,2]=a[i]
        imps[f]=imp
    return out
def essai(s,nf=NF):
    r=np.random.default_rng(s); x=np.linspace(-3.9,3.9,8)[r.permutation(8)]; p=np.stack([x,r.uniform(.6,3.2,8)],1); v=np.stack([r.uniform(-1,1,8),np.full(8,-2.)],1); arr=-np.ones(8); imps=np.zeros((nf,8)); o=course(p,v,SEG,PLO,MOU,ARR,nf,TG,arr,imps); return o,arr,imps
def note(s):
    # le choix se fait sur le suspense, jamais sur le pays gagnant
    o,arr,_=essai(s)
    if (arr<0).sum()>3: return -99,s,0,0
    a=np.sort(np.where(arr<0,99,arr)); l=o[:int(a[0]*FPS),:,1].argmin(1)[60:]; ch=int((np.diff(l)!=0).sum()); tard=int((np.diff(l[-110:])!=0).sum())
    return min(ch,16)*.35+min(tard,4)*2-abs(a[0]-EP['cible'])*.8-(a[1]-a[0])*2.5-(a[2]-a[1])*1.,s,float(a[0]),ch
if __name__=='__main__':
    nom=sys.argv[1]; note(0)
    with Pool(4) as po: L=po.map(note,range(200 if EP['modules']>10 else 800),chunksize=5)
    g=[z for z in L if z[0]>-99]; b=max(L); o,arr,imps=essai(b[1]); cl=[int(i) for i in np.argsort(np.where(arr<0,99,arr))]; Q=EP.get('q',2); fin=float(np.sort(np.where(arr<0,99,arr))[Q-1]); assert fin<90; nf=min(int((fin+3.6)*FPS),len(o)); o=o[:nf]
    print(nom,'longueur',round(-ARR),'valides',len(g),'/',len(L),'mediane',round(np.median([z[2] for z in g]),1),'| choisi',[round(float(z),1) for z in b],[EP['pays'][i] for i in cl[:2]],nf/FPS,'s',flush=True); o.tofile(f'data/{nom}.bin')
    ev=[(f/FPS,float(imps[f,i]),float(o[f,i,0]),i,float(o[f,i,1])) for f in range(1,nf) for i in range(8) if imps[f,i]>2.2 and imps[f-1,i]<2.2]
    json.dump(dict(type='course',n=nf,R=R,X=X,seg=SEG.tolist(),plo=PLO.tolist(),mou=MOU.tolist(),arr=ARR,t=[float(z) for z in arr],pays=EP['pays'],gag=cl[0],cl=cl,q=Q,fin=fin,noms=[PAYS[z] for z in EP['pays']],tg=TG,ev=ev,duree=nf/FPS,groupe=EP['groupe'],suite=EP['suite'],theme=EP['theme']),open(f'data/{nom}.json','w'))
