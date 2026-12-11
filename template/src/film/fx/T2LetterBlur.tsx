import type React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { clamp01 } from "../../ease";
import { C, FONT } from "../../theme";
import { EXIT, expoOut, pickLines, quintInOut, quintOut, ramp, stripPunct, useFit } from "./util";
import type { FxTextProps } from "./util";

const END_TRACK = -0.035; // resting letterSpacing (em)
const EXIT_TRACK = 0.12; // exit widens back to this (em)
const LETTER_WIN = 14; // each letter's own blur-in window (frames)
const BLUR = 18; // px

/**
 * Per-letter blur-in while the whole line's tracking tightens.
 * `tracking` = starting letterSpacing in em (default 0.18).
 */
export const T2LetterBlur: React.FC<FxTextProps & { tracking?: number }> = (props) => {
  const { dur, start = 0, tracking = 0.18, accentWord, accent = C.mint, color = C.text } = props;
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const lines = pickLines(props, height > width);
  const { size } = useFit(lines, props.size);

  const rows = lines.map((l) => l.trim().split(/\s+/).filter(Boolean));
  const total = rows.reduce((n, r) => n + r.reduce((m, w) => m + Array.from(w).length, 0), 0);
  const inStag = total > 1 ? Math.min(1.5, 30 / (total - 1)) : 0;
  const outStag = total > 1 ? Math.min(1.5, (EXIT - 9) / (total - 1)) : 0;
  const outLen = EXIT - outStag * (total - 1);
  const target = accentWord ? stripPunct(accentWord) : "";

  // whole-line tracking: tightens across the entry, widens again across the exit
  const trackIn = tracking + (END_TRACK - tracking) * ramp(frame, start, LETTER_WIN + (total - 1) * inStag, expoOut);
  const trackOut = ramp(frame, dur - EXIT, EXIT, quintInOut);
  const ls = trackIn + (EXIT_TRACK - trackIn) * trackOut;

  // widened tracking must never push the block outside the frame: scale down to fit
  const longest = Math.max(1, ...lines.map((l) => l.length));
  const est = longest * size * (0.56 + ls - END_TRACK);
  const fit = Math.min(1, (width * 0.92) / Math.max(1, est));

  let idx = 0;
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
          letterSpacing: `${ls}em`,
          lineHeight: 1.02,
          transform: `scale(${fit})`,
          transformOrigin: "center center",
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
              // letterSpacing leaves trailing space after the last glyph: re-centre
              transform: `translateX(${ls / 2}em)`,
            }}
          >
            {words.map((word, wi) => {
              const isAccent = Boolean(accent && target && stripPunct(word) === target);
              return (
                <span key={`${li}-${wi}`} style={{ display: "inline-block", whiteSpace: "nowrap" }}>
                  {Array.from(word).map((ch, ci) => {
                    const i = idx++;
                    const t0 = start + i * inStag;
                    const p = ramp(frame, t0, LETTER_WIN, expoOut);
                    const o = ramp(frame, t0, 9, quintOut);
                    // exit mirrors: reverse order (right -> left), blur out, opacity only reaches 0 inside it
                    const q = ramp(frame, dur - EXIT + (total - 1 - i) * outStag, outLen, quintInOut);
                    const blur = BLUR * (1 - p) + BLUR * q;
                    const op = o * (1 - clamp01((q - 0.3) / 0.7));
                    const y = 0.25 * (1 - p) + 0.25 * q;
                    return (
                      <span
                        key={ci}
                        style={{
                          display: "inline-block",
                          color: isAccent ? accent : color,
                          opacity: op,
                          transform: `translateY(${y}em)`,
                          filter: blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : "none",
                          willChange: "transform, filter, opacity",
                        }}
                      >
                        {ch}
                      </span>
                    );
                  })}
                </span>
              );
            })}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
