#!/usr/bin/env python3
"""Check that every news segment is exactly 3.000s by detecting hard cuts.

Usage:
    python3 scripts/check_shot_timing.py final.mp4 --shots 6
    python3 scripts/check_shot_timing.py final.mp4 --shots 6 --threshold 0.06

For a 6-shot / 18s news video, expected cuts are 3, 6, 9, 12, 15 seconds.
Exit 0 = all expected cuts found, no extra cuts.
"""
import argparse
import json
import re
import subprocess
import sys


def detect_cuts(path, threshold):
    cmd = [
        "ffmpeg", "-hide_banner", "-i", path,
        "-vf", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null", "-",
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stdout[-2000:])
    times = []
    for m in re.finditer(r"pts_time:([0-9]+(?:\.[0-9]+)?)", proc.stdout):
        times.append(round(float(m.group(1)), 3))
    return sorted(set(times))


def cluster(times, gap=0.25):
    if not times:
        return []
    out = [times[0]]
    for t in times[1:]:
        if t - out[-1] > gap:
            out.append(t)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--shots", type=int, required=True, help="number of news segments / shots")
    p.add_argument("--threshold", type=float, default=0.03, help="ffmpeg scene threshold; raise if motion triggers false cuts")
    p.add_argument("--tolerance", type=float, default=0.15, help="allowed seconds around 3s cut")
    args = p.parse_args()

    if args.shots < 1:
        raise SystemExit("--shots must be >= 1")

    expected = [round(3.0 * i, 3) for i in range(1, args.shots)]
    raw = detect_cuts(args.video, args.threshold)
    detected = cluster(raw)

    missing = []
    matched = []
    for e in expected:
        nearest = min(detected, key=lambda x: abs(x - e)) if detected else None
        if nearest is not None and abs(nearest - e) <= args.tolerance:
            matched.append({"expected": e, "detected": nearest})
        else:
            missing.append(e)

    extra = [t for t in detected if all(abs(t - e) > args.tolerance for e in expected)]
    ok = not missing and not extra

    result = {
        "ok": ok,
        "video": args.video,
        "shots": args.shots,
        "shotDurationSeconds": 3.0,
        "expectedCuts": expected,
        "detectedCuts": detected,
        "matched": matched,
        "missing": missing,
        "extra": extra,
        "threshold": args.threshold,
        "tolerance": args.tolerance,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
