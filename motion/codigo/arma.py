#!/usr/bin/env python3
"""Arma un video de motion graphics. Funciona en Mac, Windows y Linux.
uso: python arma.py <salida.mp4> [muestras=5]   música + cuadros en 2 carriles + video + comprobación"""
import json,os,re,subprocess as sp,sys,tempfile
if len(sys.argv)<2:sys.exit(__doc__)
sal=os.path.abspath(sys.argv[1]);N=sys.argv[2] if len(sys.argv)>2 else '5'
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs(os.path.dirname(sal),exist_ok=True)
os.environ['PYTHONUTF8']='1'
def corre(*c):sp.run(c,check=True)
corre('node','render.mjs','partitura')
tot=int(sp.run(['node','render.mjs','total'],check=True,capture_output=True,text=True,encoding='utf-8').stdout)
cps=json.load(open('partitura.json',encoding='utf-8'))['cps']
with tempfile.TemporaryDirectory() as T:
    mus,cua=os.path.join(T,'m.wav'),os.path.join(T,'c');corre(sys.executable,'musica.py',mus)
    carriles=[sp.Popen(['node','render.mjs','cuadros',str(a),str(b),N,cua]) for a,b in((0,tot//2),(tot//2,tot))]
    if any([p.wait() for p in carriles]):sys.exit('Falló el dibujo de los cuadros')
    if len(os.listdir(cua))!=tot:sys.exit('Faltan cuadros')
    corre('ffmpeg','-v','error','-y','-framerate',str(cps),'-i',os.path.join(cua,'c%05d.jpg'),'-i',mus,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','volume=-2.6dB','-ar','48000',
          '-c:v','libx264','-preset','medium','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',sal)
corre(sys.executable,'verifica_sync.py',sal)
m=sp.run(['ffmpeg','-hide_banner','-nostats','-i',sal,'-af','ebur128=peak=true:framelog=quiet','-vn','-f','null','-'],capture_output=True,text=True,encoding='utf-8',errors='replace').stderr
print(*re.findall(r'(?:I:|Peak:).*',m),sep='\n');print('LISTO',sal)
