import {base,THREE,RoundedBoxGeometry,W,H} from './scene.js';
const cv=document.createElement('canvas'); cv.width=W; cv.height=H; const x=cv.getContext('2d');
const L=t=>{t=Math.min(1,Math.max(0,t));return t*t*(3-2*t)};
function txt(s,X,Y,t,c='#fff',ct=14,a=1,al='center'){x.save();x.globalAlpha=a;x.font=`900 ${t}px Inter`;x.textAlign=al;x.textBaseline='middle';x.lineJoin='round';x.lineWidth=ct;x.strokeStyle='rgba(12,10,28,.92)';if(ct)x.strokeText(s,X,Y);x.fillStyle=c;x.fillText(s,X,Y);x.restore()}
const P=o=>new THREE.MeshPhysicalMaterial(o);
const V={};
V.gelee=(D,B)=>{
  const {r,s,c,l}=base({fond:0xff9fc0,fov:24,ombre:10,env:.42,lum:2.2,expo:1}); c.position.set(3,6.6,38.5); c.lookAt(3,5.1,0); l.position.set(-3,17,24); l.target.position.set(3,5,0);
  const mur=new THREE.Mesh(new THREE.PlaneGeometry(80,80),P({color:0xff8fb5,roughness:.9})); mur.position.set(3,5,-1.1); mur.receiveShadow=true; s.add(mur);
  const bois=P({color:0xffffff,roughness:.25,clearcoat:.6}); const box=(w,h,X,Y)=>{const m=new THREE.Mesh(new RoundedBoxGeometry(w,h,1.7,4,.15),bois); m.position.set(X,Y,0); m.castShadow=m.receiveShadow=true; s.add(m); return m};
  box(.4,11.6,-.24,5.4); box(.4,11.6,6.24,5.4); const fg=box(3.1,.4,1.5,-.22),fd=box(3.1,.4,4.5,-.22);
  const COL=[0x19c3f0,0xffc21a,0xb04dff,0x38d46a,0xff3f5e,0x3d6bff,0xff8a1f];
  const ms=D.bords.map((b,i)=>{const m=new THREE.Mesh(new THREE.BufferGeometry(),P({color:COL[D.types[i]],roughness:.13,clearcoat:1,clearcoatRoughness:.08,emissive:COL[D.types[i]],emissiveIntensity:.13,transparent:true,opacity:.93})); m.castShadow=m.receiveShadow=true; s.add(m); return m});
  const S=5, prof=[[-.62,.0],[-.60,.10],[-.52,.18],[-.38,.225],[.38,.225],[.52,.18],[.60,.10],[.62,.0]]; // z, dilatation
  return f=>{
    const q=B.subarray(f*D.np*2,(f+1)*D.np*2);
    D.bords.forEach((b,k)=>{const n=b.length,vis=q[b[0]*2+1]>-9; ms[k].visible=vis; if(!vis)return;
      const pts=[]; for(let i=0;i<n;i++){const g=j=>b[(i+j+n)%n],A=g(-1),Bb=g(0),C=g(1),E=g(2); for(let u=0;u<2;u++){const t=u/2,cr=o=>{const a=q[A*2+o],b_=q[Bb*2+o],c_=q[C*2+o],d=q[E*2+o];return .5*((2*b_)+(-a+c_)*t+(2*a-5*b_+4*c_-d)*t*t+(-a+3*b_-3*c_+d)*t*t*t)};pts.push([cr(0),cr(1)])}}
      let m=pts.length; for(let it=0;it<2;it++){const o=pts.map(p=>p.slice()); for(let i=0;i<m;i++)for(let a=0;a<2;a++)pts[i][a]=o[i][a]*.5+(o[(i+1)%m][a]+o[(i+m-1)%m][a])*.25}
      const nr=pts.map((p,i)=>{const a=pts[(i+m-1)%m],b_=pts[(i+1)%m],dx=b_[0]-a[0],dy=b_[1]-a[1],h=Math.hypot(dx,dy)||1;return[dy/h,-dx/h]});
      const pos=[],ix=[]; prof.forEach(([z,e])=>{const g=e-.105;pts.forEach((p,i)=>pos.push(p[0]+nr[i][0]*g,p[1]+nr[i][1]*g,z))});
      for(let a=0;a<prof.length-1;a++)for(let i=0;i<m;i++){const j=(i+1)%m;ix.push(a*m+i,a*m+j,(a+1)*m+i,a*m+j,(a+1)*m+j,(a+1)*m+i)}
      const av=(prof.length-1)*m,v2=[];for(let i=0;i<m;i++)v2.push(new THREE.Vector2(pos[(av+i)*3],pos[(av+i)*3+1])); for(const t of THREE.ShapeUtils.triangulateShape(v2,[]))ix.push(av+t[0],av+t[1],av+t[2]);
      const G=ms[k].geometry; G.dispose(); const N=new THREE.BufferGeometry(); N.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); N.setIndex(ix); N.computeVertexNormals(); ms[k].geometry=N;});
    const t=f/30,o=L((t-D.fin+.05)/.18)*(1-L((t-D.duree+.4)/.36)); fg.rotation.z=-o*1.45; fg.position.set(1.5-1.45*o,-.22-1.4*o,0); fd.rotation.z=o*1.45; fd.position.set(4.5+1.45*o,-.22-1.4*o,0);
    r.render(s,c); x.drawImage(r.domElement,0,0)}
};
V.devine=(D,B)=>{
  const {r,s,c,l}=base({fond:D.theme.mur,fov:24,ombre:13,env:.4,lum:2.6}); c.position.set(5,8.4,57.5); c.lookAt(5,7.7,0); l.position.set(0,20,27); l.target.position.set(5,8,0);
  const mur=new THREE.Mesh(new THREE.PlaneGeometry(90,90),P({color:D.theme.mur,roughness:.8})); mur.position.set(5,6,-.45); mur.receiveShadow=true; s.add(mur);
  const bl=P({color:0xf4f1ff,roughness:.3,clearcoat:.7}); const box=(w,h,X,Y)=>{const m=new THREE.Mesh(new RoundedBoxGeometry(w,h,1,3,.12),bl); m.position.set(X,Y,0); m.castShadow=m.receiveShadow=true; s.add(m); return m}; box(.3,18.4,-.17,8.6); box(.3,18.4,10.17,8.6); const fg=box(5.1,.3,2.5,-.17),fd=box(5.1,.3,7.5,-.17);
  const pg=new THREE.InstancedMesh(new THREE.CylinderGeometry(D.rp,D.rp,.8,18).rotateX(Math.PI/2),P({color:0xffd34d,roughness:.25,metalness:.3}),D.peg.length); pg.castShadow=true; const M=new THREE.Matrix4(); D.peg.forEach((p,i)=>pg.setMatrixAt(i,M.setPosition(p[0],p[1],0))); s.add(pg);
  const b=new THREE.InstancedMesh(new THREE.SphereGeometry(D.R*1.03,14,10),P({roughness:.28,clearcoat:.8}),D.nb); b.castShadow=b.receiveShadow=true; b.frustumCulled=false; const C=new THREE.Color(); D.col.forEach((k,i)=>b.setColorAt(i,C.setRGB(k[0]/255,k[1]/255,k[2]/255,THREE.SRGBColorSpace))); s.add(b);
  return f=>{const t=f/30,o=f*D.nb*2; let n=0; for(let i=0;i<D.nb;i++){const X=B[o+2*i],Y=B[o+2*i+1]; if(Y>-50)n++; b.setMatrixAt(i,M.setPosition(X,Y,0))} b.instanceMatrix.needsUpdate=true;
    const q=L((t-D.fin+.05)/.18)*(1-L((t-D.duree+.4)/.36)); fg.rotation.z=-q*1.45; fg.position.set(2.5-2.45*q,-.17-2.4*q,0); fd.rotation.z=q*1.45; fd.position.set(7.5+2.45*q,-.17-2.4*q,0);
    r.render(s,c); x.drawImage(r.domElement,0,0); const pc=Math.floor(100*n/D.nb); x.fillStyle=D.theme.bande;x.beginPath();x.roundRect(40,90,1000,262,46);x.fill();const qf=t>D.tf+.9;txt(qf?D.question:D.titre,540,168,84,D.theme.encre,0);txt((t<D.fin?pc:100)+'%',540,280,118,'#e5243b',0)}
};
async function drapeau(p){const i=new Image();i.src='/node_modules/flag-icons/flags/1x1/'+p+'.svg';await i.decode();const c=document.createElement('canvas');c.width=c.height=512;c.getContext('2d').drawImage(i,0,0,512,512);return c}
function tmax(s,X,Y,t,l,c,ct,a){x.font=`900 ${t}px Inter`;const w=x.measureText(s).width;txt(s,X,Y,w>l?t*l/w:t,c,ct,a)}
function rond(im,X,Y,q,b,c){x.save();x.beginPath();x.arc(X,Y,q+b,0,7);x.fillStyle=c;x.fill();x.beginPath();x.arc(X,Y,q,0,7);x.clip();x.drawImage(im,X-q,Y-q,2*q,2*q);x.restore()}
const ASP={JELLY:{roughness:.12,clearcoat:1,k:1.12},CLAY:{roughness:.75,k:.98},HONEY:{roughness:.06,clearcoat:1,k:1.12},SAND:{roughness:1,k:.8},ICE:{roughness:.08,clearcoat:1,k:.9},RUBBER:{roughness:.42,k:1.05},BUTTER:{roughness:.35,clearcoat:.4,k:1.05}};
const TEI={SAND:[.93,.76,.47,.42],ICE:[.72,.9,1,.45],HONEY:[1,.66,.08,.38],BUTTER:[1,.88,.45,.3]};
V.matiere=(D,B)=>{
  const {r,s,c,l}=base({fond:D.theme[0],fov:24,ombre:14,env:.5,lum:2.7}); const xc=D.xc*10,zc=D.zc*10,so=D.sol*10;  l.position.set(xc-9,so+24,zc+17); l.target.position.set(xc,so+3,zc);
  const mk=(g,m,X,Y,Z)=>{const o=new THREE.Mesh(g,m);o.position.set(X,Y,Z);o.castShadow=o.receiveShadow=true;s.add(o);return o};
  mk(new THREE.PlaneGeometry(300,300),P({color:D.theme[0],roughness:.9}),xc,so,zc-22).receiveShadow=false; mk(new THREE.CylinderGeometry(10.6,10.9,1.6,96),P({color:0xf7f4ff,roughness:.4,clearcoat:.5}),xc,so-.8,zc); mk(new THREE.CylinderGeometry(11.5,11.8,1.6,96),P({color:D.theme[1],roughness:.4,clearcoat:.5}),xc,so-2.4,zc);
  const ac=P({color:0xdfe5ee,roughness:.22,metalness:.85}),co=P({color:D.theme[1],roughness:.35,clearcoat:.8}); const O=new THREE.Group(); s.add(O); const ad=(g,m,y)=>{const o=new THREE.Mesh(g,m);o.position.y=y;o.castShadow=o.receiveShadow=true;O.add(o)};
  if(D.act==1)ad(new THREE.SphereGeometry(2.62,64,40),ac,0); else{const e=D.act==2?6.6:7.4;ad(new RoundedBoxGeometry(2*e,1,7.4,4,.2),ac,.5);ad(new RoundedBoxGeometry(2*e-1.6,1.1,6,4,.2),co,1.5);ad(new THREE.CylinderGeometry(1.5,1.5,30,40),ac,17)}
  if(D.act==2){for(let i=-3;i<=3;i++)mk(new THREE.CylinderGeometry(D.rb*10,D.rb*10,8,24).rotateX(Math.PI/2),ac,xc+i*D.pas*10,D.hb*10,zc);for(const z of[-4,4])mk(new RoundedBoxGeometry(15,.8,.6,3,.2),co,xc,D.hb*10,zc+z);for(const X of[-7.2,7.2])for(const z of[-4,4])mk(new THREE.CylinderGeometry(.3,.3,D.hb*10-so,20),co,xc+X,(D.hb*10+so)/2,zc+z)}
  const M=new THREE.Matrix4(),C=new THREE.Color(),g=new THREE.SphereGeometry(D.r*10,9,7); const G=D.mat.map(m=>{const a={...ASP[m]},k=a.k;delete a.k;const b=new THREE.InstancedMesh(g,P(a),D.nb);b.castShadow=b.receiveShadow=true;b.frustumCulled=false;b.visible=false;b.k=k;s.add(b);const T=TEI[m];D.col.forEach((q,i)=>{let h=((i*7919)%97)/97,n=m=='SAND'?.8+.4*h:m=='ICE'?.9+.2*h:.96+.08*h;C.setRGB(...q.map((z,j)=>Math.min(1,(T?z/255*(1-T[3])+T[j]*T[3]:z/255)*n)),THREE.SRGBColorSpace);b.setColorAt(i,C)});return b});
  return f=>{const k=Math.min(2,Math.floor(f/D.nf)),j=f-k*D.nf,t=j/30,b=G[k],o=f*D.nb*3; G.forEach((z,i)=>z.visible=i==k); M.makeScale(b.k,b.k,b.k); for(let i=0;i<D.nb;i++){M.setPosition(B[o+3*i]/1000,B[o+3*i+1]/1000,B[o+3*i+2]/1000);b.setMatrixAt(i,M)} b.instanceMatrix.needsUpdate=true; O.position.set(xc,D.outil[k][j]*10,zc); let mx=0;for(let i=0;i<D.nb;i+=9)mx+=B[o+3*i];mx=mx/Math.ceil(D.nb/9)/1000; const cx=xc+(mx-xc)*.45,cy=so+(D.act==2?5.4:3.4),an=.1+.05*Math.sin(f*.012); c.position.set(cx+58*Math.sin(an),cy+15,zc+58*Math.cos(an)); c.lookAt(cx,cy,zc);
    r.render(s,c); x.drawImage(r.domElement,0,0); tmax('WHAT IF '+D.article+(/PANCAKES|FRIES/.test(D.article)?' WERE':' WAS')+' MADE OF',540,150,66,980,'#fff',14,1); const e=1+.2*(1-L(t/.22)); x.save();x.translate(540,268);x.scale(e,e);tmax(D.mat[k]+'?',0,0,170,940,'#ffe03d',26,1);x.restore();
    for(let i=0;i<3;i++){x.fillStyle=i<k?'#fff':'rgba(255,255,255,.3)';x.beginPath();x.roundRect(330+i*145,385,130,14,7);x.fill();if(i==k){x.fillStyle='#fff';x.beginPath();x.roundRect(330+i*145,385,Math.max(14,130*j/D.nf),14,7);x.fill()}}
    if(k==2){const q=L((t-D.nf/30+1.5)/.25);if(q>0){tmax(D.question,540,1590,84,980,'#fff',18,q);D.mat.forEach((m,i)=>tmax((i+1)+' '+m,200+i*340,1700,58,300,'#ffe03d',14,q))}}}
};
V.course=async(D,B)=>{
  const {r,s,c,l}=base({fond:D.theme[0],fov:29.6,ombre:14,env:.4,lum:2.6}); const n=8,PY=D.pays;
  const mur=new THREE.Mesh(new THREE.PlaneGeometry(60,400),P({color:D.theme[0],roughness:.85})); mur.position.set(0,D.arr/2,-.75); mur.receiveShadow=true; s.add(mur);
  const zo=D.theme; for(let i=0;i<4-D.arr/10;i++){const b=new THREE.Mesh(new THREE.PlaneGeometry(10.4,10),P({color:zo[i%4],roughness:.85})); b.position.set(0,5-i*10,-.72); b.receiveShadow=true; s.add(b)}
  const add=(g,m,X,Y,a=0)=>{const o=new THREE.Mesh(g,m); o.position.set(X,Y,0); o.rotation.z=a; o.castShadow=o.receiveShadow=true; s.add(o); return o}; const bl=P({color:0xffffff,roughness:.3,clearcoat:.7}),jau=P({color:0xffcf33,roughness:.25,clearcoat:.8}),ros=P({color:0xff3f77,roughness:.2,clearcoat:1,emissive:0xff2060,emissiveIntensity:.25});
  add(new RoundedBoxGeometry(.4,400,1.5,2,.1),bl,-5.2,D.arr/2);add(new RoundedBoxGeometry(.4,400,1.5,2,.1),bl,5.2,D.arr/2);
  D.seg.forEach(([a,b,e,g])=>add(new RoundedBoxGeometry(Math.hypot(e-a,g-b)+.26,.26,1.3,3,.12),bl,(a+e)/2,(b+g)/2,Math.atan2(g-b,e-a)));
  D.plo.forEach(([a,b,R,e])=>add(new THREE.CylinderGeometry(R,R,1.2,28).rotateX(Math.PI/2),e>1?ros:jau,a,b));
  const mo=D.mou.map(([a,b,Lg,w,ph])=>{const g=new THREE.Group(); for(const z of[0,Math.PI/2]){const o=new THREE.Mesh(new RoundedBoxGeometry(2*Lg+.3,.3,1.2,3,.14),jau);o.rotation.z=z;o.castShadow=o.receiveShadow=true;g.add(o)} g.position.set(a,b,0);s.add(g);return[g,w,ph]});
  const gc=document.createElement('canvas');gc.width=1000;gc.height=100;{const g=gc.getContext('2d');for(let i=0;i<20;i++)for(let j=0;j<2;j++){g.fillStyle=(i+j)%2?'#111':'#fff';g.fillRect(i*50,j*50,50,50)}} const ft=new THREE.CanvasTexture(gc);ft.colorSpace=THREE.SRGBColorSpace; const fl=new THREE.Mesh(new THREE.PlaneGeometry(10,1),P({map:ft,roughness:.6}));fl.position.set(0,D.arr,-.7);fl.receiveShadow=true;s.add(fl);
  add(new RoundedBoxGeometry(10.4,.5,1.5,3,.15),bl,0,D.arr-5.25); const por=add(new RoundedBoxGeometry(10,.24,1.3,3,.1),ros,0,-1.72);
  const dr=await Promise.all(PY.map(drapeau)); const bi=PY.map((p,i)=>{const g=new THREE.SphereGeometry(D.R,40,28),q=g.attributes.position,u=g.attributes.uv;for(let k=0;k<q.count;k++)u.setXY(k,.5+q.getX(k)/D.R*.5,.5+q.getY(k)/D.R*.5);const t=new THREE.CanvasTexture(dr[i]);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return add(g,P({map:t,roughness:.16,clearcoat:1}),0,0)});
  const cam=[];let y=-.6;for(let f=0;f<D.n;f++){const Y=[...Array(n)].map((_,i)=>B[(f*n+i)*3+1]).sort((a,b)=>a-b);const v=Math.max(D.arr+2,Math.min(-.6,Y[0]*.75+Y[3]*.25-.3));y+=(v-y)*.13;cam.push(y)}
  const ord=[...Array(n)].map((_,i)=>i),ya=ord.map(i=>i);
  const range=f=>[...Array(n)].map((_,i)=>i).sort((a,b)=>{const ta=D.t[a]>=0&&D.t[a]<=f/30?D.t[a]-999:B[(f*n+a)*3+1],tb=D.t[b]>=0&&D.t[b]<=f/30?D.t[b]-999:B[(f*n+b)*3+1];return ta-tb});
  return f=>{const t=f/30; for(let i=0;i<n;i++){const o=(f*n+i)*3;bi[i].position.set(B[o],B[o+1],0);bi[i].rotation.z=B[o+2]} mo.forEach(([g,w,p])=>g.rotation.z=p+w*t); por.position.x=-11*L((t-D.tg)/.25);
    const Y=cam[f]; c.position.set(0,Y-2,37); c.lookAt(0,Y,0); l.position.set(-5,Y+9,22); l.target.position.set(0,Y,0); r.render(s,c); x.drawImage(r.domElement,0,0);
    // classement : places glissantes (moyenne sur 8 images)
    const pl=Array(n).fill(0);for(let k=0;k<8;k++)range(Math.max(0,f-k)).forEach((i,j)=>pl[i]+=j/8); const a=L((t-1.5)/.4)*(1-L((t-D.fin-.3)/.3));
    if(a>0){x.save();x.globalAlpha=a;x.fillStyle='rgba(12,10,40,.72)';x.beginPath();x.roundRect(90,128,900,104,52);x.fill();for(let i=0;i<n;i++){const X=150+pl[i]*111.5,q=pl[i]<.5?45:35;x.save();x.beginPath();x.arc(X,180,q,0,7);x.closePath();x.fillStyle='#fff';x.fill();x.clip();x.drawImage(dr[i],X-q+3,180-q+3,2*q-6,2*q-6);x.restore();if(pl[i]<D.q){x.strokeStyle=pl[i]<.5?'#ffd21c':'#e8ecff';x.lineWidth=7;x.beginPath();x.arc(X,180,q,0,7);x.stroke()}}x.restore()}
    if(t<1.9){const b=1-L((t-1.5)/.35);txt('PICK YOUR COUNTRY',540,190,84,'#ffd21c',16,b);txt(D.groupe+(D.q>1?'  ·  TOP '+D.q+' QUALIFY':'  ·  WINNER TAKES ALL'),540,280,50,'#fff',12,b)}
    const e=L((t-D.fin-.35)/.3);if(e>0){x.save();x.globalAlpha=e;x.fillStyle='rgba(12,10,40,.8)';x.beginPath();x.roundRect(70,190,940,720,60);x.fill();const n=D.q,po=n==1?[[540,400,160]]:n==2?[[320,410,135],[760,410,135]]:[0,1,2,3].map(i=>[185+i*237,400,95]);po.forEach((z,i)=>rond(dr[D.cl[i]],z[0],z[1],z[2],12,i?'#e8ecff':'#ffd21c'));x.restore();
      po.forEach((z,i)=>{if(n>1)txt(''+(i+1),z[0],z[1]+z[2]+30,70,i?'#e8ecff':'#ffd21c',14,e);tmax(D.noms[D.cl[i]],z[0],655,n==1?90:n==2?62:42,n==1?880:n==2?400:205,i?'#fff':'#ffd21c',0,e)});tmax(n==1?'WORLD CHAMPION!':'QUALIFIED!',540,755,84,860,'#5dff9b',0,e);tmax(D.suite,540,850,42,860,'#fff',0,e)}}
};
window.lancer=async(n)=>{await document.fonts.load('900 80px Inter');const D=await(await fetch('/data/'+n+'.json')).json(),b=await(await fetch('/data/'+n+'.bin')).arrayBuffer(),B=D.type=='matiere'?new Int16Array(b):new Float32Array(b);const d=await V[D.type||n](D,B);window.image=f=>{d(f);return cv.toDataURL('image/jpeg',.96)};return D.n};
