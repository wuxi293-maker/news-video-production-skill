import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";

const target = resolve("public/bgm.wav");
const REQUIRED_SAMPLE_RATE = 48000;
const REQUIRED_CHANNELS = 2;
const REQUIRED_BITS = 16;

function inspectWav(path) {
  const buffer = readFileSync(path);
  if (buffer.length < 44) {
    throw new Error("file is too small to be a WAV");
  }
  if (buffer.toString("ascii", 0, 4) !== "RIFF" || buffer.toString("ascii", 8, 12) !== "WAVE") {
    throw new Error("missing RIFF/WAVE header");
  }

  let offset = 12;
  let fmt = null;
  let dataSize = 0;
  while (offset + 8 <= buffer.length) {
    const id = buffer.toString("ascii", offset, offset + 4);
    const size = buffer.readUInt32LE(offset + 4);
    const body = offset + 8;
    if (id === "fmt ") {
      if (size < 16 || body + 16 > buffer.length) {
        throw new Error("invalid fmt chunk");
      }
      fmt = {
        audioFormat: buffer.readUInt16LE(body),
        channels: buffer.readUInt16LE(body + 2),
        sampleRate: buffer.readUInt32LE(body + 4),
        bitsPerSample: buffer.readUInt16LE(body + 14),
      };
    } else if (id === "data") {
      dataSize = size;
      if (body + dataSize > buffer.length) {
        throw new Error("data chunk is shorter than its declared size");
      }
    }
    offset = body + size + (size % 2);
  }

  if (!fmt) throw new Error("missing fmt chunk");
  if (fmt.audioFormat !== 1) {
    throw new Error(`audioFormat=${fmt.audioFormat}, expected PCM (1); normalize to 16-bit PCM WAV`);
  }
  if (fmt.channels !== REQUIRED_CHANNELS) {
    throw new Error(`channels=${fmt.channels}, expected ${REQUIRED_CHANNELS}`);
  }
  if (fmt.sampleRate !== REQUIRED_SAMPLE_RATE) {
    throw new Error(`sampleRate=${fmt.sampleRate}, expected ${REQUIRED_SAMPLE_RATE}`);
  }
  if (fmt.bitsPerSample !== REQUIRED_BITS) {
    throw new Error(`bitsPerSample=${fmt.bitsPerSample}, expected ${REQUIRED_BITS}`);
  }
  if (dataSize <= 0) throw new Error("empty data chunk");

  return { ...fmt, dataSize, durationSeconds: dataSize / (fmt.sampleRate * fmt.channels * (fmt.bitsPerSample / 8)) };
}

function fail(message) {
  console.error(`BGM check failed for public/bgm.wav: ${message}`);
  console.error("Normalize the source before rendering:");
  console.error("  node scripts/normalize-bgm.mjs <source-audio>");
  console.error("Canonical format: 48kHz, stereo, 16-bit PCM WAV; no playbackRate/atempo.");
  process.exit(1);
}

if (existsSync(target)) {
  try {
    const info = inspectWav(target);
    console.log(
      `BGM OK: public/bgm.wav ${info.sampleRate}Hz ${info.channels}ch ${info.bitsPerSample}-bit PCM, ${info.durationSeconds.toFixed(2)}s`,
    );
  } catch (error) {
    fail(error instanceof Error ? error.message : String(error));
  }
  process.exit(0);
}

const sampleRate = REQUIRED_SAMPLE_RATE;
const channels = REQUIRED_CHANNELS;
const seconds = 30;
const bytesPerSample = REQUIRED_BITS / 8;
const dataSize = sampleRate * channels * bytesPerSample * seconds;
const buffer = Buffer.alloc(44 + dataSize);

buffer.write("RIFF", 0);
buffer.writeUInt32LE(36 + dataSize, 4);
buffer.write("WAVE", 8);
buffer.write("fmt ", 12);
buffer.writeUInt32LE(16, 16);
buffer.writeUInt16LE(1, 20);
buffer.writeUInt16LE(channels, 22);
buffer.writeUInt32LE(sampleRate, 24);
buffer.writeUInt32LE(sampleRate * channels * bytesPerSample, 28);
buffer.writeUInt16LE(channels * bytesPerSample, 32);
buffer.writeUInt16LE(REQUIRED_BITS, 34);
buffer.write("data", 36);
buffer.writeUInt32LE(dataSize, 40);

mkdirSync(dirname(target), { recursive: true });
writeFileSync(target, buffer);
console.log("Created 30s silent placeholder BGM at public/bgm.wav (48kHz stereo 16-bit PCM)");
