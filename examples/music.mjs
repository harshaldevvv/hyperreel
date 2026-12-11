// Five original music beds for the showcase films, synthesised on the CPU (no samples, commercial-safe).
// node examples/music.mjs <tallyroom|driftwell|halo-one|zest-pop|brightside> public/audio/music.wav
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";

const SR = 48000, DUR = 20, N = SR * DUR, TAU = Math.PI * 2;
const L = new Float32Array(N), R = new Float32Array(N), sendL = new Float32Array(N), sendR = new Float32Array(N);
let seed = 11;
const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
const noise = () => rnd() * 2 - 1;
const hz = (m) => 440 * 2 ** ((m - 69) / 12);

class SVF {
  l = 0; b = 0;
  step(x, fc, q = 0.7) { const f = 2 * Math.sin(Math.PI * Math.min(fc, 11000) / SR); this.l += f * this.b; const h = x - this.l - this.b / q; this.b += f * h; return [this.l, this.b, h]; }
}
/** mix a mono voice into the stereo bus. fn(t) -> sample */
function voice(t0, len, fn, gain = 1, pan = 0, send = 0) {
  const s = Math.floor(t0 * SR), gl = gain * Math.cos((pan + 1) * Math.PI / 4), gr = gain * Math.sin((pan + 1) * Math.PI / 4);
  for (let i = 0; i < len * SR && s + i < N; i++) {
    if (s + i < 0) continue;
    const v = fn(i / SR);
    L[s + i] += v * gl; R[s + i] += v * gr;
    sendL[s + i] += v * gl * send; sendR[s + i] += v * gr * send;
  }
}
const kick = (t, g = 0.8, base = 48, decay = 9) => { let ph = 0; voice(t, 0.5, (x) => { ph += TAU * (base + 110 * Math.exp(-x * 32)) / SR; return Math.sin(ph) * Math.exp(-x * decay) + noise() * Math.exp(-x * 160) * 0.25; }, g); };
const snare = (t, g = 0.3, send = 0.25) => { const f = new SVF(); voice(t, 0.25, (x) => f.step(noise(), 2200, 1.1)[1] * Math.exp(-x * 22) + Math.sin(TAU * 190 * x) * Math.exp(-x * 38) * 0.5, g, 0, send); };
const clap = (t, g = 0.3) => { const f = new SVF(); voice(t, 0.3, (x) => f.step(noise(), 1500, 1.6)[1] * (x < 0.03 ? ((x * 100) % 1 < 0.5 ? 1 : 0.2) : Math.exp(-(x - 0.03) * 20)), g, 0.1, 0.35); };
const hat = (t, g = 0.1, pan = 0.3, d = 70) => { const f = new SVF(); voice(t, 0.15, (x) => f.step(noise(), 9500, 1.1)[2] * Math.exp(-x * d), g, pan); };
const brush = (t, g = 0.12) => { const f = new SVF(); voice(t, 0.22, (x) => f.step(noise(), 4200, 0.9)[1] * Math.min(1, x / 0.02) * Math.exp(-x * 18), g, -0.2, 0.3); };
/** Karplus-Strong string: pizzicato, guitar, ukulele */
function pluck(t, midi, g = 0.3, pan = 0, damp = 0.996, bright = 0.5, len = 1.2, send = 0.25) {
  const n = Math.max(2, Math.round(SR / hz(midi))), buf = new Float32Array(n);
  let prev = 0;
  for (let i = 0; i < n; i++) { prev = prev + (noise() - prev) * bright; buf[i] = prev; }
  let p = 0;
  voice(t, len, (x) => { const a = buf[p], b = buf[(p + 1) % n]; buf[p] = (a + b) * 0.5 * damp; p = (p + 1) % n; return a * Math.min(1, x / 0.002) * Math.min(1, (len - x) / 0.05); }, g * 1.8, pan, send);
}
const marimba = (t, m, g = 0.2, pan = 0) => voice(t, 0.9, (x) => (Math.sin(TAU * hz(m) * x) * Math.exp(-x * 6) + Math.sin(TAU * hz(m) * 3.93 * x) * Math.exp(-x * 22) * 0.35) * Math.min(1, x / 0.003), g, pan, 0.3);
const bell = (t, m, g = 0.12, pan = 0, len = 2.2) => voice(t, len, (x) => Math.sin(TAU * hz(m) * x + Math.sin(TAU * hz(m) * 3.5 * x) * 1.4 * Math.exp(-x * 5)) * Math.exp(-x * 2.6) * Math.min(1, x / 0.004), g, pan, 0.55);
/** soft felt piano */
const piano = (t, m, g = 0.2, pan = 0) => voice(t, 3.2, (x) => [1, 2, 3, 4].reduce((s, k) => s + Math.sin(TAU * hz(m) * k * 1.001 ** k * x) / k ** 2.2 * Math.exp(-x * (0.9 + k * 0.7)), 0) * Math.min(1, x / 0.018), g, pan, 0.6);
function pad(t, len, notes, g = 0.05, cut = 1100, send = 0.5, att = 0.35) {
  for (const [c, pan] of [[-8, -0.7], [0, 0], [8, 0.7]]) {
    const f = new SVF(), freqs = notes.map((m) => hz(m) * 2 ** (c / 1200));
    voice(t, len + 1.2, (x) => f.step(freqs.reduce((s, q) => s + 2 * ((x * q + c * 0.13) % 1) - 1, 0), cut * (0.75 + 0.25 * Math.sin(x * 0.7)))[0] * Math.min(1, x / (len * att)) * Math.min(1, (len + 1.2 - x) / 1.2), g, pan, send);
  }
}
const bass = (t, m, len = 0.4, g = 0.4, drive = 0.3) => { const f = new SVF(), q = hz(m); voice(t, len, (x) => { const raw = Math.sin(TAU * q * x) + f.step(2 * ((x * q) % 1) - 1, 200 + 900 * Math.exp(-x * 14), 1.2)[0] * drive; return Math.tanh(raw * 1.3) * Math.min(1, x / 0.006) * Math.min(1, (len - x) / 0.04); }, g); };
const stab = (t, notes, g = 0.08, len = 0.22) => notes.forEach((m, i) => { const f = new SVF(), q = hz(m); voice(t, len, (x) => f.step(2 * ((x * q) % 1) - 1 + 2 * ((x * q * 1.006) % 1) - 1, 700 + 4200 * Math.exp(-x * 11), 1.4)[0] * Math.min(1, x / 0.008) * Math.min(1, (len - x) / 0.06), g, (i - 1) * 0.35, 0.2); });
const riser = (t, len, g = 0.2) => { const f = new SVF(); voice(t, len, (x) => f.step(noise(), 300 * 30 ** (x / len), 1.8)[1] * (x / len) ** 2, g, 0, 0.3); };
const boom = (t, g = 0.7) => { let ph = 0; const f = new SVF(); voice(t, 2.5, (x) => { ph += TAU * (34 + 50 * Math.exp(-x * 4)) / SR; return Math.sin(ph) * Math.exp(-x * 1.6) + f.step(noise(), 3000 * Math.exp(-x * 5) + 120)[0] * Math.exp(-x * 5) * 0.6; }, g, 0, 0.2); };

const TRACKS = {
  tallyroom: { bpm: 104, wet: 0.5, play(b) {
    const chords = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]];
    const roots = [36, 45, 41, 43];
    const tune = [[79, 0], [76, 1.5], [77, 2], [79, 3], [81, 4], [76, 5.5], [72, 6], [74, 7]];
    for (let bar = 0; bar * 4 * b < DUR; bar++) {
      const t = bar * 4 * b, k = bar % 4;
      [0, 1, 2, 3, 2, 1, 3, 2].forEach((n, i) => pluck(t + i * b / 2, chords[k][n], i % 2 ? 0.1 : 0.15, i % 2 ? 0.45 : -0.45, 0.985, 0.55, 0.5));
      bass(t, roots[k], b * 0.9, 0.3, 0.15); bass(t + 2 * b, roots[k] + 7, b * 0.9, 0.24, 0.15); bass(t + 3.5 * b, roots[k] + (k === 3 ? 4 : 2), b * 0.45, 0.18, 0.15);
      if (bar >= 1) { for (let i = 0; i < 4; i++) { if (i % 2) brush(t + i * b, 0.2); else kick(t + i * b, 0.35, 55, 14); hat(t + (i + 0.66) * b, 0.04); } }
      if (bar >= 1) tune.filter(([, at]) => (bar % 2 === 1 ? at < 4 : at >= 4)).forEach(([m, at]) => marimba(t + (at % 4) * b, m, 0.17, 0.15));
    }
  } },
  driftwell: { bpm: 60, wet: 0.9, play(b) {
    const chords = [[53, 57, 60, 64], [57, 60, 64, 67], [50, 53, 57, 60], [48, 52, 55, 59]];
    chords.concat(chords).forEach((c, i) => { const t = i * 3.6; if (t >= DUR) return; pad(t, 3.6, c, 0.028, 750, 0.7, 0.45); voice(t, 4.4, (x) => Math.sin(TAU * hz(c[0] - 12) * x) * Math.min(1, x / 1) * Math.min(1, (4.4 - x) / 1.4), 0.13); });
    [[0.4, 76], [1.6, 72], [2.7, 69], [4.1, 79], [5.4, 76], [6.5, 72], [7.9, 77], [9.0, 74], [10.2, 69], [11.5, 76], [12.7, 79], [13.7, 84], [15.2, 76], [16.4, 72]].forEach(([t, m], i) => piano(t, m, 0.12, i % 2 ? 0.35 : -0.35));
    const f = new SVF(); voice(0, DUR, (x) => f.step(noise(), 380 + 260 * Math.sin(x * 1.1), 0.8)[0] * (0.55 + 0.45 * Math.sin(x * 0.85)), 0.055, 0, 0.3); // distant surf
  } },
  "halo-one": { bpm: 100, wet: 0.35, play(b) {
    const roots = [33, 33, 29, 31];
    pad(0, 3.5, [45, 52, 57], 0.03, 500);
    riser(0.4, 1.4, 0.16);
    const drop = 1.87; // lands on the first cut
    boom(drop, 0.6);
    for (let bar = 0; drop + bar * 4 * b < DUR; bar++) {
      const t = drop + bar * 4 * b, k = bar % 4;
      [0, 1.75, 2.5].forEach((x) => kick(t + x * b, 0.75, 42, 7));
      snare(t + b, 0.28); snare(t + 3 * b, 0.32);
      for (let i = 0; i < 16; i++) hat(t + i * b / 4, i % 4 === 2 ? 0.09 : 0.035, i % 2 ? 0.5 : -0.5, 110);
      bass(t, roots[k], b * 1.6, 0.42, 0.55); bass(t + 1.75 * b, roots[k], b * 0.6, 0.36, 0.55); bass(t + 2.5 * b, roots[k] + 12, b * 0.35, 0.22, 0.8); bass(t + 3 * b, roots[k], b * 0.9, 0.36, 0.55);
      for (let i = 0; i < 8; i++) { const f = new SVF(), q = hz(roots[k] + [24, 31, 36, 31, 27, 31, 36, 39][i]); voice(t + i * b / 2, 0.2, (x) => f.step(2 * ((x * q) % 1) - 1, 500 + 250 * bar + 1800 * Math.exp(-x * 25), 2.4)[0] * Math.exp(-x * 14), 0.1, i % 2 ? 0.6 : -0.6, 0.4); }
      pad(t, 4 * b, [roots[k] + 24, roots[k] + 31, roots[k] + 36], 0.014, 900 + 200 * bar);
    }
  } },
  "zest-pop": { bpm: 118, wet: 0.25, play(b) {
    const chords = [[64, 68, 71], [64, 68, 71], [69, 73, 76], [66, 71, 74]];
    const roots = [40, 40, 45, 38];
    for (let bar = 0; bar * 4 * b < DUR; bar++) {
      const t = bar * 4 * b, k = bar % 4;
      for (let i = 0; i < 4; i++) { kick(t + i * b, 0.7, 52, 11); hat(t + (i + 0.5) * b, 0.13, 0.4, 45); hat(t + (i + 0.25) * b, 0.045, -0.4); hat(t + (i + 0.75) * b, 0.045, -0.4); }
      clap(t + b, 0.4); clap(t + 3 * b, 0.4);
      [[0, 0, 0.35], [0.75, 12, 0.18], [1.5, 0, 0.25], [2.25, 10, 0.18], [2.75, 12, 0.18], [3.25, 7, 0.22], [3.75, 3, 0.18]].forEach(([x, up, len]) => bass(t + x * b, roots[k] + up, len * b * 1.6, 0.36, 0.9));
      [0.5, 1.75, 2.5].forEach((x) => stab(t + x * b, chords[k], 0.07, 0.17));
      if (k % 2) stab(t + 3.5 * b, chords[k].map((m) => m + 12), 0.055, 0.3);
      [[0, 88], [0.5, 83], [1, 85], [2, 88], [2.5, 90]].forEach(([x, m]) => bar % 2 === 0 && marimba(t + x * b, m - 12, 0.14, 0.3));
    }
  } },
  brightside: { bpm: 96, wet: 0.4, play(b) {
    const chords = [[55, 59, 62, 67, 71], [50, 57, 62, 66, 69], [52, 55, 59, 64, 67], [48, 55, 60, 64, 67]];
    const roots = [43, 38, 40, 36];
    const tune = [[83, 0], [86, 0.5], [83, 1], [79, 2], [81, 3], [78, 4], [81, 5], [83, 6], [79, 6.5]];
    const strum = (t, c, g, up) => (up ? [...c].reverse() : c).forEach((m, i) => pluck(t + i * 0.012, m, g, -0.35 + i * 0.05, 0.994, 0.65, 0.7, 0.2));
    for (let bar = 0; bar * 4 * b < DUR; bar++) {
      const t = bar * 4 * b, k = bar % 4;
      [[0, 0.09, false], [1, 0.07, false], [1.5, 0.045, true], [2.5, 0.045, true], [3, 0.075, false], [3.5, 0.045, true]].forEach(([x, g, up]) => strum(t + x * b, chords[k], g, up));
      bass(t, roots[k], b * 1.4, 0.26, 0.12); bass(t + 2 * b, roots[k] + 7, b * 1.2, 0.2, 0.12);
      kick(t, 0.4, 55, 13); kick(t + 2 * b, 0.35, 55, 13);
      if (bar >= 1) { clap(t + b, 0.2); clap(t + 3 * b, 0.22); for (let i = 0; i < 8; i++) hat(t + i * b / 2, 0.028, 0.5); }
      tune.filter(([, at]) => (bar % 2 === 0 ? at < 4 : at >= 4)).forEach(([m, at]) => bell(t + (at % 4) * b, m, 0.065, 0.35, 1.1));
    }
  } },
};

const name = process.argv[2], out = process.argv[3] ?? "public/audio/music.wav";
const track = TRACKS[name];
if (!track) { console.error("tracks: " + Object.keys(TRACKS).join(", ")); process.exit(1); }
track.play(60 / track.bpm);

// reverb: 4 feedback combs per side
for (const [send, dry, delays] of [[sendL, L, [1557, 1617, 1491, 1422]], [sendR, R, [1580, 1640, 1510, 1450]]]) {
  for (const d0 of delays) {
    const d = d0 * 2, z = new Float32Array(d), g = 0.001 ** (d / SR / (1 + track.wet * 2));
    let p = 0, lp = 0;
    for (let i = 0; i < N; i++) { const y = z[p]; lp += (y - lp) * 0.45; z[p] = send[i] + lp * g; p = (p + 1) % d; dry[i] += y * 0.22 * track.wet; }
  }
}
let peak = 0;
for (let i = 0; i < N; i++) { const fade = Math.min(1, i / (SR * 0.02), (N - i) / (SR * 1.5)); L[i] = Math.tanh(L[i] * 1.1) * fade; R[i] = Math.tanh(R[i] * 1.1) * fade; peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i])); }
const o = Buffer.alloc(44 + N * 4), k = 0.89 / peak;
o.write("RIFF", 0); o.writeUInt32LE(36 + N * 4, 4); o.write("WAVEfmt ", 8); o.writeUInt32LE(16, 16); o.writeUInt16LE(1, 20); o.writeUInt16LE(2, 22);
o.writeUInt32LE(SR, 24); o.writeUInt32LE(SR * 4, 28); o.writeUInt16LE(4, 32); o.writeUInt16LE(16, 34); o.write("data", 36); o.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { o.writeInt16LE(Math.round(L[i] * k * 32767), 44 + i * 4); o.writeInt16LE(Math.round(R[i] * k * 32767), 46 + i * 4); }
mkdirSync(dirname(out), { recursive: true });
writeFileSync(out, o);
console.log("music", name, out);
