import type React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { clamp01 } from "../../ease";
import { C, FONT } from "../../theme";
import type { FxTextProps } from "./util";
import { ENTER, EXIT, expoIn, expoOut, pickLines, ramp, stripPunct, useFit } from "./util";

export type T5Props = FxTextProps & {
  /** where the lines meet, 0..1 of the screen width (default 0.5 = centred) */
  split?: number;
};

export const T5SplitSlide: React.FC<T5Props> = (props) => {
  const { dur, start = 0, accent = C.mint, color = C.text, accentWord, split = 0.5 } = props;
  const frame = useCurrentFrame();
  const probe = useFit(props.lines, props.size);
  const lines = pickLines(props, probe.vertical);
  const { width, height, size } = useFit(lines, props.size);
  const n = Math.max(1, lines.length);

  const lh = size * 1.05;
  const gap = size * 0.15;
  const blockH = n * lh + (n - 1) * gap;
  const top = (height - blockH) / 2;
  const longest = Math.max(1, ...lines.map((l) => l.length));
  const hairW = Math.min(width * 0.8, longest * size * 0.52);
  const accentTarget = accentWord ? stripPunct(accentWord) : "";

  const exitStep = Math.min(2, (EXIT - 6) / Math.max(1, n - 1));

  /** 0 = settled; +-1 = fully off-screen on the line's own side */
  const offset = (f: number, i: number) => {
    const inE = ramp(f, start + i * 3, ENTER, expoOut);
    const outE = ramp(f, dur - EXIT + i * exitStep, EXIT - (n - 1) * exitStep, expoIn);
    return (1 - inE) + outE;
  };

  const exitHair = (i: number) => ramp(frame, dur - EXIT + i * 1.5, 9, expoIn);

  return (
    <AbsoluteFill style={{ overflow: "hidden", fontFamily: FONT }}>
      {lines.map((line, i) => {
        const side = i % 2 === 0 ? -1 : 1;
        const o = offset(frame, i);
        const speed = Math.abs(o - offset(frame - 1, i)) * width;
        const move = clamp01(speed / (width * 0.1));
        const blur = Math.min(26, speed * 0.05);
        const x = side * o * width + (split - 0.5) * width;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: top + i * (lh + gap),
              height: lh,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              whiteSpace: "nowrap",
              fontWeight: 800,
              fontSize: size,
              letterSpacing: "-0.035em",
              lineHeight: 1.05,
              color,
              transform: `translateX(${x.toFixed(2)}px) scaleX(${(1 + 0.15 * move).toFixed(4)})`,
              filter: `blur(${blur.toFixed(2)}px)`,
              willChange: "transform, filter",
            }}
          >
            {line
              .trim()
              .split(/\s+/)
              .map((w, k) => (
                <span key={k} style={{ color: accentTarget && stripPunct(w) === accentTarget ? accent : color }}>
                  {k > 0 ? "\u00A0" : ""}
                  {w}
                </span>
              ))}
          </div>
        );
      })}
      {lines.slice(1).map((_, i) => {
        const grow = ramp(frame, start + 8 + i * 3, ENTER, expoOut) * (1 - exitHair(i));
        return (
          <div
            key={`h${i}`}
            style={{
              position: "absolute",
              left: width * split - hairW / 2,
              top: top + (i + 1) * lh + i * gap + gap / 2 - 1,
              width: hairW,
              height: 2,
              borderRadius: 1,
              background: accent,
              transform: `scaleX(${grow.toFixed(4)})`,
              transformOrigin: "center",
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};
