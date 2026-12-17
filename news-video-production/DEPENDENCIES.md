# 依赖与插件清单（v4.0.0）

本文件随 Skill 打包，配合 `requirements.txt`、`plugins/manifest.json`、`scripts/install_deps.sh` 与 `assets/remotion-starter/package-lock.json` 使用。

## 1. 必需依赖

| 类别 | 依赖 | 版本/说明 | 安装/校验 |
|---|---|---|---|
| 运行时 | Node.js + npm/npx | 18+ | `node -v` |
| 媒体 | FFmpeg / ffprobe | 4+ | `ffmpeg -version` / `ffprobe -version` |
| Python | Python 3.9+ | 必须 | `python3 --version` |
| Python 包 | Pillow | ≥10.0.0，仅 `make_preflight_sheet.py` 使用 | `python3 -m pip install -r requirements.txt` |
| 字体 | Noto Sans SC 可变字体 | 已随包打包：`assets/remotion-starter/public/fonts/NotoSansSC-VF.woff2`（OFL 许可） | `check_env.py` 校验 `wOF2` 文件头 |
| 浏览器 | Chromium | 供 Remotion 渲染与网页截图 | `npx remotion browser ensure` |
| 磁盘 | ≥2GB 可用空间 | 依赖 + 渲染缓存 | `check_env.py` 报告 |

## 2. Node / Remotion 依赖

`assets/remotion-starter/package.json` + `package-lock.json` 已锁定：

- `remotion` / `@remotion/cli` / `@remotion/fonts`：`4.0.547`
- `react` / `react-dom`：`^18.3.1`
- `typescript` / `@types/react` / `@types/react-dom`（dev）

初始化时 `scripts/scaffold_remotion.sh`（Windows 用 `.ps1`）复制 starter 并执行 `npm ci`，按 lockfile 精确还原；不需要把 `node_modules` 打进压缩包（跨平台二进制且体积大）。

## 3. 可选插件 / 外部能力

见 `plugins/manifest.json` 与 `plugins/README.md`：

- 飞书文档读取：`lark-doc` 技能 / `lark-cli`
- 飞书交付：`lark-drive` 技能 / `lark-cli`
- CDN 预览：宿主 `FileBatchUpload` 工具
- 抖音下载：`douyin-fetch`
- B 站下载：`yt-dlp` + `ffmpeg`
- 截图/渲染：Chromium

所有插件均为可选增强；缺失时按 `plugins/README.md` 的降级路径继续，不阻塞本地制作。

## 4. 一键准备与自检

```bash
export SKILL_DIR="/path/to/news-video-production"
bash "$SKILL_DIR/scripts/install_deps.sh"
python3 "$SKILL_DIR/scripts/check_template_library.py"
```

`check_env.py` 输出 `ok: true` 即必需依赖齐全；`plugins_and_tools` 仅作提示，不影响 `ok`。

## 5. BGM 音频依赖

- 占位：`scripts/ensure-bgm.mjs` 生成 48kHz 立体声 16-bit PCM 静音 `public/bgm.wav`（校验格式）。
- 正式 BGM：`node scripts/normalize-bgm.mjs <音频>`（依赖 ffmpeg）统一为同规格 WAV；按用户指定或抖音热门曲，不用 AI 生成。
