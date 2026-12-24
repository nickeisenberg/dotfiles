#!/usr/bin/env bash
# Record one window to a GIF on X11.
#   bash rec.sh [output.gif] [fps]
# Click the window to record, do your demo, then press Ctrl+C to stop.
set -euo pipefail

out="${1:-$HOME/iron-images.gif}"
fps="${2:-12}"
ffdir="$HOME/.local/opt/ffmpeg"
ffmpeg="$ffdir/bin/ffmpeg"

# One-time download of a standalone ffmpeg (BtbN static builds on GitHub)
if [ ! -x "$ffmpeg" ]; then
  echo "Downloading ffmpeg to $ffdir ..."
  mkdir -p "$ffdir"
  curl -fL https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz \
    | tar -xJ -C "$ffdir" --strip-components=1
fi

echo "Click the window you want to record..."
info="$(xwininfo)"
x=$(awk '/Absolute upper-left X/ {print $4}' <<<"$info")
y=$(awk '/Absolute upper-left Y/ {print $4}' <<<"$info")
w=$(awk '/Width:/ {print $2}' <<<"$info")
h=$(awk '/Height:/ {print $2}' <<<"$info")
# Encoders want even sizes
w=$((w / 2 * 2))
h=$((h / 2 * 2))

tmp="$(mktemp --suffix=.mkv)"
echo "Recording ${w}x${h} at +${x},${y}. Starting in 3s; press Ctrl+C to stop."
sleep 3
# Ctrl+C stops ffmpeg cleanly; keep the script running afterwards
trap 'true' INT
"$ffmpeg" -loglevel error -y -f x11grab -draw_mouse 0 -framerate "$fps" \
  -video_size "${w}x${h}" -i "${DISPLAY}+${x},${y}" \
  -c:v libx264 -preset ultrafast -crf 0 "$tmp" || true
trap - INT

echo "Making GIF..."
"$ffmpeg" -loglevel error -y -i "$tmp" -vf \
  "fps=${fps},split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" \
  "$out"
rm -f "$tmp"
ls -lh "$out"
