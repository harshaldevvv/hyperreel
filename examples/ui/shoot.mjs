// Screenshot the HTML mock screens used on the 3D devices.  node examples/ui/shoot.mjs <name.html> <outDir> id:WxH [id:WxH...]
import { execFileSync } from "node:child_process";
import { mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const [page, out, ...screens] = process.argv.slice(2);
const chrome = process.env.CHROME ?? "C:/Program Files/Google/Chrome/Application/chrome.exe";
mkdirSync(out, { recursive: true });
for (const s of screens) {
  const [id, size] = s.split(":");
  const url = pathToFileURL(join(dirname(fileURLToPath(import.meta.url)), page)).href + "#" + id;
  execFileSync(chrome, ["--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1", "--default-background-color=00000000", `--window-size=${size.replace("x", ",")}`, `--screenshot=${resolve(out, id + ".png")}`, url], { stdio: "ignore" });
  console.log(id, size);
}
