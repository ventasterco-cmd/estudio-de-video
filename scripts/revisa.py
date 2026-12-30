#!/usr/bin/env python3
"""Dice qué falta en esta computadora. uso: python3 revisa.py"""
import sys
for _s in(sys.stdout,sys.stderr):_s.reconfigure(encoding='utf-8',errors='replace')
import shutil,subprocess,sys,os,importlib.util as u
mal=0
def r(ok,n,para):
    global mal;mal+=not ok;print(('LISTO ' if ok else 'FALTA ')+n.ljust(16)+para)
for n,p in [('ffmpeg','cortar y armar video'),('ffprobe','medir video (viene con ffmpeg)'),('yt-dlp','bajar un video de referencia por su liga'),('node','dibujar los motion graphics')]:r(bool(shutil.which(n)),n,p)
if shutil.which('node'):
    v=subprocess.run(['node','-v'],capture_output=True,text=True).stdout.strip();a=[int(x) for x in v[1:].split('.')[:2]];r(a>=[20,11],'node 20.11+','tienes '+v)
for m,n in [('numpy','numpy'),('scipy','scipy')]:r(bool(u.find_spec(m)),n,'pip install '+n)
ch=['/Applications/Google Chrome.app']+[os.path.join(os.environ[v],'Google','Chrome','Application','chrome.exe') for v in('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA') if v in os.environ]
r(any(map(os.path.exists,ch)) or bool(shutil.which('google-chrome')),'Google Chrome','dibujar los cuadros')
if not u.find_spec('faster_whisper'):print('OPCIONAL faster-whisper pasar la voz a texto; se instala el día que se ocupe')
print('\nTODO LISTO' if not mal else f'\nFaltan {mal}');sys.exit(bool(mal))
