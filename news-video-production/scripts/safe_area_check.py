#!/usr/bin/env python3
"""Extract key frames with a 1080x1920 Douyin safe-area guide.

用法：
  python3 safe_area_check.py final.mp4 --template N05 --times 1,6,14,21,29.4
  python3 safe_area_check.py final.mp4 --preset general --times 1,6,14,21,29.4
  python3 safe_area_check.py cover.jpg --preset cover --size 1080x1440 --times 0

预设（手选，兼容旧片）：
  general:      top 240 / bottom 300 / left 56 / right 120
  cover:        top 240 / bottom 80  / left 56 / right 120（严格版，默认）
  cover_legacy: top 120 / bottom 80  / left 56 / right 120（仅旧版封面复核）

--template N0x（2026-12-07 起优先用这个）：
  阈值从 `资讯模板库/safe-area.json` 读，按该模板自己的 title_top_min / card_bottom_max
  换算 top/bottom，不再手选 general 还是 n05，也不再凭记忆判断有没有 override。

注意：这是视觉自检辅助，不是平台官方像素；发布前仍要用抖音预览复核。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

PRESETS = {
    "general": (240, 300, 56, 120),
    "n05": (160, 200, 56, 120),
    "cover": (240, 80, 56, 120),
    "cover_legacy": (120, 80, 56, 120),
    "cover_strict": (240, 80, 56, 120),
}

SPEC_PATH = Path(__file__).resolve().parent.parent / "资讯模板库" / "safe-area.json"


def template_preset(tid: str, height: int) -> tuple[int, int, int, int]:
    """按 safe-area.json 换算某个模板的 (top, bottom, left, right)。"""
    if not SPEC_PATH.is_file():
        raise SystemExit(f"[ERROR] 找不到安全区真源 {SPEC_PATH}")
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    tspec = spec.get("templates", {}).get(tid.upper())
    if not tspec:
        raise SystemExit(f"[ERROR] {tid} 不在 safe-area.json 的模板表里，可选：{', '.join(sorted(spec.get('templates', {})))}")
    canvas_h = int(spec.get("canvas", {}).get("height", height))
    if height != canvas_h:
        raise SystemExit(f"[ERROR] --template 只用于 {canvas_h}px 画布；封面请用 --preset cover")
    top = int(tspec["title_top_min"])
    bottom = canvas_h - int(tspec["card_bottom_max"])
    left = int(tspec.get("text_left_min", 56))
    right = int(spec.get("canvas", {}).get("width", 1080)) - int(tspec.get("text_right_max", 960))
    if tspec.get("override"):
        print(f"[spec] {tid.upper()} 使用模板专属 override：{tspec.get('override_scope', '')}")
    return top, bottom, left, right


def which(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise SystemExit(f"[ERROR] 找不到 {name}，请先安装 ffmpeg。")
    return path


def probe_duration(ffprobe: str, video: str) -> float:
    out = subprocess.check_output(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", video],
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        return float(out.strip())
    except ValueError:
        return 0.0


def parse_size(value: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+)x(\d+)", value.strip())
    if not m:
        raise SystemExit(f"[ERROR] --size 必须是 WxH，例如 1080x1920，收到 {value}")
    return int(m.group(1)), int(m.group(2))


def main() -> int:
    ap = argparse.ArgumentParser(description="抽帧叠抖音安全区")
    ap.add_argument("video")
    ap.add_argument("--preset", choices=sorted(PRESETS), default="general")
    ap.add_argument("--template", default="", help="模板 ID（N01–N07），阈值读 safe-area.json；给了就不再手选 preset")
    ap.add_argument("--size", default="1080x1920", help="画布尺寸，默认 1080x1920；封面用 1080x1440")
    ap.add_argument("--times", default="", help="逗号分隔的秒数；留空则均匀抽 6 帧")
    ap.add_argument("--out-dir", default="qc/safe")
    ap.add_argument("--ffmpeg", default=None)
    ap.add_argument("--ffprobe", default=None)
    args = ap.parse_args()

    video = str(Path(args.video).expanduser().resolve())
    if not Path(video).is_file():
        raise SystemExit(f"[ERROR] 文件不存在: {video}")

    ffmpeg = which(args.ffmpeg or "ffmpeg")
    ffprobe = which(args.ffprobe or "ffprobe")
    width, height = parse_size(args.size)
    if args.template.strip():
        top, bottom, left, right = template_preset(args.template.strip(), height)
        preset_label = f"template:{args.template.strip().upper()}"
    else:
        top, bottom, left, right = PRESETS[args.preset]
        preset_label = args.preset
    bottom_y = height - bottom
    right_x = width - right

    if args.times.strip():
        times = [float(x) for x in args.times.split(",") if x.strip()]
    else:
        duration = probe_duration(ffprobe, video)
        if duration <= 0:
            times = [0.5]
        else:
            times = [round(duration * p, 2) for p in (0.05, 0.2, 0.4, 0.6, 0.8, 0.95)]

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 四条边线；不填色，避免遮住文字。
    draw = ",".join(
        [
            f"drawbox=x=0:y={top}:w={width}:h=4:color=red@0.95:t=fill",
            f"drawbox=x=0:y={bottom_y - 4}:w={width}:h=4:color=red@0.95:t=fill",
            f"drawbox=x={left}:y=0:w=4:h={height}:color=yellow@0.9:t=fill",
            f"drawbox=x={right_x - 4}:y=0:w=4:h={height}:color=red@0.95:t=fill",
        ]
    )

    is_image = Path(video).suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    if is_image and not args.times.strip():
        times = [0.0]

    outputs = []
    for i, t in enumerate(times):
        if t < 0:
            continue
        name = f"safe_{i:02d}_{t:.2f}s.jpg"
        out = out_dir / name
        cmd = [ffmpeg, "-y"]
        if not is_image:
            cmd += ["-ss", f"{t:.3f}"]
        cmd += ["-i", video, "-frames:v", "1", "-vf", draw, "-q:v", "2", str(out)]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        outputs.append(out)

    print(f"safe_area={preset_label} top={top} bottom={bottom} left={left} right={right} size={width}x{height}")
    for out in outputs:
        print(out)
    print("注意：这些是抽帧示意，必须再在抖音发布预览里复核真实 UI。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
