import type React from "react";
import { AbsoluteFill, interpolateColors, useCurrentFrame } from "remotion";
import { C, FONT } from "../../theme";
import type { FxTextProps } from "./util";
import { ENTER, EXIT, expoIn, expoOut, ramp, stripPunct, useFit } from "./util";

export type T7Props = Omit<FxTextProps, "vLines"> & {
  highlightColor?: string;
  /** frames between one item's highlight and the next (default 14) */
  interval?: number;
  fontScale?: number;
};

const ROW_EM = 1.4;

export const T7ListSweep: React.FC<T7Props> = (props) => {
  const { lines, dur, start = 0, accent = C.mint, color = C.text, accentWord } = props;
  const { highlightColor = C.blue500, interval = 14, fontScale = 1 } = props;
  const frame = useCurrentFrame();
  const fit = useFit(lines, props.size);
  const { width, height } = fit;
  const n = Math.max(1, lines.length);
  const longest = Math.max(1, ...lines.map((l) => l.length));
  const size =
    props.size ??
    Math.min(
      fit.size * fontScale,
      (width * 0.9) / (longest * 0.56 + 0.9),
      (height * 0.9) / (n * ROW_EM),
    );
  const accentTarget = accentWord ? stripPunct(accentWord) : "";

  const sweepAt = (i: number) => start + ENTER + i * interval;
  const exitStart = dur - EXIT;
  const slideStep = n > 1 ? Math.min(3, 6 / (n - 1)) : 0;

  return (
    <AbsoluteFill
      style={{
        fontFamily: FONT,
        alignItems: "center",
        justifyContent: "center",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: "0.06em",
          fontSize: size,
          fontWeight: 800,
          letterSpacing: "-0.035em",
          lineHeight: 1.05,
          whiteSpace: "nowrap",
        }}
      >
        {lines.map((line, i) => {
          const last = i === n - 1;
          const hlIn = ramp(frame, sweepAt(i), 12, expoOut);
          const barIn = ramp(frame, sweepAt(i) + 3, 12, expoOut);
          const passed = last ? 0 : ramp(frame, sweepAt(i + 1), 8, expoOut);
          const gOut = ramp(frame, exitStart, 8, expoIn);
          const hlOut = Math.max(passed, gOut);
          const rect = hlIn * (1 - hlOut);
          const bar = barIn * (1 - hlOut);
          const mixW = rect;
          const dim = 1 - 0.55 * passed;

          const enter = ramp(frame, start + i * 6, ENTER, expoOut);
          const leave = ramp(frame, exitStart + 4 + (n - 1 - i) * slideStep, 6, expoIn);
          const y = (1 - enter + leave) * 115;
          const origin = hlOut > 0 ? "right" : "left";

          return (
            <div key={i} style={{ position: "relative", display: "inline-block", padding: "0.02em 0.4em" }}>
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  borderRadius: "0.22em",
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    position: "absolute",
                    inset: 0,
                    background: highlightColor,
                    opacity: 0.9,
                    transform: `scaleX(${rect.toFixed(4)})`,
                    transformOrigin: origin,
                  }}
                />
                <div
                  style={{
                    position: "absolute",
                    left: 0,
                    right: 0,
                    bottom: 0,
                    height: 4,
                    background: accent,
                    transform: `scaleX(${bar.toFixed(4)})`,
                    transformOrigin: origin,
                  }}
                />
              </div>
              <div style={{ position: "relative", overflow: "hidden", padding: "0.08em 0.03em 0.16em", opacity: dim }}>
                <div style={{ transform: `translateY(${y.toFixed(2)}%)`, willChange: "transform" }}>
                  {line
                    .trim()
                    .split(/\s+/)
                    .map((w, k) => {
                      const base = accentTarget && stripPunct(w) === accentTarget ? accent : color;
                      return (
                        <span key={k} style={{ color: interpolateColors(mixW, [0, 1], [base, "#ffffff"]) }}>
                          {k > 0 ? " " : ""}
                          {w}
                        </span>
                      );
                    })}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
