import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";

export const FilmLook: React.FC<{ grain?: number; vignette?: number; chroma?: number }> = ({
  grain = 0.07,
  vignette = 0.45,
  chroma = 0.06,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: grain, mixBlendMode: "overlay" }}>
        <filter id="fl-grain" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency={0.9} numOctaves={2} seed={frame % 8} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#fl-grain)" />
      </svg>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,${vignette}) 100%)` }} />
      <AbsoluteFill
        style={{
          mixBlendMode: "screen",
          background: `linear-gradient(90deg, rgba(255,70,60,${chroma}) 0%, transparent 6%, transparent 94%, rgba(60,220,255,${chroma}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
