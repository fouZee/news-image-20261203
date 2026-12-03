// Entry program for news-image-20261203 (Node 22, standard library only).
//
// The entry image ships in this repository as entry.png (rendered by
// generate.py). This program copies those exact bytes to the output
// directory the grader provides, so both graded runs produce the same file:
// no network, no clock, no randomness. Before copying it checks the PNG
// signature, the IHDR dimensions and the 1 MiB cap, and reports any problem
// on stderr instead of silently shipping a picture the gate would refuse.

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const source = new URL("./entry.png", import.meta.url);
const destDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dest = join(destDir, "entry.png");

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

function checkPicture(): string[] {
  const problems: string[] = [];
  const size = statSync(source).size;
  if (size > MAX_BYTES) {
    problems.push(`entry.png is ${size} bytes, over the ${MAX_BYTES}-byte cap`);
  }
  const head = readFileSync(source).subarray(0, 24);
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng =
    head.length === 24 &&
    pngMagic.every((b, i) => head[i] === b) &&
    head.toString("ascii", 12, 16) === "IHDR";
  if (!isPng) {
    problems.push("entry.png does not start with a PNG signature and IHDR chunk");
  } else {
    const width = head.readUInt32BE(16);
    const height = head.readUInt32BE(20);
    if (width > MAX_SIDE || height > MAX_SIDE) {
      problems.push(`entry.png is ${width}x${height}, over the ${MAX_SIDE}px side cap`);
    }
  }
  return problems;
}

const problems = checkPicture();
for (const p of problems) console.error(`main.ts: ${p}`);
copyFileSync(source, dest);
console.log(`main.ts: wrote ${dest} (${statSync(dest).size} bytes)`);
