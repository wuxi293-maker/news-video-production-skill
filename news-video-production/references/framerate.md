# 非 30fps 素材：快速归一与“不卡帧”规则（2026-12-08 沉淀）

来源：05 低空经济（N07）v2「全片多处卡顿」排查。结论已在该片 v3 验证：540 帧中重复帧 0、素材带逐帧差中位数 9.0。

## 0. 一句话原则

**能整除的只做时间重映射或隔帧抽取，倍数不对的一律光流补帧；播放入口不许用 `startFrom` seek。** 卡顿一半来自帧率处理，一半来自取帧方式，只修一样仍然会卡。

## 1. 先探测，再决定

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=r_frame_rate,avg_frame_rate,width,height \
  -of csv=p=0 in.mp4
```

- `r_frame_rate` 与 `avg_frame_rate` 不一致 → 可变帧率（VFR），先按 CFR 归一再说。
- 手机/无人机素材常见 29.97、59.94、25、23.976，不要假设是 30。

## 2. 帧率决策表

| 源帧率 | 与 30fps 关系 | 处理 | 是否补帧 |
|---|---|---|---|
| 60 / 59.94 | 2:1 | `fps=30` 隔帧取 | 否 |
| 30 / 29.97 | 1:1 / 1.001:1 | `setpts=PTS*1.001,fps=30`（30 可省 setpts） | 否 |
| 50 | 5:3 | `mpdecimate` + `minterpolate` | 是 |
| 25 | 5:6 | 同上 | 是 |
| 23.976 / 24 | 4:5 / 1.25:1 | 同上（24 若允许轻微加速也可 `setpts=PTS*1.25`） | 是 |
| 15 / 12 | 1:2 / 1:2.5 | 同上；15fps 素材优先换掉 | 是 |
| VFR | 不定 | 先 `fps=30` 或 `minterpolate` 归一成 CFR，再按上表 | 视情 |
| 任意帧率但重复帧率 >10%（25fps 内容塞 60fps 容器等） | 帧是“复制”出来的 | `mpdecimate` 去重后直接 `minterpolate=fps=30` | 是（保时长） |

判据不是“是不是 30”，而是 **30 / 源帧率是否为整数**。整数倍抽帧不产生重复帧；非整数倍不补帧就必然出现 5–12 帧一次的重复帧，看起来就是“隔几帧停一下”。

## 3. 标准命令（按窗口裁，不转整段）

29.97（最常用，1 帧对 1 帧，不补帧）：

```bash
ffmpeg -y -ss 7.30 -t 1.75 -i src.mp4 -vf "\
setpts=PTS*1.001,fps=30,\
crop=1216:912:202:0,scale=1080:810:flags=lanczos,setsar=1" \
-an -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -r 30 out.mp4
```

25 / 23.976 / 50（光流补帧，源帧唯一，不需要去重）：

```bash
ffmpeg -y -ss 21.00 -t 2.20 -i src.mp4 -vf "\
minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,\
crop=720:540:0:400,scale=1080:810:flags=lanczos,setsar=1" \
-an -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -r 30 out.mp4
```

重复帧源（25fps 内容塞 60fps 容器等，`mpdecimate` 探测重复率 >10%）先删重复帧再补帧：

```bash
ffmpeg -y -ss 21.00 -t 2.20 -i src.mp4 -vf "\
mpdecimate=hi=384:lo=192:frac=0.2,\
minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,\
crop=1216:812:202:100,scale=1080:810:flags=lanczos,setsar=1" \
-an -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -r 30 out.mp4
```

> 去重后**不要写 `setpts=N/(fps*TB)` 重编号时间戳**。60fps 容器装 25fps 内容时这么写会把 1.5 秒压成 0.7 秒，成片直接少一半帧。`mpdecimate` 保留原始 PTS，`minterpolate` 按真实时间轴补帧，时长才对。实测同一条 60fps 源：setpts 版 21 帧、去 PTS 版 44 帧（1.5 秒应为 45 帧）。

要点：

- `-ss` 放 `-i` 前（快速定位），重新编码下入点仍精确；只解需要的 1.5–2.2 秒，4K 源 2–4 秒出一个片段。
- **crop / scale / fps 必须同一条 filter 链一次做完**，出片直接是 1080×810/30fps 标准片段，不再二次转码。
- `minterpolate=fps=30` 直接按输入时间戳补帧，不要在前面加 `setpts=N/(fps*TB)`；只有“容器帧率 ≠ 内容帧率且混有重复帧”的源才需要先 `mpdecimate`，且去重后同样不加 setpts。
- 切窗**多给 0.15–0.2 秒尾巴**：光流补帧末尾常少 1–2 帧，Remotion 用 Sequence 截到需要的帧数，不要在尾部留冻结。
- 可复用脚本：`bash scripts/prep_clip_30fps.sh <src> <start> <dur> <out> [WxH] [crop=w:h:x:y]`。自动探测帧率、探测重复帧率、选分支，并输出帧数/去重后帧数体检。实测：25fps→interp、60fps 含重复帧→step、29.97→near，三支都输出 30fps 全唯一帧。

## 4. Remotion 侧：不用 `startFrom`，用独立 Sequence

`<Video startFrom={n}>` / `<OffthreadVideo startFrom={n}>` 是按帧 seek 取图，seek 不推进时素材带会在镜中冻结——表现为“画面定住、字幕还在动”。

正确结构：每个素材一个 `<Sequence>`，内部组件不带 `startFrom`，从素材第 0 帧播放，入点与长度由外层控制。

```tsx
<Sequence from={i * halfDur} durationInFrames={halfDur}>
  <OffthreadVideo src={staticFile(clip.src)} muted
    style={{ width: "100%", height: "100%", objectFit: "cover" }} />
</Sequence>
```

- 素材已经在 ffmpeg 阶段裁到准确入点，组件里不再做二次 seek。
- 裁切前的 `pickClip` / `offset` / `trimBefore` 逻辑全部删掉，只保留 `src`。
- 若一条素材要复用两次（不同段落），各给一个独立 Sequence，不要靠 startFrom 偏移。

## 5. 验证：只看素材带，别测全帧

三种常见误判，逐条排掉：

| 做法 | 为什么错 |
|---|---|
| 全帧 md5 / 全帧差 | 标题、字幕、叠层每帧都在变，冻结会被完全掩盖 |
| 缩到 135×240 灰度算平均差 | 分辨率太低，运动被平均掉，正常片段也被判成重复 |
| 只看成片不看素材带 | 分不清是素材冻结、还是取帧冻结 |

正确做法：只裁素材带区域（N07 为 `crop=1080:810:0:620`），算相邻帧 Y 通道平均差。

```bash
ffmpeg -i final.mp4 -vf "\
crop=1080:810:0:620,tblend=all_mode=difference,signalstats,\
metadata=print:key=lavfi.signalstats.YAVG" -f null - 2>&1 \
| grep -o 'YAVG=[0-9.]*' | cut -d= -f2 | sort -n | head -20
```

- 通过标准：**连续 0 值帧数 = 0**，中位数 8–12；单镜最弱运动 > 0.5。
- 反查重复帧密度：`ffmpeg -i final.mp4 -vf "mpdecimate=hi=1024:lo=768:frac=0.33" -f null -`，输出 `frame=` 明显小于总帧数即为还有规则性重复。

## 6. 选窗口：帧率对了，静段照样像卡住

- 上片前按 1/6 秒抽帧算相邻差，滑动 1.5 秒窗口取均值排序，避开静段；原片几乎不动的窗口（远山、静态展台）不要用。
- 一条素材内部自带硬切时，取到跨界点会跳一帧：要么只取前半段，要么换窗口。抽帧验证镜头连续性后再入片。
- 1.5 倍速实拍必须配 `minterpolate`，源 29.97 转 30 的抽帧顿挫同理。

## 7. 3 分钟执行顺序

1. `ffprobe` 批量列出全部候选素材帧率；
2. 按决策表分组，`prep_clip_30fps.sh` 并行切窗口归一（只切要用的 1.5–2.2 秒）；
3. 每个片段跑一次 `mpdecimate` 反查，重复帧比例 > 5% 就回查分支是否选错；
4. Remotion 用独立 `Sequence`，全工程搜 `startFrom` 必须为 0 处；
5. 成片只测素材带逐帧差，连续 0 值帧数必须为 0。
