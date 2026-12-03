import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";

const input = process.argv[2];
if (!input) {
  console.error("Usage: node scripts/normalize-bgm.mjs <source-audio>");
  console.error("Example: node scripts/normalize-bgm.mjs ~/Downloads/hot-music.mp3");
  process.exit(2);
}

const source = resolve(input);
if (!existsSync(source)) {
  console.error(`Source audio not found: ${source}`);
  process.exit(2);
}

const target = resolve("public/bgm.wav");
const ffmpeg = process.env.FFMPEG || "ffmpeg";
mkdirSync(dirname(target), { recursive: true });

const result = spawnSync(
  ffmpeg,
  [
    "-hide_banner",
    "-loglevel",
    "error",
    "-y",
    "-i",
    source,
    "-vn",
    "-ac",
    "2",
    "-ar",
    "48000",
    "-c:a",
    "pcm_s16le",
    target,
  ],
  { stdio: "inherit" },
);

if (result.error) {
  console.error(`Could not run ffmpeg: ${result.error.message}`);
  process.exit(1);
}
if (result.status !== 0) {
  console.error(`ffmpeg failed with exit code ${result.status ?? "unknown"}`);
  process.exit(result.status ?? 1);
}

console.log(`Normalized BGM -> public/bgm.wav (48kHz stereo 16-bit PCM): ${source}`);
