// Quatre chateaux, un roi sur chaque tour. Chacun tire a son tour ; un roi tombe ou reste couche, son chateau est elimine
// node sim_chateaux.mjs <nom> [graine]   (sans graine : cherche la partie la plus serree)
import R from '@dimforge/rapier3d-compat';import fs from 'fs';import {spawn} from 'child_process';
await R.init();
const FPS=30,G=14,A=.86,DEB=3.2,MAXF=80*FPS,NB=90,BON=['','TRIPLE','GIANT','BOMB','BACKFIRE'];
const POS=[[-4.1,6.7],[4.1,6.7],[-4.1,-6.7],[4.1,-6.7]],CAN=POS.map(([x,z])=>[Math.sign(x)*1.15,1.25,Math.sign(z)*2.4]);
export function jeu(graine,garde){
  let sd=graine*7919+13;const al=()=>{sd|=0;sd=sd+0x6D2B79F5|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},no=()=>Math.sqrt(-2*Math.log(1-al()))*Math.cos(6.2832*al());
  const w=new R.World({x:0,y:-G,z:0});w.timestep=1/60;w.integrationParameters.numSolverIterations=8;const C=R.ColliderDesc,D=R.RigidBodyDesc;
  w.createCollider(C.cuboid(7.4,.5,10.4).setTranslation(0,-.5,0).setFriction(.8));CAN.forEach(p=>w.createCollider(C.cylinder(.45,.62).setTranslation(p[0],.45,p[2])));
  const cor=[],inf=[]; // inf : [equipe, genre] genre 0 cube, 1 brique, 2 roi
  const bloc=(k,g,x,y,z,h,d,ry=0)=>{const b=w.createRigidBody(D.dynamic().setTranslation(x,y,z).setRotation({x:0,y:Math.sin(ry/2),z:0,w:Math.cos(ry/2)}));w.createCollider(C.roundCuboid(h[0]-.03,h[1]-.03,h[2]-.03,.03).setDensity(d).setFriction(.75).setRestitution(.05),b);cor.push(b);inf.push([k,g])};
  const roi=[];POS.forEach(([X,Z],k)=>{const q=A/2-.004;
    for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++){const b=Math.abs(i)==2||Math.abs(j)==2,c=Math.abs(i)==2&&Math.abs(j)==2;if(b)for(let h=0;h<(c?3:2);h++)bloc(k,0,X+i*A*1.02,A/2+h*A,Z+j*A*1.02,[q,A/2,q],1)}
    for(let h=0;h<4;h++)for(const s of[-1,1])bloc(k,1,X+(h%2?s*A/2:0),A/2+h*A,Z+(h%2?0:s*A/2),[A-.004,A/2,q],1.6,h%2?Math.PI/2:0);
    roi.push(cor.length);bloc(k,2,X,4*A+.5,Z,[.5,.5,.5],1)});
  const N=cor.length,bal=[],P=garde?[]:null,tirs=[],ch=[],mort=[-1,-1,-1,-1],vv=new Float32Array((N+NB)*3),touche=[0,0,0,0],peur=[0,0,0,0],couche=[0,0,0,0];let tour=Math.floor(al()*4),pro=DEB,nt=0,fin=-1,q=null,f=0,dsp=0;
  const lance=(k,cx,cy,cz,r,ty)=>{const p=CAN[k],dx=cx-p[0],dz=cz-p[2],T=Math.max(.55,Math.min(1.15,Math.hypot(dx,dz)/9.5)),b=w.createRigidBody(D.dynamic().setTranslation(...p).setLinvel(dx/T,(cy-p[1]+.5*G*T*T)/T,dz/T).setCcdEnabled(true));w.createCollider(C.ball(r).setDensity(r>.6?2.2:2.6).setRestitution(.2).setFriction(.6).setCollisionGroups(0xffffffff),b);bal.push({b,k,r,f,ty,vif:true,ne:p})};
  for(;f<MAXF;f++){const t=f/FPS,viv=[0,1,2,3].filter(k=>mort[k]<0);
    if(fin<0&&!q&&t>=pro){while(mort[tour]>=0)tour=(tour+1)%4;const au=viv.filter(k=>k!=tour);let ty=0;if(nt>3&&nt-dsp>2&&al()<.42){ty=1+Math.floor(al()*3.45);dsp=nt}const ci=ty==4?tour:au[Math.floor(al()*au.length)];q={k:tour,ci,ty,f0:f,ft:f+Math.round((ty?1.35:1.05)*FPS)};tirs.push([f,q.ft,tour,ci,ty]);nt++}
    if(q&&f>=q.ft&&fin<0){const c=cor[roi[q.ci]].translation(),n=q.ty==1?3:1;for(let i=0;i<n;i++){const e=q.ty==1?1.15:.8;lance(q.k,c.x+no()*e,Math.max(.5,c.y-.75+no()*e*1.05),c.z+no()*e,q.ty==2?.85:.46,q.ty)}q=null;tour=(tour+1)%4;pro=t+(viv.length>2?1.35:1.25)}
    for(let s=0;s<2;s++)w.step();
    const tout=[...cor,...bal.map(z=>z.b)];tout.forEach((b,i)=>{if(!b)return;const v=b.linvel(),d=Math.hypot(v.x-vv[i*3],v.y-vv[i*3+1],v.z-vv[i*3+2]);const ba=i>=N?bal[i-N]:null;
      if(d>(ba?3.5:2.6)&&!(ba&&f-ba.f<2)){const p=b.translation();if(ch.length<6000)ch.push([f,ba?1:0,+d.toFixed(1),+p.x.toFixed(1),ba?ba.k:inf[i][0]]);
        if(ba&&ba.vif){ba.vif=false;for(let k=0;k<4;k++)if(Math.hypot(p.x-POS[k][0],p.z-POS[k][1])<3)touche[k]++;if(ba.ty==3){ba.boum=f;cor.forEach(o=>{const z=o.translation(),dx=z.x-p.x,dy=z.y-p.y+.4,dz=z.z-p.z,h=Math.hypot(dx,dy,dz);if(h<2.3){const j=3.6*(1-h/2.3)*o.mass()/h;o.applyImpulse({x:dx*j,y:dy*j+j*.5,z:dz*j},true)}});ch.push([f,2,9,+p.x.toFixed(1),ba.k])}}}
      vv[i*3]=v.x;vv[i*3+1]=v.y;vv[i*3+2]=v.z});
    bal.forEach((z,i)=>{if(z.b&&(z.boum||f-z.f>3.4*FPS)){w.removeRigidBody(z.b);z.b=null;z.f1=f}});
    if(fin<0)roi.forEach((r,k)=>{if(mort[k]>=0)return;const p=cor[r].translation(),h=cor[r].rotation(),up=1-2*(h.x*h.x+h.z*h.z);couche[k]=up<.55?couche[k]+1:0;if(up>.9&&(p.y<3.6||Math.hypot(p.x-POS[k][0],p.z-POS[k][1])>.3))peur[k]=1;if(p.y<2.7||couche[k]>14){mort[k]=f;if(mort.filter(z=>z>=0).length==3)fin=f}});
    if(P){const o=new Float32Array((N+NB)*7).fill(-99);[...cor,...bal.map(z=>z.b)].forEach((b,i)=>{if(!b||i>=N+NB)return;const p=b.translation(),h=b.rotation();o.set([p.x,p.y,p.z,h.x,h.y,h.z,h.w],i*7)});P.push(o)}
    if(fin>=0&&f>=fin+5*FPS)break}
  w.free();const g=mort.indexOf(-1),m=mort.filter(z=>z>=0).map(z=>z/FPS).sort((a,b)=>a-b),dur=f/FPS;
  let s=-99;if(fin>=0&&dur>50&&dur<78&&m[0]>11&&m[0]<30&&m[1]-m[0]>7&&m[2]-m[1]>9)s=touche[g]+4*peur[g]+2*peur.reduce((a,b)=>a+b)+new Set(tirs.map(z=>z[4])).size*1.5-Math.abs(dur-66)*.15;
  return {s,graine,g,m,dur,nt,touche,peur,P,N,inf,tirs,ch,mort,fin,roi,bal:bal.map(z=>[z.k,z.r,z.f,z.f1??-1,z.ty,z.boum??-1])}}
const [,,nom,a,b]=process.argv;
if(nom=='--lot'){for(let g=+a;g<+b;g++){const {s,graine,g:ga,m,dur,nt,touche,peur}=jeu(g);console.log(JSON.stringify([s,graine,ga,m.map(Math.round),Math.round(dur),nt,touche,peur]))}}
else{const EP=JSON.parse(fs.readFileSync('episodes.json'))[nom]||{},DEC=(EP.graine||0)*1000;let gr=a;if(gr==null){const NG=+process.env.PARTIES||400,L=[];await Promise.all([0,1,2,3].map(i=>new Promise(ok=>{const c=spawn('node',['sim_chateaux.mjs','--lot',DEC+Math.floor(i*NG/4)+'',DEC+Math.floor((i+1)*NG/4)+'']);let o='';c.stdout.on('data',d=>o+=d);c.stderr.pipe(process.stderr);c.on('close',()=>{L.push(...o.trim().split('\n').filter(Boolean).map(JSON.parse));ok()})})));L.sort((x,y)=>y[0]-x[0]);console.log(L.filter(z=>z[0]>-99).length,'parties retenues sur',L.length);L.slice(0,6).forEach(z=>console.log(JSON.stringify(z)));if(process.env.VOIR)L.slice(-14).forEach(z=>console.log(JSON.stringify(z)));if(L[0][0]<=-99)process.exit(1);gr=L[0][1]}
  const d=jeu(+gr,1),n=d.P.length,o=new Float32Array(n*d.P[0].length);d.P.forEach((p,i)=>o.set(p,i*p.length));fs.writeFileSync(`data/${nom}.bin`,Buffer.from(o.buffer));
  fs.writeFileSync(`data/${nom}.json`,JSON.stringify({type:'chateaux',n,N:d.N,nb:NB,inf:d.inf,tirs:d.tirs,ch:d.ch,mort:d.mort,fin:d.fin,roi:d.roi,bal:d.bal,pos:POS,can:CAN,A,deb:DEB,bon:BON,graine:+gr,duree:n/FPS,victoires:EP.victoires}));console.log(nom,'graine',gr,'gagnant',d.g,'chutes',d.m,'duree',n/FPS,'tirs',d.nt)}
