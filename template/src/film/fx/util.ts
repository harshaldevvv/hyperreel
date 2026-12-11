import { Easing, useCurrentFrame, useVideoConfig } from "remotion";
import { clamp01 } from "../../ease";

export const expoOut = Easing.bezier(0.16, 1, 0.3, 1);
export const expoIn = Easing.bezier(0.7, 0, 0.84, 0);
export const quintInOut = Easing.bezier(0.83, 0, 0.17, 1);
export const quintOut = Easing.bezier(0.22, 1, 0.36, 1);
/** slight overshoot, use sparingly */
export const backOut = Easing.bezier(0.34, 1.4, 0.64, 1);

/** 0..1 eased progress of frame f over [a, a+len] */
export const ramp = (f: number, a: number, len: number, e: (t: number) => number = expoOut) =>
  e(clamp01((f - a) / Math.max(1, len)));

export const ENTER = 22;
export const EXIT = 16;

export type FxTextProps = {
  lines: string[];
  /** lines used in 9:16; falls back to lines */
  vLines?: string[];
  /** word that gets `accent` colour (punctuation ignored) */
  accentWord?: string;
  accent?: string;
  color?: string;
  /** font px override; default auto-fit */
  size?: number;
  /** local frame where entry begins (default 0) */
  start?: number;
  /** total frames the text lives, exit finishes at dur */
  dur: number;
};

export const stripPunct = (w: string) => w.replace(/[.,!?;:…—\-"'”’]+$/u, "");

/** layout info + auto-fit font size for lines */
export const useFit = (lines: string[], sizeOverride?: number, maxFont = 170) => {
  const { width, height } = useVideoConfig();
  const vertical = height > width;
  const longest = Math.max(1, ...lines.map((l) => l.length));
  const wf = (width * 0.86) / (longest * 0.56);
  const hf = (height * 0.7) / Math.max(1, lines.length * 1.12);
  const size = sizeOverride ?? Math.min(vertical ? maxFont * 0.9 : maxFont, wf, hf);
  return { width, height, vertical, size };
};

export const useLocalFrame = (start = 0) => useCurrentFrame() - start;

export const pickLines = (p: { lines: string[]; vLines?: string[] }, vertical: boolean) =>
  vertical ? (p.vLines ?? p.lines) : p.lines;
