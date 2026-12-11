import type React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT } from "../../theme";
import { ENTER, EXIT, expoIn, expoOut, pickLines, ramp, stripPunct, useFit } from "./util";
import type { FxTextProps } from "./util";

// mask padding so descenders / overshoot never clip (outer margin cancels inner padding => layout unchanged)
const PADT = 0.1;
const PADB = 0.2;
const PADX = 0.06;

/** Per-word mask slide-up with motion blur, skew settle, and a mirrored slide-up exit. */
export const T1MaskSlide: React.FC<FxTextProps & { stagger?: number }> = (props) => {
  const { dur, start = 0, stagger = 4, accentWord, accent = C.mint, color = C.text } = props;
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const lines = pickLines(props, height > width);
  const { size } = useFit(lines, props.size);

  const rows = lines.map((l) => l.trim().split(/\s+/).filter(Boolean));
  const total = rows.reduce((n, r) => n + r.length, 0);
  // exit keeps the same order, but compresses the stagger so the last word still lands inside EXIT frames
  const exitStag = total > 1 ? Math.min(stagger, (EXIT - 8) / (total - 1)) : 0;
  const exitLen = EXIT - exitStag * (total - 1);
  const target = accentWord ? stripPunct(accentWord) : "";

  let counter = 0;
  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        fontFamily: FONT,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          fontWeight: 800,
          fontSize: size,
          letterSpacing: "-0.035em",
          lineHeight: 1.02,
          maxWidth: width * 0.94,
        }}
      >
        {rows.map((words, li) => (
          <div
            key={li}
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent: "center",
              columnGap: "0.25em",
            }}
          >
            {words.map((word, wi) => {
              const i = counter++;
              const p = ramp(frame, start + i * stagger, ENTER, expoOut);
              const x = ramp(frame, dur - EXIT + i * exitStag, exitLen, expoIn);
              const rem = 1 - p + x; // remaining travel (in / out), drives blur + settle
              const y = (1 - p) * 110 - x * 110;
              const blur = Math.min(18, rem * size * 0.09);
              const skew = rem * 6;
              const scale = 1 - rem * 0.04;
              const isAccent = Boolean(accent && target && stripPunct(word) === target);
              return (
                <span
                  key={`${li}-${wi}`}
                  style={{
                    display: "inline-block",
                    overflow: "hidden",
                    verticalAlign: "top",
                    margin: `-${PADT}em -${PADX}em -${PADB}em`,
                  }}
                >
                  <span
                    style={{
                      display: "inline-block",
                      padding: `${PADT}em ${PADX}em ${PADB}em`,
                      color: isAccent ? accent : color,
                      transform: `translateY(${y}%) skewY(${skew}deg) scale(${scale})`,
                      transformOrigin: "left bottom",
                      filter: blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : "none",
                      willChange: "transform, filter",
                    }}
                  >
                    {word}
                  </span>
                </span>
              );
            })}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
