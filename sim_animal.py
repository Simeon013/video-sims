# 2 400 billes tombent ; leur couleur est choisie d'apres leur position FINALE -> l'image apparait
import numpy as np, json
from numba import njit
from PIL import Image, ImageDraw
BX,BY,R,FPS,SUB=10.,13.,.128,30,14
def renard():
    k=60; im=Image.new('RGB',(600,780),(38,166,154)); d=ImageDraw.Draw(im); O=(245,124,32);OF=(205,84,18);B=(255,246,232);N=(38,28,36)
    for i in range(7): d.ellipse((-60+i*110,-70+(i%2)*40,60+i*110,50+(i%2)*40),fill=(28,138,134))
    d.polygon([(70,60),(80,330),(290,230)],fill=O);d.polygon([(530,60),(520,330),(310,230)],fill=O)
    d.polygon([(105,130),(115,300),(225,240)],fill=N);d.polygon([(495,130),(485,300),(375,240)],fill=N)
    d.ellipse((60,190,540,610),fill=O); d.polygon([(70,440),(530,440),(300,740)],fill=O)
    d.polygon([(62,400),(150,390),(262,520),(300,740),(130,570)],fill=B);d.polygon([(538,400),(450,390),(338,520),(300,740),(470,570)],fill=B)
    d.polygon([(262,215),(338,215),(300,400)],fill=OF)
    for x in(195,405): d.ellipse((x-44,365,x+44,453),fill=N);d.ellipse((x-6,378,x+26,410),fill=(255,255,255))
    d.ellipse((246,606,354,690),fill=N); d.ellipse((268,618,300,640),fill=(150,140,150))
    return im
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
def main():
    rng=np.random.default_rng(4); peg=np.array([(x+(.62 if j%2 else 0)+.0,BY+1.5+j*1.0) for j in range(3) for x in np.arange(.62,BX,1.24)]); peg=peg[peg[:,0]<BX-.3]
    N=int(BX*BY*.93*.875/(np.pi*R*R)); TF=15.2; p=np.zeros((N,2)); q=p.copy(); v=p.copy(); fr=[]; n=0; tics=[]; FIN=TF+2.6; TOT=FIN+1.7
    for f in range(round(TOT*FPS)):
        t=f/FPS; cible=min(N,int(N*(min(t/TF,1)**1.25)))
        while n<cible:
            p[n]=(rng.uniform(.4,BX-.4),BY+5.2+rng.uniform(0,.6)); v[n]=(rng.uniform(-1,1),-7); n+=1
        tic=np.zeros(1); pas(p,q,v,n,peg,.17,t>=FIN,1/FPS/SUB,SUB,tic); tics.append(float(tic[0]))
        o=p.copy(); o[n:]=(0,-60); fr.append(o.astype(np.float32))
    ref=fr[int(FIN*FPS)-1]; im=renard(); im.save('data/animal.png'); a=np.asarray(im); haut=np.percentile(ref[:,1],99.7)
    x=np.clip(ref[:,0]/BX*600,0,599).astype(int); y=np.clip((1-ref[:,1]/haut)*780,0,779).astype(int); col=a[y,x]
    np.array(fr).tofile('data/animal.bin'); json.dump(dict(n=len(fr),nb=N,R=R,BX=BX,BY=BY,peg=peg.tolist(),rp=.17,col=col.tolist(),fin=FIN,tf=TF,tics=tics,duree=len(fr)/FPS),open('data/animal.json','w'))
    print('animal',N,'billes',len(fr)/FPS,'s haut',haut)
main()
