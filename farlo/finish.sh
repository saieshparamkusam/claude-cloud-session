#!/bin/bash
set -e; cd "$(dirname "$0")"; mkdir -p out; [ -f out/mix.wav ] || python audio.py
[ "$(ls "$1"/s[1-8]_*.jpg | wc -l)" = 720 ] || { echo "frames missing"; exit 1; }
ffmpeg -y -loglevel error -framerate 24 -pattern_type glob -i "$1/s[1-8]_*.jpg" -i out/mix.wav -c:v libx264 -crf 15 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest out/farlo.mp4
