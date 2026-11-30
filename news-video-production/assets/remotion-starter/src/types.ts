export type Shot = {
  src: string;
  kind: "image" | "video";
  /** 源视频起始帧，仅对 kind="video" 生效；镜头本身固定 3 秒 */
  startFrom?: number;
  heading: string;
  body: string;
  highlight?: string;
  source?: string;
};

export type NewsVideoProps = {
  title: string;
  shots: Shot[];
};
