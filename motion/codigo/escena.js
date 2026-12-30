// DEMO de 8 s: se borra y se escribe la del video. Regla: primero los brincos (armar), luego lo que se dibuja.
const {txt,top,H,E,dt,pop,palo,rr,pt,circulo,pr,oE,kick,g}=Motor,T={};
Motor.arranca({
  bpm:120,cps:60,fin:16,radio:30,                                 // fin en beats
  fondo:'#fbfaf6',tinta:'#17151f',titular:'"Bricolage Grotesque"',texto:'Inter',
  fuentes:'https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800&family=Inter:wght@600;700&display=block',
  acordes:[[57,60,64,71],[53,57,60,67],[48,55,60,64],[48,55,60,67]], // uno por compás de 4 beats
  secciones:['calma','ritmo','ritmo','cierre'],                      // calma | ritmo | corte | subida | respiro | cierre
  armar(){
    T.a=txt('Una idea',90,760,190,{max:900});T.b=txt('que brinca.',90,950,190,{max:900,col:'#5b3df5'});
    T.c=txt('Listo',540,980,360,{al:'c',max:900,col:'#fbfaf6'});
    H(0,top(T.a,0),{n:69});H(1,top(T.a,2),{n:72});H(2,top(T.a,5),{n:76});H(3,top(T.a,7),{n:74});
    H(4,top(T.b,0),{n:77});H(5,top(T.b,4),{n:81});H(6,top(T.b,7),{n:76});H(7,top(T.b,9),{n:84});
    H(8,[540,900],{n:88,dentro:1});E(8,'boom');
    [0,1,2,3,4].forEach(i=>H(9+i*.5,top(T.c,i),{n:[72,76,79,84,88][i]}));
    H(12,[540,1200],{n:84});E(12,'click');H(13,[540,1200],{n:88});H(14,[540,1200],{n:96,fin:1})},
  dibuja(t){
    dt(T.a,t,-1,{f:7.6});dt(T.b,t,3.4,{f:7.6});
    circulo(t,8,540,900,'#100e18',t=>{dt(T.c,t,8.2,{st:.08});
      const k=kick(540,1200,t,300,26);pop(540,1275,pr(t,11.4,.5),()=>{g.translate(-540,-1275);rr(190,1200+k,700,150,75,t>=12?'#c6ff3d':'#2b2740','#c6ff3d',5);pt('Hagamos el tuyo',540,1277+k,62,t>=12?'#17151f':'#fbfaf6',{al:'center'})})})},
  punto:t=>t<8?'#5b3df5':'#c6ff3d'});
