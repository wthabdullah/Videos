// Makes a 1920x1080 letterboxed copy of the master.
// The video is 4:1 (3840x954), so at 1920 wide it is 477 px tall; the rest is plum bars.
// Run from videos/spark-network-launch AFTER `npm run render:master`:
//   npm run make:1080p
// Needs FFmpeg on the PATH.
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";

const IN = "renders/spark-launch-3840x954-master.mp4";
const OUT = "renders/spark-launch-1920x1080-letterbox.mp4";
const BAR = "0x2a0c24"; // --plum-deep, the video's own darkest background

if (!existsSync(IN)) {
  console.error(`Missing ${IN}. Run "npm run render:master" first.`);
  process.exit(1);
}
const args = [
  "-y", "-i", IN,
  "-vf", `scale=1920:478:flags=lanczos,pad=1920:1080:0:(oh-ih)/2:color=${BAR},setsar=1`,
  "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p",
  "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
  "-movflags", "+faststart", OUT,
];
const r = spawnSync("ffmpeg", args, { stdio: "inherit" });
if (r.status === 0) console.log(`\nDone: ${OUT}`);
process.exit(r.status ?? 1);
