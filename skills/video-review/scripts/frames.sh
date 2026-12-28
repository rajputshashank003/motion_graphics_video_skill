#!/usr/bin/env bash
# Turns a video into contact sheets: grids of frames an agent can look at as images.
#   frames.sh <video> <out_dir> overview                                      # 3 frames a second, 40 a sheet
#   frames.sh <video> <out_dir> zoom <start_s> <dur_s> [fps=30] [w:h:x:y]     # one moment, optionally cropped
# Needs ffmpeg. Writes PNGs only into <out_dir>; never touches the video.
set -euo pipefail
[ $# -ge 2 ] || { sed -n '2,5p' "$0"; exit 1; }
video="$1"; out="$2"; mode="${3:-overview}"
mkdir -p "$out"
IFS=, read -r w h < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$video")
echo "info: ${w}x${h}, $(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$video") fps, $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$video") s"
grid() { if [ "$1" -gt "$2" ]; then echo "scale=400:-2,tile=5x8"; else echo "scale=190:-2,tile=10x4"; fi; } # wide frames need more room
if [ "$mode" = overview ]; then
	rm -f "$out"/overview_*.png # sheets of an earlier, longer video would mislead
	ffmpeg -loglevel error -y -i "$video" -vf "fps=3,$(grid "$w" "$h")" "$out/overview_%02d.png"
	ls "$out"/overview_*.png
elif [ "$mode" = zoom ] && [ $# -ge 5 ]; then
	start="$4"; dur="$5"; fps="${6:-30}"; crop="${7:-}"; filter="fps=$fps"
	if [ -n "$crop" ]; then filter="$filter,crop=$crop"; w=$(echo "$crop" | cut -d: -f1); h=$(echo "$crop" | cut -d: -f2); fi
	name="$out/zoom_${start}s_${dur}s${crop:+_${crop//:/-}}.png"
	ffmpeg -loglevel error -y -ss "$start" -t "$dur" -i "$video" -vf "$filter,$(grid "$w" "$h")" -frames:v 1 "$name"
	echo "$name"
else
	sed -n '2,5p' "$0"; exit 1
fi
