// Quatre equipes de billes sur un plateau qui penche de plus en plus et perd ses bords. La derniere couleur sur le plateau gagne
// node sim_plateau.mjs <nom> [graine]
import R from '@dimforge/rapier3d-compat';import fs from 'fs';import {spawn} from 'child_process';
await R.init();
const FPS=30,G=14,RB=.56,GROS=1.02,DEB=3.2,MAXF=80*FPS,NB=28,PAR=4,RAY=[6.6,5.3,4.1],CHUTE=[17,36],EAU=-5.2;
const lis=u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)};
export function jeu(graine,garde){
  let sd=graine*7919+29;const al=()=>{sd|=0;sd=sd+0x6D2B79F5|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
  const w=new R.World({x:0,y:-G,z:0});w.timestep=1/60;const pl=w.createRigidBody(R.RigidBodyDesc.kinematicPositionBased());let nr=0,co=w.createCollider(R.ColliderDesc.cylinder(.3,RAY[0]).setTranslation(0,-.3,0).setFriction(.9),pl);
  const ph=[0,1,2,3,4,5].map(()=>al()*6.283),fr=[.42,.71,1.13].map(z=>z*(.85+.3*al())),L=[],hits=[],P=garde?[]:null,obj=[],mort=[-1,-1,-1,-1],hist=[];
  const nait=(k,x,y,z,f)=>{const b=w.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(x,y,z).setLinearDamping(.25).setAngularDamping(.3)),c=w.createCollider(R.ColliderDesc.ball(RB).setDensity(1).setFriction(.8).setRestitution(.55),b);L.push({b,c,k,f,f1:-1,vx:0,vz:0,gros:-9,gel:-9,ch:0,fo:al()*2-1,fq:.5+al()*.8,pro:DEB+1.5+al()*5,a:al()*6.283,e:1})};
  // de face : jaune et vert au fond, rouge et bleu devant, comme dans les autres arenes
  const Q=[[-1,1],[1,1],[-1,-1],[1,-1]];for(let i=0;i<PAR;i++)for(let k=0;k<4;k++){const a=Math.atan2(Q[k][1],Q[k][0])+(i%2?.27:-.27),r=i<2?2.6:4.5;nait(k,Math.cos(a)*r,RB+.02,Math.sin(a)*r,0)}
  let fin=-1,pi=DEB+4,f=0,q={x:0,y:0,z:0,w:1};const surf=(x,z)=>{const n={x:2*(q.x*q.y-q.w*q.z),y:1-2*(q.x*q.x+q.z*q.z),z:2*(q.y*q.z+q.w*q.x)};return[-(n.x*x+n.z*z)/n.y,n]};
  for(;f<MAXF;f++){const t=f/FPS,u=t-DEB;if(nr<2&&fin<0&&t>=CHUTE[nr]){nr++;w.removeCollider(co,true);co=w.createCollider(R.ColliderDesc.cylinder(.3,RAY[nr]).setTranslation(0,-.3,0).setFriction(.9),pl);hits.push([f,3,9,0,-1])}
    const Rc=RAY[nr],av=nr<2&&t>CHUTE[nr]-3;
    let am=(nr>1?.8:1)*(5.2+2*lis(u/50)+Math.max(0,t-56)*.3)*Math.PI/180*lis(u/3);if(fin>=0)am*=1-lis((f-fin)/40);const tx=am*(.62*Math.sin(fr[0]*u+ph[0])+.5*Math.sin(fr[1]*u+ph[1])+.25*Math.sin(fr[2]*u+ph[2])),tz=am*(.62*Math.sin(fr[0]*1.13*u+ph[3])+.5*Math.sin(fr[1]*.9*u+ph[4])+.25*Math.sin(fr[2]*1.07*u+ph[5])),h=Math.hypot(tx,tz)||1e-9,s=Math.sin(h/2)/h;q={x:tx*s,y:0,z:tz*s,w:Math.cos(h/2)};pl.setNextKinematicRotation(q);
    const viv=L.filter(z=>z.f1<0);
    if(fin<0&&t>=pi&&obj.filter(z=>z[4]<0).length<2){pi=t+3.4+al()*2.2;const r=Math.sqrt(al())*(RAY[Math.min(2,nr+(nr<2&&t>CHUTE[nr]-6?1:0))]-.9),x=al();let a=al()*6.283;for(const e of obj)if(e[4]<0&&Math.hypot(e[1]-Math.cos(a)*r,e[2]-Math.sin(a)*r)<2)a+=Math.PI;obj.push([f,Math.cos(a)*r,Math.sin(a)*r,x<.27?0:x<.54?2:x<.8?1:3,-1,-1])}
    for(const z of viv){const p=z.b.translation(),[y,n]=surf(p.x,p.z),r=Math.hypot(p.x,p.z),ra=z.gros>t?GROS:RB;if(z.c.radius()!=ra)z.c.setRadius(ra);z.c.setFriction(z.gel>t?.02:.8);
      if(r<Rc+.1&&p.y-y<ra+.25&&z.gel<=t&&u>0){let ax=0,az=0;const m=(av?RAY[nr+1]:Rc),c=3.4*lis((r-.35*m)/(.5*m))*(.62+z.fo*.2+.42*Math.sin(t*z.fq+z.a));ax-=p.x/(r||1)*c;az-=p.z/(r||1)*c;
        if(fin<0){let d=99,o=null;for(const e of viv)if(e.k!=z.k){const v=e.b.translation(),g=Math.hypot(v.x-p.x,v.z-p.z);if(g<d){d=g;o=v}}
          if(t>z.pro){z.ch=t+.55;z.pro=t+2.2+al()*4}if(z.ch>t&&o&&r<Rc*.86){ax+=(o.x-p.x)/d*10;az+=(o.z-p.z)/d*10}
          for(const e of obj)if(e[4]<0&&f-e[0]>12&&Math.hypot(e[1],e[2])<Rc-.5){const dx=e[1]-p.x,dz=e[2]-p.z,g=Math.hypot(dx,dz);if(g<ra+.55){e[4]=f;e[5]=z.k;if(e[3]==0&&L.length<NB)nait(z.k,p.x*.9,p.y+1.5,p.z*.9,f);if(e[3]==2)z.gros=t+8;if(e[3]==3)z.gel=t+3.5;if(e[3]==1){for(const o of viv){if(o==z)continue;const v=o.b.translation(),bx=v.x-p.x,bz=v.z-p.z,l=Math.hypot(bx,bz);if(l<3.2){const j=o.b.mass()*(o.k==z.k?1.5:5.2)*(1-l/3.8)/(l||1);o.b.applyImpulse({x:bx*j,y:o.b.mass()*1.6,z:bz*j},true)}}hits.push([f,2,9,p.x,z.k])}}else if(g<2.6){ax+=dx/g*1.5;az+=dz/g*1.5}}}
        const k=z.b.mass()/60*2;z.b.applyImpulse({x:ax*k,y:0,z:az*k},true)}}
    for(let s=0;s<2;s++)w.step();
    for(const z of viv){const v=z.b.linvel(),p=z.b.translation(),d=Math.hypot(v.x-z.vx,v.z-z.vz);if(d>1.3&&hits.length<5000&&f-z.f>2&&p.y>-1.5)hits.push([f,1,+d.toFixed(1),+p.x.toFixed(1),z.k]);z.vx=v.x;z.vz=v.z;
      if(p.y<EAU){z.f1=f;{const h=Math.hypot(p.x,p.z)||1;let X=p.x+p.x/h*1.6,Z=p.z+p.z/h*1.6;
        // les billes a l'eau s'ecartent les unes des autres
        for(let it=0;it<60;it++)for(const o of L)if(o.pf){const dx=X-o.pf[2],dz=Z-o.pf[3],g=Math.hypot(dx,dz)||.01;if(g<1.35){X+=dx/g*(1.36-g);Z+=dz/g*(1.36-g)}}z.pf=[p.x,p.z,X,Z]}w.removeRigidBody(z.b);hits.push([f,0,5,+p.x.toFixed(1),z.k])}}
    const nb=[0,1,2,3].map(k=>L.filter(z=>z.k==k&&z.f1<0&&(z.b.translation().y>-1.6)).length);hist.push(nb);nb.forEach((v,k)=>{if(fin<0&&!v&&mort[k]<0){mort[k]=f;if(mort.filter(z=>z>=0).length==3)fin=f}});
    if(P){const o=new Float32Array(4+NB*5).fill(-99);o.set([q.x,q.y,q.z,q.w]);L.forEach((z,i)=>{if(z.f1>=0){return}const p=z.b.translation();o.set([p.x,p.y,p.z,z.gros>t?GROS:RB,(z.gel>t?1:0)+(z.ch>t&&fin<0?2:0)],4+i*5)});P.push(o)}
    if(fin>=0&&f>=fin+5*FPS)break}
  w.free();const g=mort.indexOf(-1),m=mort.filter(z=>z>=0).map(z=>z/FPS).sort((a,b)=>a-b),dur=(f+1)/FPS,F=hist[Math.min(f,hist.length-1)];let s=-99;
  if(fin>=0&&mort.filter(z=>z<0).length==1&&F[g]>0&&dur>48&&dur<76&&m[0]>14&&m[1]-m[0]>4&&m[2]-m[1]>5){let rem=0,ld=0,av=-1;hist.slice(0,fin).forEach(h=>{const x=Math.max(...h.filter((_,k)=>k!=g));rem=Math.max(rem,x-h[g]);const l=h.indexOf(Math.max(...h));if(h.filter(v=>v==h[l]).length==1&&l!=av){ld++;av=l}});s=rem*3+ld+obj.filter(z=>z[4]>=0).length*.5-(F[g]-1)*1.5-Math.abs(dur-63)*.12+Math.min(m[2]-m[1],14)*.2}
  return {s,graine,g,m,dur,P,L,hits,obj,mort,fin,hist,chutes:CHUTE.filter(z=>fin<0||z*FPS<fin)}}
const [,,nom,a,b]=process.argv;
if(nom=='--lot'){for(let g=+a;g<+b;g++){const {s,graine,g:ga,m,dur,hist}=jeu(g);console.log(JSON.stringify([+s.toFixed(1),graine,ga,m.map(Math.round),Math.round(dur),[10,20,30,40,50].map(t=>(hist[t*30]||[]).join(''))]))}}
else{const EP=JSON.parse(fs.readFileSync('episodes.json'))[nom]||{},DEC=(EP.graine||0)*1000;let gr=a;if(gr==null){const NG=+process.env.PARTIES||400,T=[];await Promise.all([0,1,2,3].map(i=>new Promise(ok=>{const c=spawn('node',['sim_plateau.mjs','--lot',DEC+Math.floor(i*NG/4)+'',DEC+Math.floor((i+1)*NG/4)+'']);let o='';c.stdout.on('data',d=>o+=d);c.stderr.pipe(process.stderr);c.on('close',()=>{T.push(...o.trim().split('\n').filter(Boolean).map(z=>JSON.parse(z)));ok()})})));T.sort((x,y)=>y[0]-x[0]);console.log(T.filter(z=>z[0]>-99).length,'parties retenues sur',T.length);T.slice(0,5).forEach(z=>console.log(JSON.stringify(z)));if(process.env.VOIR)T.slice(-14).forEach(z=>console.log(JSON.stringify(z)));if(T[0][0]<=-99)process.exit(1);gr=T[0][1]}
  const d=jeu(+gr,1),n=d.P.length,o=new Float32Array(n*d.P[0].length);d.P.forEach((p,i)=>o.set(p,i*p.length));fs.writeFileSync(`data/${nom}.bin`,Buffer.from(o.buffer));
  fs.writeFileSync(`data/${nom}.json`,JSON.stringify({type:'plateau',n,nb:NB,ray:RAY,eau:EAU,deb:DEB,chutes:d.chutes,bil:d.L.map(z=>[z.k,z.f,z.f1,...(z.pf||[0,0,0,0])]),hits:d.hits,obj:d.obj,part:d.hist,mort:d.mort,fin:d.fin,graine:+gr,duree:n/FPS,victoires:EP.victoires}));console.log(nom,'graine',gr,'gagnant',d.g,'chutes',d.m,'duree',n/FPS)}
