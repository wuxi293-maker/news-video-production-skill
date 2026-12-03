#!/usr/bin/env python3
"""Validate the 资讯模板库: index, specs, frames, and isolation rules.

Run after any template change, or before installing/publishing the skill:
    python3 scripts/check_template_library.py
Exit code 0 = clean, 1 = at least one error.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "资讯模板库"
ID_RE = re.compile(r"^N\d{2}$")
REQUIRED_SPEC_SECTIONS = [
    "元信息",
    "坐标（1080×1920）",
    "样片偏差 / 规范修正",
    "复用清单",
    "验收",
]
LEGACY_RE = re.compile(r"(theme-kit|theme-system|TP0[12]|\bT0[1-4]\b)")


def main():
    errors = []
    warnings = []
    checks = {}

    if not LIB.is_dir():
        errors.append("缺少 资讯模板库/ 目录")
        return report(errors, warnings, checks)

    index_path = LIB / "index.json"
    if not index_path.exists():
        errors.append("缺少 资讯模板库/index.json")
        return report(errors, warnings, checks)

    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"index.json 无法解析: {exc}")
        return report(errors, warnings, checks)

    for key in ("library", "version", "updated", "templates", "governance"):
        if key not in index:
            errors.append(f"index.json 缺少字段: {key}")
    if index.get("library") != "资讯模板库":
        errors.append("index.json library 必须是 资讯模板库")

    gov = index.get("governance", {})
    if gov.get("only_source") is not True:
        errors.append("governance.only_source 必须为 true")
    if gov.get("id_pattern") != r"^N\d{2}$":
        errors.append(r"governance.id_pattern 必须是 ^N\d{2}$")
    if gov.get("spec_dir") != "templates":
        errors.append("governance.spec_dir 必须是 templates")
    if gov.get("frame_dir") != "frames":
        errors.append("governance.frame_dir 必须是 frames")

    templates = index.get("templates", [])
    if not isinstance(templates, list) or not templates:
        errors.append("templates 必须是非空数组")
        templates = []

    seen = set()
    spec_dir = (LIB / "templates").resolve()
    frame_dir = (LIB / "frames").resolve()
    checks["template_count"] = len(templates)

    for item in templates:
        tid = item.get("id", "")
        if not ID_RE.match(tid):
            errors.append(f"模板 ID 不合规: {tid!r}（必须是 N01–N99）")
        if tid in seen:
            errors.append(f"模板 ID 重复: {tid}")
        seen.add(tid)

        status = item.get("status")
        if status not in ("active", "draft", "deprecated"):
            errors.append(f"{tid}: status 必须是 active/draft/deprecated")

        spec = (LIB / str(item.get("file", ""))).resolve()
        if spec.parent != spec_dir:
            errors.append(f"{tid}: spec 必须放在 templates/ 内")
        elif not spec.exists():
            errors.append(f"{tid}: spec 不存在 {spec.relative_to(LIB)}")
        else:
            text = spec.read_text(encoding="utf-8")
            for section in REQUIRED_SPEC_SECTIONS:
                if section not in text:
                    errors.append(f"{tid}: spec 缺少章节「{section}」")
            id_match = re.search(r"\|\s*ID\s*\|\s*(N\d{2})\s*\|", text)
            ver_match = re.search(r"\|\s*版本\s*\|\s*([0-9]+(?:\.[0-9]+)?)\s*\|", text)
            if not id_match:
                errors.append(f"{tid}: spec 缺少「| ID | {tid} |」元信息行")
            elif id_match.group(1) != tid:
                errors.append(f"{tid}: spec 内 ID 为 {id_match.group(1)}，与索引不一致")
            if not ver_match:
                errors.append(f"{tid}: spec 缺少「| 版本 | ... |」元信息行")
            elif ver_match.group(1) != str(item.get("version")):
                errors.append(
                    f"{tid}: spec 版本 {ver_match.group(1)}，索引版本 {item.get('version')}，必须同步"
                )

        sample = (LIB / str(item.get("sample", ""))).resolve()
        if sample.parent != frame_dir:
            errors.append(f"{tid}: sample 必须放在 frames/ 内")
        elif not sample.exists():
            errors.append(f"{tid}: sample 不存在 {sample.relative_to(LIB)}")
        else:
            try:
                from PIL import Image

                with Image.open(sample) as im:
                    if im.size != (1080, 1920):
                        errors.append(f"{tid}: sample 尺寸 {im.size}，应为 1080×1920")
            except ImportError:
                warnings.append("未安装 Pillow，跳过 sample 尺寸检查")
            except Exception as exc:
                errors.append(f"{tid}: sample 无法读取: {exc}")

    for name in ("README.md", "CHANGELOG.md"):
        if not (LIB / name).exists():
            errors.append(f"缺少 资讯模板库/{name}")

    # 1) 禁用的旧模板实体
    for rel in gov.get("forbidden_paths", []):
        if (ROOT / rel).exists():
            errors.append(f"仍存在旧模板实体: {rel}")

    # 2) 模板目录唯一
    dirs = [p for p in ROOT.rglob("templates") if p.is_dir()]
    if dirs != [spec_dir]:
        errors.append(
            "templates/ 目录必须唯一，实际: "
            + ", ".join(str(p.relative_to(ROOT)) for p in dirs)
        )

    # 3) 活动文档不得引用旧主题体系
    scan_files = [ROOT / "SKILL.md"] + sorted((ROOT / "references").glob("*.md"))
    for path in scan_files:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        hits = sorted(set(LEGACY_RE.findall(text)))
        if hits:
            errors.append(f"{path.relative_to(ROOT)} 仍引用旧主题: {', '.join(hits)}")

    skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8") if (ROOT / "SKILL.md").exists() else ""
    for needle in ("资讯模板库", "N01"):
        if needle not in skill_text:
            errors.append(f"SKILL.md 未指向 {needle}")
    guide = ROOT / "references/style-guide.md"
    if guide.exists() and "资讯模板库" not in guide.read_text(encoding="utf-8"):
        errors.append("references/style-guide.md 未指向 资讯模板库")

    checks["ids"] = sorted(seen)
    checks["legacy_scan"] = [str(p.relative_to(ROOT)) for p in scan_files if p.exists()]
    return report(errors, warnings, checks)


def report(errors, warnings, checks):
    result = {
        "ok": not errors,
        "library": str(LIB),
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
