import React from "react";
import { AbsoluteFill, random, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../../../theme";

export const MeshGradient: React.FC<{ colors?: string[]; speed?: number; seed?: number }> = ({
  colors,
  speed = 1,
  seed = 1,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const m = Math.max(width, height);
  const cols = colors ?? [C.blue500, C.blue700, C.mint, C.blue600, C.bg];
  const alphas = [0.55, 0.6, 0.28, 0.45, 1];
  const f = frame * speed * 0.012;

  const blobs = cols.slice(0, 4).map((c, i) => {
    const p1 = random(`${seed}-a${i}`) * 6.28;
    const p2 = random(`${seed}-b${i}`) * 6.28;
    const fx = 0.6 + random(`${seed}-c${i}`) * 0.8;
    const fy = 0.5 + random(`${seed}-d${i}`) * 0.9;
    const x = 0.5 + 0.34 * Math.sin(f * fx + p1);
    const y = 0.5 + 0.34 * Math.cos(f * fy + p2);
    const size = m * (0.7 + 0.2 * random(`${seed}-e${i}`));
    return (
      <div
        key={i}
        style={{
          position: "absolute",
          left: x * width - size / 2,
          top: y * height - size / 2,
          width: size,
          height: size,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${c} 0%, transparent 68%)`,
          opacity: alphas[i],
          mixBlendMode: "screen",
          filter: "blur(40px)",
        }}
      />
    );
  });

  return (
    <AbsoluteFill style={{ background: cols[4] ?? C.bg, overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          background: `conic-gradient(from ${frame * 0.25 * speed}deg at 50% 50%, ${C.blue600}, ${C.blue700}, ${C.mint}, ${C.blue500}, ${C.blue600})`,
          opacity: 0.25,
          filter: "blur(80px)",
          transform: "scale(1.3)",
        }}
      />
      {blobs}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 45%, rgba(5,7,13,0.7) 100%)" }} />
      <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: 0.06, mixBlendMode: "overlay" }}>
        <filter id="mg-grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves={2} seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#mg-grain)" />
      </svg>
    </AbsoluteFill>
  );
};
