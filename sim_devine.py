# Des billes tombent ; leur couleur vient de leur position FINALE dans l'image a deviner
import numpy as np, json, sys
from numba import njit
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
def main(nom,titre,fond,theme,seed=4,TF=13.,manche='',question='WHAT WAS YOUR % ?'):
    rng=np.random.default_rng(seed); peg=np.array([(x+(.62 if j%2 else 0),BY+1.5+j*1.0) for j in range(3) for x in np.arange(.62,BX,1.24)]); peg=peg[peg[:,0]<BX-.3]
    N=int(BX*BY*.93*.875/(np.pi*R*R)); PRE=1.1; TF+=PRE; p=np.zeros((N,2)); q=p.copy(); v=p.copy(); fr=[]; n=0; tics=[]; FIN=TF+2.5; TOT=FIN+1.45
    for f in range(round(TOT*FPS)):
        t=f/FPS; cible=min(N,int(N*(.012*min(t/.5,1)+.988*min(t/TF,1)**1.2)))
        while n<cible: p[n]=(rng.uniform(.4,BX-.4),BY+5.2+rng.uniform(0,.6)); v[n]=(rng.uniform(-1,1),-7); n+=1
        tic=np.zeros(1); pas(p,q,v,n,peg,.17,t>=FIN,1/FPS/SUB,SUB,tic); tics.append(float(tic[0]))
        o=p.copy(); o[n:]=(0,-60); fr.append(o.astype(np.float32))
    ref=fr[int(FIN*FPS)-1]; a=np.asarray(sujet(nom,fond)); haut=np.percentile(ref[:,1],99)
    x=np.clip(ref[:,0]/BX*600,0,599).astype(int); y=np.clip((1-ref[:,1]/haut)*780,0,779).astype(int); col=a[y,x]
    d=int(PRE*FPS); fr=fr[d:]; tics=tics[d:]; PRE=d/FPS
    np.array(fr).tofile(f'data/{sys.argv[1]}.bin'); json.dump(dict(type='devine',n=len(fr),nb=N,R=R,BX=BX,BY=BY,peg=peg.tolist(),rp=.17,col=col.tolist(),fin=FIN-PRE,tf=TF-PRE,tics=tics,duree=len(fr)/FPS,titre=titre,theme=theme,manche=manche,question=question),open(f'data/{sys.argv[1]}.json','w'))
    print(sys.argv[1],N,'billes',round(len(fr)/FPS,1),'s haut',round(float(haut),2))
if __name__=='__main__': main(**json.loads(open('episodes.json').read())[sys.argv[1]])
