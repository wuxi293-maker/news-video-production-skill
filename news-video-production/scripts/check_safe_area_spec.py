#!/usr/bin/env python3
"""校对模板安全区是否与 资讯模板库/safe-area.json 一致。

用法：
  python3 "$SKILL_DIR/scripts/check_safe_area_spec.py"
  python3 "$SKILL_DIR/scripts/check_safe_area_spec.py" --json-out qc/safe_area_spec.json

做什么：
  1. 读 safe-area.json，逐个模板核对 spec / index.json / hard-rules.md 里的关键数字。
  2. 校验 N05 的模板专属 override 只写在 N05 内，且 index.json 标注了 safe_area_correction。
  3. 发现漂移即非 0 退出；改模板后、发 CDN 前都该跑一次。

边界：
  只做“文档口径一致”的静态检查，不看成片；成片安全区仍用
  `safe_area_check.py <mp4> --template N0x` 抽帧复核。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
LIB = SKILL_DIR / "资讯模板库"


def main() -> int:
    ap = argparse.ArgumentParser(description="校对模板安全区口径")
    ap.add_argument("--json-out", default="", help="可选，把结果写成 json")
    args = ap.parse_args()

    errors: list[str] = []
    rows: list[dict] = []

    spec_path = LIB / "safe-area.json"
    if not spec_path.is_file():
        print("[ERROR] 缺少 资讯模板库/safe-area.json")
        return 1
    try:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] safe-area.json 无法解析: {exc}")
        return 1

    index_path = LIB / "index.json"
    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] index.json 无法解析: {exc}")
        return 1

    items = {it.get("id"): it for it in index.get("templates", [])}
    global_spec = spec.get("global", {})
    g_top = global_spec.get("title_top_min")
    g_card = global_spec.get("card_bottom_max")

    # 1. 每个模板：全局默认必须等于 global，override 必须显式标注
    for tid, tspec in spec.get("templates", {}).items():
        item = items.get(tid)
        if not item:
            errors.append(f"{tid}: index.json 里没有这个模板")
            continue
        top = tspec.get("title_top_min")
        card = tspec.get("card_bottom_max")
        override = bool(tspec.get("override"))
        if not override:
            if top != g_top:
                errors.append(f"{tid}: title_top {top} 与全局 {g_top} 不一致，且未标 override")
            if card is not None and card > (g_card or 0):
                errors.append(f"{tid}: card_bottom {card} 越过全局上限 {g_card}，且未标 override")
        elif not tspec.get("override_scope"):
            errors.append(f"{tid}: 标了 override 但没写 override_scope")

        # index.json 的安全区标注：override 模板必须有修正说明；普通模板只要字段存在
        if "safe_area_correction" not in item:
            errors.append(f"{tid}: index.json 缺少 safe_area_correction 字段")
        elif override and item.get("safe_area_correction") is not True:
            errors.append(f"{tid}: 有 override，但 index.json safe_area_correction 不是 true")

        # 2. spec 里必须出现约定数字，防“文档被改回旧坐标”
        spec_file = LIB / (item.get("file") or f"templates/{tid}.md")
        if not spec_file.is_file():
            errors.append(f"{tid}: 缺少 spec 文件 {spec_file.name}")
            continue
        text = spec_file.read_text(encoding="utf-8")
        for token in spec.get("drift_tokens", {}).get(tid, []):
            if token not in text:
                errors.append(f"{tid}: spec 缺少安全区口径 “{token}”，可能被改回旧坐标")
        rows.append(
            {
                "id": tid,
                "name": item.get("name"),
                "version": item.get("version"),
                "title_top_min": top,
                "card_bottom_max": card,
                "bottom_margin_min": None if card is None else 1920 - card,
                "override": override,
            }
        )

    # 3. index 里有、spec 里没有的模板也算漂移
    for tid in items:
        if tid not in spec.get("templates", {}):
            errors.append(f"{tid}: index.json 有该模板，但 safe-area.json 没登记")

    # 4. hard-rules 必须写全局数字
    hard = (SKILL_DIR / "references" / "hard-rules.md").read_text(encoding="utf-8")
    for token in (f"**{g_top}px**", f"y ≤ {g_card}", "**56px**", "`x > 960`"):
        if token not in hard:
            errors.append(f"hard-rules.md 缺少全局安全区口径 “{token}”")

    out = {
        "ok": not errors,
        "safe_area_json": str(spec_path),
        "global": {"title_top_min": g_top, "card_bottom_max": g_card},
        "templates": sorted(rows, key=lambda r: str(r["id"])),
        "errors": errors,
    }
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json_out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("id   ver   title_top  card_bottom  bottom_margin  override")
    for r in out["templates"]:
        print(f"{r['id']}  {r['version']:<5} {r['title_top_min']:>9}  {r['card_bottom_max']:>11}  "
              f"{r['bottom_margin_min']:>13}  {'yes' if r['override'] else '-'}")
    if errors:
        print("\n[FAIL] 安全区口径不一致：")
        for e in errors:
            print(f" - {e}")
        return 1
    overrides = ", ".join(r["id"] for r in out["templates"] if r["override"]) or "无"
    print(f"\n[OK] {len(out['templates'])} 套模板与 safe-area.json 口径一致；override 仅限：{overrides}。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
