# 资讯视频制作 Skill

从飞书脚本到 Remotion 成片的竖屏资讯短视频工作流，可跨环境安装。

- 版本：v3.1（2026-12-03）
- 技能名：`news-video-production`
- 中文名：资讯视频制作
- 调用：`$news-video-production`
- 核心规则：资讯片**固定 3 秒/镜**（总时长=镜头数×3 秒）；1080×1920 / 30fps / 12Mbps / H.264 main；从 `资讯模板库/` 选 N01–N05；Remotion 合成；字体随 starter 打包；BGM 统一 `public/bgm.wav`、48kHz 双声道、增益约 0.20、只保留 BGM 不加音效；成片后强制素材、字幕、封面、抖音安全区自检；用户确认后只保留最终版，删除过程版本；参考过往视频只用最后版本。

## 直接给 AI 助手

- 仓库主页：https://github.com/wuxi293-maker/news-video-production-skill
- 一键下载 zip：https://github.com/wuxi293-maker/news-video-production-skill/archive/refs/heads/main.zip
- 原始 `SKILL.md`：https://raw.githubusercontent.com/wuxi293-maker/news-video-production-skill/main/news-video-production/SKILL.md
- 安装提示词索引：https://github.com/wuxi293-maker/news-video-production-skill/blob/main/%E5%AE%89%E8%A3%85%E6%8F%90%E7%A4%BA%E8%AF%8D.md
- 更新记录：[CHANGELOG.md](./CHANGELOG.md)（当前 [VERSION](./VERSION) = 3.1.0）

## 两种安装提示词

- [只安装新版（不删除旧版）](./安装提示词_仅安装新版.md)
- [删除旧版并全新安装](./安装提示词_删除旧版重装.md)

不要混用两种模式：A 会保留旧版并改名备份；B 会先删除旧版目标目录，再全新安装。

## 快速安装

```bash
git clone --depth 1 https://github.com/wuxi293-maker/news-video-production-skill.git
cd news-video-production-skill
```

把 `news-video-production` 整个文件夹放到目标环境的用户技能目录：

```text
<workspace>/.user_skills/news-video-production
```

不要只复制 `SKILL.md`；`agents/`、`references/`、`scripts/`、`assets/`、`资讯模板库/` 必须一起保留。

## 环境与模板库检查

```bash
export SKILL_DIR="$PWD/news-video-production"
python3 "$SKILL_DIR/scripts/check_env.py"
python3 "$SKILL_DIR/scripts/check_template_library.py"
```

需要 Node 18+、FFmpeg、ffprobe、npm/npx；Chromium 可由 `npx remotion browser ensure` 自动准备。模板库检查必须 `ok: true`，否则不得发布。

## 初始化并渲染 starter

```bash
bash "$SKILL_DIR/scripts/scaffold_remotion.sh" ./remotion-news-video
cd ./remotion-news-video
npm run render
```

Windows：

```powershell
powershell -ExecutionPolicy Bypass -File "$env:SKILL_DIR\scripts\scaffold_remotion.ps1" ".\remotion-news-video"
```

starter 已内置 Noto Sans SC 可变字体（`public/fonts/NotoSansSC-VF.woff2`，OFL 1.1），中文统一用 `NewsVideoSans`；字体缺失时 `check_env.py` 直接失败，渲染不会静默回退系统字体。

starter 会自动生成 30 秒静音 `public/bgm.wav` 占位（48kHz / 双声道 / 16-bit PCM）；正式制作时用 `node scripts/normalize-bgm.mjs <source>` 转成规范 WAV，再替换为抖音热门音乐，音量约 0.20。

## 目录

```text
news-video-production/
├── SKILL.md
├── agents/
├── references/                 # 通用规则 + 新片专属规则
├── scripts/                    # 环境、QC、安全区、模板库、BGM 校验
├── assets/
│   └── remotion-starter/       # 通用 Remotion 起点（含字体）
└── 资讯模板库/                  # 唯一模板真源
    ├── README.md
    ├── index.json
    ├── CHANGELOG.md
    ├── templates/              # N01–N05 + _TEMPLATE.md
    └── frames/                 # 关键帧、安全区帧、总览图
```

## 模板库边界

- 模板只在 `资讯模板库/` 内：选用、修改、新增、弃用都以该目录为准。
- `references/style-guide.md` 只保留所有模板共用的安全区与字号底线，不定义单个模板。
- 旧 `T01–T04`、`assets/theme-kit/`、`references/theme-system.md` 已移除；模板 ID 改为 `N01–N05`，不再复用旧编号。
- N01–N04 按通用底线：标题 top ≥240、底卡 bottom ≥300；N05 1.1 使用模板专属 override（top 160 / bottom 200），只适用于 N05，不改全局规则。
- `scripts/check_template_library.py` 会检查索引、spec 版本、样帧、模板目录唯一性和旧主题残留；非 0 退出不得发布。

## v3.1 主要更新

- 新增 N05「全屏黄牌 · 双胶囊」及 N05 1.1 安全区 override；模板库升至 1.2.1，共 N01–N05。
- 新增 `references/new-video-rules.md` 与 `references/3s-news-segment-rules.md`，明确新片专属规则和版本边界：不做独立结尾卡、标题去标点并居中、转场只在章节/时空跳点、数据结论配原文截图、同批多条换模板/换 BGM。
- 字体随 starter 打包：`public/fonts/NotoSansSC-VF.woff2` + `OFL.txt`，`src/fonts.ts` 通过 `@remotion/fonts` 的 `loadFont` 统一加载 `NewsVideoSans`；字体缺失时环境检查失败，不再静默回退。
- BGM 统一规范：唯一路径 `public/bgm.wav`、48kHz 双声道 16-bit PCM；新增 `normalize-bgm.mjs`，`ensure-bgm.mjs` 会拒绝 44.1kHz、单声道、非 PCM 与伪 WAV；`qc_video.py` 对非 48kHz/非双声道判失败。
- Remotion/依赖锁定 `4.0.547`，脚手架改用 `npm ci`；新增 `check_shot_timing.py`、`qc_video.py --expected-profile`，模板库校验增加 spec 版本一致性检查。

## v3.0 主要更新

- 新建 `资讯模板库/`：N01 深蓝蓝图、N02 黑金快讯、N03 深蓝金 APEC、N04 黄牌白卡，全部从本对话 4 条最终版反推。
- 每套模板含 spec（坐标/色板/字号/动效/封面）、关键帧、安全区参考帧；库级含 `index.json` 与 `CHANGELOG.md`。
- 删除 `assets/theme-kit/`、`references/theme-system.md`、`references/audit-2026-11-27.md`，Skill 体积从 24MB 降到约 3.4MB。
- 新增 `scripts/check_template_library.py`，把“模板库唯一来源”变成可执行校验。
- 新模板安全区校正：N02 卡底 1765→1620；N03 1740→1620；N01 数据列 998→960；N04 原样合规。
- 安装提示词同步到 v3.0，不再引用 `theme-kit` CDN 包。

## 许可

本仓库是个人工作流模板；使用第三方字体、音乐、素材时请自行确认授权。
