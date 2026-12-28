#!/usr/bin/env bash
# Type-check, render, level the sound to -14 LUFS with a true-peak ceiling, and save a poster.
#   bash scripts/render_film.sh                                   1080p draft
#   SCALE=2 NAME=film-4k bash scripts/render_film.sh              4K master, plus a 1080p copy scaled down from it
#   TRAILER=1 NAME=trailer SCALE=2 bash scripts/render_film.sh    the 3 to 5 s trailer at 4K 60 fps
# "shape" in film.json (wide or tall) decides 16:9 or 9:16, for the film and its trailer alike. To render the other shape as well:
#   COMP=FilmVertical NAME=film-9x16 bash scripts/render_film.sh
# CRF (default 16) sets the quality and CONCURRENCY the browser tabs; use CONCURRENCY=1 if 4K frames come out with holes.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/check_config.py
if [ -z "${COMP:-}" ]; then
	COMP=${TRAILER:+Trailer}; COMP=${COMP:-Film}
	[ "$(python3 -c 'import json; print(json.load(open("film.json")).get("shape"))')" != tall ] || COMP=${COMP}Vertical
fi
NAME=${NAME:-film}; SCALE=${SCALE:-1}; RAW="out/$NAME.raw.mp4"; OUT="out/$NAME.mp4"
mkdir -p out
[ -f public/music.wav ] || python3 scripts/compose_music.py
[ -f public/sfx/click.wav ] || python3 scripts/make_sfx.py
npx tsc --noEmit -p .
npx remotion render "$COMP" "$RAW" --scale="$SCALE" --crf="${CRF:-16}" --audio-bitrate=320k ${CONCURRENCY:+--concurrency=$CONCURRENCY} --log=error

# a gain to -14 LUFS, then a 4x-oversampled limiter. AAC overshoots, usually by up to 2 dB, so the ceiling sits at -3 dBFS
loudness() { ffmpeg -nostats -i "$1" -vn -af "$2ebur128" -f null - 2>&1 | awk '/^ *I:/{v=$2} END{print v}'; }
peak() { ffmpeg -nostats -i "$1" -vn -af ebur128=peak=true -f null - 2>&1 | awk '/^ *Peak:/{v=$2} END{print v}'; }
LIMIT="aresample=192000,alimiter=limit=0.7:attack=1:release=60:level=false,aresample=48000"
FADE="" # a trailer stops in the middle of the music: let it go instead of cutting it off
case "$COMP" in Trailer*) FADE=",areverse,afade=t=in:d=0.4,areverse" ;; esac
gain=$(python3 -c "print(round(-14 - ($(loudness "$RAW" "")), 2))")
after=$(loudness "$RAW" "volume=${gain}dB,$LIMIT,")
gain=$(python3 -c "print(round($gain + min(3, max(0, -14 - ($after))), 2))") # what the limiter took off
trim=0
for _ in 1 2 3; do # some music overshoots more: take off what is over -1 dBFS and encode again
	ffmpeg -v error -y -i "$RAW" -c:v copy -af "volume=${gain}dB,$LIMIT$FADE,volume=${trim}dB" -c:a aac -b:a 256k -movflags +faststart "$OUT"
	over=$(python3 -c "print(round($(peak "$OUT") + 1.1, 2))")
	[ "$(python3 -c "print($over > 0)")" = True ] || break
	trim=$(python3 -c "print(round($trim - $over, 2))")
done
rm "$RAW"
if [ "$SCALE" = 2 ]; then # scaling a 4K render down is visibly sharper than rendering 1080p
	ffmpeg -v error -y -i "$OUT" -vf "scale=iw/$SCALE:ih/$SCALE:flags=lanczos" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a copy -movflags +faststart "out/$NAME-1080.mp4"
fi
ffmpeg -v error -y -sseof -1.5 -i "$OUT" -frames:v 1 "out/$NAME-poster.jpg"
echo "wrote $OUT (sound raised ${gain} dB)"
