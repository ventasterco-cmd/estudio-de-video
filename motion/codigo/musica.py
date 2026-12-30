# Música original sintetizada (sin licencias). Lee partitura.json: cada brinco ES una nota; el arreglo sigue acordes y secciones.
import json,sys,wave,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rng=np.random.default_rng(7)
P=json.load(open('partitura.json'));BT=60/P['bpm'];N=int(P['fin']*BT*SR);dry=np.zeros((N+SR*3,2));wet=np.zeros_like(dry);duck=np.ones(N+SR*3)
f=lambda n:440*2**((n-69)/12)
tt=lambda d:np.arange(int(d*SR))/SR
def fl(x,c,k='low',o=2):return sosfilt(butter(o,c,k,fs=SR,output='sos'),x)
def pon(x,b,v=1.,pan=0.,rev=0.):
    i=round(b*BT*SR);x=x[:len(dry)-i];a=(pan+1)*np.pi/4
    st=np.stack([x*np.cos(a),x*np.sin(a)],1)*v*1.25;dry[i:i+len(x)]+=st;wet[i:i+len(x)]+=st*rev
fin=lambda x,m=.004:x*np.minimum(1,(len(x)-np.arange(len(x)))/(m*SR))
def marimba(n,d=.7):
    t=tt(d);w=2*np.pi*f(n)*t
    x=np.sin(w)*np.exp(-6*t)+.45*np.sin(3.93*w)*np.exp(-20*t)+.18*np.sin(9.2*w)*np.exp(-45*t)+.35*np.sin(w/2)*np.exp(-9*t)
    x[:int(.004*SR)]+=rng.normal(0,.25,int(.004*SR))*np.linspace(1,0,int(.004*SR));return fin(x)
def campana(n,d=2.2):
    t=tt(d);w=2*np.pi*f(n)*t;return fin(np.sin(w+1.6*np.exp(-5*t)*np.sin(3.5*w))*np.exp(-2.6*t),.05)
def bombo(v=1):
    t=tt(.38);x=np.sin(2*np.pi*(47*t+ (155-47)/28*(1-np.exp(-28*t))))*np.exp(-8.5*t);x[:120]+=rng.normal(0,.3,120);return fin(np.tanh(1.7*x))*v
def palma():
    t=tt(.24);x=rng.normal(0,1,len(t));e=np.exp(-22*t)
    for k in(0,.011,.021):e+=.7*np.exp(-240*np.abs(t-k))
    return fin(fl(x,[900,6500],'band')*e)
def plato(d=.05):t=tt(d*4);return fin(fl(rng.normal(0,1,len(t)),7500,'high')*np.exp(-t/d*1.6))
def bajo(n,d):
    t=tt(d);w=f(n)*t;x=sum(np.sin(2*np.pi*w*k)/k*np.exp(-k*3.2*t) for k in range(1,9))+.7*np.sin(2*np.pi*w);return fin(np.tanh(1.3*x)*np.minimum(1,t/.003),.012)
def acorde(ns,d,br=1800,at=.004,dec=5):
    t=tt(d);x=np.zeros(len(t))
    for n in ns:
        for de in(-.07,0,.08):x+=2*((f(n+de)*t+rng.random())%1)-1
    return fin(fl(x/len(ns)/3,br)*np.minimum(1,t/at)*np.exp(-dec*t),.03)
def soplo(d,a,b,sube=True):
    t=tt(d);x=rng.normal(0,1,len(t));o=np.zeros(len(t));B=1200
    for i in range(0,len(t),B):
        c=a*(b/a)**(i/len(t));o[i:i+B]=fl(x[max(0,i-B):i+B],[c*.7,min(c*1.4,22000)],'band')[-len(x[i:i+B]):]
    e=(t/d)**2 if sube else (1-t/d)**2;return fin(o*e)
def clic(fr=2400,d=.05):t=tt(d);return fin(np.sin(2*np.pi*fr*t)*np.exp(-90*t)+.4*fl(rng.normal(0,1,len(t)),3000,'high')*np.exp(-200*t))
def burbuja(n):t=tt(.13);return fin(np.sin(2*np.pi*np.cumsum(f(n)*(1+.55*(1-np.exp(-35*t))))/SR)*np.exp(-22*t))
def pum():
    t=tt(1.6);x=np.sin(2*np.pi*(38*t+(120-38)/9*(1-np.exp(-9*t))))*np.exp(-2.6*t)+.35*fl(rng.normal(0,1,len(t)),900)*np.exp(-7*t);return fin(np.tanh(1.5*x),.1)

# ---- lo que se ve, se oye ----
SEC=P['secciones'];CH=P['acordes'];sec=lambda b:SEC[min(len(SEC)-1,int(b//4))]
for h in P['hits']:
    b,n=h['b'],h['n'];pan=(h['x']-540)/540*.55
    if h.get('fin'):
        for k,q in enumerate((72,79,84,88,96)):pon(campana(q),b,.2,(k-2)*.2,.5)
        pon(marimba(n,1),b,.4,0,.4);continue
    pon(marimba(n),b,.5 if sec(b) in('calma','corte','respiro') else .42,pan,.22);pon(marimba(n-12,.4),b,.16,pan,.1)
for e in P['ev']:
    b,k=e['b'],e['k']
    if k=='pop':pon(burbuja(69+[0,3,5,7,12,-5][e.get('n',0)%6]),b,.2,.25 if e.get('n',0)%2 else -.25,.15)
    elif k=='check':pon(clic(3100),b,.13,.1,.1)
    elif k=='click':pon(clic(1700,.08),b,.3,0,.15)
    elif k=='tecla':pon(clic(rng.uniform(2600,3600),.02),b,.07,.2)
    elif k=='giro':pon(soplo(.16,900,4200,False),b,.12)
    elif k=='boom':pon(pum(),b,.8,0,.25);pon(palma(),b,.5,0,.4);[pon(campana(q+12),b,.16,(q%3-1)*.4,.5) for q in CH[min(len(CH)-1,int(b//4))]];pon(plato(.5),b,.16,0,.4)
    elif k=='caida':
        t=tt(1.05);fr=1320*np.exp(-2.6*t);pon(fin(np.sin(2*np.pi*np.cumsum(fr*(1+.012*np.sin(2*np.pi*7*t)))/SR)*np.exp(-1.3*t),.05),b+.12,.2,.2,.45)
    else:sys.exit(f'sonido desconocido: {k}')
# ---- arreglo por compás ----
kd=[];K=lambda b,v=1:(pon(bombo(),b,.72*v),kd.append(b));seg=lambda beats:beats*BT
for c in range(int(np.ceil(P['fin']/4))):
    b=c*4;s=SEC[min(c,len(SEC)-1)];ch=[n+12 for n in CH[min(c,len(CH)-1)]];r=CH[min(c,len(CH)-1)][0]-24;r+=12*(r<28)
    if s=='calma':
        for i in range(8):pon(clic(1900 if i%2 else 2500,.03),b+i*.5,.10,.3 if i%2 else -.3,.1)
        pon(acorde(ch,seg(4),900,.25,.6),b,.16,0,.4)
    elif s=='corte':                          # la música se apaga en seco tras el primer beat
        K(b,.8);pon(bajo(r,seg(.4)),b,.33);pon(acorde(ch,seg(.9),1300,.02,.8),b,.2,0,.3)
    elif s=='respiro':
        pon(acorde(ch,seg(4),1500,.05,.5),b,.3,0,.5);pon(bajo(r,seg(3)),b,.36);K(b)
        for i in range(8):pon(plato(.02),b+i*.5,.06,.3)
    elif s=='subida':
        q=0
        while q<3.7:pon(palma(),b+q,.08+.055*q,0,.12);q+=.5 if q<2 else .25 if q<3 else .125
        for z in(0,1,2,2.5,3):K(b+z)
        pon(soplo(seg(3.7),500,9000),b,.32,0,.05);pon(acorde(ch,seg(3.7),2600,1.2*seg(2),.05),b,.26,0,.1)
    elif s=='cierre':
        ult=c==len(SEC)-1 or SEC[min(c+1,len(SEC)-1)]!='cierre'
        if ult and c and SEC[c-1]=='cierre':continue      # el último compás deja sonar la cola
        K(b);K(b+1);pon(palma(),b+1,.34,0,.2);K(b+2);pon(bajo(r,seg(.8)),b,.4);pon(bajo(r,seg(.8)),b+1,.36);pon(bajo(r,seg(4.8)),b+2,.42)
        for i in range(4):pon(plato(.025),b+i*.5,.12,.25)
        for z in(.5,1.5):pon(acorde(ch,seg(.6),3000,.004,6),b+z,.3,0,.2)
        pon(acorde(ch,seg(6),2400,.01,.9),b+2,.34,0,.6)
    elif s=='ritmo':
        for i in range(4):K(b+i)
        for i in(1,3):pon(palma(),b+i,.38,0,.2)
        for i in range(16):
            v=.13 if i%4==2 else .05 if i%2 else .075
            pon(plato(.05 if i%4==2 else .018),b+i*.25,v,.3 if i%2 else -.2)
        for q,d,o in((0,.2,0),(.75,.1,0),(1.5,.2,12),(2,.2,0),(2.75,.1,0),(3.5,.2,7 if c%2 else 12)):pon(bajo(r+o,d*1.5),b+q,.42)
        for q in(.5,1.5,2.5,3.5):pon(acorde(ch,seg(.68),3200,.004,7),b+q,.34,0,.22)
        if c%2:[pon(palma(),b+3.5+i*.125,.07+.04*i) for i in range(4)]
    else:sys.exit(f'sección desconocida: {s}')
# el bombo hace respirar lo demás
bajoN=dry.copy()
t=tt(.26);e=1-.42*np.exp(-t*13)
for b in kd:
    i=round(b*BT*SR);duck[i:i+len(e)]=np.minimum(duck[i:i+len(e)],e)
ir=np.stack([rng.normal(0,1,int(1.5*SR))*np.exp(-4.2*tt(1.5)) for _ in(0,1)],1);ir=np.stack([fl(fl(ir[:,k],6000),250,'high') for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(wet[:,k],ir[:,k])[:len(dry)] for k in(0,1)],1)
m=(dry*(.35+.65*duck[:,None])+rv*.55*duck[:,None])[:N]
m=np.stack([fl(m[:,k],28,'high') for k in(0,1)],1);m=np.tanh(m*1.25/np.percentile(np.abs(m),99.7)*.8)
m[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None];m*=.89/np.abs(m).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes());w.close();print('música',N/SR,'s')
