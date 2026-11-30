import { Composition } from "remotion";
import { NewsVideo } from "./NewsVideo";
import data from "./data.example.json";
import type { NewsVideoProps } from "./types";

const props = data as NewsVideoProps;

const durationInFrames = props.shots.length * 90;

export const Root = () => (
  <Composition
    id="NewsVideo"
    component={NewsVideo}
    durationInFrames={durationInFrames}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={props}
  />
);
