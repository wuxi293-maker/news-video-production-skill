#!/usr/bin/env python3
"""生成「段-素材矩阵图」预演页，用于渲染前的合并确认。

一张图里看完：每段用什么素材 + 画面长什么样 + 有没有越安全区。
4 列 × N 行，每格 9:16 缩略图，叠安全区参考线（红=顶/卡底，黄=左界，红=右界）。

用法：
  python3 make_preflight_sheet.py shots.json --template N05 --out probe/preflight.png
  python3 make_preflight_sheet.py shots.json --template N05 --out p.png --cols 4 --title "10｜刚刚，宁德时代宣布建6000座换电站"

shots.json 结构：
{
  "title": "10｜刚刚，宁德时代宣布建6000座换电站",
  "version": "v5",
  "segments": [
    {"seg": "S1", "text": "6000座换电站 2027年覆盖297城", "media": "public/img/ev1_6000_map.jpg"},
    {"seg": "S2", "text": "发布会现场", "media": "public/video/clip_s2_car.mp4", "time": 1.2}
  ]
}
media 支持 jpg/png/webp 与 mp4/mov；视频取 time 秒的帧（默认 0.5 秒）。
缩略图按 cover 裁切铺满 9:16，不拉伸。
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SKILL_DIR = Path(__file__).resolve().parent.parent
SPEC_PATH = SKILL_DIR / "资讯模板库" / "safe-area.json"

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]

THUMB_W, THUMB_H = 320, 569          # 9:16
PAD, GAP = 32, 24
LABEL_H = 92
HEADER_H = 104
BG = (18, 18, 20)
CARD_BG = (30, 30, 34)
TXT = (240, 240, 240)
SUB = (150, 150, 156)
LINE_TOP = (255, 74, 74)
LINE_LEFT = (255, 196, 0)
LINE_RIGHT = (255, 74, 74)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            idx = 1 if (bold and path.endswith(".ttc")) else 0
            try:
                return ImageFont.truetype(path, size, index=idx)
            except Exception:  # noqa: BLE001
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def cover_crop(img: Image.Image, w: int, h: int) -> Image.Image:
    img = img.convert("RGB")
    scale = max(w / img.width, h / img.height)
    nw, nh = max(w, int(img.width * scale + 0.5)), max(h, int(img.height * scale + 0.5))
    img = img.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = (nh - h) // 2
    return img.crop((left, top, left + w, top + h))


def contain(img: Image.Image, w: int, h: int) -> Image.Image:
    """整图放进 9:16 框，不裁切；用于检查“这张素材是否用对”。"""
    img = img.convert("RGB")
    scale = min(w / img.width, h / img.height)
    nw, nh = max(1, int(img.width * scale + 0.5)), max(1, int(img.height * scale + 0.5))
    img = img.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", (w, h), (12, 12, 14))
    canvas.paste(img, ((w - nw) // 2, (h - nh) // 2))
    return canvas


def load_media(path: str, time_s: float, w: int, h: int) -> tuple[Image.Image, str]:
    """返回 (缩略图, 提示标签)。非 9:16 的图片不裁切，避免把关键文字裁掉看不清。"""
    p = Path(path)
    tag = ""
    if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}:
        src = Image.open(p)
        ratio = src.width / src.height
        if abs(ratio - w / h) > 0.08:
            tag = f"原图 {src.width}×{src.height} · 未裁切"
            return contain(src, w, h), tag
        return cover_crop(src, w, h), tag
    tmp = Path(tempfile.mkstemp(suffix=".png")[1])
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{time_s:.3f}", "-i", str(p), "-frames:v", "1", str(tmp)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    img = cover_crop(Image.open(tmp), w, h)
    tmp.unlink(missing_ok=True)
    return img, tag


def safe_lines(tid: str | None) -> dict[str, int] | None:
    if not tid or not SPEC_PATH.is_file():
        return None
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    t = spec.get("templates", {}).get(tid.upper())
    if not t:
        return None
    h = int(spec["canvas"]["height"])
    w = int(spec["canvas"]["width"])
    return {
        "top": int(t["title_top_min"]),
        "bottom": int(t["card_bottom_max"]),
        "left": int(t.get("text_left_min", 56)),
        "right": int(t.get("text_right_max", 960)),
        "height": h,
        "width": w,
    }


def draw_guides(thumb: Image.Image, g: dict[str, int]) -> None:
    d = ImageDraw.Draw(thumb, "RGBA")
    sx = thumb.width / g["width"]
    sy = thumb.height / g["height"]
    top_y = int(g["top"] * sy)
    card_y = int(g["bottom"] * sy)
    left_x = int(g["left"] * sx)
    right_x = int(g["right"] * sx)
    d.rectangle([0, top_y - 1, thumb.width, top_y + 1], fill=LINE_TOP + (235,))
    d.rectangle([0, card_y - 1, thumb.width, card_y + 1], fill=LINE_TOP + (235,))
    d.rectangle([left_x - 1, 0, left_x + 1, thumb.height], fill=LINE_LEFT + (190,))
    d.rectangle([right_x - 1, 0, right_x + 1, thumb.height], fill=LINE_RIGHT + (190,))


def short(text: str, n: int = 26) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1] + "…"


def main() -> int:
    ap = argparse.ArgumentParser(description="生成段-素材矩阵预演图")
    ap.add_argument("shots")
    ap.add_argument("--template", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--title", default="")
    ap.add_argument("--guide", action="store_true", default=True, help="叠安全区参考线（默认开）")
    ap.add_argument("--no-guide", dest="guide", action="store_false")
    args = ap.parse_args()

    data = json.loads(Path(args.shots).read_text(encoding="utf-8"))
    segs = data.get("segments", [])
    if not segs:
        raise SystemExit("[ERROR] shots.json 里没有 segments")

    title = args.title or data.get("title", "")
    version = data.get("version", "")
    guide = safe_lines(args.template) if args.guide else None

    cols = max(1, args.cols)
    rows = (len(segs) + cols - 1) // cols
    cell_w = THUMB_W
    cell_h = THUMB_H + LABEL_H
    W = PAD * 2 + cols * cell_w + (cols - 1) * GAP

    head = f"{title}" if title else "段-素材矩阵预演"
    # 标题过长自动换行，避免右侧被裁
    max_chars = max(12, int((W - PAD * 2) / 34))
    lines = [head[i:i + max_chars] for i in range(0, len(head), max_chars)][:2]

    header_h = HEADER_H + (40 if len(lines) > 1 else 0)
    H = header_h + PAD + rows * cell_h + (rows - 1) * GAP + PAD

    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)

    f_head = font(34, bold=True)
    f_sub = font(20)
    f_seg = font(24, bold=True)
    f_txt = font(19)

    head = f"{title}" if title else "段-素材矩阵预演"
    # 标题过长自动换行，避免右侧被裁
    max_chars = max(12, int((W - PAD * 2) / 34))
    lines = [head[i:i + max_chars] for i in range(0, len(head), max_chars)][:2]
    for i, line in enumerate(lines):
        d.text((PAD, 20 + i * 40), line, font=f_head, fill=TXT)
    meta_y = 20 + len(lines) * 40
    meta = f"{version} · 模板 {args.template.upper() or '未指定'} · {len(segs)} 段 · 红线=标题 top/卡底，黄线=左界，红线=右界"
    d.text((PAD, meta_y), meta, font=f_sub, fill=SUB)

    for i, s in enumerate(segs):
        r, c = divmod(i, cols)
        x = PAD + c * (cell_w + GAP)
        y = header_h + PAD + r * (cell_h + GAP)
        d.rounded_rectangle([x - 8, y - 8, x + cell_w + 8, y + cell_h + 8], radius=14, fill=CARD_BG)

        media = s.get("media")
        if media:
            thumb, tag = load_media(media, float(s.get("time", 0.5)), THUMB_W, THUMB_H)
            if guide:
                draw_guides(thumb, guide)
            sheet.paste(thumb, (x, y))
            if tag:
                d.rectangle([x, y + THUMB_H - 26, x + THUMB_W, y + THUMB_H], fill=(0, 0, 0))
                d.text((x + 8, y + THUMB_H - 24), tag, font=font(15), fill=(255, 196, 0))
        else:
            d.rectangle([x, y, x + cell_w, y + THUMB_H], fill=(48, 48, 54))
            d.text((x + 12, y + 12), "缺素材", font=f_txt, fill=LINE_TOP)

        d.text((x, y + THUMB_H + 12), str(s.get("seg", f"S{i + 1}")), font=f_seg, fill=(255, 212, 0))
        d.text((x, y + THUMB_H + 46), short(str(s.get("text", ""))), font=f_txt, fill=TXT)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=92)
    print(f"sheet={out} size={W}x{H} segs={len(segs)} cols={cols} guide={'on' if guide else 'off'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
