#!/usr/bin/env python3
"""Legacy lightweight news master checker; prefer qc_video.py + check_shot_timing.py.

资讯固定 3 秒/段（1 段=1 镜）：用 --shots N 校验 N×3 秒；加封面帧后用 --expected-duration 或 --no-duration-check。
"""
import argparse
import json
import subprocess
import sys
from fractions import Fraction


def ffprobe(path):
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", path,
    ]
    out = subprocess.check_output(cmd, stderr=subprocess.STDOUT)
    return json.loads(out)


def rate(value):
    try:
        return float(Fraction(value))
    except Exception:
        return 0.0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--expected-duration", type=float, default=None, help="期望成片秒数；资讯默认 N×3")
    p.add_argument("--duration-tolerance", type=float, default=0.35)
    p.add_argument("--shots", type=int, default=0, help="资讯段数，仅作记录")
    p.add_argument("--legacy-3s", action="store_true", help="兼容旧命令；--shots 已默认按 N 段×3 秒校验")
    p.add_argument("--no-duration-check", action="store_true", help="口播/访谈等跳过时长校验")
    p.add_argument("--fps", type=float, default=30.0)
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--min-bitrate", type=float, default=11.0, help="实测 Mbps 下限，目标 12Mbps")
    p.add_argument("--max-bitrate", type=float, default=14.0)
    p.add_argument("--allow-no-audio", action="store_true")
    args = p.parse_args()

    info = ffprobe(args.video)
    streams = info.get("streams", [])
    fmt = info.get("format", {})
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)

    errors = []
    checks = {}

    if not video:
        errors.append("no video stream")
    else:
        w, h = int(video.get("width", 0)), int(video.get("height", 0))
        fps = rate(video.get("avg_frame_rate") or video.get("r_frame_rate"))
        duration = float(fmt.get("duration") or video.get("duration") or 0)
        size = int(fmt.get("size") or 0)
        bitrate = float(fmt.get("bit_rate") or 0)
        if not bitrate and duration > 0:
            bitrate = size * 8 / duration
        frames = int(round(duration * fps)) if fps else 0

        checks.update({
            "width": w, "height": h, "fps": round(fps, 4),
            "duration": round(duration, 3), "frames": frames,
            "bitrate_mbps": round(bitrate / 1e6, 3) if bitrate else 0,
            "shots": args.shots or None,
        })

        if w != args.width or h != args.height:
            errors.append(f"resolution {w}x{h}, expected {args.width}x{args.height}")
        if abs(fps - args.fps) > 0.01:
            errors.append(f"fps {fps:.4f}, expected {args.fps}")

        if not args.no_duration_check:
            expected = None
            if args.expected_duration is not None:
                expected = args.expected_duration
            elif args.shots:
                expected = args.shots * 3.0
                checks["expected_frames"] = args.shots * 90
            if expected is not None:
                checks["expected_duration"] = round(expected, 3)
                if abs(duration - expected) > args.duration_tolerance:
                    errors.append(
                        f"duration {duration:.3f}s, expected {expected:.3f}s "
                        f"(±{args.duration_tolerance}s)"
                    )

        if args.min_bitrate and checks["bitrate_mbps"] < args.min_bitrate:
            errors.append(f"bitrate {checks['bitrate_mbps']} Mbps below {args.min_bitrate}")
        if args.max_bitrate and checks["bitrate_mbps"] > args.max_bitrate:
            errors.append(f"bitrate {checks['bitrate_mbps']} Mbps above {args.max_bitrate}")

    if audio:
        checks["audio"] = {
            "codec": audio.get("codec_name"),
            "sample_rate": audio.get("sample_rate"),
            "channels": audio.get("channels"),
        }
    elif not args.allow_no_audio:
        errors.append("no audio stream")

    result = {"ok": not errors, "video": args.video, "checks": checks, "errors": errors}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
