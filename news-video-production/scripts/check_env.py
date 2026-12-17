#!/usr/bin/env python3
"""Check the host environment before using the news-video-production skill."""
import json
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd):
    try:
        out = subprocess.run(
            cmd, capture_output=True, text=True, timeout=15, check=False
        )
        text = (out.stdout or out.stderr or "").strip().splitlines()
        return text[0] if text else ""
    except Exception:
        return ""


def first_on_path(candidates):
    for name in candidates:
        path = shutil.which(name)
        if path:
            return name, path
    return None, None


def main():
    checks = {}
    errors = []
    warnings = []

    checks["python"] = {
        "version": ".".join(str(x) for x in sys.version_info[:3]),
        "executable": sys.executable,
    }
    if sys.version_info < (3, 9):
        warnings.append("Python 3.9+ recommended for qc_video.py / check_shot_timing.py.")

    core = {
        "ffmpeg": ["ffmpeg"],
        "ffprobe": ["ffprobe"],
        "node": ["node"],
        "npm": ["npm"],
        "npx": ["npx"],
    }
    for key, candidates in core.items():
        name, path = first_on_path(candidates)
        checks[key] = {"found": bool(path), "path": path}
        if not path:
            errors.append(f"{key} not found on PATH")
        else:
            checks[key]["version"] = run([path, "-version"] if key.startswith("ff") else [path, "-v"])

    _, node_path = first_on_path(["node"])
    node_version = checks.get("node", {}).get("version", "")
    if node_path and node_version:
        try:
            major = int(node_version.lstrip("v").split(".")[0])
            if major < 18:
                errors.append(f"Node {node_version} is too old; Node 18+ required for Remotion")
        except ValueError:
            warnings.append(f"Could not parse Node version: {node_version}")

    chromium_name, chromium_path = first_on_path(
        ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable"]
    )
    checks["chromium"] = {"found": bool(chromium_path), "name": chromium_name, "path": chromium_path}
    if not chromium_path:
        warnings.append("Chromium not found; run `npx remotion browser ensure` inside the project.")

    if shutil.which("zip"):
        checks["zip"] = {"found": True, "path": shutil.which("zip")}
    else:
        checks["zip"] = {"found": False, "path": None}

    bundled_font = (
        Path(__file__).resolve().parent.parent
        / "assets/remotion-starter/public/fonts/NotoSansSC-VF.woff2"
    )
    font_ok = False
    if bundled_font.is_file():
        try:
            with bundled_font.open("rb") as font_file:
                font_ok = font_file.read(4) == b"wOF2"
        except OSError:
            font_ok = False
    checks["cjk_font"] = {
        "bundled": str(bundled_font),
        "found": font_ok,
        "source": "bundled" if font_ok else None,
    }
    if not font_ok:
        errors.append(
            "Bundled CJK font missing or invalid: assets/remotion-starter/public/fonts/NotoSansSC-VF.woff2; "
            "copy the whole skill folder, do not omit assets/"
        )
    else:
        fc_list = shutil.which("fc-list")
        if fc_list:
            try:
                out = subprocess.run(
                    [fc_list, ":lang=zh", "family"],
                    capture_output=True, text=True, timeout=15, check=False,
                )
                families = [line.strip() for line in out.stdout.splitlines() if line.strip()]
                checks["cjk_font"]["system_sample"] = families[:5]
            except Exception:
                pass

    try:
        import PIL
        from PIL import Image, ImageDraw, ImageFont  # noqa: F401
        checks["python_pillow"] = {"found": True, "version": PIL.__version__}
    except Exception as exc:
        checks["python_pillow"] = {"found": False, "error": str(exc)}
        warnings.append(
            "Pillow not installed; run `python3 -m pip install -r requirements.txt` for make_preflight_sheet.py."
        )

    optional_tools = {
        "lark_cli": ["lark-cli"],
        "douyin_fetch": ["douyin-fetch"],
        "yt_dlp": ["yt-dlp"],
    }
    checks["plugins_and_tools"] = {}
    for key, candidates in optional_tools.items():
        name, path = first_on_path(candidates)
        checks["plugins_and_tools"][key] = {"found": bool(path), "path": path}
        if not path:
            warnings.append(
                f"Optional tool {candidates[0]} not found; see plugins/README.md for fallback."
            )

    try:
        free = shutil.disk_usage(".").free / (1024**3)
        checks["disk_free_gb"] = round(free, 2)
        if free < 2:
            warnings.append("Less than 2GB free; Remotion install/render may fail.")
    except Exception:
        checks["disk_free_gb"] = None

    ok = not errors
    result = {
        "ok": ok,
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
        "next": [
            "python3 scripts/check_env.py",
            "bash scripts/scaffold_remotion.sh ./remotion-news-video",
            "cd ./remotion-news-video && npm run render",
        ],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
