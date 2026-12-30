#!/bin/zsh
# uso: arma.sh <salida.mp4> [muestras=5]   desde codigo/ · música + cuadros en 2 carriles + video + comprobación
set -e; cd "${0:A:h}"; SAL=${1:a}; N=${2:-5}; mkdir -p "${SAL:h}"; T=$(mktemp -d); trap 'rm -rf $T' EXIT
node render.mjs partitura; TOT=$(node render.mjs total); CPS=$(python3 -c "import json;print(json.load(open('partitura.json'))['cps'])")
nice python3 musica.py $T/m.wav
M=$((TOT/2)); nice node render.mjs cuadros 0 $M $N $T/c & P1=$!; nice node render.mjs cuadros $M $TOT $N $T/c & P2=$!; wait $P1; wait $P2
[[ $(ls $T/c | wc -l) -eq $TOT ]] || { echo "faltan cuadros"; exit 1 }
nice ffmpeg -v error -y -framerate $CPS -i $T/c/c%05d.jpg -i $T/m.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -af volume=-2.6dB -ar 48000 -c:v libx264 -preset medium -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart "$SAL"
python3 verifica_sync.py "$SAL"; ffmpeg -hide_banner -nostats -i "$SAL" -af ebur128=peak=true:framelog=quiet -vn -f null - 2>&1 | grep -E ' I:|Peak:'
