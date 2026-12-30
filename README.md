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

## Qué está probado
- El video de ejemplo: probado en Mac. Está escrito para correr también en Windows y Linux, pero ahí todavía no se ha probado; si algo falla, abre un issue.
- `colab/animar.py`: usa una receta ya probada en GPU L4; este cuaderno todavía no se ha corrido completo.

## Proyectos en los que se apoya
Cada uno conserva su licencia: yt-dlp, FFmpeg, faster-whisper, Playwright, ComfyUI (GPL-3.0), Wan 2.2 (Apache 2.0) y LTX-2.5 (licencia propia de Lightricks: gratis para empresas que facturan menos de US$10 millones al año).
