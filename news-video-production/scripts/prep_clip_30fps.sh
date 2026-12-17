#!/usr/bin/env bash
# 把任意帧率素材的指定窗口归一成 30fps CFR 片段（默认 1080×810）
# 用法：
#   bash prep_clip_30fps.sh <src> <start> <dur> <out> [WxH] [crop=w:h:x:y]
# 例：
#   bash prep_clip_30fps.sh in.mp4 7.30 1.75 out.mp4 1080x810 "crop=1216:912:202:0"
# 规则见 references/framerate.md：整数倍抽帧、非整数倍光流补帧、重复帧源先去重再补帧
set -euo pipefail

SRC="${1:?src}"; START="${2:?start}"; DUR="${3:?dur}"; OUT="${4:?out}"
SIZE="${5:-1080x810}"; CROP="${6:-}"

command -v ffmpeg >/dev/null || { echo "缺少 ffmpeg" >&2; exit 1; }
command -v ffprobe >/dev/null || { echo "缺少 ffprobe" >&2; exit 1; }

RAW=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$SRC")
FPS=$(awk -v r="$RAW" 'BEGIN{ n=split(r, a, "/"); if (n==2) printf "%.5f", a[1]/a[2]; else printf "%.5f", r }')
[ -z "$FPS" ] && { echo "读不到帧率: $SRC" >&2; exit 1; }

# 1) 重复帧探测：窗口内 mpdecimate 后保留帧数 / 理论帧数
EXPECT=$(awk -v f="$FPS" -v d="$DUR" 'BEGIN{printf "%d", f*d+0.5}')
KEPT=$(ffmpeg -hide_banner -ss "$START" -t "$DUR" -i "$SRC" \
  -vf "mpdecimate=hi=384:lo=192:frac=0.2" -f null - 2>&1 \
  | grep -o 'frame= *[0-9]*' | tail -1 | grep -o '[0-9]*' || echo "$EXPECT")
DUP_RATIO=$(awk -v e="$EXPECT" -v k="$KEPT" 'BEGIN{ if (e>0) printf "%.2f", 1-k/e; else print 0 }')

# 2) 分支：step=重复帧源先去重再光流补帧；near=29.97 重定时；div=整数倍抽帧；interp=直接光流补帧
CLASS=$(awk -v f="$FPS" -v r="$DUP_RATIO" 'BEGIN{
  rp = 30 / f;
  if (r >= 0.10) { print "step"; exit }
  if (f >= 29.5 && f <= 30.5) { print "near"; exit }
  if (rp >= 1.95 && (rp - int(rp + 0.5)) == 0) { print "div"; exit }
  if (rp <= 1.05 && rp >= 0.95) { print "same"; exit }
  print "interp";
}')
[ "$CLASS" = "same" ] && CLASS="near"

W="${SIZE%x*}"; H="${SIZE#*x}"

case "$CLASS" in
  step)
    # 去重后直接按原时间戳光流补帧，保时长（不要 setpts 重编号，否则会整体变速变短）
    BASE="mpdecimate=hi=384:lo=192:frac=0.2,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1" ;;
  near)
    BASE="setpts=PTS*1.001,fps=30" ;;
  div)
    BASE="fps=30" ;;
  interp)
    BASE="minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1" ;;
esac

CHAIN="$BASE"
[ -n "$CROP" ] && CHAIN="$CHAIN,$CROP"
CHAIN="$CHAIN,scale=${W}:${H}:flags=lanczos,setsar=1"

echo "src=$SRC fps=$FPS class=$CLASS 重复帧比=$DUP_RATIO (保留 $KEPT / 理论 $EXPECT) start=$START dur=$DUR out=${W}x${H}"
ffmpeg -y -hide_banner -ss "$START" -t "$DUR" -i "$SRC" \
  -vf "$CHAIN" -an \
  -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -r 30 \
  -movflags +faststart "$OUT" 2>&1 | tail -2

# 3) 输出体检：帧数应与 dur×30 相符，去重后帧数应接近总帧数
FILESIZE=$(stat -f%z "$OUT" 2>/dev/null || stat -c%s "$OUT")
FRAMES=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$OUT")
RATE=$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of csv=p=0 "$OUT")
KEPT2=$(ffmpeg -hide_banner -i "$OUT" -vf "mpdecimate=hi=1024:lo=768:frac=0.33" -f null - 2>&1 \
  | grep -o 'frame= *[0-9]*' | tail -1 | grep -o '[0-9]*' || echo "?")
echo "out=$OUT bytes=$FILESIZE frames=$FRAMES avg_rate=$RATE 去重后帧=$KEPT2"
echo "（frames 应≈ dur×30；去重后帧数明显少于 frames 说明仍有重复帧）"
