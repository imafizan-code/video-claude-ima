#!/usr/bin/env bash
# Prepares source iPhone clips (HDR HLG, rotated) for the HyperFrames project.
#  - bakes rotation, scales/crops to 1080x1920 @30fps, short GOP (frame-accurate seeks)
#  - tone-maps HDR (BT.2020 HLG) -> SDR BT.709 so colours are not washed out
#  - cleans the voice: high-pass, denoise, loudness -16 LUFS
#  - "r" variants: footage shifted down by D px, top filled with a blurred copy of
#    the same frame (feathered), so pop-ups can float ABOVE the head inside the
#    TikTok safe zone without covering the head or face.
# Usage: tools/prep_footage.sh <dir-with-IMG_xxxx.MOV> <scratch-dir>
set -euo pipefail
SRC=${1:?source dir}; TMP=${2:?scratch dir}
OUT="$(cd "$(dirname "$0")/.." && pwd)/assets/video"
mkdir -p "$OUT" "$TMP"

TM="zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv"
# per-clip grade: default keeps the natural (v2) brightness; the hook clip
# IMG_1781 ("No dark spot...", bright mall lighting) is darkened on request.
grade() { case $1 in
  1781) echo "eq=saturation=1.0:gamma=0.60:brightness=-0.07:contrast=1.08" ;;
  *)    echo "eq=saturation=0.95:gamma=0.95" ;;
esac; }
ENC=(-c:v libx264 -preset medium -crf 18 -g 30 -keyint_min 30 -sc_threshold 0 -r 30
     -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart)

base() { # IMG id
  ffmpeg -v error -y -i "$SRC/IMG_$1.MOV" -map 0:v:0 -map 0:a:0 \
    -vf "$TM,$(grade $1),scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p" \
    -af "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 160k \
    "${ENC[@]}" "$TMP/$1.mp4"
}

# feather mask for the shifted foreground (top 220 px fades in)
python3 -I - "$TMP/feather.png" <<'EOF'
import sys
from PIL import Image
m = Image.new('L', (1080, 1920), 255); px = m.load()
for y in range(220):
    v = int(255 * (y / 220) ** 1.6)
    for x in range(1080): px[x, y] = v
m.save(sys.argv[1])
EOF

reframe() { # id D
  ffmpeg -v error -y -i "$TMP/$1.mp4" -loop 1 -i "$TMP/feather.png" -filter_complex \
    "[0:v]split[a][b];[a]scale=1404:2496,crop=1080:1920:162:0,gblur=sigma=45,eq=brightness=-0.03:saturation=1.08[bg];[1:v]format=gray[m];[b]format=rgba[bb];[bb][m]alphamerge[fg];[bg][fg]overlay=0:$2:shortest=1,format=yuv420p" \
    -map 0:a -c:a copy "${ENC[@]}" -shortest "$OUT/${1}r.mp4"
}

for id in 1775 1777 1780 1781 1803 1805 1806 1807; do base $id & done; wait
cp "$TMP/1777.mp4" "$TMP/1780.mp4" "$TMP/1803.mp4" "$OUT/"
reframe 1775 420 & reframe 1780 340 & reframe 1781 440 & reframe 1805 330 & wait
reframe 1806 230 & reframe 1807 300 & wait
ls -la "$OUT"
