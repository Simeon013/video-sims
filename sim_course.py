# Course de billes, 32 familles d'obstacles tirees au hasard. Trois formats :
#   course : personne n'est elimine, on cherche les remontees ; survie : la derniere saute a chaque etape ; duel : 1 contre 1, des quarts a la finale
from banque import PAYS
import numpy as np, json, sys
from numba import njit
from multiprocessing import Pool
R=.44; FPS=36; VID=30; SUB=13; X=5.; TG=1.7; PEN=2.5 # simule a 36 images/s, montre a 30 : ralenti de 1,2
# Segment : x1 y1 x2 y2 mode amp w ph rebond tapis couleur | mode 0 fixe 1 glisse en x 2 glisse en y 3 tourne 4 balance (milieu) 5 pendule (bout 1) 6 trappe (bout 1)
# Rond : x y r rebond mode amp w ph cassable | mode 0 fixe 1 glisse en x 2 orbite 3 pendule ; Zone : x1 y1 x2 y2 ay frein genre w ph ; Portail : x y r x2 y2 bon
class T:
    def __init__(s): s.S=[];s.C=[];s.Z=[];s.P=[]
    def seg(s,a,b,c,d,mode=0,amp=0,w=0,ph=0,e=.35,tapis=0,col=0): s.S.append((a,b,c,d,mode,amp,w,ph,e,tapis,col))
    def rond(s,x,y,r=.27,e=.55,mode=0,amp=0,w=0,ph=0,cas=0): s.C.append((x,y,r,e,mode,amp,w,ph,cas))
    def zone(s,a,b,c,d,ay,fr,g,w=0,ph=0): s.Z.append((a,b,c,d,ay,fr,g,w,ph))
    def croix(s,x,y,L,w,ph=0): s.seg(x-L,y,x+L,y,3,0,w,ph,col=1); s.seg(x,y-L,x,y+L,3,0,w,ph,col=1)
def m_zig(t,y,r,c):
    for _ in range(2): t.seg(-X*c,y,(-X+6.6)*c,y-2.3); c=-c; y-=2.9
    return y-.4
def m_plots(t,y,r,c):
    n=int(r.integers(3,5)); g=r.random()<.5
    for j in range(n):
        for x in np.arange(-4 if j%2==0 else -5,5.1,2.): t.rond(x,y-.4-j*1.75,mode=int(g),amp=.8,w=2.2,ph=j*1.6)
    return y-n*1.75-.7
def m_duo(t,y,r,c): w=r.uniform(2.4,3.6); t.croix(-2.6,y-1.7,1.75,w*c); t.croix(2.6,y-1.7,1.75,-w*c,.7); return y-4.2
def m_goulot(t,y,r,c): t.seg(-X,y,-1.1,y-2.6); t.seg(X,y,1.1,y-2.6); t.croix(0,y-4.9,1.6,3*c); return y-7.2
def m_rebonds(t,y,r,c):
    for a,b in((-3,0),(0,-.9),(3,0),(-1.5,-2.4),(1.5,-2.4),(-3.5,-3.6),(3.5,-3.6),(0,-4.3)): t.rond(a,y-.6+b,.5,1.)
    return y-5.9
def m_roue(t,y,r,c): t.croix(0,y-2.7,2.5,2.4*c,.3); t.rond(-4.15,y-2.3,.4,1.15); t.rond(4.15,y-2.3,.4,1.15); return y-5.8
def m_tapis(t,y,r,c):
    for _ in range(3): t.seg(-X*c,y-.6,2.9*c,y-.6,tapis=6.5*c,col=2); c=-c; y-=2.1
    return y-.6
def m_trampo(t,y,r,c):
    for a in(-2.95,0,2.95): t.seg(a-.7,y-2.2,a+.7,y-2.2+.9*c,e=1.,col=3)
    for a in(-1.7,1.7): t.seg(a-.7,y-4.9,a+.7,y-4.9-.9*c,e=1.,col=3)
    return y-6.
def m_navettes(t,y,r,c):
    for j in range(3): t.seg(-1.9,y-.8-j*2,1.9,y-.8-j*2+.25*c,1,2.9,1.7+.4*j,j*2.1,col=4); c=-c
    return y-6.4
def m_pendules(t,y,r,c):
    for j,a in enumerate((-3,0,3)): t.seg(a,y,a,y-2.6,5,.95,2.6,j*1.3,col=5); t.rond(a,y,.62,.9,3,2.9,2.6,j*1.3)
    return y-4.8
def m_trappe(t,y,r,c): t.seg(-X,y-1.4,-.04,y-1.4,6,-1.35,2.6,0,col=6); t.seg(X,y-1.4,.04,y-1.4,6,1.35,2.6,0,col=6); return y-6.6
def m_bonbons(t,y,r,c):
    for j in range(4):
        for x in np.arange(-4.5 if j%2==0 else -4.05,4.7,.92): t.rond(x,y-.6-j*.82,.4,.35,cas=1)
    return y-4.6
def m_vent(t,y,r,c): t.zone(-X if c>0 else .2,y-5,-.2 if c>0 else X,y,19,.6,0,2.2,0); t.zone(.2 if c>0 else -X,y-5,X if c>0 else -.2,y,19,.6,0,2.2,3.14); t.seg(0,y-.2,0,y-4.6); return y-5.8
def m_miel(t,y,r,c): t.zone(-X if c>0 else -1.2,y-3.6,1.2 if c>0 else X,y-.4,0,5.5,1); t.seg(1.2*c,y-.3,1.2*c,y-3.4); t.croix(3.1*c,y-2,1.2,4*c); return y-4.8
def m_portails(t,y,r,c):
    k=r.permutation(3)
    for j,a in enumerate((-3.2,0,3.2)): b=k[j]>0; t.P.append((a,y-2.2,.85,r.uniform(-3,3),y-8.2 if b else y-.2,float(b)))
    for a in(-1.6,1.6): t.rond(a,y-1.5,.4,1.1)
    for x in(-4,-2,0,2,4): t.rond(x,y-4.6)
    for x in(-3,-1,1,3): t.rond(x,y-6.2)
    return y-7.6
def m_orbites(t,y,r,c):
    for s in(-1,1):
        for j in range(5): t.rond(2.5*s,y-2.2,.36,.8,2,1.65,2.1*c*s,j*2*np.pi/5)
    return y-5.
def m_bascules(t,y,r,c):
    for j,(a,b) in enumerate(((-2.5,1.2),(2.5,1.2),(0,3.4))): t.seg(a-1.5,y-b,a+1.5,y-b,4,1.,2.8,j*2.,col=4)
    return y-5.
def m_flippers(t,y,r,c):
    t.seg(-X,y,-3.1,y-1.4); t.seg(X,y,3.1,y-1.4); t.seg(-3.1,y-1.5,-1.25,y-2.6,6,.9,5,0,e=.7,col=6); t.seg(3.1,y-1.5,1.25,y-2.6,6,-.9,5,2.5,e=.7,col=6); t.rond(-2.2,y-4.2,.5,1.1); t.rond(2.2,y-4.2,.5,1.1); return y-5.2
def m_couloirs(t,y,r,c):
    for a in(-2.5,0,2.5): t.seg(a,y-.6,a,y-5.2)
    for a,k in zip((-3.75,-1.25,1.25,3.75),r.permutation(4)):
        if k==0: t.zone(a-1.2,y-5,a+1.2,y-.8,0,3.,1)
        if k==1: t.zone(a-1.2,y-5,a+1.2,y-.8,-24,0,2)
        if k==2: [t.rond(a+(.8 if j%2 else -.8),y-1.6-j*1.4,.22,.6) for j in range(3)]
        if k==3: t.croix(a,y-3,.72,4.5)
    return y-6.
def m_presse(t,y,r,c):
    for j in range(3): t.seg(-6.6,y-.5-j*1.9,-1.6,y-1.5-j*1.9,1,1.5,2.4,j*2.,col=6); t.seg(6.6,y-.5-j*1.9,1.6,y-1.5-j*1.9,1,-1.5,2.4,j*2.,col=6)
    return y-6.2
def m_escalier(t,y,r,c):
    for j in range(5): t.seg((-X+j*1.62)*c,y-.4-j*.8,(-X+j*1.62+1.25)*c,y-.62-j*.8,e=.6,col=4)
    t.rond(-2.9*c,y-3.9,.5,1.1); return y-5.
def m_sablier(t,y,r,c):
    for q in(0,3.7): t.seg(-X,y-q,-1.05,y-q-2.1); t.seg(X,y-q,1.05,y-q-2.1)
    t.rond(-2.6,y-3.4,.4,1.); t.rond(2.6,y-3.4,.4,1.); t.croix(0,y-7.4,1.4,3.4*c); return y-9.
def m_moulins(t,y,r,c):
    for a in(-3.3,0,3.3): t.croix(a,y-1.5,1.1,3.4*c,a); c=-c
    for a in(-1.65,1.65): t.croix(a,y-4.1,1.1,3.4*c,a); c=-c
    return y-5.7
def m_rideau(t,y,r,c):
    for j,a in enumerate((-4,-2,0,2,4)): t.seg(a,y-.2,a,y-2.6,5,.7,3.,j*.9,col=5)
    for j,a in enumerate((-3,-1,1,3)): t.seg(a,y-3.4,a,y-5.6,5,.7,3.,j*.9+2,col=5)
    return y-6.
def m_pistons(t,y,r,c):
    for j in range(3): [t.rond(a,y-.9-j*2.1,.6,.95,1,1.5,2.3,j*2.1+(a>0)*np.pi) for a in(-2.6,2.6)]; t.rond(0,y-1.9-j*2.1,.25,.6) if j<2 else None
    return y-6.2
def m_ascenseurs(t,y,r,c):
    for j,a in enumerate((-3,0,3)): t.seg(a-.85,y-2.6+.22*c,a+.85,y-2.6-.22*c,2,1.7,2.1,j*1.6,col=2); c=-c
    return y-5.2
def m_granderoue(t,y,r,c):
    for j in range(6): t.rond(0,y-3.6,.42,.7,2,2.85,1.5*c,j*np.pi/3)
    t.croix(0,y-3.6,1.5,-3*c); return y-7.3
def m_losanges(t,y,r,c):
    for a,b in((-2.5,1.3),(2.5,1.3),(0,3.7)):
        for u,v in((1,1),(1,-1),(-1,1),(-1,-1)): t.seg(a,y-b+.95*v,a+1.05*u,y-b,e=.55,col=3)
    return y-5.2
def m_toboggan(t,y,r,c):
    for _ in range(2):
        h=[((-X+7.2*k)*c,y-3.1*k**.62) for k in np.linspace(0,1,8)]; [t.seg(*a,*b,col=4) for a,b in zip(h,h[1:])]; y-=3.4; c=-c
    return y-.6
def m_turbo(t,y,r,c):
    for a in(-3.3,0,3.3): t.zone(a-.8,y-3,a+.8,y,-26,0,2)
    for a in(-3.3,0,3.3): t.rond(a,y-4.1,.55,1.15)
    for a in(-4.6,-1.65,1.65,4.6): t.rond(a,y-5.3,.3,.8)
    return y-6.2
def m_vortex(t,y,r,c):
    for j in range(4): t.rond(0,y-3.4,.34,.8,2,1.35,2.6*c,j*np.pi/2)
    for j in range(7): t.rond(0,y-3.4,.3,.8,2,3.05,-1.3*c,j*2*np.pi/7)
    return y-7.
def m_foret(t,y,r,c):
    L=[]
    for _ in range(400):
        q=r.uniform(.2,.6); a,b=r.uniform(-4.1,4.1),r.uniform(.7,6.3)
        if all(np.hypot(a-u,b-v)>q+w+1.12 for u,v,w in L) and 5-abs(a)-q>1.08: L.append((a,b,q)); t.rond(a,y-b,q,.75)
    return y-6.8
MODS=[m_escalier,m_sablier,m_moulins,m_rideau,m_pistons,m_ascenseurs,m_granderoue,m_losanges,m_toboggan,m_turbo,m_vortex,m_foret,m_zig,m_plots,m_duo,m_goulot,m_rebonds,m_roue,m_tapis,m_trampo,m_navettes,m_pendules,m_trappe,m_bonbons,m_vent,m_miel,m_portails,m_orbites,m_bascules,m_flippers,m_couloirs,m_presse]
def piste(graine,parts):
    """Aucun obstacle ne revient tant que les 32 ne sont pas passes"""
    r=np.random.default_rng(graine); t=T(); y=-2.6; lig=[]; sac=[]; noms=[]; niv=[]; N=sum(parts)//5 if len(parts)==1 else 99
    for m in parts:
        for z in range(m):
            if z and z%N==0: niv.append(y-.9); y-=1.9 # un nouveau niveau
            if not sac: sac=[int(k) for k in r.permutation(len(MODS))]
            k=sac.pop(); noms.append(MODS[k].__name__[2:]); y=MODS[k](t,y,r,int(r.choice([-1,1])))-.5
        lig.append(y); y-=PEN+1.
    f=lambda L,n:np.array(L or [(999.,)*n],float); return f(t.S,11),f(t.C,9),f(t.Z,9),f(t.P,6),np.array(lig),noms,niv
@njit(cache=True,fastmath=True)
def pose(s,t):
    x1,y1,x2,y2,m,amp,w,ph=s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7]
    if m==0: return x1,y1,x2,y2
    if m==1: d=amp*np.sin(w*t+ph); return x1+d,y1,x2+d,y2
    if m==2: d=amp*np.sin(w*t+ph); return x1,y1+d,x2,y2+d
    if m==3 or m==4: cx=(x1+x2)/2; cy=(y1+y2)/2; a=w*t+ph if m==3 else amp*np.sin(w*t+ph)
    else:
        cx=x1; cy=y1; a=amp*np.sin(w*t+ph)
        if m==6: u=min(max(np.sin(w*t+ph)*2.2-.4,0.),1.); a=amp*u*u*(3-2*u)
    c=np.cos(a); q=np.sin(a); return cx+(x1-cx)*c-(y1-cy)*q,cy+(x1-cx)*q+(y1-cy)*c,cx+(x2-cx)*c-(y2-cy)*q,cy+(x2-cx)*q+(y2-cy)*c
@njit(cache=True,fastmath=True)
def posc(c,t):
    m=c[4]
    if m==1: return c[0]+c[5]*np.sin(c[6]*t+c[7]),c[1]
    if m==2: a=c[6]*t+c[7]; return c[0]+c[5]*np.cos(a),c[1]+c[5]*np.sin(a)
    if m==3: a=.95*np.sin(c[6]*t+c[7]); return c[0]+c[5]*np.sin(a),c[1]-c[5]*np.cos(a)
    return c[0],c[1]
@njit(cache=True,fastmath=True)
def contact(p,v,w,i,qx,qy,rr,vx,vy,e,tapis,imp):
    dx=p[i,0]-qx; dy=p[i,1]-qy; l=np.sqrt(dx*dx+dy*dy)+1e-9
    if l>=R+rr: return False
    nx=dx/l; ny=dy/l; p[i,0]+=nx*(R+rr-l); p[i,1]+=ny*(R+rr-l); rx=v[i,0]-vx; ry=v[i,1]-vy; vn=rx*nx+ry*ny
    if vn<0:
        k=e if vn<-1.2 or e>1 else 0.; v[i,0]-=(1+k)*vn*nx; v[i,1]-=(1+k)*vn*ny
        if -vn>imp[i]: imp[i]=-vn
    if tapis!=0 and ny>.5: v[i,0]+=(tapis-v[i,0])*.08
    w[i]+=((-rx*ny+ry*nx)/R-w[i])*.06; return True
@njit(cache=True,fastmath=True)
def course(p,v,S,C,Z,P,lig,nf,garde,t0,gy0,survie,q0):
    n=len(p); out=np.zeros((nf,n,3),np.float32); w=np.zeros(n); a=np.zeros(n); lent=np.zeros(n); dt=1/FPS/SUB; imps=np.zeros((nf,n)); el=-np.ones(n); cas=-np.ones(len(C)); tel=np.zeros((nf,n)); ne=len(lig); pas=-np.ones((ne,n)); ouv=np.full(ne,1e9); ch=np.full(ne,-1.); et=0; viv=n; tp=-np.ones(n); mv=0; fin=-1.
    ymS=np.zeros((len(S),2))
    for k in range(len(S)): L=np.sqrt((S[k,2]-S[k,0])**2+(S[k,3]-S[k,1])**2)+1; ymS[k]=(min(S[k,1],S[k,3])-L,max(S[k,1],S[k,3])+L)
    for f in range(nf):
        imp=np.zeros(n)
        for s in range(SUB):
            t=t0+(f*SUB+s)*dt; tete=1e9
            for i in range(n):
                if el[i]<0: tete=min(tete,p[i,1])
            for i in range(n):
                if el[i]>=0: continue
                ec=min(p[i,1]-tete,14.); g=11+(.7 if survie else .95)*ec; fr=0.
                for k in range(len(Z)):
                    if Z[k,0]<p[i,0]<Z[k,2] and Z[k,1]<p[i,1]<Z[k,3]:
                        if Z[k,6]!=0 or np.sin(Z[k,7]*t+Z[k,8])>0: g-=Z[k,4]
                        fr+=Z[k,5]
                v[i,1]-=g*dt; q=max(1-fr*dt,0.); v[i,0]*=q; v[i,1]*=q; vm=8.8+.5*ec; sp=np.sqrt(v[i,0]**2+v[i,1]**2)
                if sp>vm: v[i]*=vm/sp
                p[i]+=v[i]*dt; a[i]+=w[i]*dt
                if p[i,0]<-X+R: p[i,0]=-X+R; v[i,0]=abs(v[i,0])*.5
                if p[i,0]>X-R: p[i,0]=X-R; v[i,0]=-abs(v[i,0])*.5
                if t<t0+TG and p[i,1]<gy0+R: p[i,1]=gy0+R; v[i,1]=abs(v[i,1])*.3
                for e in range(ne):
                    gy=lig[e]-PEN
                    if pas[e,i]>=0 and t<ouv[e] and p[i,1]<gy+R and p[i,1]>gy-1: p[i,1]=gy+R; v[i,1]=abs(v[i,1])*.25; v[i,0]*=.99
                    if pas[e,i]<0 and p[i,1]<lig[e]: pas[e,i]=t
                for k in range(len(P)):
                    if (p[i,0]-P[k,0])**2+(p[i,1]-P[k,1])**2<P[k,2]**2*.6 and t-tp[i]>.7: p[i,0]=P[k,3]; p[i,1]=P[k,4]; tp[i]=t; tel[f,i]=1+P[k,5]
                for k in range(len(S)):
                    if p[i,1]<ymS[k,0] or p[i,1]>ymS[k,1]: continue
                    x1,y1,x2,y2=pose(S[k],t); ux=x2-x1;uy=y2-y1;h=min(max(((p[i,0]-x1)*ux+(p[i,1]-y1)*uy)/(ux*ux+uy*uy),0.),1.); vx=0.;vy=0.
                    if S[k,4]>0: b1,c1,b2,c2=pose(S[k],t-dt); vx=(x1+h*ux-b1-h*(b2-b1))/dt; vy=(y1+h*uy-c1-h*(c2-c1))/dt
                    contact(p,v,w,i,x1+h*ux,y1+h*uy,.13,vx,vy,S[k,8],S[k,9],imp)
                for k in range(len(C)):
                    if cas[k]>=0 or abs(p[i,1]-C[k,1])>C[k,5]*(C[k,4]>1)+1.6: continue
                    x1,y1=posc(C[k],t); x2,y2=posc(C[k],t-dt)
                    if contact(p,v,w,i,x1,y1,C[k,2],(x1-x2)/dt,(y1-y2)/dt,C[k,3],0.,imp) and C[k,8]>0 and t>t0+TG+.2: cas[k]=t
            for i in range(n):
                if el[i]>=0: continue
                for j in range(i+1,n):
                    if el[j]>=0: continue
                    dx=p[j,0]-p[i,0];dy=p[j,1]-p[i,1];l=np.sqrt(dx*dx+dy*dy)+1e-9
                    if l<2*R:
                        nx=dx/l;ny=dy/l;q=(2*R-l)/2;p[i,0]-=nx*q;p[i,1]-=ny*q;p[j,0]+=nx*q;p[j,1]+=ny*q;vn=(v[j,0]-v[i,0])*nx+(v[j,1]-v[i,1])*ny
                        if vn<0:
                            q=vn*.8; v[i,0]+=q*nx;v[i,1]+=q*ny;v[j,0]-=q*nx;v[j,1]-=q*ny
                            if -vn>imp[i]: imp[i]=-vn
            if et<ne:
                m=0; der=-1
                for i in range(n):
                    if el[i]<0:
                        if pas[et,i]>=0: m+=1
                        else: der=i
                if not survie:
                    if m>=q0: fin=t; ch[0]=t; et=1
                    continue
                if ch[et]<0 and m==viv-1: ch[et]=t
                if ch[et]>=0 and t>ch[et]+garde and der>=0: # la derniere saute meme si elle arrive juste apres
                    el[der]=t; viv-=1; ouv[et]=t+1.0 if viv>q0 else 1e9; et+=1
                elif ch[et]>=0 and der<0: # tout le monde a passe : le dernier passage perd
                    q=-1.; der=0
                    for i in range(n):
                        if el[i]<0 and pas[et,i]>q: q=pas[et,i]; der=i
                    el[der]=t; viv-=1; ouv[et]=t+1.0 if viv>q0 else 1e9; et+=1
                if et==ne: fin=t
        for i in range(n):
            lent[i]=lent[i]+1 if v[i,0]**2+v[i,1]**2<.5 and f/FPS>TG+.5 else 0
            attend=et<ne and pas[et,i]>=0
            if lent[i]>16 and not attend: v[i,0]+=3.5*np.sin(f*1.7+i*2.1); v[i,1]+=3.; lent[i]=0
            out[f,i,0]=p[i,0];out[f,i,1]=p[i,1];out[f,i,2]=a[i]
        imps[f]=imp
        if fin>0 and t0+f/FPS>fin+(3.6 if t0==0 else 1.5): return out[:f],imps[:f],el,cas,tel[:f],pas,ouv,ch,fin
    return out,imps,el,cas,tel,pas,ouv,ch,-1.
EP=json.load(open('episodes.json'))[sys.argv[1]]; Q=EP.get('q',2); MODE=EP.get('mode','course')
PARTS=dict(course=[EP.get('modules',30)],survie=[24//(8-Q)+(i>=(8-Q)-24%(8-Q)) for i in range(8-Q)],duel=[2]*6+[4])[MODE]; S,C,Z,P,LIG,NOMS,NIV=piste(EP['piste'],PARTS)
def depart(r,n,y): x=np.linspace(-3.9,3.9,n)[r.permutation(n)] if n>2 else np.array([-1.6,1.6])[r.permutation(2)]*r.uniform(.6,1.8); return np.stack([x,y+r.uniform(.6,3.2,n)],1),np.stack([r.uniform(-1,1,n),np.full(n,-2.)],1)
def essai(s):
    r=np.random.default_rng(s); p,v=depart(r,8,0.); return course(p,v,S,C,Z,P,LIG,125*FPS,.45,0.,-1.6,MODE=='survie',Q)
def note(s):
    # le choix se fait sur le suspense, jamais sur le pays gagnant
    o,_,el,_,_,pas,ouv,ch,fin=essai(s)
    if fin<0: return -999,s,0,0
    if MODE=='course':
        d=np.where(pas[0]<0,1e9,pas[0]); cl=np.argsort(d); n=int(fin*FPS); rg=lambda x:np.argsort(np.argsort(o[min(int(n*x),n-1),:,1]))
        rem=sum(max(rg(x)[cl[0]]-1,0)*w for x,w in((.45,.5),(.65,.9),(.8,1.4))); l=o[45:n:4,:,1].argmin(1); ch2=min((np.diff(l)!=0).sum(),25); y=np.sort(o[n,:,1]); serre=1/(1+max(y[Q]-y[Q-1],0))
        m=o[45:n,:,1].min(1); lent=max(0,4.5-(m[:-3*FPS]-m[3*FPS:]).min()) # le premier ne doit jamais pietiner 3 s
        return -lent*1.6+rem*.8+ch2*.12+serre*4-abs(fin-EP['cible'])*.3,s,fin,float(rg(.65)[cl[0]]+1)
    serre=0; ch2=0; deb=np.r_[TG,ouv[:-1]]; dur=ch-deb
    for e in range(len(LIG)):
        k=int(np.argmax((el>=0)&(np.abs(el+1-ouv[e])<.02))); ecart=o[min(int(ch[e]*FPS),len(o)-1),k,1]-LIG[e]; serre+=1/(1+max(ecart,0)*.8)
        q=o[int(deb[e]*FPS):int(ch[e]*FPS):4,:,1].copy(); q[:,(el>=0)&(el<deb[e]+.01)]=-1e9; ch2+=(np.diff(q.argmax(1))!=0).sum()
    return serre*3+min(ch2,30)*.12-abs(fin-EP['cible'])*.25-max(0,dur.max()-17)*1.5,s,fin,serre/len(LIG)
def joue(z):
    k,s,t0=z; a=LIG[k-1]-PEN if k else -1.6; r=np.random.default_rng(s*7+k); p,v=depart(r,2,a-.4 if k else 0.); return course(p,v,S,C,Z,P,LIG[k:k+1],24*FPS,.45,t0,a,True,1)
def noted(z):
    o,_,el,_,_,pas,ouv,ch,fin=joue(z)
    if fin<0: return -999,z[1]
    n=int((ch[0]-z[2])*FPS); d=o[int(TG*FPS):n,0,1]-o[int(TG*FPS):n,1,1]; return min((np.diff(np.sign(d))!=0).sum(),6)*1.+4/(1+abs(d[-1]))-max(0,(fin-z[2])-(8 if z[0]<6 else 13))*1.2,z[1]
def tournoi(po,nom):
    """Quarts, demies, finale : 7 duels a la suite sur la meme piste"""
    t0=0.; rest=list(range(8)); O=[];I=[]; el=-np.ones(8); cas=-np.ones(len(C)); tel=[]; duels=[]; suiv=[]
    for k in range(7):
        i,j=rest[0],rest[1]; rest=rest[2:]; b=max(po.map(noted,[(k,s,t0) for s in range(120)],chunksize=4)); assert b[0]>-999,'duel sans fin'; o,imps,e,c,tl,pas,ouv,ch,fin=joue((k,b[1],t0)); g=0 if e[0]<0 else 1; n=len(o) if k<6 else len(o)
        f0=round(t0*FPS); u=np.full((n,8,3),999.,np.float32); m=np.zeros((n,8)); u[:,[i,j]]=o; m[:,[i,j]]=imps; O.append(u); I.append(m); per=(i,j)[1-g]; vain=(i,j)[g]; el[per]=e[1-g]; cas=np.where(c>=0,c,cas); tel+=[(t0+f/FPS,(i,j)[a],float(tl[f,a]-1)) for f in range(n) for a in range(2) if tl[f,a]>0]
        duels.append(dict(f0=f0,f1=f0+n,a=i,b=j,g=vain,fin=float(e[1-g]),nom='QUARTER-FINAL %d'%(k+1) if k<4 else 'SEMI-FINAL %d'%(k-3) if k<6 else 'FINAL')); rest.append(vain); t0=(f0+n)/FPS
    x=np.repeat(O[-1][-1:],int(2.2*FPS),0); O.append(x); I.append(np.zeros((len(x),8))); cl=[vain,per]+[int(i) for i in np.argsort(-el) if el[i]>=0 and i!=per]
    return np.concatenate(O),np.concatenate(I),el,cas,tel,duels,duels[-1]['fin'],cl
if __name__=='__main__':
    nom=sys.argv[1]; note(0) if MODE!='duel' else noted((0,0,0.)); D={}
    with Pool(4) as po:
        if MODE=='duel': o,imps,el,cas,tel,D['duels'],fin,cl=tournoi(po,nom); b=(0,)
        else:
            L=po.map(note,range(500),chunksize=5); g=[z for z in L if z[0]>-999]; b=max(L); assert b[0]>-999,'aucune course valide'; o,imps,el,cas,tl,pas,ouv,ch,fin=essai(b[1]); print('valides',len(g),'/',len(L),'mediane',round(np.median([z[2] for z in g]),1))
            if MODE=='course': o=o[:int((fin+3.6)*FPS)]; cl=[int(i) for i in np.argsort(np.where(pas[0]<0,1e6+o[-1,:,1],pas[0]))]
            else: viv=[i for i in range(8) if el[i]<0]; viv.sort(key=lambda i:pas[-1,i] if pas[-1,i]>=0 else 1e9); cl=viv+[int(i) for i in np.argsort(-el) if el[i]>=0]
            tel=[(f/FPS,int(i),float(tl[f,i]-1)) for f in range(len(o)) for i in range(8) if tl[f,i]>0]; D=dict(ouv=ouv.tolist(),ch=ch.tolist(),pas=pas[0].tolist())
    nf=len(o); print(nom,MODE,'longueur',round(-LIG[-1]),'choisi',[round(float(z),2) for z in b],[EP['pays'][i] for i in cl[:Q]],round(nf/VID,1),'s |',*NOMS,flush=True); o.astype(np.float32).tofile(f'data/{nom}.bin')
    ev=[(f/FPS,float(imps[f,i]),float(o[f,i,0]),i,float(o[f,i,1])) for f in range(1,nf) for i in range(8) if o[f,i,1]<500 and (el[i]<0 or f/FPS<el[i]) and imps[f,i]>2.2 and imps[f-1,i]<2.2]
    json.dump(dict(type='survie',mode=MODE,fs=FPS,n=nf,R=R,X=X,S=S.tolist(),C=C.tolist(),Z=Z.tolist(),P=P.tolist(),lig=LIG.tolist(),niv=NIV,pen=PEN,el=el.tolist(),cas=cas.tolist(),tel=tel,fin=float(fin),pays=EP['pays'],noms=[PAYS[z] for z in EP['pays']],cl=cl,q=Q,tg=TG,ev=ev,duree=nf/VID,groupe=EP['groupe'],suite=EP['suite'],theme=EP['theme'],**D),open(f'data/{nom}.json','w'))
