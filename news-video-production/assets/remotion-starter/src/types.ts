export type Clip = {
  src: string;
  kind?: "image" | "video";
  /** 本条素材在段内占用的帧数；省略则按 clips 数量平分 90 帧 */
  frames?: number;
};

export type Shot = {
  /** 单素材简写；段内 1–2 条素材时用 clips */
  src?: string;
  kind?: "image" | "video";
  /** 段内多素材：每条一个独立 Sequence，从素材第 0 帧播放 */
  clips?: Clip[];
  /** 画面轻微推近；默认 none，N04 等模板要求不做 Ken Burns */
  motion?: "none" | "zoom";
  /** 段间入场；默认 cut，N04 等要求硬切的模板不要用 fade */
  enter?: "cut" | "fade";
  heading: string;
  body: string;
  highlight?: string;
  source?: string;
};

// 注意：不再提供 startFrom。素材在 ffmpeg 阶段已裁到准确入点，
// 组件里按帧 seek 会让 OffthreadVideo 取帧不推进、素材带冻结。
// 段内多素材一律用 clips + 独立 Sequence（见 references/framerate.md 第 4 节）。

export type NewsVideoProps = {
  title: string;
  shots: Shot[];
};
