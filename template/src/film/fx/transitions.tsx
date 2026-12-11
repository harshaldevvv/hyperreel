import { useId, useMemo } from "react";
import type { CSSProperties, FC, ReactNode } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { getLength, getPointAtLength } from "@remotion/paths";
import { C } from "../../theme";
import { clamp01 } from "../../ease";
import { expoIn, expoOut, quintInOut, ramp } from "./util";

export type TransitionProps = { a: ReactNode; b: ReactNode; at: number; dur?: number };
export type TransitionKind = "whip" | "push" | "iris" | "leak" | "path";
type Rect = { x: number; y: number; w: number; h: number };

const DUR = 18;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const useUid = (prefix: string) => prefix + useId().replace(/[^a-zA-Z0-9]/g, "");

/** local frame, raw 0..1 progress of the transition and whether it has started / finished */
const useTrans = (at: number, dur: number) => {
  const f = useCurrentFrame();
  return { f, p: clamp01((f - at) / Math.max(1, dur)), started: f >= at, done: f >= at + dur };
};

const Layer: FC<{ children: ReactNode; style?: CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill style={style}>{children}</AbsoluteFill>
);

/** numerical slope of an easing curve at t */
const slope = (e: (t: number) => number, t: number) => {
  const lo = Math.max(0, t - 0.01), hi = Math.min(1, t + 0.01);
  return (e(hi) - e(lo)) / (hi - lo);
};
const PEAK = Math.max(...Array.from({ length: 41 }, (_, i) => slope(quintInOut, i / 40)));

/* ---------------------------------------------------------------- WhipPan */

export const WhipPan: FC<TransitionProps & { direction?: "left" | "right" | "up" | "down" }> = ({
  a, b, at, dur = DUR, direction = "left",
}) => {
  const { width, height } = useVideoConfig();
  const { p, started, done } = useTrans(at, dur);
  const id = useUid("whip");
  if (!started) return <Layer>{a}</Layer>;
  if (done) return <Layer>{b}</Layer>;
  const horiz = direction === "left" || direction === "right";
  const sign = direction === "left" || direction === "up" ? -1 : 1;
  const size = horiz ? width : height;
  const q = quintInOut(p);
  const v = clamp01(slope(quintInOut, p) / PEAK);
  const offA = sign * q * size;
  const offB = offA - sign * size;
  const sd = 90 * v;
  const style = (o: number): CSSProperties => ({
    transform: `${horiz ? `translate(${o}px, 0)` : `translate(0, ${o}px)`} scale(${1 + 0.08 * v})`,
    filter: `url(#${id}) brightness(${1 + 0.15 * v})`,
  });
  return (
    <AbsoluteFill>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <defs>
          <filter id={id} x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
            <feGaussianBlur stdDeviation={horiz ? `${sd} 0` : `0 ${sd}`} />
          </filter>
        </defs>
      </svg>
      <Layer style={style(offA)}>{a}</Layer>
      <Layer style={style(offB)}>{b}</Layer>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------ PushThrough */

const SWAP = 0.6;

export const PushThrough: FC<TransitionProps & { rect: Rect; rectB?: Rect }> = ({
  a, b, at, dur = DUR, rect, rectB,
}) => {
  const { width: W, height: H } = useVideoConfig();
  const { f, p, started, done } = useTrans(at, dur);
  if (!started) return <Layer>{a}</Layer>;
  if (done) return <Layer>{b}</Layer>;
  const swapF = at + dur * SWAP;
  const cx = rect.x + rect.w / 2, cy = rect.y + rect.h / 2;
  const full = Math.max(W / rect.w, H / rect.h);
  const flash = 0.5 * Math.exp(-(((p - SWAP) / 0.14) ** 2));
  let shot: ReactNode;
  if (f < swapF) {
    const k = ramp(f, at, dur * SWAP, expoIn);
    shot = (
      <Layer
        style={{
          transformOrigin: `${cx}px ${cy}px`,
          transform: `translate(${(W / 2 - cx) * k}px, ${(H / 2 - cy) * k}px) scale(${full ** k})`,
          filter: `blur(${28 * k ** 1.5}px)`,
        }}
      >
        {a}
      </Layer>
    );
  } else {
    const k = ramp(f, swapF, dur * (1 - SWAP), expoOut);
    const o = rectB ? { x: rectB.x + rectB.w / 2, y: rectB.y + rectB.h / 2 } : { x: W / 2, y: H / 2 };
    shot = (
      <Layer
        style={{
          transformOrigin: `${o.x}px ${o.y}px`,
          transform: `scale(${lerp(0.92, 1, k)})`,
          filter: `blur(${24 * (1 - k)}px)`,
        }}
      >
        {b}
      </Layer>
    );
  }
  return (
    <AbsoluteFill>
      {shot}
      <AbsoluteFill
        style={{
          opacity: flash,
          mixBlendMode: "screen",
          background: `radial-gradient(circle at 50% 50%, #fff 0%, ${C.blue400} 38%, rgba(124,144,255,0) 78%)`,
        }}
      />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------- IrisCircle */

export const IrisCircle: FC<TransitionProps & { cx?: number; cy?: number; color?: string }> = ({
  a, b, at, dur = DUR, cx, cy, color = C.mint,
}) => {
  const { width: W, height: H } = useVideoConfig();
  const { p, started, done } = useTrans(at, dur);
  if (!started) return <Layer>{a}</Layer>;
  if (done) return <Layer>{b}</Layer>;
  const x = cx ?? W / 2, y = cy ?? H / 2;
  const q = quintInOut(p);
  const r = q * Math.hypot(W, H);
  const ringOpacity = Math.min(1, p * 12) * (1 - clamp01((p - 0.7) / 0.3));
  return (
    <AbsoluteFill>
      <Layer
        style={{
          transformOrigin: `${x}px ${y}px`,
          transform: `scale(${1 + 0.06 * q})`,
          filter: `brightness(${1 - 0.45 * q})`,
        }}
      >
        {a}
      </Layer>
      <Layer style={{ clipPath: `circle(${r}px at ${x}px ${y}px)` }}>{b}</Layer>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: ringOpacity }}>
        <circle cx={x} cy={y} r={r} fill="none" stroke={color} strokeWidth={10} opacity={0.3} style={{ filter: "blur(8px)" }} />
        <circle
          cx={x} cy={y} r={r} fill="none" stroke={color} strokeWidth={2}
          style={{ filter: `drop-shadow(0 0 6px ${color}) drop-shadow(0 0 18px ${color})` }}
        />
      </svg>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------- LightLeak */

const LEAKS = {
  warm: [
    { c: "#FF7A1A", s: 1, z: 0.9, l: -0.14 },
    { c: "#FF3D8B", s: 0.85, z: 0.8, l: 0.14 },
    { c: "#FFF1DC", s: 1.2, z: 0.55, l: 0 },
  ],
  cool: [
    { c: "#3A6BFF", s: 1, z: 0.9, l: -0.14 },
    { c: "#27D8FF", s: 0.85, z: 0.8, l: 0.14 },
    { c: "#EAF6FF", s: 1.2, z: 0.55, l: 0 },
  ],
};

export const LightLeak: FC<TransitionProps & { warm?: boolean }> = ({ a, b, at, dur = DUR, warm = false }) => {
  const { width: W, height: H } = useVideoConfig();
  const { f, p, started, done } = useTrans(at, dur);
  if (!started) return <Layer>{a}</Layer>;
  if (done) return <Layer>{b}</Layer>;
  const M = Math.max(W, H);
  const bump = Math.sin(Math.PI * p) ** 1.6;
  const showA = f < at + dur / 2;
  const scale = showA ? 1 + 0.05 * p : 1.05 - 0.05 * p;
  return (
    <AbsoluteFill>
      <Layer style={{ transform: `scale(${scale})` }}>{showA ? a : b}</Layer>
      {LEAKS[warm ? "warm" : "cool"].map((k, i) => {
        const u = p ** k.s;
        const size = k.z * M;
        const x = lerp(-0.25, 1.25, u) * W + k.l * M * 0.7;
        const y = lerp(1.15, -0.15, u) * H + k.l * M * 0.7;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x - size / 2,
              top: y - size / 2,
              width: size,
              height: size,
              background: `radial-gradient(circle, ${k.c} 0%, rgba(255,255,255,0) 68%)`,
              filter: "blur(40px)",
              mixBlendMode: "screen",
              opacity: bump,
            }}
          />
        );
      })}
      <AbsoluteFill style={{ background: "#fff", mixBlendMode: "screen", opacity: 0.6 * bump ** 4 }} />
    </AbsoluteFill>
  );
};

/* --------------------------------------------------------------- PathWipe */

// default S-curves in 1920x1080 (horizontal) / 1080x1920 (vertical, top to bottom)
const D_H = "M -1250 540 C -900 120, -500 1000, -50 560 S 650 120, 1100 540";
const D_V = "M 540 -1250 C 120 -900, 1000 -500, 560 -50 S 120 650, 540 1250";

export const PathWipe: FC<TransitionProps & { d?: string; stroke?: string }> = ({
  a, b, at, dur = DUR, d, stroke = C.mint,
}) => {
  const { width: W, height: H } = useVideoConfig();
  const { p, started, done } = useTrans(at, dur);
  const uid = useUid("pw");
  const vertical = H > W;
  const path = d ?? (vertical ? D_V : D_H);
  const len = useMemo(() => getLength(path), [path]);
  if (!started) return <Layer>{a}</Layer>;
  if (done) return <Layer>{b}</Layer>;
  const vw = d || !vertical ? 1920 : 1080, vh = d || !vertical ? 1080 : 1920;
  const sc = Math.max(W / vw, H / vh);
  const tf = `translate(${(W - vw * sc) / 2} ${(H - vh * sc) / 2}) scale(${sc})`;
  const q = quintInOut(p);
  const head = getPointAtLength(path, len * q);
  const dash = { fill: "none", strokeLinecap: "round" as const, strokeDasharray: `${len} ${len}`, strokeDashoffset: len * (1 - q) };
  const lineOpacity = Math.min(1, p * 10) * (1 - clamp01((p - 0.8) / 0.2));
  const region = { filterUnits: "userSpaceOnUse" as const, x: -W, y: -H, width: 3 * W, height: 3 * H };
  return (
    <AbsoluteFill>
      <Layer>{a}</Layer>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <filter id={`${uid}s`} {...region}>
            <feGaussianBlur stdDeviation={8} />
          </filter>
          <filter id={`${uid}g`} {...region}>
            <feGaussianBlur stdDeviation={6} result="b" />
            <feMerge>
              <feMergeNode in="b" />
              <feMergeNode in="b" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          <mask id={`${uid}m`} maskUnits="userSpaceOnUse" x={0} y={0} width={W} height={H}>
            <g filter={`url(#${uid}s)`}>
              <g transform={tf}>
                <path d={path} stroke="#fff" strokeWidth={2400} {...dash} />
              </g>
            </g>
          </mask>
        </defs>
        <g mask={`url(#${uid}m)`}>
          <foreignObject x={0} y={0} width={W} height={H}>
            <div style={{ position: "relative", width: W, height: H }}>
              <Layer>{b}</Layer>
            </div>
          </foreignObject>
        </g>
        <g filter={`url(#${uid}g)`} opacity={lineOpacity}>
          <g transform={tf}>
            <path d={path} stroke={stroke} strokeWidth={6} {...dash} />
            <circle cx={head?.x ?? 0} cy={head?.y ?? 0} r={11} fill="#fff" />
          </g>
        </g>
      </svg>
    </AbsoluteFill>
  );
};
