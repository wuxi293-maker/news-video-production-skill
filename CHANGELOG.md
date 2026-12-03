# 更新记录

## v3.1 — 2026-12-03

- 模板库升至 1.2.1：新增 N05「全屏黄牌 · 双胶囊」及 1.1 安全区 override（top 160 / bottom 200）；共 N01–N05，docs、索引、样帧、总览同步。
- 新增 `references/new-video-rules.md`、`references/3s-news-segment-rules.md`：新片专属规则与版本边界，旧模板/旧片不回溯。
- 字体随 starter 打包：`assets/remotion-starter/public/fonts/NotoSansSC-VF.woff2`（OFL 1.1）+ `src/fonts.ts`；中文统一 `NewsVideoSans`，缺失时 `check_env.py` 失败，不静默回退。
- BGM 统一为 `public/bgm.wav`，48kHz / 双声道 / 16-bit PCM；新增 `normalize-bgm.mjs`，`ensure-bgm.mjs` 解析 WAV 头并拒绝不合规文件；`Audio` 显式 `playbackRate={1}`。
- `qc_video.py` 将非 48kHz / 非双声道判失败，新增 `--expected-profile`；新增 `check_shot_timing.py`；模板库校验增加 spec ID/版本一致性检查。
- Remotion 相关包锁定 `4.0.547`，starter 加入 `@remotion/fonts`，脚手架改用 `npm ci`。
- 安装提示词、README、VERSION 同步到 v3.1。

## v3.0 — 2026-11-30

- 新建 `资讯模板库/`，作为 Skill 内**唯一模板真源**：
  - N01 深蓝蓝图 · Field Note ← 01 bauma 绿巨人 v3
  - N02 黑金快讯 · 红问句条 ← 07 换电 v4
  - N03 深蓝金 · APEC 报道 ← 06 宁王 v4
  - N04 黄牌白卡 · 快讯 ← 土耳其维修中心 v10
- 每套模板含 spec（坐标/色板/字号/动效/封面）、关键帧、安全区参考帧；库级含 `README.md`、`index.json`、`CHANGELOG.md`、`templates/_TEMPLATE.md`。
- 安全区校正：N02 卡底 1765→1620；N03 1740→1620；N01 数据列 998→960；N04 原样合规。
- 删除 `assets/theme-kit/`、`references/theme-system.md`、`references/audit-2026-11-27.md`；Skill 体积从 24MB 降到约 3.4MB。
- 新增 `scripts/check_template_library.py`：校验索引、spec、样帧、模板目录唯一性、旧主题残留；非 0 退出不得发布。
- `SKILL.md`、`style-guide.md`、`hard-rules.md`、`self-check.md`、`install.md`、`remotion.md`、`pitfalls.md` 全部改写为 N01–N04 口径，不再引用 T01–T04。
- 安装提示词与 README 同步到 v3.0；不再引用 `theme-kit` CDN 包。

## v2.0 — 2026-11-27

- 资讯模板恢复固定 3 秒/镜：`durationInFrames = shots.length * 90`，总时长=镜头数×3 秒。
- Starter 与 ThemeKit 同步固定 90 帧/镜；移除按脚本改单镜时长的字段。
- 新增 `references/self-check.md`：素材对应、素材异常、字幕闪动、封面、抖音安全区五项自检。
- 新增 `references/theme-system.md` 与 `assets/theme-kit/` 主题工程。
- 新增 `scripts/qc_video.py`、`scripts/safe_area_check.py`；`verify_video.py` 支持 `--shots N` 固定 3 秒校验。
- TP01 标题 `top≥240`、底部卡/字幕底边 `y≤1620`；T04 卡片 `top1088`、底边 `1620`。
- 封面 3:4：TP01 标题 `top≥240`，T04/TP02 `top≥120`；TP01 必须隐藏信息卡后单独渲染。
- 交付规则改为：用户确认后只保留最终版，删除过程版本；参考过往视频只使用最后版本。
- 本版仓库新增完整 `assets/theme-kit/`，并补齐 `package-lock.json`。

## v1.1 — 2026-11-26

- 首次发布资讯视频 Skill：固定 3 秒/镜、T01–T03、Remotion starter、环境检查与校验脚本。
