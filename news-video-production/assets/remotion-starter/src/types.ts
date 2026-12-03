export type Shot = {
  src: string;
  kind: "image" | "video";
  /** 源视频起始帧，仅对 kind="video" 生效；镜头本身固定 3 秒 */
  startFrom?: number;
  /** 画面轻微推近；默认 none，N04 等模板要求不做 Ken Burns */
  motion?: "none" | "zoom";
  /** 段间入场；默认 cut，N04 等要求硬切的模板不要用 fade */
  enter?: "cut" | "fade";
  heading: string;
  body: string;
  highlight?: string;
  source?: string;
};

export type NewsVideoProps = {
  title: string;
  shots: Shot[];
};
