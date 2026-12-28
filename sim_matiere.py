# 10 manches : un objet, une matiere, un outil, et la part de l'objet qui survit (methode des points materiels, 3D)
import numpy as np, json, sys
from numba import njit
from multiprocessing import Pool
from PIL import Image, ImageFilter
G=32; DX=1/G; NX,NY,NZ=68,70,26; FPS=30; SOL=4*DX; ZC=NZ*DX/2; XC=NX*DX/2; HB=.62; RB=.045; PAS=.205
# mu, lambda, seuil, genre : 0 elastique, 1 plastique, 2 visqueux (seuil = temps), 3 casse en grains
MAT=dict(JELLY=(75.,190.,9.,0),RUBBER=(210.,320.,9.,0),FOAM=(45.,40.,9.,0),CLAY=(170.,260.,.035,1),BUTTER=(100.,240.,.02,1),WAX=(230.,300.,.022,1),GOLD=(400.,460.,.012,1),HONEY=(60.,220.,.13,2),SLIME=(40.,200.,.45,2),LAVA=(80.,240.,.25,2),WATER=(8.,220.,.004,2),SAND=(170.,230.,.045,3),ICE=(330.,430.,.03,3),SNOW=(100.,130.,.03,3),CHOCOLATE=(230.,300.,.06,3),GLASS=(360.,420.,.017,3))
SPECIAL=('STEEL','DIAMOND'); OUTIL=dict(press=0,ball=1,grid=2,cannon=3,roller=4,mixer=5); DUREE=[3.4,2.9,3.9,2.8,3.7,3.9]
# Chaque manche prend son temps : l'objet presente, l'action a vitesse tranquille, le resultat
RAL=[1.3,1.25,1.2,1.35,1.2,1.15]; INTRO=54; RESTE=36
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
def image(x,v,C,B,dom,res,vol,mu,la,seuil,genre,dt,nsub,act,xo,ux,yo,vo,an,om,gr,gm):
    n=len(x); T=np.zeros((3,3)); V=np.zeros((3,3)); F=np.zeros((3,3)); M=np.zeros((3,3)); w=np.zeros((3,3)); e=np.zeros(3); k4=4*G*G; force=0.
    for s in range(nsub):
        y0=yo+vo*dt*s; x0=xo+ux*dt*s; ca=np.cos(an+om*dt*s); sa=np.sin(an+om*dt*s); gr[:]=0; gm[:]=0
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
                    if act==1 or act==3: # boule
                        ax=X-x0; ay=Y-y0; az=K*DX-ZC; r=np.sqrt(ax*ax+ay*ay+az*az)
                        if r<.27: ax/=r; ay/=r; az/=r; vn=min((vx-ux)*ax+(vy-vo)*ay+vz*az,0.); force-=vn*m; vx-=vn*ax; vy-=vn*ay; vz-=vn*az
                    elif act==4: # rouleau
                        ax=X-x0; ay=Y-y0; r=np.sqrt(ax*ax+ay*ay)
                        if r<.3+.3*DX: q=-ux/.3; vx=ux-q*ay; vy=min(q*ax,0.) if ay<0 else q*ax; vz*=.5; force+=m*abs(ux)
                    elif act==5: # melangeur
                        ax=X-XC; ay=Y-y0; az=K*DX-ZC
                        for z in range(2):
                            c1=ca if z==0 else -sa; s1=sa if z==0 else ca; h=min(max(ax*c1+az*s1,-.36),.36); rx=ax-h*c1; rz=az-h*s1; r=np.sqrt(rx*rx+ay*ay+rz*rz)
                            if r<.05+.55*DX: vx=-om*h*s1; vz=om*h*c1; vy=vo; force+=m*3
                        if ay>0 and ax*ax+az*az<.0036: vx=0.;vz=0.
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
    """Position (x, y) et angle de l'outil a l'instant t"""
    if act==0:
        h,b,d=1.16,SOL+.2,1.6
        if t<d: k=t/d; return XC,h+(b-h)*(k*.6+.4*k*k*(3-2*k)),0.
        return XC,b if t<d+.35 else min(h+.15,b+2*(t-d-.35)**1.5),0.
    if act==1:
        d=.75; h=1.7; b=SOL+.33
        if t<.2: return XC,h,0.
        if t<d: return XC,h-(h-b)*((t-.2)/(d-.2))**2,0.
        k=t-d; return XC,b+max(0,.9*k-1.6*k*k) if k<.5625 else b,0.
    if act==2: k=min(t/2.7,1); return XC,1.6+(HB+.1-1.6)*k,0.
    if act==3: return -.45+max(t-.25,0)*3.4,SOL+.42,0.
    if act==4: return -.4+t*.86,SOL+.37,-t*.86/.3
    k=min(t/1.7,1); return XC,1.15+(SOL+.1-1.15)*k*k*(3-2*k),t*9.
def essai(z):
    nom,mat,act,taille=z; bas=SOL+.005 if act!=2 else HB+RB+.03; x,col,vol=objet(nom,taille if act!=2 else taille*.88,bas); n=len(x); nf=int((DUREE[act] if mat not in SPECIAL else 4.8)*FPS*RAL[act]); fs=FPS*RAL[act]
    if mat in SPECIAL: # l'objet ne bouge pas, c'est la presse qui casse
        haut=x[:,1].max()+.012; Y=[max(haut,1.16-(1.16-haut)*min(f/fs/.9,1)) for f in range(nf)]; return np.repeat((x*10000).astype(np.int16)[None],nf,0),col,[0 if f/fs<.9 else min((f/fs-.9)/1.1,1) for f in range(nf)],[(XC,y,0.) for y in Y],[1.]*nf,INTRO/FPS+(.9+1.25)*RAL[act]
    mu,la,se,ge=MAT[mat]; sub=int((60*np.sqrt(la+2*mu)/18.4+(6 if act<3 else 14))/RAL[act])+1; v=np.zeros((n,3)); C=np.zeros((n,3,3)); B=np.tile(np.eye(3),(n,1,1)); g=np.random.default_rng(3); res=g.uniform(.6,1.7,144)[np.clip((x[:,0]-.5)*11,0,11).astype(int)*12+np.clip(x[:,1]*11,0,11).astype(int)]; dom=np.zeros(n)
    i=g.integers(0,n,9000); j=g.integers(0,n,(9000,60)); d=np.linalg.norm(x[j]-x[i][:,None],axis=2); ok=(d>.09)&(d<.17); w=ok.any(1); i=i[w]; j=j[w,ok[w].argmax(1)]; d0=np.linalg.norm(x[i]-x[j],axis=1)
    gr=np.zeros((NX,NY,NZ,3)); gm=np.zeros((NX,NY,NZ)); out=[]; F=[]; Y=[]; V=[]
    for f in range(nf):
        q=np.linalg.norm(x[i]-x[j],axis=1)/d0; V.append(float(np.clip((((q>.78)&(q<1.28)).mean()-.2)/.8,.01,.97))); out.append((x*10000).astype(np.int16)); a=trajet(act,f/fs); b=trajet(act,(f+1)/fs); Y.append(a); F.append(image(x,v,C,B,dom,res,vol,mu,la,se,ge,1/fs/sub,sub,act,a[0],(b[0]-a[0])*fs,a[1],(b[1]-a[1])*fs,a[2],(b[2]-a[2])*fs,gr,gm))
    print(nom,mat,act,n,'grains, survie',round(V[-1]*100),'%',flush=True); return np.array(out),col,F,Y,V,-1.
def main(cle,manches,taille=.8):
    """manches : liste de [objet, article, matiere, outil, couleur du fond, couleur du socle]"""
    with Pool(4) as p: R=p.map(essai,[(o,m,OUTIL[a],taille) for o,_,m,a,_,_ in manches],chunksize=1)
    M=[]; deb=0; f0=0
    with open(f'data/{cle}.bin','wb') as h:
        for (o,art,m,a,c1,c2),(x,col,F,Y,V,casse) in zip(manches,R): x.tofile(h); ns=len(x); nf=INTRO+ns+RESTE; pad=lambda z,d,e:[d]*INTRO+list(z)+[e]*RESTE; F=pad(F,0,0); Y=pad(Y,Y[0],Y[-1]); V=pad(V,V[0],V[-1]); M.append(dict(article=art,mat=m,act=OUTIL[a],c1=c1,c2=c2,f0=f0,nf=nf,ns=ns,nb=len(col),deb=deb,col=col.tolist(),force=F,outil=Y,survie=V,casse=casse)); deb+=x.size; f0+=nf
    fin=100; json.dump(dict(type='labo',n=f0+fin,manches=M,sol=SOL,xc=XC,zc=ZC,hb=HB,rb=RB,intro=INTRO,pas=PAS,r=DX/1.62*.66,duree=(f0+fin)/FPS),open(f'data/{cle}.json','w')); print(cle,round((f0+fin)/FPS,1),'s',[(z['mat'],round(z['survie'][-1]*100)) for z in M])
if __name__=='__main__': main(sys.argv[1],**json.load(open('episodes.json'))[sys.argv[1]])
