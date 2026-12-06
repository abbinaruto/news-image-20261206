// main.ts — entrypoint for the news-image-20261206 bounty.
//
// Finds entry.png next to this file (or under $MAKEFUN_BOT_DIR when set),
// validates it (PNG magic, <= 1 MiB, 1024x1024, expected sha256) and copies
// it to $MAKEFUN_OUTPUT_DIR (default /output). Never uses a CWD-relative
// path, so it works from any working directory.

import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const EXPECTED_SHA256 =
  "086097e0d0c9c528e4fd8217d2cff6562a026f294a40e7e4b04080fa95584a4f";
const MAX_BYTES = 1048576;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message: string): never {
  console.error("main.ts: " + message);
  process.exit(1);
}

// Resolve entry.png: $MAKEFUN_BOT_DIR first, then the directory holding
// this script. Both are absolute, never relative to the working directory.
function locateEntryPng(): string {
  const botDir = process.env.MAKEFUN_BOT_DIR;
  if (botDir) {
    const candidate = join(botDir, "entry.png");
    if (existsSync(candidate)) return candidate;
    fail("entry.png not found under MAKEFUN_BOT_DIR=" + botDir);
  }
  const here = dirname(fileURLToPath(import.meta.url));
  const candidate = join(here, "entry.png");
  if (existsSync(candidate)) return candidate;
  fail("entry.png not found next to main.ts (" + here + ")");
}

function checkPng(bytes: Buffer): void {
  if (bytes.length > MAX_BYTES) {
    fail("entry.png is " + bytes.length + " bytes, over the 1 MiB limit");
  }
  if (bytes.length < 33 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("entry.png does not start with the PNG magic bytes");
  }
  // IHDR: width at bytes 16-19, height at bytes 20-23 (big-endian).
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width !== 1024 || height !== 1024) {
    fail("entry.png is " + width + "x" + height + ", expected 1024x1024");
  }
  const digest = createHash("sha256").update(bytes).digest("hex");
  if (digest !== EXPECTED_SHA256) {
    fail("entry.png sha256 mismatch: got " + digest);
  }
  console.log("entry.png OK: " + bytes.length + " bytes, 1024x1024, sha256=" + digest);
}

function main(): void {
  const source = locateEntryPng();
  const bytes = readFileSync(source);
  checkPng(bytes);
  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  copyFileSync(source, target);
  const written = statSync(target).size;
  if (written !== bytes.length) {
    fail("wrote " + written + " bytes to " + target + ", expected " + bytes.length);
  }
  console.log("wrote " + target + " (" + written + " bytes)");
}

main();
