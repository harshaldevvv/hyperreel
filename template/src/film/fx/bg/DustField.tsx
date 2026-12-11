import React from "react";
import { AbsoluteFill, random, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../../../theme";

export const DustField: React.FC<{ count?: number; color?: string; depth?: number; seed?: number }> = ({
  count = 90,
  color = C.blue400,
  depth = 0.5,
  seed = 1,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const groups: React.ReactNode[][] = [[], [], []];
  for (let i = 0; i < count; i++) {
    const s = `${seed}-${i}`;
    const d = random(`${s}-d`); // 0 far .. 1 near
    const base = 2 + random(`${s}-s`) * 8;
    const defocus = Math.abs(d - depth);
    const lvl = defocus < 0.15 ? 0 : defocus < 0.35 ? 1 : 2;
    const r = (base * (1 + defocus * 1.2)) / 2;
    const par = 0.3 + d * 1.2;
    const speed = 0.35 * par;
    const x0 = random(`${s}-x`) * width;
    const y0 = random(`${s}-y`) * height;
    const pad = 40;
    const w = width + pad * 2;
    const h = height + pad * 2;
    const x = ((((x0 + frame * speed * 0.5) % w) + w) % w) - pad;
    const y = ((((y0 - frame * speed) % h) + h) % h) - pad;
    const tw = 0.55 + 0.45 * Math.sin(frame * (0.03 + random(`${s}-t`) * 0.05) + random(`${s}-p`) * 6.28);
    const fill = random(`${s}-c`) < 0.25 ? "#FFFFFF" : color;
    groups[lvl].push(<circle key={i} cx={x} cy={y} r={r} fill={fill} opacity={(0.18 + 0.45 * (1 - defocus)) * tw} />);
  }
  const blurs = [0, 2.5, 6];
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        {groups.map((g, k) => (
          <g key={k} style={{ filter: blurs[k] ? `blur(${blurs[k]}px)` : undefined }}>
            {g}
          </g>
        ))}
      </svg>
    </AbsoluteFill>
  );
};
