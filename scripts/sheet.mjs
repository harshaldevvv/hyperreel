// Contact sheet: one still from the middle of every scene, to review before the full render.
// Run inside a film folder:  node <skill>/scripts/sheet.mjs [Landscape|Vertical]   -> out/sheet/NN.jpg
import { execSync } from "node:child_process";
import { readFileSync } from "node:fs";
const comp = process.argv[2] || "Landscape";
let at = 0;
JSON.parse(readFileSync("film.json", "utf8")).scenes.forEach((s, i) => {
  const frame = at + Math.floor(s.dur * 0.6);
  at += s.dur;
  execSync(`npx remotion still ${comp} out/sheet/${String(i).padStart(2, "0")}.jpg --frame=${frame} --scale=0.4`, { stdio: "inherit" });
});
