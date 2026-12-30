// uso: node render.mjs partitura | fotos b1,b2,… carpeta | cuadros desde hasta muestras carpeta | total
import http from 'http';import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const sitios=[process.env.PLAYWRIGHT_DIR,import.meta.dirname].filter(Boolean);let chromium;
for(const s of sitios)try{({chromium}=createRequire(path.join(s,'node_modules/x.js'))('playwright-core'));break}catch{}
if(!chromium){console.log('Falta playwright-core: npm i playwright-core en esta carpeta');process.exit(1)}
const raiz=path.resolve(import.meta.dirname,'..'),[,,modo,a,b,n,dir]=process.argv;
const tipos={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{const f=path.join(raiz,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(raiz+path.sep)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':tipos[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));
const nav=await chromium.launch({channel:'chrome',headless:true});let mal=0;
try{const p=await nav.newPage();p.on('pageerror',e=>{console.log('ERROR',e.message);p.evaluate(m=>{window.falla||=m},e.message).catch(()=>{});mal=1});
await p.goto(`http://127.0.0.1:${srv.address().port}/codigo/index.html`);await p.waitForFunction('window.listo||window.falla',null,{timeout:40000});
const falla=await p.evaluate('window.falla');if(falla)throw new Error(falla);
const P=await p.evaluate('partitura'),pb=P.cps*60/P.bpm;
const toma=(f,N,q)=>p.evaluate(([f,N,q])=>{pinta(f,N);return document.getElementById('c').toDataURL('image/jpeg',q).slice(23)},[f,N,q]);
if(modo==='total')console.log(await p.evaluate('cuadros'));
if(modo==='partitura'){fs.writeFileSync(raiz+'/codigo/partitura.json',JSON.stringify(P));console.log(P.hits.length,'brincos',P.ev.length,'sonidos')}
if(modo==='fotos'){fs.mkdirSync(b,{recursive:true});let i=0;for(const t of a.split(','))fs.writeFileSync(`${b}/f${String(i++).padStart(3,'0')}.jpg`,Buffer.from(await toma(Math.round(t*pb),1,.9),'base64'))}
if(modo==='cuadros'){fs.mkdirSync(dir,{recursive:true});const t0=Date.now();for(let f=+a;f<+b;f++)fs.writeFileSync(`${dir}/c${String(f).padStart(5,'0')}.jpg`,Buffer.from(await toma(f,+n,.96),'base64'));console.log(a,b,((Date.now()-t0)/1000).toFixed(0)+'s')}
}catch(e){mal=1;console.log('FALLA',e.message)}await nav.close();srv.close();process.exit(mal);
