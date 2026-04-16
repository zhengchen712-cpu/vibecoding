#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";

// Import silk-wasm
import { decode } from "silk-wasm";

const SILK_SAMPLE_RATE = 24_000;

function pcmBytesToWav(pcm: Uint8Array, sampleRate: number): Buffer {
  const pcmBytes = pcm.byteLength;
  const totalSize = 44 + pcmBytes;
  const buf = Buffer.allocUnsafe(totalSize);
  let offset = 0;

  buf.write("RIFF", offset); offset += 4;
  buf.writeUInt32LE(totalSize - 8, offset); offset += 4;
  buf.write("WAVE", offset); offset += 4;
  buf.write("fmt ", offset); offset += 4;
  buf.writeUInt32LE(16, offset); offset += 4;
  buf.writeUInt16LE(1, offset); offset += 2;
  buf.writeUInt16LE(1, offset); offset += 2;
  buf.writeUInt32LE(sampleRate, offset); offset += 4;
  buf.writeUInt32LE(sampleRate * 2, offset); offset += 4;
  buf.writeUInt16LE(2, offset); offset += 2;
  buf.writeUInt16LE(16, offset); offset += 2;
  buf.write("data", offset); offset += 4;
  buf.writeUInt32LE(pcmBytes, offset); offset += 4;

  Buffer.from(pcm.buffer, pcm.byteOffset, pcm.byteLength).copy(buf, offset);
  return buf;
}

async function main() {
  const silkPath = process.argv[2];
  if (!silkPath) {
    console.error("Usage: node convert-silk.ts <silk-file>");
    process.exit(1);
  }

  console.log(`Reading SILK file: ${silkPath}`);
  const silkBuf = fs.readFileSync(silkPath);

  console.log(`Decoding SILK (${silkBuf.length} bytes)...`);
  const result = await decode(silkBuf, SILK_SAMPLE_RATE);
  console.log(`Decoded: ${result.duration}ms, ${result.data.byteLength} bytes PCM`);

  const wav = pcmBytesToWav(result.data, SILK_SAMPLE_RATE);
  const wavPath = `${silkPath}.wav`;
  fs.writeFileSync(wavPath, wav);

  console.log(`WAV saved to: ${wavPath}`);
  console.log(`\nTo transcribe, use:\ninfsh app run infsh/fast-whisper-large-v3 --input '{"audio_url": "file://${wavPath}"}'`);
}

main().catch(console.error);
