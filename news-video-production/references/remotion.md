# Remotion 合成指南

> **版本边界（2026-12-02 起）**：v1 之后单独提出的要求，只对当条视频的后续修改及该视频对应的专属模板生效，不写进全局默认，不影响其他模板或旧片；全局变更必须单独确认。新片专属规则见 `references/new-video-rules.md`。

## 0. 快速起步

```bash
bash "$SKILL_DIR/scripts/scaffold_remotion.sh" ./remotion-news-video
cd ./remotion-news-video
npm run render
```

- 脚本会复制 `assets/remotion-starter/`，安装依赖，并尝试下载 Chromium。
- Windows 用 `scripts/scaffold_remotion.ps1`。
- 离线环境设置 `SKIP_INSTALL=1`、`SKIP_BROWSER=1`，手动准备 `node_modules` 和浏览器。

## 1. 工程初始化（手动）

目标环境需具备 Node 18+、Chromium、FFmpeg；先运行 `python3 "$SKILL_DIR/scripts/check_env.py"` 检查。每个新片建独立 Remotion 工程，不要把素材写死在代码里。

```bash
mkdir project && cd project
npm init -y
npm i remotion@4.0.547 @remotion/cli@4.0.547 @remotion/fonts@4.0.547 react react-dom
npm i -D typescript @types/react @types/react-dom
```

目录约定：

```text
project/
├── public/
│   ├── fonts/         # 随 starter 打包的 NotoSansSC-VF.woff2 + OFL.txt
│   └── bgm.wav        # 唯一 BGM 路径；48kHz 双声道 16-bit PCM
├── src/
│   ├── index.ts       # registerRoot
│   ├── Root.tsx       # Composition
│   ├── fonts.ts       # loadFont + delayRender
│   ├── NewsVideo.tsx  # 主合成
│   └── types.ts
├── out/
└── remotion.config.ts
```

## 2. 帧数与镜头

**资讯片固定 3 秒/段（1 段=1 镜）**：`durationInFrames = segments.length * 90`。不要写 `start/duration`，也不要把单镜拉长/缩短；要改总时长只能增删资讯段/镜头。

```tsx
// Root.tsx：总帧数 = 资讯段数 × 90
import { Composition } from "remotion";
import { NewsVideo } from "./NewsVideo";
import { shots } from "./data";

export const Root = () => (
  <Composition
    id="NewsVideo"
    component={NewsVideo}
    durationInFrames={shots.length * 90}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{ shots }}
  />
);
```

```tsx
// NewsVideo.tsx：第 i 镜从 i*90 开始，持续 90 帧
import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";

export const NewsVideo = ({ shots }) => {
  const frame = useCurrentFrame();
  const current = Math.min(Math.floor(frame / 90), shots.length - 1);

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070c" }}>
      {shots.map((shot, i) => (
        <Sequence key={i} from={i * 90} durationInFrames={90}>
          <Shot shot={shot} index={i} total={shots.length} />
        </Sequence>
      ))}
      <FixedTitle />
      <InfoCard shot={shots[current]} />
    </AbsoluteFill>
  );
};
```

- 3 秒 = 90 帧；3 段 270 帧（9 秒）、5 段 450 帧（15 秒）、6 段 540 帧（18 秒）。
- 开头封面冻结帧另计，例如 3 帧 → 总帧数 `N×90 + 3`；用 `--no-duration-check` 复核其余规格。
- 段间转场在段内做，不改变硬切点；需要章节转场时单独加，不占用下一段时长。

## 3. 固定标题与卡片

标题、下方标题、资讯卡都放在所有 `Sequence` 之外，保证全片固定：

```tsx
<AbsoluteFill>
  <FixedTitle text={scriptTitle} />
  <FixedLowerTitle text={scriptTitle} />
  <InfoCard shot={shots[currentShotIndex]} />
</AbsoluteFill>
```

- 大标题只用脚本标题，按所选模板左对齐或居中、加粗、全片固定。
- 每镜只替换 `InfoCard` 的正文与重点词；卡片 headline 可随段变化。
- 字幕/信息卡圆角底板常驻；卡片无描边；时间轴只在模板规定时使用（N01 在卡内）。
- **模板常量**：从 `资讯模板库/templates/N0x_*.md` 抄色板、字号、坐标到 `src/layout.ts`；不在组件里散落魔数。
- **安全区常量**：`TITLE_TOP = 240`、`CARD_BOTTOM = 300`、`LEFT = 56`、`RIGHT_SAFE = 120`（关键文字右边界 `1080 - 120 = 960`）。
- 安全区常量放在 `src/layout.ts`，不要在每个组件里重复写死；卡底一律按 `bottom 300` 计算。模板坐标若与安全区冲突，以安全区为准并回到模板库修正 spec。

## 4. 素材与转场

```tsx
<Img
  src={staticFile(shot.src)}
  style={{ width: "100%", height: "100%", objectFit: "cover" }}
/>
```

```tsx
<Video
  src={staticFile(shot.src)}
  startFrom={shot.startFrom ?? 0}
  muted
  style={{ width: "100%", height: "100%", objectFit: "cover" }}
/>
```

交叉淡入：只有模板允许时才在每段开头 4–8 帧做透明度过渡；默认 `enter: "cut"`（硬切），N04 等要求硬切的模板不要用 fade。

```tsx
import { interpolate } from "remotion";

const fade = interpolate(localFrame, [0, 6], [0, 1], {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});
<AbsoluteFill style={{ opacity: fade }}>...</AbsoluteFill>
```

轻微放大：仅在模板允许时用 `interpolate(localFrame, [0, 90], [1.0, 1.06])`；N04/黄牌白卡不做 Ken Burns，默认 `scale=1`；N05 全屏黄牌允许 1.00→1.04–1.085 的轻推（不超过 1.10）。

## 5. 实拍视频转 30fps CFR（不做运动插帧）

进 Remotion 前，把 24/25fps 实拍统一转 30fps；用 `setpts` 对齐源帧，不做 `minterpolate`：

```bash
ffmpeg -y -i input.mp4 \
  -vf "setpts=PTS/1.0,fps=30" \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -an output_30fps.mp4
```

- 24fps 素材可用 `setpts=PTS*(30/24),fps=30`；避免直接 `fps=30` 造成周期性快慢帧。
- 检查快速运动处无鬼影/撕裂；有严重问题就换素材，不要靠插帧掩盖。
- 成片必须是 CFR 30fps；交付前用 ffprobe 复核 `avg_frame_rate=30/1`。

## 6. 声音

BGM 直接用 Remotion `Audio`，避免二次混音：

```tsx
<Audio src={staticFile("bgm.wav")} volume={0.20} playbackRate={1} />
```

- 唯一合法路径是 `public/bgm.wav`；必须是 48kHz、双声道、16-bit PCM WAV。
- 换曲后先跑 `node scripts/normalize-bgm.mjs <source-audio>`，再渲染；`ensure-bgm.mjs` 会拒绝 44.1kHz、单声道、非 PCM 或改扩展名的文件。
- 显式保持 `playbackRate={1}`；不要用 `playbackRate` / `atempo` / `setpts` 给 BGM 补时长或变速。
- BGM 音量 0.20；口播清晰优先。
- **资讯视频不添加任何音效**；不要放 whoosh/impact/click 的 `<Audio>` 或 `<Sequence>`。

## 7. 渲染与封装

先渲染高质量母版：

```bash
npx remotion render src/index.ts NewsVideo out/master.mp4 \
  --codec=h264 --crf=16 --pixel-format=yuv420p --concurrency=1 --muted
```

再封装成 12Mbps 母版（音频用已确认的最终音轨）：

> 2026-12-02 起新片最终成片必须 **H.264 main profile**；不能从 High 母版用 `-c:v copy` 继承。旧片复核可用第一条 copy 命令；新片用第二条重编命令，或下面的 2-pass（已带 `-profile:v main`）。

```bash
# 旧片/已确认母版复核：不改变 profile
ffmpeg -y -i out/master.mp4 -i out/audio_final.m4a \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -shortest -movflags +faststart out/final.mp4

# 2026-12-02 起新片：重编为 main profile
ffmpeg -y -i out/master.mp4 -i out/audio_final.m4a \
  -map 0:v:0 -map 1:a:0 -c:v libx264 -profile:v main -level 4.0 \
  -preset medium -b:v 12000k -maxrate 13000k -bufsize 24000k -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart out/final.mp4
```

如果母版码率不足 12Mbps，做 2-pass：

```bash
ffmpeg -y -i out/master.mp4 -c:v libx264 -profile:v main -level 4.0 -preset medium \
  -b:v 12000k -maxrate 13000k -bufsize 24000k -pix_fmt yuv420p \
  -pass 1 -passlogfile /tmp/news-pass -an -f mp4 /dev/null
ffmpeg -y -i out/master.mp4 -c:v libx264 -profile:v main -level 4.0 -preset medium \
  -b:v 12000k -maxrate 13000k -bufsize 24000k -pix_fmt yuv420p \
  -pass 2 -passlogfile /tmp/news-pass -an -movflags +faststart out/video_12m.mp4
```

- 目标 12Mbps，实测视频码率 **≥11.0Mbps**；10.5Mbps 不算达标。
- 默认 `--concurrency=1`：多线程截图曾出现随机单帧整体泛白；只有在本环境实测稳定时才用 2，不要默认 2。
- 封面不能用带信息卡的 9:16 帧直接裁 0–1440；用 `--frame` 渲染一个隐藏卡片的帧，再裁 1080×1440。

## 8. 字体与授权

- 字体已随 starter 打包：`public/fonts/NotoSansSC-VF.woff2`（可变字重 100–900，OFL 1.1）。
- starter 在 `src/fonts.ts` 用 `@remotion/fonts` 的 `loadFont` 加载为 `NewsVideoSans`；`NewsVideo.tsx` 的所有中文文本使用该 family，渲染前会等待字体就绪，缺字体会取消渲染而不是静默回退。
- 不要删 `public/fonts/`，也不要把系统字体当作唯一依赖；迁移到新客户端时字体文件必须跟项目一起复制。
- Remotion 商用授权按团队规模确认；团队超过 3 人通常需要商业许可。
- 不要把未授权字体、音乐、素材打进成片。
