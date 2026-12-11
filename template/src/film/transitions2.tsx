/** Brand transitions: sheet (paper panels), dissolve (soft fog), flash (hard cut + slices), blob (colour circles), squeegee (glass wipe). */
import React from "react";
import { AbsoluteFill, random, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../theme";
import { clamp01 } from "../ease";
import { quintInOut } from "./fx/util";
import type { TransitionProps } from "./fx/transitions";

const useP = (at: number, dur: number) => {
  const f = useCurrentFrame();
  return { f, p: clamp01((f - at) / dur) };
};

export const Sheet: React.FC<TransitionProps> = ({ a, b, at, dur = 16 }) => {
  const { width: W } = useVideoConfig();
  const { p } = useP(at, dur);
  if (p >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  const panel = (delay: number, color: string, tilt: number) => {
    const q = quintInOut(clamp01((p - delay) / (1 - 2 * delay)));
    return <div style={{ position: "absolute", top: "-10%", height: "120%", width: W * 1.25, left: -W * 1.3 + q * W * 2.65, background: color, transform: `rotate(${tilt}deg)`, boxShadow: "0 0 60px rgba(0,0,0,0.25)" }} />;
  };
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {p < 0.5 ? a : b}
      {panel(0, C.mint, 4)}
      {panel(0.1, C.blue600, -3)}
    </AbsoluteFill>
  );
};

export const Dissolve: React.FC<TransitionProps> = ({ a, b, at, dur = 16 }) => {
  const { p } = useP(at, dur);
  if (p >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  const q = p * p * (3 - 2 * p);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ filter: `blur(${30 * q}px)`, transform: `scale(${1 + 0.08 * q})` }}>{a}</AbsoluteFill>
      <AbsoluteFill style={{ opacity: q, filter: `blur(${30 * (1 - q)}px)`, transform: `scale(${1.08 - 0.08 * q})` }}>{b}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Flash: React.FC<TransitionProps> = ({ a, b, at, dur = 16 }) => {
  const { height: H } = useVideoConfig();
  const { f, p } = useP(at, dur);
  if (p >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  const cut = 0.35;
  const shot = p < cut ? a : b;
  const g = Math.max(0, 1 - Math.abs(p - cut) / 0.3);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ transform: `scale(${1 + 0.12 * g})` }}>{shot}</AbsoluteFill>
      {g > 0.05 &&
        [0, 1, 2, 3].map((i) => {
          const y = random(`y${i}-${f}`) * H * 0.85;
          const h = H * (0.03 + 0.09 * random(`h${i}-${f}`));
          return (
            <AbsoluteFill key={i} style={{ clipPath: `inset(${y}px 0 ${Math.max(0, H - y - h)}px 0)`, transform: `translateX(${(random(`x${i}-${f}`) - 0.5) * 220 * g}px)` }}>
              {shot}
            </AbsoluteFill>
          );
        })}
      <AbsoluteFill style={{ background: C.mint, opacity: 0.55 * g ** 3, mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ background: "#fff", opacity: 0.5 * g ** 6 }} />
    </AbsoluteFill>
  );
};

export const Blob: React.FC<TransitionProps> = ({ a, b, at, dur = 16 }) => {
  const { width: W, height: H } = useVideoConfig();
  const { p } = useP(at, dur);
  if (p >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  const R = Math.hypot(W, H);
  const r = (d: number) => quintInOut(clamp01((p - d) / 0.7)) * R * 1.05;
  const at_ = `${W * 0.12}px ${H * 0.9}px`;
  return (
    <AbsoluteFill>
      {a}
      <AbsoluteFill style={{ background: C.mint, clipPath: `circle(${r(0)}px at ${at_})` }} />
      <AbsoluteFill style={{ background: C.blue500, clipPath: `circle(${r(0.13)}px at ${at_})` }} />
      <AbsoluteFill style={{ clipPath: `circle(${r(0.3)}px at ${at_})` }}>{b}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Squeegee: React.FC<TransitionProps> = ({ a, b, at, dur = 16 }) => {
  const { width: W, height: H } = useVideoConfig();
  const { p } = useP(at, dur);
  if (p >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  const lean = H * 0.28;
  const x = -80 + quintInOut(p) * (W + lean + 160);
  return (
    <AbsoluteFill>
      {a}
      <AbsoluteFill style={{ clipPath: `polygon(0 0, ${x}px 0, ${x - lean}px ${H}px, 0 ${H}px)` }}>{b}</AbsoluteFill>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <polygon points={`${x - 190},0 ${x},0 ${x - lean},${H} ${x - lean - 190},${H}`} fill="rgba(255,255,255,0.22)" />
        <line x1={x} y1={-10} x2={x - lean} y2={H + 10} stroke="#fff" strokeWidth={16} />
        <line x1={x + 18} y1={-10} x2={x - lean + 18} y2={H + 10} stroke={C.mint} strokeWidth={12} />
        {Array.from({ length: 14 }, (_, i) => {
          const y = random(`d${i}`) * H;
          const lx = x - (lean * y) / H;
          return <circle key={i} cx={lx + 30 + random(`e${i}`) * 90} cy={y} r={4 + random(`f${i}`) * 10} fill="#fff" opacity={0.75 * (1 - p)} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};
