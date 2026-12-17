# 更新记录

## v4.0.0 — 2026-12-17

- Skill 升级为完整自包含包：打包 7.8MB `NotoSansSC-VF.woff2` 字体（OFL）与 `src/fonts.ts`，starter 激活打包字体加载，跨环境不再依赖系统字体名。
- Remotion starter 合并最新版能力：保留 `clips` 多素材独立 Sequence / `OffthreadVideo` / 无 `startFrom`，补回 `@remotion/fonts`、`package-lock.json` 锁定 `4.0.547`、`normalize-bgm.mjs`、严格 48kHz 立体声 16-bit PCM 的 `ensure-bgm.mjs`，scaffold 改用 `npm ci`。
- 模板库统一到 N01–N13（库版本 1.10.0）：新增 N09 深蓝光影、N10 暖橙公路、N11 青绿工厂、N12 紫夜合金、N13 赤陶朱砂；安全区唯一真源 `safe-area.json` 与 `check_safe_area_spec.py`。
- 新增依赖与插件清单：`DEPENDENCIES.md`、`requirements.txt`（Pillow）、`plugins/manifest.json`、`plugins/README.md`、`scripts/install_deps.sh`；`check_env.py` 增加打包字体、Pillow 与可选插件检测。
- 同步最新规则：2026-12-02 新片规则、3 秒/段、改动流与静帧前置、素材下载固定命令、光流补帧与非 30fps 处理、H.264 main 12Mbps 封装、封面安全区、标题/底卡/高亮矩形等最新偏好。
- 文档统一更新为 v4.0.0 / N01–N13 口径；安装提示词同步仓库、zip 与依赖安装步骤。

## v3.1 — 2026-11-30

- 口径统一：资讯片从“3 秒/镜”统一为“3 秒/段（1 段=1 镜）”；新增 `references/3s-news-segment-rules.md` 与 `scripts/check_shot_timing.py`。
- N02 升 1.1（A 方案）：标题/封面改为 2 行、top 240、64–72px、行高 80；问句条 424、主画面 540 不变。
- N03 升 1.1：主标题 top 230→240，副标题 352 不动。
- 封面安全区：`safe_area_check.py` 的 `cover` 默认 top 240，旧版封面用 `cover_legacy`。
- `qc_video.py` 增加 `blackdetect/freezedetect/volumedetect` 退出码检查，检测失败不再静默通过。
- `check_template_library.py` 增加 spec ID/版本与 `index.json` 一致性校验。
- Remotion starter：默认硬切、不推近；只有 `motion:"zoom"` / `enter:"fade"` 才启用；渲染并发默认 1。
- 文档清理：全静图例外、单图连续限制、install 自检命令、N04 多段 3 秒说明。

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
