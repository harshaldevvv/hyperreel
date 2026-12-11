import type React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT } from "../../theme";
import { ENTER, EXIT, expoIn, expoOut, pickLines, ramp, stripPunct, useFit } from "./util";
import type { FxTextProps } from "./util";

// mask padding so descenders never clip (outer margin cancels padding => layout unchanged)
const PADT = 0.1;
const PADB = 0.2;
const PADX = 0.06;
const LH = 1.02;
const CHAR_EM = 0.47; // slot width estimate per character (no DOM measuring)
const SWAP = 14; // frames per swap
const WORD_STAG = 3; // prefix word stagger

type Seg = { kind: "text"; words: string[] } | { kind: "slot" };

const split = (s: string) => s.trim().split(/\s+/).filter(Boolean);

/** rows of segments; "{}" marks the slot, otherwise the slot joins the last row (same) or gets its own row */
const buildRows = (lines: string[], token: boolean, same: boolean): Seg[][] => {
  const text = (s: string): Seg[] => (split(s).length ? [{ kind: "text", words: split(s) }] : []);
  if (token) {
    let used = false;
    return lines.map((l) => {
      const at = l.indexOf("{}");
      if (used || at < 0) return text(l.replace(/\{\}/g, ""));
      used = true;
      return [...text(l.slice(0, at)), { kind: "slot" } as Seg, ...text(l.slice(at + 2).replace(/\{\}/g, ""))];
    });
  }
  const rows = lines.map(text);
  if (same && rows.length) rows[rows.length - 1].push({ kind: "slot" });
  else rows.push([{ kind: "slot" }]);
  return rows;
};

/**
 * Static prefix + a slot whose word swaps (outgoing slides up + blurs, incoming slides up from below).
 * `swapAt` = frames after `start` of the first swap (default 28), then every `swapEvery` (default 18).
 */
export const T6WordSwap: React.FC<FxTextProps & { words: string[]; swapAt?: number; swapEvery?: number }> = (props) => {
  const { dur, start = 0, words, swapAt = 28, swapEvery = 18, accentWord, accent = C.mint, color = C.text } = props;
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const lines = pickLines(props, height > width);
  const token = lines.some((l) => l.includes("{}"));
  const longest = words.reduce((a, w) => (w.length > a.length ? w : a), "");

  const rowStr = (rows: Seg[][]) =>
    rows.map((r) => r.map((s) => (s.kind === "slot" ? longest : s.words.join(" "))).join(" "));
  const sep = buildRows(lines, token, false);
  const same = buildRows(lines, token, true);
  const fitSep = useFit(rowStr(sep), props.size);
  const fitSame = useFit(rowStr(same), props.size);
  const joined = !token && fitSame.size >= fitSep.size * 0.8;
  const rows = joined ? same : sep;
  const size = joined ? fitSame.size : fitSep.size;

  // reading-order position of the slot (prefix words before it enter first)
  let before = 0;
  let found = false;
  rows.forEach((r) =>
    r.forEach((s) => {
      if (s.kind === "slot") found = true;
      else if (!found) before += s.words.length;
    }),
  );

  const exitStart = dur - EXIT;
  const te = (i: number) => (i === 0 ? start + before * WORD_STAG : start + swapAt + (i - 1) * swapEvery);
  let last = 0;
  words.forEach((_, i) => {
    if (i > 0 && te(i) <= exitStart - 6) last = i;
  });
  let cur = 0;
  for (let i = 0; i <= last; i++) if (te(i) <= frame) cur = i;
  const widthOf = (i: number) => (words[i] ? words[i].length * CHAR_EM : 0);
  const prevW = widthOf(Math.max(0, cur - 1));
  const slotW = cur > 0 ? prevW + (widthOf(cur) - prevW) * ramp(frame, te(cur), SWAP, expoOut) : widthOf(0);

  const target = accentWord ? stripPunct(accentWord) : "";
  const tint = (w: string) => (accent && target && stripPunct(w) === target ? accent : color);
  const blurCss = (px: number) => (px > 0.05 ? `blur(${Math.min(18, px).toFixed(2)}px)` : "none");
  const exitQ = ramp(frame, exitStart, EXIT, expoIn);

  let pos = 0;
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
          fontWeight: 800,
          fontSize: size,
          letterSpacing: "-0.035em",
          lineHeight: LH,
        }}
      >
        {rows.map((row, ri) => (
          <div key={ri} style={{ display: "flex", justifyContent: "center", alignItems: "flex-start", columnGap: "0.25em" }}>
            {row.map((seg, si) => {
              if (seg.kind === "slot") {
                pos++;
                return (
                  <span
                    key={si}
                    style={{
                      position: "relative",
                      display: "block",
                      flex: "none",
                      overflow: "hidden",
                      width: `${slotW + 2 * PADX}em`,
                      height: `${LH + PADT + PADB}em`,
                      margin: `-${PADT}em -${PADX}em -${PADB}em`,
                    }}
                  >
                    {words.slice(0, last + 1).map((w, i) => {
                      const p = ramp(frame, te(i), SWAP, expoOut);
                      const out = i < last ? ramp(frame, te(i + 1), SWAP, expoOut) : exitQ;
                      if (p <= 0 || out >= 1) return null;
                      const rem = 1 - p + out;
                      return (
                        <span
                          key={i}
                          style={{
                            position: "absolute",
                            left: `${PADX}em`,
                            top: 0,
                            padding: `${PADT}em 0 ${PADB}em`,
                            whiteSpace: "nowrap",
                            color: tint(w),
                            transform: `translateY(${(1 - p) * 110 - out * 110}%)`,
                            filter: blurCss(rem * size * 0.09),
                            willChange: "transform, filter",
                          }}
                        >
                          {w}
                        </span>
                      );
                    })}
                  </span>
                );
              }
              return seg.words.map((w, wi) => {
                const i = pos++;
                const p = ramp(frame, start + i * WORD_STAG, ENTER, expoOut);
                const rem = 1 - p + exitQ;
                return (
                  <span
                    key={`${si}-${wi}`}
                    style={{
                      display: "block",
                      overflow: "hidden",
                      margin: `-${PADT}em -${PADX}em -${PADB}em`,
                    }}
                  >
                    <span
                      style={{
                        display: "block",
                        padding: `${PADT}em ${PADX}em ${PADB}em`,
                        color: tint(w),
                        transform: `translateY(${(1 - p) * 110 + exitQ * 110}%)`,
                        filter: blurCss(rem * size * 0.09),
                        willChange: "transform, filter",
                      }}
                    >
                      {w}
                    </span>
                  </span>
                );
              });
            })}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
