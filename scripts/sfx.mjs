// Procedural SFX kit (original synthesis, no samples -> commercial-safe). Usage: node scripts/sfx.mjs
// Writes public/audio/sfx/*.wav (48 kHz stereo 16-bit).
import { writeFileSync, mkdirSync } from "node:fs";
const SR = 48000; mkdirSync("public/audio/sfx", { recursive: true });
let s = 1; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
const noise = () => rnd() * 2 - 1;
const buf = (sec) => [new Float32Array(Math.ceil(sec * SR)), new Float32Array(Math.ceil(sec * SR))];
class SVF { constructor() { this.l = 0; this.b = 0; }
  bp(x, fc, q) { const f = 2 * Math.sin(Math.PI * Math.min(fc, 12000) / SR); this.l += f * this.b; const h = x - this.l - this.b / q; this.b += f * h; return this.b; }
  lp(x, fc, q = 0.7) { const f = 2 * Math.sin(Math.PI * Math.min(fc, 12000) / SR); this.l += f * this.b; const h = x - this.l - this.b / q; this.b += f * h; return this.l; } }
function reverb(b, mix, t) { // 4 combs + 2 allpass per channel, decay t seconds
  const dl = [[1557, 1617, 1491, 1422], [1580, 1640, 1510, 1450]];
  b.forEach((ch, c) => { const out = new Float32Array(ch.length);
    for (const d of dl[c]) { const g = Math.pow(0.001, d / SR / t), z = new Float32Array(d); let p = 0;
      for (let i = 0; i < ch.length; i++) { const y = z[p]; z[p] = ch[i] + y * g; p = (p + 1) % d; out[i] += y * 0.3; } }
    for (let i = 0; i < ch.length; i++) ch[i] = ch[i] * (1 - mix) + out[i] * mix; }); }
function norm(b, peak = 0.89) { let m = 0; b.forEach((c) => c.forEach((v) => (m = Math.max(m, Math.abs(v))))); const g = peak / (m || 1); b.forEach((c) => { for (let i = 0; i < c.length; i++) c[i] *= g; }); }
function fade(b, ms = 4) { const n = Math.floor(ms / 1000 * SR); b.forEach((c) => { for (let i = 0; i < n; i++) { c[i] *= i / n; c[c.length - 1 - i] *= i / n; } }); }
function save(name, b) { norm(b); fade(b); const n = b[0].length, o = Buffer.alloc(44 + n * 4);
  o.write("RIFF", 0); o.writeUInt32LE(36 + n * 4, 4); o.write("WAVEfmt ", 8); o.writeUInt32LE(16, 16); o.writeUInt16LE(1, 20); o.writeUInt16LE(2, 22);
  o.writeUInt32LE(SR, 24); o.writeUInt32LE(SR * 4, 28); o.writeUInt16LE(4, 32); o.writeUInt16LE(16, 34); o.write("data", 36); o.writeUInt32LE(n * 4, 40);
  for (let i = 0; i < n; i++) for (let c = 0; c < 2; c++) o.writeInt16LE(Math.round(Math.max(-1, Math.min(1, b[c][i])) * 32767), 44 + i * 4 + c * 2);
  writeFileSync(`public/audio/sfx/${name}.wav`, o); console.log(name, (n / SR).toFixed(2) + "s"); }
const env = (t, a, r) => Math.min(1, t / a) * Math.exp(-Math.max(0, t - a) / r);

function whoosh(name, dur, f0, f1, dir, q) {
  const b = buf(dur), fl = new SVF(), fr = new SVF();
  for (let i = 0; i < b[0].length; i++) { const t = i / SR, u = t / dur;
    const fc = f0 * Math.pow(f1 / f0, u), a = Math.pow(Math.sin(Math.PI * Math.pow(u, 0.7)), 2);
    const pan = dir > 0 ? u : 1 - u, n = noise();
    b[0][i] = fl.bp(n, fc, q) * a * Math.cos(pan * Math.PI / 2); b[1][i] = fr.bp(noise(), fc, q) * a * Math.sin(pan * Math.PI / 2); }
  reverb(b, 0.18, 0.6); save(name, b); }
whoosh("whoosh-1", 0.9, 300, 3800, 1, 1.4);
whoosh("whoosh-2", 0.7, 5000, 400, -1, 1.1);
whoosh("whoosh-3", 1.2, 200, 2600, 1, 2.2);

function hit(name, dur, f, nz, tail) {
  const b = buf(dur), fl = new SVF();
  for (let i = 0; i < b[0].length; i++) { const t = i / SR;
    const fr = f * (0.62 + 0.38 * Math.exp(-t * 6)); const sub = Math.sin(2 * Math.PI * fr * t) * env(t, 0.003, 0.55 * tail);
    const body = Math.sin(2 * Math.PI * fr * 2.01 * t) * env(t, 0.002, 0.12);
    const n = fl.lp(noise(), 4500 * Math.exp(-t * 7) + 200) * env(t, 0.001, nz);
    const v = sub * 0.9 + body * 0.35 + n * 0.9; b[0][i] = v; b[1][i] = v; }
  reverb(b, 0.35, 1.2 * tail); save(name, b); }
hit("hit-1", 2.4, 52, 0.12, 1);
hit("hit-2", 4.0, 42, 0.25, 1.8);

function riser(name, dur, up) {
  const b = buf(dur), fl = new SVF(), fr = new SVF(); let ph = 0;
  for (let i = 0; i < b[0].length; i++) { const t = i / SR; const u = up ? t / dur : 1 - t / dur;
    const fc = 250 * Math.pow(9000 / 250, u), a = up ? Math.pow(t / dur, 2) : Math.pow(1 - t / dur, 1.6) * Math.min(1, t / 0.01);
    ph += 2 * Math.PI * (120 * Math.pow(12, u)) / SR; const tone = (Math.sin(ph) + 0.5 * Math.sin(ph * 2.003)) * 0.25;
    b[0][i] = (fl.bp(noise(), fc, 1.6) * 0.9 + tone) * a; b[1][i] = (fr.bp(noise(), fc, 1.6) * 0.9 + tone) * a; }
  reverb(b, 0.2, 0.8); save(name, b); }
riser("riser-2s", 2.0, true);
riser("downlifter", 1.6, false);

(function tick() { const b = buf(0.12), f = new SVF();
  for (let i = 0; i < b[0].length; i++) { const t = i / SR; const v = Math.sin(2 * Math.PI * 2600 * t) * env(t, 0.0005, 0.012) * 0.6 + f.bp(noise(), 5000, 2) * env(t, 0.0003, 0.004) * 0.5; b[0][i] = b[1][i] = v; }
  save("ui-tick", b); })();

(function chime() { const b = buf(2.2);
  [[880, 1], [1318.5, 0.55], [1760, 0.4], [2637, 0.18]].forEach(([f, g]) => { for (let i = 0; i < b[0].length; i++) { const t = i / SR; const v = Math.sin(2 * Math.PI * f * t) * env(t, 0.004, 0.55) * g * 0.3; b[0][i] += v; b[1][i] += v * 0.95; } });
  reverb(b, 0.3, 1.4); save("chime-soft", b); })();

(function typing() { const b = buf(1.2); let t0 = 0.02; const f = new SVF();
  while (t0 < 1.05) { const k = Math.floor(t0 * SR), amp = 0.6 + rnd() * 0.4, fc = 1500 + rnd() * 1200, pan = rnd();
    for (let j = 0; j < 0.05 * SR && k + j < b[0].length; j++) { const t = j / SR; const v = (f.bp(noise(), fc, 2.5) * env(t, 0.0003, 0.006) * 0.9 + Math.sin(2 * Math.PI * 170 * t) * env(t, 0.0005, 0.012) * 0.5) * amp;
      b[0][k + j] += v * (1 - pan * 0.6); b[1][k + j] += v * (0.4 + pan * 0.6); }
    t0 += 0.055 + rnd() * 0.07; }
  reverb(b, 0.08, 0.3); save("typing-burst", b); })();
