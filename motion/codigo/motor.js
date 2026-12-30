// Motor de motion graphics. El tiempo se mide en BEATS, nunca en segundos.
// hits = partitura única: mueve el punto, hunde lo que toca y suena. No se toca este archivo por video: se escribe escena.js.
(()=>{
const W=1080,HH=1920,cv=document.getElementById('c'),out=cv.getContext('2d'),buf=document.createElement('canvas');buf.width=W;buf.height=HH;const g=buf.getContext('2d');
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,u)=>a+(b-a)*u,pr=(t,b,d)=>cl((t-b)/d);
const oE=u=>u>=1?1:1-Math.pow(2,-10*u),oB=u=>1+2.4*Math.pow(u-1,3)+1.4*Math.pow(u-1,2),iE=u=>u*u*u,io=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
const M=window.Motor={W,HH,g,cl,mix,pr,oE,oB,iE,io,R:30,hits:[],ev:[],titular:'800 100px sans-serif',DF:'sans-serif',TF:'sans-serif'};
const hits=M.hits,ev=M.ev;let S,cps=60,porBeat=30;
// brinco: cae en el beat b sobre el punto p. o: n nota MIDI, alt altura del arco, dentro (el centro cae en p), mudo, oculto
M.H=(b,p,o={})=>hits.push({b,x:p[0],sy:p[1],y:p[1]-(o.dentro?0:M.R),n:o.n??72,...o});
M.E=(b,k,o={})=>ev.push({b,k,...o});            // pop, check, click, tecla, giro, boom, caida
M.txt=(s,x,y,size,o={})=>{const f=`${o.w||800} ${size}px ${o.f||M.DF}`,tr=(o.tr??(o.f?0:-.025))*size;g.font=f;
  if(o.max){const w=g.measureText(s).width+tr*s.length;if(w>o.max)return M.txt(s,x,y,size*o.max/w,{...o,max:0})}
  const ls=[];let i=0,txt='';for(const c of s){const m=g.measureText(c);ls.push({c,x:g.measureText(txt).width+tr*i,w:m.width,a:m.actualBoundingBoxAscent});txt+=c;i++}
  const z=ls[ls.length-1],w=z.x+z.w,ox=o.al==='c'?x-w/2:o.al==='r'?x-w:x;ls.forEach(l=>l.x+=ox);return{s,ls,x:ox,y,size,f,w,col:o.col}};
M.top=(o,i)=>{const l=o.ls[i<0?o.ls.length+i:i];return[l.x+l.w/2,o.y-l.a]};   // lomo de la letra i: ahí cae el punto
M.kick=(x,y,t,ancho,fuerza)=>{let d=0;for(const h of hits){if(h.b>t)break;const s=(t-h.b)*30/porBeat*.5;if(s>.75||h.mudo||Math.abs(h.sy-y)>ancho*.75)continue;const q=(x-h.x)/ancho;d+=fuerza*Math.exp(-q*q)*Math.exp(-6.5*s)*Math.sin(17*s)*1.5}return d};
M.dt=(o,t,b0,p={})=>{if(t<b0)return;const st=p.st??.035;g.font=o.f;g.fillStyle=p.col||o.col||S.tinta;g.textBaseline='alphabetic';g.textAlign='left';   // entra en b0, sale en p.f
  o.ls.forEach((l,i)=>{const u=oE(pr(t,b0+i*st,.75));let a=pr(t,b0+i*st,.22),dy=(1-u)*o.size*.75;if(p.f!=null){const q=iE(pr(t,p.f+i*st*.35,.42));dy-=q*o.size*.9;a*=1-q}
    if(a<=0)return;dy+=M.kick(l.x+l.w/2,o.y-l.a,t,o.size*.5,o.size*.24);g.globalAlpha=a*(p.a??1);g.fillText(l.c,l.x,o.y+dy)});g.globalAlpha=1};
M.rr=(x,y,w,h,r,c,s,lw=3)=>{g.beginPath();g.roundRect(x,y,w,h,Math.min(r,w/2,h/2));if(c){g.fillStyle=c;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=lw;g.stroke()}};
M.pt=(s,x,y,size,c,o={})=>{g.font=`${o.w||700} ${size}px ${o.f||M.TF}`;g.fillStyle=c;g.textAlign=o.al||'left';g.textBaseline='middle';g.fillText(s,x,y);g.textAlign='left'};
M.pop=(x,y,u,fn,rot=0)=>{if(u<=0)return;g.save();g.translate(x,y);const s=oB(cl(u));g.scale(s,s);g.rotate(rot);g.globalAlpha*=cl(u*4);fn();g.restore()};
M.palo=(x,y,r,u,fondo,c)=>M.pop(x,y,u,()=>{g.beginPath();g.arc(0,0,r,0,7);g.fillStyle=fondo;g.fill();g.strokeStyle=c;g.lineWidth=r*.24;g.lineCap=g.lineJoin='round';g.beginPath();g.moveTo(-r*.42,r*.04);g.lineTo(-r*.1,r*.36);g.lineTo(r*.45,-r*.32);g.stroke()});
M.circulo=(t,b,x,y,color,dib,d=1)=>{const p=oE(pr(t,b,d));if(p<=0)return;g.save();if(p<1){g.beginPath();g.arc(x,y,p*2300,0,7);g.clip()}g.fillStyle=color;g.fillRect(0,0,W,HH);dib(t);g.restore()}; // cambio de mundo desde el punto
function punto(t){let i=0;while(i<hits.length-1&&hits[i+1].b<=t)i++;const a=hits[i],b=hits[i+1];if(!a)return null;if(!b||t<a.b)return{x:a.x,y:a.y,vx:0,vy:0,s:t-a.b};if(b.oculto)return null;
  const d=b.b-a.b,u=(t-a.b)/d,alt=b.alt??Math.min(330,215*Math.pow(d,1.25));return{x:mix(a.x,b.x,u),y:mix(a.y,b.y,u)-4*alt*u*(1-u),vx:(b.x-a.x)/d*2,vy:((b.y-a.y)-4*alt*(1-2*u))/d*2,s:t-a.b}}
function dibPunto(t,c){for(const h of hits){if(h.b>t)break;const q=(t-h.b)/1.1;if(q<1&&!h.mudo){g.globalAlpha=(1-q)*(1-q)*.55;g.strokeStyle=c;g.lineWidth=4*(1-q)+1;g.beginPath();g.arc(h.x,h.sy,20+oE(q)*(h.fin?260:105),0,7);g.stroke()}}g.globalAlpha=1;
  const p=punto(t);if(!p)return;const R=M.R,v=Math.hypot(p.vx,p.vy),e=Math.min(.32,v/6500),sq=p.s<.16?Math.cos(p.s/.16*Math.PI/2)*.38:0;g.save();g.translate(p.x,p.y+R*sq*.8);
  if(sq>.02)g.scale(1+sq*.8,1-sq);else{g.rotate(Math.atan2(p.vy,p.vx));g.scale(1+e,1-e*.6)}g.beginPath();g.arc(0,0,R,0,7);g.fillStyle=c;g.fill();g.restore()}
function cuadro(t){g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.fillStyle=S.fondo;g.fillRect(0,0,W,HH);S.dibuja(t);if(S.punto)dibPunto(t,S.punto(t))}
window.pinta=(f,N=1)=>{for(let k=0;k<N;k++){cuadro((f+k/N*.5)/porBeat);out.globalAlpha=1/(k+1);out.drawImage(buf,0,0)}out.globalAlpha=1}; // obturador de 180°
M.arranca=async e=>{try{S=e;cps=e.cps||60;porBeat=cps*60/e.bpm;M.DF=e.titular;M.TF=e.texto;M.R=e.radio||30;
  if(e.fuentes){const l=document.createElement('link');l.rel='stylesheet';l.href=e.fuentes;await new Promise((r,x)=>{l.onload=r;l.onerror=()=>x('no cargó la letra');document.head.append(l)});
    const k=await Promise.all([document.fonts.load(`800 100px ${M.DF}`,'áéíóúñ¿Aa'),document.fonts.load(`600 50px ${M.TF}`,'áéíóúñ¿Aa')]);if(k.some(z=>!z.length))throw 'la letra pedida no existe en la hoja de fuentes'}
  if(e.carga)await e.carga();await e.armar();hits.sort((a,b)=>a.b-b.b);ev.sort((a,b)=>a.b-b.b);
  window.partitura={bpm:e.bpm,cps,fin:e.fin,acordes:e.acordes,secciones:e.secciones,hits:hits.filter(h=>!h.mudo).map(h=>({b:h.b,n:h.n,x:h.x,fin:h.fin})),ev};window.cuadros=Math.round(e.fin*porBeat);window.listo=true}catch(z){window.falla=String(z.stack||z)}};
})();
