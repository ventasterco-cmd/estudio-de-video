#!/usr/bin/env python3
"""Radiografía de un video de referencia. uso: estudia.py <video> <carpeta>
Saca: hojas de contacto, cortes, tempo, golpes, colores y volumen por segundo."""
import sys
for _s in(sys.stdout,sys.stderr):_s.reconfigure(encoding='utf-8',errors='replace')
import os,json,subprocess as sp,numpy as np
V,O=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]);os.makedirs(O,exist_ok=True)
J=json.loads(sp.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',V],capture_output=True,text=True).stdout)
v=next(s for s in J['streams'] if s['codec_type']=='video');au=any(s['codec_type']=='audio' for s in J['streams'])
W,H=v['width'],v['height'];a,b=map(int,v['avg_frame_rate'].split('/'));fps=a/b;D=float(J['format']['duration'])
paso=max(1,D/72)   # hasta 3 hojas de 24 cuadros, uno por segundo o más separado
sp.run(['ffmpeg','-v','error','-y','-threads','2','-i',V,'-vf',f'fps={max(1/paso,min(2,72/D)):.4f},scale=240:-2,tile=6x4:padding=4','-q:v','3',f'{O}/hoja_%02d.jpg'])
w=96;h=max(2,round(w*H/W/2)*2);R=12
raw=sp.run(['ffmpeg','-v','error','-threads','2','-i',V,'-vf',f'fps={R},scale={w}:{h}','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,h,w,3).astype(np.float32)
mov=np.abs(np.diff(F,axis=0)).mean((1,2,3));tm=(np.arange(len(mov))+1)/R
hist=np.stack([np.histogramdd(f.reshape(-1,3),bins=(4,4,4),range=((0,256),)*3)[0].ravel() for f in F]);dh=np.abs(np.diff(hist,axis=0)).sum(1)/(2*w*h)
cortes=[round(float(t),2) for i,t in enumerate(tm) if dh[i]>.45 and dh[i]==dh[max(0,i-3):i+4].max()]
q=(F[::max(1,len(F)//40)].reshape(-1,3)//32).astype(int);u,n=np.unique(q,axis=0,return_counts=True);k=n.argsort()[::-1][:6]
col=['#%02x%02x%02x (%d%%)'%(*(u[i]*32+16),round(100*n[i]/n.sum())) for i in k]
r=dict(archivo=V,medida=f'{W}x{H}',fps=round(fps,2),duracion=round(D,2),cortes=cortes,seg_por_toma=round(D/(len(cortes)+1),2),colores=col)
if au:
    sr=22050;x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',V,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    hp=220;N=1024;win=np.hanning(N);S=np.abs(np.array([np.fft.rfft(x[i:i+N]*win) for i in range(0,len(x)-N,hp)]))
    f=np.maximum(np.diff(np.log1p(S*10),axis=0),0).sum(1);t=(np.arange(len(f))*hp+hp+N/2)/sr;f=f/(f.max()+1e-9)
    on=np.array([t[i] for i in range(3,len(f)-3) if f[i]==f[i-3:i+4].max() and f[i]>f[max(0,i-40):i+40].mean()*1.8 and f[i]>.12])
    r['golpes']=len(on);r['golpes_s']=[round(float(z),2) for z in on]
    fc=f-f.mean();ac=np.correlate(fc,fc,'full')[len(fc)-1:];rr=sr/hp   # tempo por autocorrelación, prefiere 85-150
    if len(on)>5:
        B=np.arange(70,180.5,.5);val=lambda z:sum(np.interp(k*rr*60/z,np.arange(len(ac)),ac) for k in(1,2,4))*np.exp(-.5*(np.log2(z/115)/.6)**2)
        r['bpm']=float(max(B,key=val));r['bpm_nota']='confirmar contra golpes_s: puede ser el doble o la mitad'
    r['volumen_por_seg_dB']=[int(round(20*np.log10(np.sqrt((x[i*sr:(i+1)*sr]**2).mean())+1e-6))) for i in range(int(D))]
json.dump(r,open(f'{O}/radiografia.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);print(json.dumps(r,ensure_ascii=False,indent=1));print('Mirar:',O+'/hoja_*.jpg')
