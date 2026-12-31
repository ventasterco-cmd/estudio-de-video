# Estudio de video para Claude Code
Una habilidad que convierte a Claude Code en tu equipo de video: estudia una referencia, escribe el guion, anima, monta y pone subtítulos.

Requiere Claude Code (planes Pro o Max). Pégale este mensaje a Claude:

```
Instala la habilidad «estudio-de-video» desde https://github.com/ventasterco-cmd/estudio-de-video.
Antes de instalar, lee todos sus archivos y dime en palabras sencillas qué hace.
Cópiala a ~/.claude/skills/estudio-de-video y corre scripts/revisa.py.
Instala lo que falte, explicándome qué es cada cosa.
Al final hazme el video de ejemplo y ábrelo.
```

## ¿Quieres tu propio avatar?
Cuando ya esté instalada, dile a Claude: «Ayúdame a hacer mi avatar». Sigue la guía [avatar/LEEME.md](avatar/LEEME.md): tu foto, tu voz y los labios en Google Colab. Usa solo tu cara y tu voz, o las de alguien que te dio permiso.

## Qué está probado
- El video de ejemplo: probado en Mac. Está escrito para correr también en Windows y Linux, pero ahí todavía no se ha probado; si algo falla, abre un issue.
- El cuaderno de Colab (`colab/de-imagen-a-video.ipynb`): corrido completo el 30-dic-2026 en GPU L4. Una toma de 5 segundos tardó 18 minutos: 3 de preparación y 15 de animación. Al empezar, Google avisa que el cuaderno viene de GitHub; es normal, y puedes leer el código antes de aceptar.
- Los labios (`colab/ltx_*`): con este mismo programa hicimos cuatro tomas el 31-dic-2026 en GPU L4, de 11 a 15 minutos cada una. Lo que falta probar desde cero es el camino de `avatar/LEEME.md` con el token propio de Hugging Face; si algo falla, abre un issue.

## Proyectos en los que se apoya
Cada uno conserva su licencia: yt-dlp, FFmpeg, faster-whisper, Playwright, ComfyUI (GPL-3.0), Wan 2.2 (Apache 2.0) y LTX-2.5 (licencia propia de Lightricks: gratis para empresas que facturan menos de US$10 millones al año).
