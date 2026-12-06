// main.ts — news-image-20261206 "THE SUNDAY LEDGER"
// Node 22, stdlib only. Copies the pre-rendered poster (entry.png, in this
// repo) to the output directory and validates it on the way:
//   - PNG magic bytes
//   - at most 1 MiB
//   - at most 1024 x 1024 pixels (read from the IHDR chunk)
//   - exact sha256 of the verified render (draw_poster.py, run twice)
// The output directory is $MAKEFUN_OUTPUT_DIR, default /output.
// Deterministic: same input bytes produce the same output bytes.
import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";

const SRC = join(dirname(fileURLToPath(import.meta.url)), "entry.png");
const OUT = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

const buf = readFileSync(SRC);

// Verified render: draw_poster.py run twice, byte-identical, 0 truncations.
const EXPECTED_SHA256 = "ae1d3a4837f90215714456a95a0eb23e2d42175adfa82ab71e418b618ab1d6c7";
const actual = createHash("sha256").update(buf).digest("hex");
if (actual !== EXPECTED_SHA256) {
  throw new Error(`entry.png sha256 mismatch: got ${actual}`);
}

const MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!buf.subarray(0, 8).equals(MAGIC)) {
  throw new Error("entry.png is not a PNG file");
}
if (buf.length > 1024 * 1024) {
  throw new Error(`entry.png is ${buf.length} bytes, over the 1 MiB limit`);
}
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
}

mkdirSync(OUT, { recursive: true });
copyFileSync(SRC, join(OUT, "entry.png"));
console.log(`wrote ${join(OUT, "entry.png")} (${width}x${height}, ${buf.length} bytes)`);
