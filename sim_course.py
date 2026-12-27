import numpy as np, json, sys
from numba import njit
from multiprocessing import Pool
R=.44; FPS=30; SUB=20; X=5.
PAYS=['BR','US','IN','JP','NG','FR','DE','AR']
def piste():
    S=[];C=[];M=[]  # segments (x1,y1,x2,y2) ; plots (x,y,r,rebond) ; moulins (x,y,L,w,phase)
    y=-3.
    def zig(y,n,l=6.9,pente=1.5,pas=2.9):
        for i in range(n):
            if i%2==0: S.append((-X,y,-X+l,y-pente))
            else: S.append((X,y,X-l,y-pente))
            y-=pas
        return y-.4
    def plots(y,n,rb=.55,r=.27,dx=2.):
        for j in range(n):
            for x in np.arange(-4 if j%2==0 else -5,5.1,dx): C.append((x,y-j*1.75,r,rb))
        return y-n*1.75-.8
    y=zig(y,3); y=plots(y,4)
    y-=1.2; M.extend([(-2.6,y,1.75,2.6,0),(2.6,y,1.75,-2.6,.7)]); y-=3.9; M.append((0,y,1.9,3.,.3)); C.extend([(-4.1,y,.45,1.15),(4.1,y,.45,1.15)]); y-=3.2
    S.extend([(-X,y,-1.05,y-2.6),(X,y,1.05,y-2.6)]); y-=5; M.append((0,y,1.6,-3.4,0)); y-=3.
    for a,b in((-3,0),(0,-.9),(3,0),(-1.5,-2.3),(1.5,-2.3),(-3.4,-3.4),(3.4,-3.4),(0,-4.1)): C.append((a,y+b,.55,1.25))
    y-=6.4; y=zig(y,3); M.extend([(-2.6,y-1,1.75,-3.,0),(2.6,y-1,1.75,3.,.5)]); y-=4.4; y=plots(y,2)
    return np.array(S),np.array(C),np.array(M),y-1.5
SEG,PLO,MOU,ARR=piste()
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
    n=len(p); out=np.zeros((nf,n,3),np.float32); w=np.zeros(n); a=np.zeros(n); dt=1/FPS/SUB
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
        for i in range(n): out[f,i,0]=p[i,0];out[f,i,1]=p[i,1];out[f,i,2]=a[i]
        imps[f]=imp
    return out
def essai(s,nf=1100):
    r=np.random.default_rng(s); x=np.linspace(-3.9,3.9,8)[r.permutation(8)]; p=np.stack([x,-1.1+r.uniform(0,.6,8)],1); v=r.uniform(-.6,.6,(8,2)); arr=-np.ones(8); imps=np.zeros((nf,8)); o=course(p,v,SEG,PLO,MOU,ARR,nf,1.6,arr,imps); return o,arr,imps
def note(s):
    o,arr,_=essai(s)
    if (arr<0).sum()>2: return -9,s,0,0,0
    a=np.sort(np.where(arr<0,99,arr)); l=o[:int(a[0]*FPS),:,1].argmin(1)[60:]; ch=int((np.diff(l)!=0).sum()); w=int(np.where(arr<0,99,arr).argmin()); tard=int((np.diff(l[-130:])!=0).sum())
    sc=min(ch,14)*.4+tard*2-abs(a[0]-21)*.7-(a[-3]-a[0])*.8-(a[1]-a[0])*3; return sc,s,float(a[0]),ch,w
if __name__=='__main__':
    note(0)
    with Pool(4) as po: L=po.map(note,range(1600))
    g=[z for z in L if z[0]>-9]; print('piste',ARR,'valides',len(g),'temps',np.percentile([z[2] for z in g],[5,50,95]),'victoires',np.bincount([z[4] for z in g]))
    b=max(L); print('choix',b,PAYS[b[4]]); o,arr,imps=essai(b[1]); nf=int((b[2]+3.4)*FPS); o=o[:nf]; o.tofile('data/course.bin')
    ev=[(f/FPS,float(imps[f,i]),float(o[f,i,0]),i,float(o[f,i,1])) for f in range(1,nf) for i in range(8) if imps[f,i]>2.2 and imps[f-1,i]<2.2]
    json.dump(dict(n=nf,R=R,X=X,seg=SEG.tolist(),plo=PLO.tolist(),mou=MOU.tolist(),arr=ARR,t=[float(z) for z in arr],pays=PAYS,gag=b[4],tg=1.6,ev=ev,duree=nf/FPS),open('data/course.json','w'))
