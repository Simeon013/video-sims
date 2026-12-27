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
V.animal=(D,B)=>{
  const {r,s,c,l}=base({fond:0x1c1f3a,fov:24,ombre:13,env:.4,lum:2.6}); c.position.set(5,8.4,57.5); c.lookAt(5,7.7,0); l.position.set(0,20,27); l.target.position.set(5,8,0);
  const mur=new THREE.Mesh(new THREE.PlaneGeometry(90,90),P({color:0x2b2f5c,roughness:.8})); mur.position.set(5,6,-.45); mur.receiveShadow=true; s.add(mur);
  const bl=P({color:0xf4f1ff,roughness:.3,clearcoat:.7}); const box=(w,h,X,Y)=>{const m=new THREE.Mesh(new RoundedBoxGeometry(w,h,1,3,.12),bl); m.position.set(X,Y,0); m.castShadow=m.receiveShadow=true; s.add(m); return m}; box(.3,18.4,-.17,8.6); box(.3,18.4,10.17,8.6); const fg=box(5.1,.3,2.5,-.17),fd=box(5.1,.3,7.5,-.17);
  const pg=new THREE.InstancedMesh(new THREE.CylinderGeometry(D.rp,D.rp,.8,18).rotateX(Math.PI/2),P({color:0xffd34d,roughness:.25,metalness:.3}),D.peg.length); pg.castShadow=true; const M=new THREE.Matrix4(); D.peg.forEach((p,i)=>pg.setMatrixAt(i,M.setPosition(p[0],p[1],0))); s.add(pg);
  const b=new THREE.InstancedMesh(new THREE.SphereGeometry(D.R*1.03,14,10),P({roughness:.28,clearcoat:.8}),D.nb); b.castShadow=b.receiveShadow=true; b.frustumCulled=false; const C=new THREE.Color(); D.col.forEach((k,i)=>b.setColorAt(i,C.setRGB(k[0]/255,k[1]/255,k[2]/255,THREE.SRGBColorSpace))); s.add(b);
  return f=>{const t=f/30,o=f*D.nb*2; let n=0; for(let i=0;i<D.nb;i++){const X=B[o+2*i],Y=B[o+2*i+1]; if(Y>-50)n++; b.setMatrixAt(i,M.setPosition(X,Y,0))} b.instanceMatrix.needsUpdate=true;
    const q=L((t-D.fin+.05)/.18)*(1-L((t-D.duree+.4)/.36)); fg.rotation.z=-q*1.45; fg.position.set(2.5-2.45*q,-.17-2.4*q,0); fd.rotation.z=q*1.45; fd.position.set(7.5+2.45*q,-.17-2.4*q,0);
    r.render(s,c); x.drawImage(r.domElement,0,0); const pc=Math.floor(100*n/D.nb); x.fillStyle='#ffd34d';x.beginPath();x.roundRect(40,90,1000,262,46);x.fill();const qf=t>D.tf+.9;txt(qf?'WHAT WAS YOUR % ?':'GUESS THE ANIMAL',540,168,84,'#1c1f3a',0);txt((t<D.fin?pc:0)+'%',540,280,118,'#e5243b',0)}
};
const DR={FR:['v','#1f3fa8','#fff','#e5283a'],AR:['h','#6cb8ee','#fff','#6cb8ee'],NG:['v','#0a8a4b','#fff','#0a8a4b'],DE:['h','#161616','#dc1f1f','#ffcf1c'],IN:['h','#ff9a33','#fff','#128a1c']};
function drap(p,T=256){const c=document.createElement('canvas');c.width=c.height=T;const g=c.getContext('2d'),e=T/3;g.fillStyle='#fff';g.fillRect(0,0,T,T);
  if(DR[p]){const[a,...k]=DR[p];k.forEach((z,i)=>{g.fillStyle=z;a=='v'?g.fillRect(i*e,0,e+1,T):g.fillRect(0,i*e,T,e+1)});if(p=='IN'){g.strokeStyle='#0a3a9a';g.lineWidth=5;g.beginPath();g.arc(T/2,T/2,33,0,7);g.stroke();g.lineWidth=2;for(let i=0;i<24;i++){g.beginPath();g.moveTo(T/2,T/2);g.lineTo(T/2+33*Math.cos(i*Math.PI/12),T/2+33*Math.sin(i*Math.PI/12));g.stroke()}}}
  if(p=='AR'){g.fillStyle='#f7b322';g.beginPath();g.arc(T/2,T/2,27,0,7);g.fill()}
  if(p=='JP'){g.fillStyle='#d4102f';g.beginPath();g.arc(T/2,T/2,62,0,7);g.fill()}
  if(p=='BR'){g.fillStyle='#0a9c3c';g.fillRect(0,0,T,T);g.fillStyle='#ffdf1c';g.beginPath();g.moveTo(T/2,34);g.lineTo(T-22,T/2);g.lineTo(T/2,T-34);g.lineTo(22,T/2);g.fill();g.fillStyle='#12308a';g.beginPath();g.arc(T/2,T/2,46,0,7);g.fill();g.strokeStyle='#fff';g.lineWidth=8;g.beginPath();g.arc(T/2-14,T/2+68,76,-2.0,-.86);g.stroke()}
  if(p=='US'){for(let i=0;i<13;i++){g.fillStyle=i%2?'#fff':'#c4203a';g.fillRect(0,i*T/13,T,T/13+1)}g.fillStyle='#2b3a78';g.fillRect(0,0,T*.55,T*7/13);g.fillStyle='#fff';for(let i=0;i<5;i++)for(let j=0;j<5;j++){g.beginPath();g.arc(16+i*28,14+j*27,6,0,7);g.fill()}}
  return c}
V.course=(D,B)=>{
  const {r,s,c,l}=base({fond:0x12b5c9,fov:29.6,ombre:14,env:.4,lum:2.6}); const n=8,PY=D.pays;
  const mur=new THREE.Mesh(new THREE.PlaneGeometry(60,160),P({color:0x1cc0cf,roughness:.85})); mur.position.set(0,D.arr/2,-.75); mur.receiveShadow=true; s.add(mur);
  const zo=[0x25cbd8,0x7a6cf0,0xff8f6b,0x3fc97f]; for(let i=0;i<14;i++){const b=new THREE.Mesh(new THREE.PlaneGeometry(10.4,10),P({color:zo[i%4],roughness:.85})); b.position.set(0,5-i*10,-.72); b.receiveShadow=true; s.add(b)}
  const add=(g,m,X,Y,a=0)=>{const o=new THREE.Mesh(g,m); o.position.set(X,Y,0); o.rotation.z=a; o.castShadow=o.receiveShadow=true; s.add(o); return o}; const bl=P({color:0xffffff,roughness:.3,clearcoat:.7}),jau=P({color:0xffcf33,roughness:.25,clearcoat:.8}),ros=P({color:0xff3f77,roughness:.2,clearcoat:1,emissive:0xff2060,emissiveIntensity:.25});
  add(new RoundedBoxGeometry(.4,160,1.5,2,.1),bl,-5.2,D.arr/2);add(new RoundedBoxGeometry(.4,160,1.5,2,.1),bl,5.2,D.arr/2);
  D.seg.forEach(([a,b,e,g])=>add(new RoundedBoxGeometry(Math.hypot(e-a,g-b)+.26,.26,1.3,3,.12),bl,(a+e)/2,(b+g)/2,Math.atan2(g-b,e-a)));
  D.plo.forEach(([a,b,R,e])=>add(new THREE.CylinderGeometry(R,R,1.2,28).rotateX(Math.PI/2),e>1?ros:jau,a,b));
  const mo=D.mou.map(([a,b,Lg,w,ph])=>{const g=new THREE.Group(); for(const z of[0,Math.PI/2]){const o=new THREE.Mesh(new RoundedBoxGeometry(2*Lg+.3,.3,1.2,3,.14),jau);o.rotation.z=z;o.castShadow=o.receiveShadow=true;g.add(o)} g.position.set(a,b,0);s.add(g);return[g,w,ph]});
  const gc=document.createElement('canvas');gc.width=1000;gc.height=100;{const g=gc.getContext('2d');for(let i=0;i<20;i++)for(let j=0;j<2;j++){g.fillStyle=(i+j)%2?'#111':'#fff';g.fillRect(i*50,j*50,50,50)}} const ft=new THREE.CanvasTexture(gc);ft.colorSpace=THREE.SRGBColorSpace; const fl=new THREE.Mesh(new THREE.PlaneGeometry(10,1),P({map:ft,roughness:.6}));fl.position.set(0,D.arr,-.7);fl.receiveShadow=true;s.add(fl);
  add(new RoundedBoxGeometry(10.4,.5,1.5,3,.15),bl,0,D.arr-5.25); const por=add(new RoundedBoxGeometry(10,.24,1.3,3,.1),ros,0,-1.72);
  const dr=PY.map(p=>drap(p)); const bi=PY.map((p,i)=>{const g=new THREE.SphereGeometry(D.R,40,28),q=g.attributes.position,u=g.attributes.uv;for(let k=0;k<q.count;k++)u.setXY(k,.5+q.getX(k)/D.R*.5,.5+q.getY(k)/D.R*.5);const t=new THREE.CanvasTexture(dr[i]);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return add(g,P({map:t,roughness:.16,clearcoat:1}),0,0)});
  const cam=[];let y=-4.5;for(let f=0;f<D.n;f++){const Y=[...Array(n)].map((_,i)=>B[(f*n+i)*3+1]).sort((a,b)=>a-b);const v=Math.max(D.arr+2,Math.min(-4.5,Y[0]*.75+Y[3]*.25-.3));y+=(v-y)*.13;cam.push(y)}
  const ord=[...Array(n)].map((_,i)=>i),ya=ord.map(i=>i);
  const range=f=>[...Array(n)].map((_,i)=>i).sort((a,b)=>{const ta=D.t[a]>=0&&D.t[a]<=f/30?D.t[a]-999:B[(f*n+a)*3+1],tb=D.t[b]>=0&&D.t[b]<=f/30?D.t[b]-999:B[(f*n+b)*3+1];return ta-tb});
  return f=>{const t=f/30; for(let i=0;i<n;i++){const o=(f*n+i)*3;bi[i].position.set(B[o],B[o+1],0);bi[i].rotation.z=B[o+2]} mo.forEach(([g,w,p])=>g.rotation.z=p+w*t); por.position.x=-11*L((t-D.tg)/.25);
    const Y=cam[f]; c.position.set(0,Y-2,37); c.lookAt(0,Y,0); l.position.set(-5,Y+9,22); l.target.position.set(0,Y,0); r.render(s,c); x.drawImage(r.domElement,0,0);
    // classement : places glissantes (moyenne sur 8 images)
    const pl=Array(n).fill(0);for(let k=0;k<8;k++)range(Math.max(0,f-k)).forEach((i,j)=>pl[i]+=j/8); const a=L((t-1.3)/.4)*(1-L((t-D.t[D.gag]-.5)/.3));
    if(a>0){x.save();x.globalAlpha=a;x.fillStyle='rgba(12,10,40,.72)';x.beginPath();x.roundRect(90,128,900,104,52);x.fill();for(let i=0;i<n;i++){const X=150+pl[i]*111.5,q=pl[i]<.5?45:35;x.save();x.beginPath();x.arc(X,180,q,0,7);x.closePath();x.fillStyle='#fff';x.fill();x.clip();x.drawImage(dr[i],X-q+3,180-q+3,2*q-6,2*q-6);x.restore();if(pl[i]<.5){x.strokeStyle='#ffd21c';x.lineWidth=7;x.beginPath();x.arc(X,180,q,0,7);x.stroke()}}x.restore()}
    if(t<2.1){const b=1-L((t-1.7)/.35);txt('PICK YOUR COUNTRY',540,250,84,'#ffd21c',16,b)}
    const e=L((t-D.t[D.gag]-.45)/.35);if(e>0){const N={BR:'BRAZIL',US:'USA',IN:'INDIA',JP:'JAPAN',NG:'NIGERIA',FR:'FRANCE',DE:'GERMANY',AR:'ARGENTINA'}[PY[D.gag]];x.save();x.globalAlpha=e;const q=150;x.beginPath();x.arc(540,400,q+12,0,7);x.fillStyle='#ffd21c';x.fill();x.beginPath();x.arc(540,400,q,0,7);x.clip();x.drawImage(dr[D.gag],540-q,400-q,2*q,2*q);x.restore();txt(N+' WINS!',540,650,N.length>7?96:N.length>5?112:132,'#ffd21c',18,e);txt('Which country next?',540,770,68,'#fff',14,L((t-D.t[D.gag]-1)/.3))}}
};
window.lancer=async(n)=>{await document.fonts.load('900 80px Inter');const D=await(await fetch('/data/'+n+'.json')).json(),B=new Float32Array(await(await fetch('/data/'+n+'.bin')).arrayBuffer());const d=V[n](D,B);window.image=f=>{d(f);return cv.toDataURL('image/jpeg',.96)};return D.n};
