import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  Video,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import type { NewsVideoProps, Shot } from "./types";
import { FONT_STACK, loadNewsFonts } from "./fonts";

const DEFAULT_SHOT_FRAMES = 90;

const MainTitle = ({ text }: { text: string }) => (
  <div
    style={{
      position: "absolute",
      top: 240,
      left: 86,
      width: 914,
      color: "#ffffff",
      fontFamily: FONT_STACK,
      fontSize: 76,
      fontWeight: 900,
      lineHeight: 1.12,
      textAlign: "left",
      textShadow: "0 4px 24px rgba(0,0,0,.45)",
    }}
  >
    {text}
  </div>
);

const InfoCard = ({ shot }: { shot: Shot }) => (
  <div
    style={{
      position: "absolute",
      left: 56,
      right: 56,
      bottom: 300,
      background: "#ffffff",
      borderRadius: 26,
      padding: "24px 64px 24px 28px",
      boxShadow: "0 10px 30px rgba(0,0,0,.18)",
    }}
  >
    <div
      style={{
        color: "#0b1220",
        fontFamily: FONT_STACK,
        fontSize: 44,
        fontWeight: 900,
        lineHeight: 1.2,
        textAlign: "left",
      }}
    >
      {shot.heading}
    </div>
    <div
      style={{
        marginTop: 10,
        color: "#334155",
        fontFamily: FONT_STACK,
        fontSize: 28,
        lineHeight: 1.32,
        textAlign: "left",
      }}
    >
      {shot.body}
    </div>
    <div style={{ marginTop: 18, display: "flex", alignItems: "center", gap: 12 }}>
      <div style={{ height: 6, width: 120, background: "#e11d48", borderRadius: 999 }} />
      <div
        style={{
          color: "#64748b",
          fontFamily: FONT_STACK,
          fontSize: 22,
        }}
      >
        {shot.source ?? "来源"}
      </div>
    </div>
  </div>
);

const ShotLayer = ({ shot }: { shot: Shot }) => {
  const frame = useCurrentFrame();
  const opacity = shot.enter === "fade"
    ? interpolate(frame, [0, 6], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 1;
  const scale = shot.motion === "zoom"
    ? interpolate(frame, [0, DEFAULT_SHOT_FRAMES], [1.0, 1.06], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 1;

  return (
    <AbsoluteFill style={{ opacity }}>
      {shot.kind === "video" ? (
        <Video
          src={staticFile(shot.src)}
          startFrom={shot.startFrom ?? 0}
          muted
          style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})` }}
        />
      ) : (
        <Img
          src={staticFile(shot.src)}
          style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})` }}
        />
      )}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,.35), transparent 30%, transparent 55%, rgba(0,0,0,.55))",
        }}
      />
    </AbsoluteFill>
  );
};

export const NewsVideo = ({ title, shots }: NewsVideoProps) => {
  loadNewsFonts();
  const frame = useCurrentFrame();
  const current = Math.min(Math.floor(frame / DEFAULT_SHOT_FRAMES), shots.length - 1);

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070c" }}>
      {shots.map((shot, index) => (
        <Sequence key={index} from={index * DEFAULT_SHOT_FRAMES} durationInFrames={DEFAULT_SHOT_FRAMES}>
          <ShotLayer shot={shot} />
        </Sequence>
      ))}
      <MainTitle text={title} />
      <InfoCard shot={shots[current]} />
      <Audio src={staticFile("bgm.wav")} volume={0.2} playbackRate={1} />
    </AbsoluteFill>
  );
};
