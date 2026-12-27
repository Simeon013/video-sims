// node rendre.mjs <nom> <dossier> <debut> <fin> <pas>   (ou liste d'images : --img 10,50)
import {createRequire} from 'module';const {chromium}=createRequire(import.meta.url)('playwright');import fs from 'fs';import http from 'http';
const [,,nom,dos,a,b,pas]=process.argv;fs.mkdirSync(dos,{recursive:true});
const srv=http.createServer((q,r)=>{const f=q.url=='/'?null:'.'+q.url;if(!f){r.setHeader('content-type','text/html');r.end('<style>@font-face{font-family:Inter;font-weight:900;src:url(/inter.otf)}</style><body style="margin:0"><script src="/dist.js"></script>')}else{const p=f=='./inter.otf'?'/usr/share/fonts/opentype/inter/Inter-Black.otf':f;if(p.endsWith('.svg'))r.setHeader('content-type','image/svg+xml');fs.existsSync(p)?r.end(fs.readFileSync(p)):(r.statusCode=404,r.end())}}).listen(0);
await new Promise(r=>srv.once('listening',r));
const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()=='error')console.log(m.text())});
await p.goto('http://localhost:'+srv.address().port);const n=await p.evaluate(x=>lancer(x),nom);
const L=a=='--img'?b.split(',').map(Number):[];if(a!='--img')for(let i=+(a||0);i<Math.min(n,+(b||n));i+=+(pas||1))L.push(i);
const t=Date.now();for(const i of L){const f=`${dos}/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(f)&&a!='--img')continue;const d=await p.evaluate(i=>image(i),i);fs.writeFileSync(f+'.t',Buffer.from(d.split(',')[1],'base64'));fs.renameSync(f+'.t',f)}
console.log(nom,L.length,'images',((Date.now()-t)/L.length|0)+' ms/image',n);await br.close();srv.close();
