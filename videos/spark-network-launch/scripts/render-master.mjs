// Renders the full-quality master: lossless PNG frame capture, H.264 at CRF 10.
// Run from videos/spark-network-launch with:  npm run render:master
// Works on Windows, macOS and Linux. Needs Node 22+ and FFmpeg on the PATH.
import { execSync, spawn } from "node:child_process";
import { existsSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const VERSION = "0.8.82";
const OUT = "renders/spark-launch-3840x954-master.mp4";
const cli = join("node_modules", "hyperframes", "dist", "cli.js");
const bin = join("node_modules", "hyperframes", "bin", "hyperframes.mjs");

// 1. Install the pinned renderer into this folder (not committed; node_modules is ignored).
let installed = false;
try { installed = JSON.parse(readFileSync(join("node_modules", "hyperframes", "package.json"), "utf8")).version === VERSION; } catch {}
if (!installed) {
  console.log(`Installing hyperframes@${VERSION} ...`);
  execSync(`npm install --no-save --no-package-lock hyperframes@${VERSION}`, { stdio: "inherit" });
}

// 2. Patch it so HF_PNG_CAPTURE=1 captures PNG frames instead of quality-80 JPEGs.
let s = readFileSync(cli, "utf8");
const edits = [
  ['return input2.needsAlpha || input2.motionBlur ? "png" : "jpeg";',
   'return process.env.HF_PNG_CAPTURE || input2.needsAlpha || input2.motionBlur ? "png" : "jpeg";'],
  ['format: plan2.dimensions.format === "mp4" ? "jpeg" : "png",',
   'format: plan2.dimensions.format === "mp4" && !process.env.HF_PNG_CAPTURE ? "jpeg" : "png",'],
  ['quality: plan2.dimensions.format === "mp4" ? 80 : void 0,',
   'quality: plan2.dimensions.format === "mp4" && !process.env.HF_PNG_CAPTURE ? 80 : void 0,'],
];
for (const [from, to] of edits) {
  if (s.includes(to)) continue;
  if (!s.includes(from)) { console.error("Could not patch the renderer: the expected code was not found. Stopping."); process.exit(1); }
  s = s.replace(from, to);
}
writeFileSync(cli, s);
console.log("Renderer patched for lossless capture.");

// 3. Render.
if (!existsSync("renders")) mkdirSync("renders");
console.log(`Rendering ${OUT} (this takes a while: about 40 minutes on 4 cores) ...`);
const p = spawn(process.execPath, [bin, "render", "-f", "30", "-q", "high", "--crf", "10", "-o", OUT],
  { stdio: "inherit", env: { ...process.env, HF_PNG_CAPTURE: "1" } });
p.on("exit", (code) => {
  if (code === 0) console.log(`\nDone: ${OUT}`);
  process.exit(code ?? 1);
});
