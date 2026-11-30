# Remotion 合成指南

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
npm i remotion @remotion/cli react react-dom
npm i -D typescript @types/react @types/react-dom
```

目录约定：

```text
project/
├── public/            # 素材、字体、BGM、音效；用 staticFile() 引用
├── src/
│   ├── index.ts       # registerRoot
│   ├── Root.tsx       # Composition
│   ├── NewsVideo.tsx  # 主合成
│   └── types.ts
├── out/
└── remotion.config.ts
```

## 2. 帧数与镜头

**资讯片固定 3 秒/镜**：`durationInFrames = shots.length * 90`。不要写 `start/duration`，也不要把单镜拉长/缩短；要改总时长只能增删镜头。

```tsx
// Root.tsx：总帧数 = 镜头数 × 90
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

- 3 秒 = 90 帧；3 镜 270 帧（9 秒）、5 镜 450 帧（15 秒）。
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

交叉淡入：在每镜开头 4–8 帧做透明度过渡，不改变分镜的硬切点。

```tsx
import { interpolate } from "remotion";

const fade = interpolate(localFrame, [0, 6], [0, 1], {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});
<AbsoluteFill style={{ opacity: fade }}>...</AbsoluteFill>
```

轻微放大：`interpolate(localFrame, [0, 90], [1.0, 1.06])`。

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

BGM 与音效直接用 Remotion `Audio`，避免二次混音：

```tsx
<Audio src={staticFile("bgm.mp3")} volume={0.20} />
```

```tsx
<Sequence from={sectionStartFrame}>
  <Audio src={staticFile("sfx/whoosh.wav")} volume={0.35} />
</Sequence>
```

- BGM 音量 0.20；口播清晰优先。
- 音效只在段落起点、数据卡、结尾；约 10 处/100 秒。
- 不逐镜加音效。

## 7. 渲染与封装

先渲染高质量母版：

```bash
npx remotion render src/index.ts NewsVideo out/master.mp4 \
  --codec=h264 --crf=16 --pixel-format=yuv420p --concurrency=2 --muted
```

再封装成 12Mbps 母版（音频用已确认的最终音轨）：

```bash
ffmpeg -y -i out/master.mp4 -i out/audio_final.m4a \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k \
  -shortest -movflags +faststart out/final.mp4
```

如果母版码率不足 12Mbps，做 2-pass：

```bash
ffmpeg -y -i out/master.mp4 -c:v libx264 -preset medium \
  -b:v 12000k -maxrate 13000k -bufsize 24000k -pix_fmt yuv420p \
  -pass 1 -passlogfile /tmp/news-pass -an -f mp4 /dev/null
ffmpeg -y -i out/master.mp4 -c:v libx264 -preset medium \
  -b:v 12000k -maxrate 13000k -bufsize 24000k -pix_fmt yuv420p \
  -pass 2 -passlogfile /tmp/news-pass -an -movflags +faststart out/video_12m.mp4
```

- 目标 12Mbps，实测视频码率 **≥11.0Mbps**；10.5Mbps 不算达标。
- `--concurrency=1` 或 `2` 降低内存峰值，避免单帧泛白/崩溃。
- 封面不能用带信息卡的 9:16 帧直接裁 0–1440；用 `--frame` 渲染一个隐藏卡片的帧，再裁 1080×1440。

## 8. 字体与授权

- 中文用 Noto Sans CJK / 思源黑体；把字体文件放 `public/fonts/` 并在 CSS 里显式 `fontFamily`，避免目标环境字体缺失。
- Remotion 商用授权按团队规模确认；团队超过 3 人通常需要商业许可。
- 不要把未授权字体、音乐、素材打进成片。
