import type React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT } from "../../theme";
import { ENTER, EXIT, expoIn, expoOut, ramp, stripPunct, useFit } from "./util";
import type { FxTextProps } from "./util";

type Props = Omit<FxTextProps, "lines" | "vLines"> & {
  from: string;
  to: string;
  caption?: string;
  digitWidthEm?: number;
};

const CELL = 1.2; // one digit cell, em tall (also the mask height)
const ROLL = 26; // base roll length (frames); rightmost digit rolls longest
const SPACE_EM = 0.28;
const isDigit = (ch: string) => ch.length === 1 && ch >= "0" && ch <= "9";
const blurCss = (px: number) => (px > 0.05 ? `blur(${px.toFixed(2)}px)` : "none");

type Tok =
  | { kind: "digit"; a: number; b: number; di: number }
  | { kind: "run"; text: string; ri: number }
  | { kind: "space" };

/** Odometer roll for strings like "00:00" -> "11:42". Digits roll, other glyphs mask-slide. */
export const T4Odometer: React.FC<Props> = (props) => {
  const { from, to, caption, dur, start = 0, accentWord, accent = C.mint, color = C.text } = props;
  const dw = props.digitWidthEm ?? 0.66;
  const frame = useCurrentFrame();
  const { width } = useVideoConfig();

  // tokenise the target string; `from` is aligned from the right, missing digits count as 0
  const toCh = Array.from(to);
  const fromCh = Array.from(from);
  const off = fromCh.length - toCh.length;
  const toks: Tok[] = [];
  let di = 0;
  let ri = 0;
  let widthEm = 0;
  toCh.forEach((ch, j) => {
    if (isDigit(ch)) {
      const f = fromCh[j + off];
      toks.push({ kind: "digit", a: f !== undefined && isDigit(f) ? Number(f) : 0, b: Number(ch), di: di++ });
      widthEm += dw;
    } else if (ch === " ") {
      toks.push({ kind: "space" });
      widthEm += SPACE_EM;
    } else {
      const last = toks[toks.length - 1];
      if (last && last.kind === "run") last.text += ch;
      else toks.push({ kind: "run", text: ch, ri: ri++ });
      widthEm += /[:.,'!|]/.test(ch) ? 0.3 : 0.7;
    }
  });
  const D = di;

  const fit = useFit([to], props.size, 100);
  const size = props.size ?? Math.min(fit.size, (width * 0.88) / Math.max(1, widthEm));

  const xs = D > 1 ? Math.min(1, 6 / (D - 1)) : 0;
  const xl = EXIT - xs * (D - 1);
  const rollEnd = D > 0 ? start + (D - 1) * 2 + ROLL + (D - 1) * 4 : start + ENTER;
  const exitStart = dur - EXIT;

  const accentAll = Boolean(accentWord && accentWord === to);
  const target = accentWord ? stripPunct(accentWord) : "";

  /** digit column state at local frame f: scroll position (in cells), shift (em), mask insets (0..1) */
  const col = (t: Extract<Tok, { kind: "digit" }>, f: number) => {
    const cycles = 1 + (D > 1 ? Math.round((2 * t.di) / (D - 1)) : 0); // at least one full spin
    const steps = ((t.b - t.a + 10) % 10) + 10 * cycles;
    const t0 = start + t.di * 2;
    const p = ramp(f, t0, ROLL + t.di * 4, expoOut);
    const ex = ramp(f, exitStart + t.di * xs, xl, expoIn);
    return {
      pos: t.a + steps * p - 2 * ex,
      shift: ex * 0.8 * CELL,
      intro: 1 - ramp(f, t0, 10, expoOut),
      ex,
    };
  };

  const renderTok = (t: Tok, k: number) => {
    if (t.kind === "space") return <span key={k} style={{ width: `${SPACE_EM}em`, height: `${CELL}em` }} />;
    if (t.kind === "run") {
      const p = ramp(frame, start + 4 + t.ri * 3, 18, expoOut);
      const x = ramp(frame, exitStart, EXIT, expoIn);
      const rem = 1 - p + x;
      const isAccent = accentAll || Boolean(accent && target && stripPunct(t.text) === target);
      return (
        <span
          key={k}
          style={{
            display: "block",
            height: `${CELL}em`,
            lineHeight: `${CELL}em`,
            whiteSpace: "pre",
            clipPath: "inset(0 -0.3em)",
          }}
        >
          <span
            style={{
              display: "block",
              color: isAccent ? accent : color,
              transform: `translateY(${(1 - p) * 110 + x * 110}%)`,
              filter: blurCss(rem * size * 0.06),
            }}
          >
            {t.text}
          </span>
        </span>
      );
    }
    const s1 = col(t, frame);
    const s0 = col(t, frame - 1);
    // blur scales with roll speed (px / frame)
    const speed = size * (Math.abs(s1.pos - s0.pos) * CELL + Math.abs(s1.shift - s0.shift));
    const blur = Math.min(16, speed * 0.02);
    const base = Math.floor(s1.pos);
    const cells: React.ReactNode[] = [];
    for (let c = base - 2; c <= base + 2; c++) {
      cells.push(
        <span
          key={c}
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 0,
            height: `${CELL}em`,
            lineHeight: `${CELL}em`,
            textAlign: "center",
            transform: `translateY(${(c - s1.pos) * CELL + s1.shift}em)`,
          }}
        >
          {((c % 10) + 10) % 10}
        </span>,
      );
    }
    return (
      <span
        key={k}
        style={{
          position: "relative",
          display: "block",
          width: `${dw}em`,
          height: `${CELL}em`,
          color: accentAll ? accent : color,
          fontVariantNumeric: "tabular-nums",
          clipPath: `inset(${Math.min(100, 16 + s1.intro * 84)}% -0.3em ${Math.min(100, 8 + s1.ex * 92)}% -0.3em)`,
        }}
      >
        <span style={{ position: "absolute", inset: 0, filter: blurCss(blur) }}>{cells}</span>
      </span>
    );
  };

  // caption: mask slide-up once the roll has landed, slides down on exit
  const capSize = caption
    ? Math.min(size * 0.18, (width * 0.86) / (Math.max(1, caption.length) * 0.56))
    : 0;
  const cp = ramp(frame, rollEnd - 4, ENTER, expoOut);
  const cx = ramp(frame, exitStart, EXIT, expoIn);
  const crem = 1 - cp + cx;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        fontFamily: FONT,
        pointerEvents: "none",
      }}
    >
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
        <div
          style={{
            display: "flex",
            alignItems: "flex-start",
            fontWeight: 800,
            fontSize: size,
            letterSpacing: "-0.035em",
          }}
        >
          {toks.map(renderTok)}
        </div>
        {caption ? (
          <div
            style={{
              marginTop: size * 0.04,
              fontSize: capSize,
              fontWeight: 700,
              letterSpacing: "0.01em",
              lineHeight: 1.6,
              color: C.muted,
              whiteSpace: "nowrap",
              clipPath: "inset(0 -0.3em)",
            }}
          >
            <div
              style={{
                transform: `translateY(${(1 - cp) * 110 + cx * 110}%)`,
                filter: blurCss(crem * capSize * 0.3),
              }}
            >
              {caption}
            </div>
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
