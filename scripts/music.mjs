// Procedural trailer score v4 (fallback for ACE-Step). ~100 BPM, 64 s. Usage: node scripts/music.mjs [out.wav]
// Map: 0-14 sub pulse + clock ticks (tension) | 14-17.4 riser | 17.5 hit (logo) | 17.5-41 driving pulse + wide pads
// | 41-45.5 half-time breath | 45.5-49.5 build | 49.5 resolve hit | soft tail to 62 | fade 64.
import { writeFileSync } from "node:fs";
const SR = 48000, DUR = 64, N = SR * DUR, BEAT = 0.6, TAU = Math.PI * 2;
const L = new Float32Array(N), R = new Float32Array(N);
let seed = 5; const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296), noise = () => rnd() * 2 - 1;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
class SVF { constructor() { this.l = 0; this.b = 0; }
  step(x, fc, q) { const f = 2 * Math.sin(Math.PI * Math.min(fc, 12000) / SR); this.l += f * this.b; const h = x - this.l - this.b / q; this.b += f * h; return [this.l, this.b, h]; } }
const add = (t, i, l, r = l) => { if (i >= 0 && i < N) { L[i] += l; R[i] += r; } };
const hz = (m) => 440 * Math.pow(2, (m - 69) / 12);

function sub(t0, len, f, g = 0.7, pitchDrop = 0) { for (let i = 0; i < len * SR; i++) { const t = i / SR, e = Math.min(1, t / 0.01) * Math.exp(-t / (len * 0.45));
  const fr = f * (1 + pitchDrop * Math.exp(-t * 8)); const v = (Math.sin(TAU * fr * t) + 0.25 * Math.sin(TAU * fr * 2 * t) * Math.exp(-t * 6)) * e * g; add(0, Math.floor(t0 * SR) + i, v); } }
function kick(t0, g = 0.8) { let ph = 0; for (let i = 0; i < 0.35 * SR; i++) { const t = i / SR; ph += TAU * (46 + 90 * Math.exp(-t * 28)) / SR; const v = Math.sin(ph) * Math.exp(-t * 9) * g + noise() * Math.exp(-t * 90) * 0.15; add(0, Math.floor(t0 * SR) + i, v); } }
function tick(t0, g = 0.35, fc = 3800) { const f = new SVF(); for (let i = 0; i < 0.06 * SR; i++) { const t = i / SR; const v = f.step(noise(), fc, 4)[1] * Math.exp(-t * 90) * g + Math.sin(TAU * 1900 * t) * Math.exp(-t * 120) * g * 0.4; add(0, Math.floor(t0 * SR) + i, v * 0.9, v * 0.9); } }
function hat(t0, g = 0.12) { const f = new SVF(); for (let i = 0; i < 0.08 * SR; i++) { const t = i / SR; const v = f.step(noise(), 8500, 1.2)[2] * Math.exp(-t * 60) * g; add(0, Math.floor(t0 * SR) + i, v, v * 0.7); } }
function pad(t0, len, notes, g = 0.05, cut = 1400) { // detuned saws, slow swell, stereo spread
  const voices = notes.flatMap((m) => [-9, 0, 9].map((c, k) => ({ f: hz(m) * Math.pow(2, c / 1200), k }))); const fl = new SVF(), fr = new SVF();
  for (let i = 0; i < (len + 2) * SR; i++) { const t = i / SR, e = clamp(t / (len * 0.35), 0, 1) * clamp((len + 2 - t) / 2, 0, 1); let sl = 0, sr = 0;
    for (const v of voices) { const s = 2 * ((t * v.f) % 1) - 1; if (v.k === 0) { sl += s * 0.7; sr += s * 0.7; } else if (v.k === 1) sl += s; else sr += s; }
    add(0, Math.floor(t0 * SR) + i, fl.step(sl, cut * (0.6 + 0.4 * e), 0.8)[0] * g * e, fr.step(sr, cut * (0.6 + 0.4 * e), 0.8)[0] * g * e); } }
function riser(t0, len) { const fl = new SVF(), fr = new SVF(); let ph = 0; for (let i = 0; i < len * SR; i++) { const t = i / SR, u = t / len; const fc = 300 * Math.pow(10000 / 300, u);
  ph += TAU * (110 * Math.pow(16, u)) / SR; const tone = Math.sin(ph) * 0.18 + Math.sin(ph * 1.5) * 0.08;
  add(0, Math.floor(t0 * SR) + i, (fl.step(noise(), fc, 1.8)[1] * 0.8 + tone) * u * u * 0.5, (fr.step(noise(), fc, 1.8)[1] * 0.8 + tone) * u * u * 0.5); } }
function impact(t0, g = 1, tail = 3.5) { const f = new SVF(); let ph = 0; for (let i = 0; i < tail * SR; i++) { const t = i / SR; ph += TAU * (36 + 40 * Math.exp(-t * 3)) / SR;
  const v = Math.sin(ph) * Math.exp(-t / 1.3) * 0.95 + f.step(noise(), 5000 * Math.exp(-t * 4) + 150, 0.7)[0] * Math.exp(-t * 5) * 0.8 + Math.sin(TAU * 110 * t) * Math.exp(-t * 3) * 0.3;
  add(0, Math.floor(t0 * SR) + i, v * g, v * g); } }
const beat = (b) => b * BEAT;
const prog = [33, 29, 36, 31]; // A1 F1 C2 G1 (midi)  -> bass roots per bar (4 beats = 2.4 s)
const chords = [[57, 60, 64, 69], [53, 57, 60, 65], [60, 64, 67, 72], [55, 59, 62, 67]];

// ACT 1 (0-14): ticking + sub pulse + dark drone
pad(0, 14.5, [33, 40, 45], 0.07, 500);
for (let b = 0; b * BEAT < 14; b++) { tick(beat(b), b % 4 === 0 ? 0.42 : 0.22); if (b % 2 === 0) sub(beat(b), 1.0, hz(33), 0.35 + 0.2 * (b * BEAT / 14)); }
// 10-14: add heartbeat kicks creeping in
for (let b = 17; b * BEAT < 14; b += 2) kick(beat(b), 0.25 + 0.03 * (b - 17));
// RISE (14-17.4), gap, HIT at 17.5
riser(14, 3.4); for (let b = 24; b * BEAT < 17.3; b++) tick(beat(b), 0.3, 5200 + (b - 24) * 300);
impact(17.5, 1);
pad(17.5, 3, chords[0], 0.07, 2500);
// ACT 3 (20-41): driving pulse
for (let t = 20, bar = 0; t < 41 - 0.01; t += 4 * BEAT, bar++) {
  const k = bar % 4; pad(t, 4 * BEAT, chords[k], 0.045, 1800 + 150 * bar);
  for (let s = 0; s < 8; s++) { const tt = t + s * BEAT / 2; sub(tt, 0.26, hz(prog[k]), 0.5); if (s % 2 === 0) hat(tt + BEAT / 4, 0.1); hat(tt, 0.06); }
  for (let b = 0; b < 4; b++) kick(t + b * BEAT, 0.7); }
// ACT 4 (41-45.5): half-time breath
for (let t = 41, k = 0; t < 45.5; t += 2 * BEAT, k++) { kick(t, 0.5); sub(t, 1.2, hz(prog[k % 4]), 0.4); }
pad(41, 4.6, chords[2], 0.05, 1200);
// BUILD (45.5-49.5)
for (let b = 0; b < 7; b++) { const tt = 45.5 + b * BEAT; kick(tt, 0.55); sub(tt + BEAT / 2, 0.3, hz(33), 0.4); hat(tt + BEAT / 2, 0.1); }
riser(46.5, 2.9);
// RESOLVE (49.5): hit + open major chord + soft tail
impact(49.5, 0.95, 4); pad(49.5, 12, [45, 52, 57, 61, 64], 0.06, 3000);
for (let i = 0; i < 4; i++) tick(52.5 + i * 2.4, 0.08, 2600);

// master: gentle soft-clip, fade out 60-64, write 16-bit stereo
for (let i = 0; i < N; i++) { const t = i / SR, g = t > 60 ? Math.max(0, (64 - t) / 4) : 1; L[i] = Math.tanh(L[i] * 0.9) * g; R[i] = Math.tanh(R[i] * 0.9) * g; }
let pk = 0; for (let i = 0; i < N; i++) pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i])); const k = 0.89 / pk;
const o = Buffer.alloc(44 + N * 4); o.write("RIFF", 0); o.writeUInt32LE(36 + N * 4, 4); o.write("WAVEfmt ", 8); o.writeUInt32LE(16, 16); o.writeUInt16LE(1, 20); o.writeUInt16LE(2, 22);
o.writeUInt32LE(SR, 24); o.writeUInt32LE(SR * 4, 28); o.writeUInt16LE(4, 32); o.writeUInt16LE(16, 34); o.write("data", 36); o.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { o.writeInt16LE(Math.round(L[i] * k * 32767), 44 + i * 4); o.writeInt16LE(Math.round(R[i] * k * 32767), 46 + i * 4); }
(await import("node:fs")).mkdirSync("public/audio", { recursive: true });
writeFileSync(process.argv[2] || "public/audio/music.wav", o); console.log("score ok");
