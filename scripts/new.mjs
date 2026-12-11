// Create a new film folder from the template.  node <skill>/scripts/new.mjs my-film
import { cpSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
const skill = join(dirname(fileURLToPath(import.meta.url)), "..");
const dest = resolve(process.argv[2] || "promo-film");
if (existsSync(join(dest, "film.json"))) { console.error(`${dest} already has a film.json; pick another folder.`); process.exit(1); }
cpSync(join(skill, "template"), dest, { recursive: true, filter: (p) => !p.includes("node_modules") });
mkdirSync(join(dest, "public", "plates"), { recursive: true });
console.log(`Film created in ${dest}\nNext: cd into it, run npm install, then edit film.json.`);
