# ¿Suena cada brinco en su instante? compara partitura contra el audio final
import json,sys,subprocess,numpy as np
SR=48000;x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
P=json.load(open('partitura.json'));CU=1000/P['cps'];h=96;n=960;w=np.hanning(n);L=(len(x)-n)//h
F=np.fft.rfftfreq(n,1/SR);sel=(F>350)&(F<9000);D=np.zeros(L);prev=None
for i in range(L):
    s=np.log1p(60*np.abs(np.fft.rfft(x[i*h:i*h+n]*w))[sel]);D[i]=0 if prev is None else np.maximum(s-prev,0).sum();prev=s
T=(np.arange(L)*h+n/2)/SR;base=np.median(D);er=[];fl=[]
for q in P['hits']:
    t=q['b']*60/P['bpm']
    if t<.03:continue
    m=(T>t-.06)&(T<t+.06);d=D[m];k=T[m][d.argmax()]-t;er.append(k*1000);fl.append(d.max()/base)
er=np.array(er);fl=np.array(fl);print(f'{len(er)} brincos · desfase mediano {np.median(er):+.1f} ms · peor {er[np.abs(er).argmax()]:+.1f} ms · dentro de 1 cuadro ({CU:.1f} ms): {(np.abs(er)<CU).mean()*100:.0f}% · fuerza mediana x{np.median(fl):.1f} mínima x{fl.min():.1f}')
print('débiles o corridos:',[ (q['b'],round(float(a)),round(float(b),1)) for q,a,b in zip(P['hits'][1:],er,fl) if abs(a)>CU or b<3])
print('volumen cada 2 s dB:',[round(float(20*np.log10(np.sqrt((x[i*2*SR:(i+1)*2*SR]**2).mean())+1e-9)),1) for i in range(int(len(x)/SR/2))])
