# 资讯视频制作 Skill

从飞书脚本到云端 Remotion 成片的竖屏资讯短视频工作流，完整自包含、可跨环境安装。

- 版本：v4.0.0（2026-12-17）
- 技能名：`news-video-production`
- 中文名：资讯视频制作
- 调用：`$news-video-production`
- 核心规则：资讯片**固定 3 秒/段（1 段=1 镜）**，总时长=段数×3 秒；1080×1920 / 30fps / 实测≥11Mbps / H.264 main；模板库 **N01–N13**；仅 BGM、无音效；标题/底卡/字幕/封面必须在抖音安全区；先发 CDN 预览确认，确认后只保留最终 `_vN.mp4` + 同版本 3:4 封面。

## 仓库与下载

- 仓库主页：https://github.com/wuxi293-maker/news-video-production-skill
- 一键下载 zip：https://github.com/wuxi293-maker/news-video-production-skill/archive/refs/heads/main.zip
- 入口：`news-video-production/SKILL.md`
- 修改记录：[CHANGELOG.md](./CHANGELOG.md)

## 两种安装提示词

- [只安装新版（不删除旧版）](./安装提示词_仅安装新版.md)
- [删除旧版并全新安装](./安装提示词_删除旧版重装.md)

不要混用：A 会将旧版改名备份；B 先删除旧版 Skill 目录再全新安装（只删 Skill，不碰视频和素材）。

## 快速安装

```bash
git clone --depth 1 https://github.com/wuxi293-maker/news-video-production-skill.git
cd news-video-production-skill
```

把 `news-video-production` 整个文件夹放到目标环境的用户技能目录：

```text
<workspace>/.user_skills/news-video-production
```

不要只复制 `SKILL.md`；`agents/`、`references/`、`scripts/`、`assets/`、`plugins/`、`资讯模板库/`、`requirements.txt`、`DEPENDENCIES.md` 必须一起保留。

## 依赖与插件

详见 [news-video-production/DEPENDENCIES.md](./news-video-production/DEPENDENCIES.md) 与 `plugins/manifest.json`。

必需：Node 18+、npm/npx、FFmpeg/ffprobe 4+、Python 3.9+、Pillow（`pip install -r requirements.txt`）、Chromium、打包字体 `public/fonts/NotoSansSC-VF.woff2`（已随包）。

可选插件：飞书 `lark-doc` / `lark-drive`、宿主 `FileBatchUpload` CDN、`douyin-fetch`、`yt-dlp`；缺失时可按 `plugins/README.md` 降级。

```bash
export SKILL_DIR="$PWD/news-video-production"
bash "$SKILL_DIR/scripts/install_deps.sh"
python3 "$SKILL_DIR/scripts/check_env.py"
python3 "$SKILL_DIR/scripts/check_template_library.py"
```

## 初始化并渲染 starter

```bash
bash "$SKILL_DIR/scripts/scaffold_remotion.sh" ./remotion-news-video
cd ./remotion-news-video
npm run render
```

starter 会按 lockfile 执行 `npm ci`（Remotion 4.0.547），复制打包字体并生成 48kHz 静音 `public/bgm.wav` 占位；正式制作时用 `node scripts/normalize-bgm.mjs <音频>` 替换为用户指定或抖音热门曲。

## 目录

```text
news-video-production/
├── SKILL.md
├── DEPENDENCIES.md
├── requirements.txt
├── agents/
├── references/                 # 通用规则；不写单个模板坐标
├── scripts/                    # 环境、依赖、QC、安全区、模板库校验
├── plugins/                    # 外部插件清单与降级说明
├── assets/
│   └── remotion-starter/       # Remotion 起点（打包字体 + lockfile + BGM 脚本）
└── 资讯模板库/                  # 唯一模板真源（N01–N13）
    ├── README.md
    ├── index.json
    ├── safe-area.json
    ├── CHANGELOG.md
    ├── templates/              # N01–N13 + _TEMPLATE.md
    └── frames/                 # 关键帧、安全区帧、总览图
```

## 模板库边界

- 模板只在 `资讯模板库/` 内新增、修改、选用；`index.json` 是选型入口，`safe-area.json` 是安全区唯一真源。
- 当前 13 套：N01–N08 及 N09 深蓝光影、N10 暖橙公路、N11 青绿工厂、N12 紫夜合金、N13 赤陶朱砂。
- `scripts/check_template_library.py` 与 `scripts/check_safe_area_spec.py` 必须 `ok: true`；非 0 退出不得发布。

## 许可

个人工作流模板；第三方字体（Noto Sans SC，OFL）见 starter 内 `public/fonts/OFL.txt`。音乐、素材请自行确认授权。
