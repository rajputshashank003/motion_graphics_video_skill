#!/usr/bin/env bash
# Turn a screen recording into contact sheets you can look at with the Read tool.
#   frames.sh <video> <out_dir> overview               # whole video, 3 frames/s, 10x4 grid per sheet
#   frames.sh <video> <out_dir> zoom <start_s> <dur_s> [fps=30] [crop=w:h:x:y]   # one moment, frame by frame
# Needs ffmpeg/ffprobe. Writes PNGs only into <out_dir>; never touches the video.
set -euo pipefail
video="$1"; out="$2"; mode="${3:-overview}"
mkdir -p "$out"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of csv=p=0 "$video" | sed 's/^/info: /'
if [ "$mode" = "overview" ]; then
    ffmpeg -loglevel error -y -i "$video" -vf "fps=3,scale=160:-1,tile=10x4" "$out/overview_%02d.png"
    ls "$out"/overview_*.png
else
    start="$4"; dur="$5"; fps="${6:-30}"; crop="${7:-}"
    filter="fps=$fps"
    [ -n "$crop" ] && filter="$filter,crop=$crop"
    filter="$filter,scale=180:-1,tile=10x4"
    name="$out/zoom_${start}s.png"
    ffmpeg -loglevel error -y -ss "$start" -t "$dur" -i "$video" -vf "$filter" -frames:v 1 "$name"
    echo "$name"
fi
