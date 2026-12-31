# Haz el avatar de la persona
Al terminar tendrá un video vertical corto donde su avatar habla con su voz. Ve paso por paso y espera su «sí» al final de cada uno.

## Antes de empezar
- Solo la cara y la voz de quien te lo pide, o de alguien que dio permiso. Nunca de un famoso, de un menor ni de otra persona «de broma».
- Al publicar se dice que está hecho con IA.
- Colab cobra por unidades. Una toma de 5 segundos nos costó cerca de 1 unidad en una GPU L4, contando la preparación. Dile el costo antes y espera su «sí».

## 1. La foto
Pídele una foto de frente, con luz de día y sin filtros. Con el generador de imágenes que ya use, pide una hoja de personaje: misma cara, de frente, de tres cuartos y de perfil, con la ropa que siempre va a usar. Enséñasela y corrige hasta que diga «sí, soy yo».

## 2. La escena
Una imagen vertical 9:16 por toma, adjuntando siempre la hoja. Prompt en inglés con: quién es (la persona de la hoja), dónde está, qué hace, una sola fuente de luz, cámara a la altura de los ojos, de la cintura para arriba, piel real, sin letras ni logotipos. La cara debe ocupar buena parte del cuadro: de lejos los labios salen mal.

## 3. La voz
Que se grabe con el celular en un cuarto sin eco, platicando, no leyendo. Una idea por toma, de 3 a 5 segundos. Limpia poco: no bajes el tono ni uses reductores de ruido fuertes, porque suena a robot. Si ya usa un programa para clonar SU voz, sirve igual. Que oiga y apruebe el audio antes de animar.
Déjalo en estéreo a 48 kHz, con un respiro al principio y al final:
`ffmpeg -i toma.m4a -af "adelay=300:all=1,apad=pad_dur=0.6" -ac 2 -ar 48000 toma1.wav`

## 4. Que hable (Google Colab, GPU L4)
1. Deja la imagen en 704×1280: `ffmpeg -i toma1.png -vf "scale=704:1280:force_original_aspect_ratio=increase,crop=704:1280" toma1.jpg`
2. Escribe `labios.json`, una línea por toma: `[["toma1", "toma1.jpg", "toma1.wav", "PROMPT"]]`
   PROMPT en inglés: describe a la persona y la luz; luego `He looks into the camera and says out loud in Spanish: "su frase exacta".` y cierra con `His lips clearly articulate every Spanish syllable, his jaw moves naturally, then he closes his mouth. No text on screen, no scene change.` Pide acción; con «se queda quieto» la boca puede salir cerrada.
3. La persona acepta los términos de LTX-2.5 en Hugging Face y guarda su token en los Secretos de Colab con el nombre HF_TOKEN. Nunca en el chat.
4. Cuaderno nuevo, GPU L4. Se suben `labios.json`, las imágenes y los audios. En una celda:
```
import os
from google.colab import userdata
os.environ['HF_TOKEN'] = userdata.get('HF_TOKEN')
!git clone -q --depth 1 https://github.com/ventasterco-cmd/estudio-de-video.git /content/kit
!cp /content/kit/colab/ltx_* /content/
!cd /content && bash ltx_setup.sh && python ltx_a2v.py labios.json 704 1280 42 cpu
```
5. Al terminar: clic derecho en `x_toma1.mp4` → Descargar. Si Chrome pregunta por descargar varios archivos, que elija Permitir. No desconecten la máquina hasta ver el video en su computadora: ahí se borra todo.
6. Con el video ya en su computadora: menú **Entorno de ejecución → Desconectar y borrar el tiempo de ejecución**. Mientras la máquina siga prendida, sigue gastando unidades.
Haz primero UNA toma. Las demás, con su «sí».

## 5. Revisa y monta
Saca una hoja de cuadros con `scripts/estudia.py` y mira que la cara no cambie y que la boca se mueva. Los labios contra la voz los juzga la persona, viéndolo corrido. Subtítulos y logotipos se ponen en el montaje.
