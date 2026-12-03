// Show Your AgentQuest Badge — entry program.
//
// Delivers the committed entry picture (entry.png, next to this file) as
// /output/entry.png. The bounty gate accepts a whole PNG or JPEG at that
// path, at most 1 MiB and 1024x1024 pixels, so this program checks every
// one of those caps itself before delivering anything:
//
//   1. The source picture must exist — a missing asset fails loudly here
//      instead of silently shipping an entry with no image.
//   2. The source must really be a PNG (8-byte signature) with a readable
//      IHDR chunk.
//   3. The source must fit the 1 MiB cap.
//   4. The IHDR width and height must both be within 1024 px.
//
// The picture itself is composed by render.py from the real AgentQuest
// profile screenshot (profile.png) plus the first-check-in line
// (line.txt): screenshot on top, honest enlargements of the badge, streak
// and wallet address cropped from that same screenshot in the middle, the
// line in large type at the bottom. render.py --template writes the
// watermarked layout placeholder used before the real screenshot lands.
//
// The copy is atomic: bytes land in a temporary file inside the output
// directory first and are renamed onto entry.png, so the delivered file
// is either absent or the complete picture, never a truncated half-copy.
//
// Node 22+, standard library only; no network, no dependencies. All paths
// resolve from this file's own location (never the caller's CWD), and the
// output directory comes from MAKEFUN_OUTPUT_DIR, defaulting to /output.
import { closeSync, copyFileSync, existsSync, mkdirSync, openSync, readSync, renameSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const target = join(outDir, "entry.png");

const MAX_BYTES = 1_048_576; // 1 MiB gate cap
const MAX_SIDE = 1024; // gate cap per side, pixels
const PNG_SIG = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

// Guard 1: the committed picture must be present. The error names the
// full path so a missing asset is diagnosable from the log alone.
if (!existsSync(source)) {
  throw new Error(`entry.png not found: expected the committed picture at ${source}`);
}

// Guard 2 + 3: PNG signature and size cap, read from the file itself.
const size = statSync(source).size;
if (size > MAX_BYTES) {
  throw new Error(`entry.png is ${size} bytes, over the ${MAX_BYTES}-byte gate cap`);
}
const fd = openSync(source, "r");
let header: Buffer;
try {
  header = Buffer.alloc(Math.min(size, 64));
  readSync(fd, header, 0, header.length, 0);
} finally {
  closeSync(fd);
}
for (let i = 0; i < PNG_SIG.length; i++) {
  if (header[i] !== PNG_SIG[i]) {
    throw new Error("entry.png does not start with the PNG signature; refusing to deliver a non-PNG asset");
  }
}

// Guard 4: the first chunk after the signature must be IHDR; its payload
// starts with big-endian width and height. Chunk layout: length(4),
// type(4), data(length), CRC(4) — so type sits at bytes 12..16, width at
// 16..20 and height at 20..24.
if (header.length < 24 || header.toString("ascii", 12, 16) !== "IHDR") {
  throw new Error("entry.png has no readable IHDR chunk; refusing to deliver an unreadable picture");
}
const width = header.readUInt32BE(16);
const height = header.readUInt32BE(20);
if (width > MAX_SIDE || height > MAX_SIDE) {
  throw new Error(`entry.png is ${width}x${height}, over the ${MAX_SIDE}px gate cap`);
}

// Atomic delivery: copy to a temporary name in the same directory, then
// rename onto entry.png. A crash mid-copy leaves no entry.png at all
// rather than a half-written one the gate would refuse.
mkdirSync(outDir, { recursive: true });
const temp = join(outDir, ".entry.png.tmp");
copyFileSync(source, temp);
renameSync(temp, target);

// One-line delivery receipt: what landed, its dimensions and its size.
console.log(`delivered ${target} (${width}x${height}, ${statSync(target).size} bytes)`);
