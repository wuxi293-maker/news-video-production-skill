# 插件与外部能力

本目录记录 `news-video-production` 用到的外部插件/工具及其降级路径。插件本体通常由宿主环境（飞书、CDN、浏览器、下载 CLI）提供，**不重复打包第三方登录态或凭据**；`manifest.json` 是机器可读清单，`scripts/check_env.py` 会报告可用性。

## 必需（本地制作硬依赖）

- **Node.js 18+ / npm / npx**：Remotion 渲染。
- **FFmpeg / ffprobe ≥4**：转 30fps CFR、光流补帧、12Mbps 母版封装与 QC。
- **Python 3.9+ + Pillow**：QC、安全区检查、矩阵图；安装：`python3 -m pip install -r ../requirements.txt`。
- **中文字体**：已随 starter 打包 `assets/remotion-starter/public/fonts/NotoSansSC-VF.woff2`（SIL OFL，见同目录 `OFL.txt`）；`check_env.py` 会校验文件头 `wOF2`。
- **Chromium**：`bash scripts/scaffold_remotion.sh` 会自动执行 `npx remotion browser ensure`。

## 可选插件（缺失时降级）

| 插件 | 用途 | 检测 | 缺失时 |
|---|---|---|---|
| lark-doc / lark-cli | 读取飞书文档脚本 | `command -v lark-cli` | 让用户粘贴指定段落正文 |
| lark-drive / lark-cli | 交付到飞书云盘或文档 | `command -v lark-cli` | 本地归档 + 网盘链接 |
| FileBatchUpload（宿主工具） | CDN 预览链接 | 宿主工具列表 | 本地文件或网盘链接预览 |
| douyin-fetch | 抖音素材下载 | `command -v douyin-fetch` | 用本地授权素材或用户本地下载 |
| yt-dlp + ffmpeg | B 站素材下载 | `command -v yt-dlp` | 用本地授权素材或用户本地下载 |
| Chromium | 网页截图/渲染 | `npx remotion browser ensure` | 用已有截图或本地电脑截图 |

**降级原则**：不伪造链接、不绕过确认流、不使用在线解析站、不跳过自检；缺什么在交付说明中写清。

## 在宿主环境启用

1. 在宿主 AI 工作台启用“飞书 / lark-doc / lark-drive”插件并完成授权；
2. 若需要下载素材，确认 `douyin-fetch`、`yt-dlp`、`ffmpeg` 在 PATH；
3. 运行 `bash scripts/install_deps.sh`（或手动 `pip install -r requirements.txt`）准备 Python 依赖；
4. 运行 `python3 scripts/check_env.py`，`ok` 应为 `true`。
