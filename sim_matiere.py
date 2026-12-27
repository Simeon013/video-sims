# Un meme objet dans 3 matieres, soumis a la meme action (methode des points materiels, 3D)
import numpy as np, json, sys
from numba import njit
from multiprocessing import Pool
from PIL import Image, ImageFilter
G=32; DX=1/G; NX,NY,NZ=68,70,26; FPS=30; SOL=4*DX; ZC=NZ*DX/2; XC=NX*DX/2; HB=.62; RB=.045; PAS=.205
# mu, lambda, seuil (deformation), genre : 0 elastique, 1 plastique, 2 visqueux, 3 casse en grains ; sous-pas
MAT=dict(JELLY=(75.,190.,9.,0,60),CLAY=(170.,260.,.035,1,75),HONEY=(60.,220.,.13,2,60),SAND=(170.,230.,.045,3,75),ICE=(330.,430.,.03,3,100),RUBBER=(210.,320.,9.,0,85),BUTTER=(100.,240.,.02,1,65))
@njit(fastmath=True,cache=True)
def propre(a,V):
    """Valeurs et vecteurs propres d'une matrice symetrique 3x3 (Jacobi)"""
    for i in range(3):
        for j in range(3): V[i,j]=1. if i==j else 0.
    for _ in range(4):
        for p,q in((0,1),(0,2),(1,2)):
            if abs(a[p,q])<1e-9: continue
            th=(a[q,q]-a[p,p])/(2*a[p,q]); t=(1. if th>=0 else -1.)/(abs(th)+np.sqrt(th*th+1)); c=1/np.sqrt(t*t+1); s=t*c
            for k in range(3): x=a[k,p]; y=a[k,q]; a[k,p]=c*x-s*y; a[k,q]=s*x+c*y
            for k in range(3): x=a[p,k]; y=a[q,k]; a[p,k]=c*x-s*y; a[q,k]=s*x+c*y
            for k in range(3): x=V[k,p]; y=V[k,q]; V[k,p]=c*x-s*y; V[k,q]=s*x+c*y
@njit(fastmath=True,cache=True)
def image(x,v,C,B,dom,res,vol,mu,la,seuil,genre,dt,nsub,act,yo,vo,gr,gm):
    n=len(x); T=np.zeros((3,3)); V=np.zeros((3,3)); F=np.zeros((3,3)); M=np.zeros((3,3)); w=np.zeros((3,3)); e=np.zeros(3); k4=4*G*G; force=0.
    for s in range(nsub):
        y0=yo+vo*dt*s; gr[:]=0; gm[:]=0
        for p in range(n):
            # contrainte (deformation logarithmique)
            for i in range(3):
                for j in range(3): M[i,j]=B[p,i,j]
            propre(M,V); tr=0.
            for i in range(3): e[i]=.5*np.log(min(max(M[i,i],1e-3),1e3)); tr+=e[i]
            d0=e[0]-tr/3; d1=e[1]-tr/3; d2=e[2]-tr/3; nd=np.sqrt(d0*d0+d1*d1+d2*d2)+1e-12; f=1.; plast=False
            if genre==1 and nd>seuil: f=seuil/nd; plast=True
            elif genre==2: f=np.exp(-dt/seuil); plast=True
            elif genre==3:
                if dom[p]<1:
                    y=seuil*res[p]
                    if nd>y: dom[p]+=(nd-y)*14; f=y/nd; plast=True
                    if tr>.05: dom[p]=1.
                else:
                    plast=True
                    if tr>=0: f=0.; tr=0.
                    else: f=min(1.,-tr*(3*la+2*mu)/(2*mu)*.42/nd)
            if plast:
                e[0]=d0*f+tr/3; e[1]=d1*f+tr/3; e[2]=d2*f+tr/3
                for i in range(3):
                    for j in range(3): B[p,i,j]=V[i,0]*V[j,0]*np.exp(2*e[0])+V[i,1]*V[j,1]*np.exp(2*e[1])+V[i,2]*V[j,2]*np.exp(2*e[2])
            for i in range(3):
                for j in range(3): T[i,j]=-dt*k4*vol*(V[i,0]*V[j,0]*(2*mu*e[0]+la*tr)+V[i,1]*V[j,1]*(2*mu*e[1]+la*tr)+V[i,2]*V[j,2]*(2*mu*e[2]+la*tr))+vol*C[p,i,j]
            b0=int(x[p,0]*G-.5); b1=int(x[p,1]*G-.5); b2=int(x[p,2]*G-.5)
            for a,b in((0,b0),(1,b1),(2,b2)): fx=x[p,a]*G-b; w[0,a]=.5*(1.5-fx)**2; w[1,a]=.75-(fx-1)**2; w[2,a]=.5*(fx-.5)**2
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        q=w[i,0]*w[j,1]*w[k,2]; ax=(b0+i)*DX-x[p,0]; ay=(b1+j)*DX-x[p,1]; az=(b2+k)*DX-x[p,2]; I=b0+i;J=b1+j;K=b2+k; gm[I,J,K]+=q*vol
                        for a in range(3): gr[I,J,K,a]+=q*(vol*v[p,a]+T[a,0]*ax+T[a,1]*ay+T[a,2]*az)
        for I in range(NX):
            for J in range(NY):
                for K in range(NZ):
                    m=gm[I,J,K]
                    if m<=0: continue
                    vx=gr[I,J,K,0]/m; vy=gr[I,J,K,1]/m-9.8*dt; vz=gr[I,J,K,2]/m; X=I*DX; Y=J*DX
                    if act==1: # boule
                        ax=X-XC; ay=Y-y0; az=K*DX-ZC; r=np.sqrt(ax*ax+ay*ay+az*az)
                        if r<.27: ax/=r; ay/=r; az/=r; vn=vx*ax+(vy-vo)*ay+vz*az; (vn<0) and True; vn=min(vn,0.); force-=vn*m; vx-=vn*ax; vy-=vn*ay; vz-=vn*az
                    elif Y>y0 and abs(X-XC)<.72 and vy>min(vo,0) - 0.: 
                        force+=(vy-vo)*m; vy=vo if vo<=0 else min(vy,vo); vx*=.9; vz*=.9
                    if act==2: # grille de barres
                        u=(X-XC)/PAS; ax=(u-np.round(u))*PAS; ay=Y-HB; r=np.sqrt(ax*ax+ay*ay)
                        if r<RB+.3*DX: r+=1e-6; vn=min((vx*ax+vy*ay)/r,0.); vx-=vn*ax/r; vy-=vn*ay/r; vx*=.98; vy*=.98; vz*=.98
                    if Y<=SOL: vy=max(vy,0.); vx*=.8; vz*=.8
                    if I<3: vx=max(vx,0.)
                    if I>NX-4: vx=min(vx,0.)
                    if K<3: vz=max(vz,0.)
                    if K>NZ-4: vz=min(vz,0.)
                    if J>NY-4: vy=min(vy,0.)
                    gr[I,J,K,0]=vx; gr[I,J,K,1]=vy; gr[I,J,K,2]=vz
        for p in range(n):
            b0=int(x[p,0]*G-.5); b1=int(x[p,1]*G-.5); b2=int(x[p,2]*G-.5)
            for a,b in((0,b0),(1,b1),(2,b2)): fx=x[p,a]*G-b; w[0,a]=.5*(1.5-fx)**2; w[1,a]=.75-(fx-1)**2; w[2,a]=.5*(fx-.5)**2
            for a in range(3):
                v[p,a]=0
                for b in range(3): M[a,b]=0
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        q=w[i,0]*w[j,1]*w[k,2]; ax=(b0+i)*DX-x[p,0]; ay=(b1+j)*DX-x[p,1]; az=(b2+k)*DX-x[p,2]
                        for a in range(3): g=q*gr[b0+i,b1+j,b2+k,a]; v[p,a]+=g; M[a,0]+=g*ax*k4; M[a,1]+=g*ay*k4; M[a,2]+=g*az*k4
            for a in range(3):
                x[p,a]+=dt*v[p,a]; hi=(NX,NY,NZ)[a]*DX-2.1*DX; x[p,a]=min(max(x[p,a],2.1*DX),hi)
                for b in range(3): C[p,a,b]=M[a,b]; F[a,b]=(1. if a==b else 0.)+dt*M[a,b]
            for i in range(3):
                for j in range(3): M[i,j]=F[i,0]*B[p,0,j]+F[i,1]*B[p,1,j]+F[i,2]*B[p,2,j]
            for i in range(3):
                for j in range(3): B[p,i,j]=M[i,0]*F[j,0]+M[i,1]*F[j,1]+M[i,2]*F[j,2]
    return force/nsub
def objet(nom,taille,bas):
    s=Image.open(f'sujets/{nom}.png').convert('RGBA'); s=s.crop(s.getbbox()); k=360/max(s.size); s=s.resize((int(s.width*k),int(s.height*k)),Image.LANCZOS); W,H=s.size
    pad=Image.new('L',(W+80,H+80)); pad.paste(s.split()[3],(40,40)); fl=np.asarray(pad.filter(ImageFilter.GaussianBlur(17)))[40:-40,40:-40]/255.; a=np.asarray(s); pas=DX/1.62; ech=taille/360; P=[];C=[]; r=np.random.default_rng(1)
    for i in np.arange(0,W*ech,pas):
        for j in np.arange(0,H*ech,pas):
            u,v=int(i/ech),int(j/ech)
            if a[v,u,3]<128: continue
            ep=.15*np.sqrt(max(fl[v,u]-.42,0)/.58)+.02
            for z in np.arange(pas/2,ep,pas):
                for sg in(-1,1): P.append((XC-W*ech/2+i,bas+H*ech-j,ZC+sg*z)); C.append(a[v,u,:3])
    P=np.array(P); P[:,0]+=XC-P[:,0].mean(); P=P+r.uniform(-.2,.2,(len(P),3))*pas; return P,np.array(C),pas**3
def trajet(act,t):
    """Hauteur de l'outil a l'instant t"""
    if act==0:
        h,b,d=1.22,SOL+.2,2.3
        if t<d: k=t/d; return h+(b-h)*(k*.6+.4*k*k*(3-2*k))
        return b if t<d+.45 else min(h+.15,b+1.5*(t-d-.45)**1.5)
    if act==1:
        d=.95; h=1.75; b=SOL+.33
        if t<.35: return h
        if t<d: return h-(h-b)*((t-.35)/(d-.35))**2
        k=t-d; return b+max(0,.9*k-1.6*k*k) if k<.5625 else b
    h,b,d=1.68,HB+.1,3.6; k=min(t/d,1); return h+(b-h)*k
def essai(z):
    nom,mat,act,taille,duree=z; mu,la,se,ge,sub=MAT[mat]; bas=SOL+.005 if act!=2 else HB+RB+.03
    x,col,vol=objet(nom,taille,bas); n=len(x); v=np.zeros((n,3)); C=np.zeros((n,3,3)); B=np.tile(np.eye(3),(n,1,1)); g=np.random.default_rng(3); res=np.repeat(g.uniform(.6,1.7,(12,12)).ravel(),1)[(np.clip((x[:,0]-.5)*11,0,11).astype(int)*12+np.clip(x[:,1]*11,0,11).astype(int))]; dom=np.zeros(n)
    gr=np.zeros((NX,NY,NZ,3)); gm=np.zeros((NX,NY,NZ)); out=[]; F=[]; Y=[]
    for f in range(int(duree*FPS)):
        out.append((x*10000).astype(np.int16)); y0=trajet(act,f/FPS); Y.append(y0); F.append(image(x,v,C,B,dom,res,vol,mu,la,se,ge,1/FPS/sub,sub,act,y0,(trajet(act,(f+1)/FPS)-y0)*FPS,gr,gm))
    print(nom,mat,n,'grains, haut final',round(float(np.percentile(x[:,1],99)),2),'abime',round(float((dom>=1).mean()),2),flush=True); return np.array(out),col,F,Y
def main(cle,objet,article,matieres,action,theme,taille=.86,duree=5.2,question='WHICH ONE WAS BEST?'):
    act=dict(press=0,ball=1,grid=2)[action]
    with Pool(3) as p: R=p.map(essai,[(objet,m,act,taille,duree) for m in matieres])
    np.concatenate([r[0].ravel() for r in R]).tofile(f'data/{cle}.bin'); nf=len(R[0][0])
    json.dump(dict(type='matiere',n=3*nf,nf=nf,nb=len(R[0][1]),col=R[0][1].tolist(),act=act,outil=[r[3] for r in R],force=[r[2] for r in R],mat=matieres,article=article,theme=theme,question=question,sol=SOL,xc=XC,zc=ZC,hb=HB,rb=RB,pas=PAS,r=(R[0][0][0].max()*0+DX/1.62*.66),duree=3*nf/FPS),open(f'data/{cle}.json','w'))
if __name__=='__main__': main(sys.argv[1],**json.load(open('episodes.json'))[sys.argv[1]])
