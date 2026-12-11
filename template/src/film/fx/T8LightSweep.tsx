import React from "react";
import { useCurrentFrame } from "remotion";
import { C, FONT } from "../../theme";
import {
  ENTER,
  EXIT,
  FxTextProps,
  pickLines,
  quintInOut,
  ramp,
  stripPunct,
  useFit,
} from "./util";

const SWEEP = Math.round(ENTER * 1.6);
const XSWEEP = Math.round(EXIT * 1.6);

/** Soft-edge mask, 300% wide, slid with mask-position. */
const maskStyle = (grad: string, xPct: number): React.CSSProperties => {
  const g = grad;
  const pos = `${xPct}% 0%`;
  return {
    maskImage: g,
    WebkitMaskImage: g,
    maskSize: "300% 100%",
    WebkitMaskSize: "300% 100%",
    maskRepeat: "no-repeat",
    WebkitMaskRepeat: "no-repeat",
    maskPosition: pos,
    WebkitMaskPosition: pos,
  };
};

export const T8LightSweep: React.FC<
  FxTextProps & { sweepColor?: string; angle?: number }
> = (props) => {
  const f = useCurrentFrame();
  const {
    accentWord,
    accent = C.mint,
    color = C.text,
    sweepColor = C.blue400,
    angle = 18,
    start = 0,
    dur,
  } = props;
  const { vertical, size: fit } = useFit(pickLines(props, false), props.size);
  const lines = pickLines(props, vertical);
  const { size } = useFit(lines, props.size);
  void fit;

  const p = ramp(f, start, SWEEP, quintInOut);
  const e = ramp(f, dur - XSWEEP, XSWEEP, quintInOut);
  if (f < start || f >= dur || (p <= 0 && e <= 0)) return null;

  const exiting = e > 0;
  const prog = exiting ? e : p;
  const x = 100 * (1 - prog);
  const dir = 90 + angle;
  const soft = "33.3%";
  const soft2 = "66.6%";
  // entry: visible on the left; exit: hidden on the left
  const gradIn = `linear-gradient(${dir}deg, #000 0%, #000 ${soft}, transparent ${soft2}, transparent 100%)`;
  const gradOut = `linear-gradient(${dir}deg, transparent 0%, transparent ${soft}, #000 ${soft2}, #000 100%)`;
  const band = `linear-gradient(${dir}deg, transparent 38%, #000 50%, transparent 62%)`;
  const grad = exiting ? gradOut : gradIn;

  const active = prog > 0.001 && prog < 0.999;
  const barLeft = (2 * prog - 0.5) * 100;
  const barOpacity = active ? Math.sin(Math.PI * prog) ** 0.5 : 0;
  const scale = exiting ? 1 + 0.04 * e : 1 + 0.04 * (1 - p);

  const words = (line: string, li: number, glare: boolean) =>
    line.split(" ").map((w, wi) => {
      const isAcc = !!accentWord && stripPunct(w) === stripPunct(accentWord);
      const col = glare ? "#fff" : isAcc ? accent : color;
      return (
        <span key={`${li}-${wi}`} style={{ color: col }}>
          {w}
          {" "}
        </span>
      );
    });

  const block = (glare: boolean): React.CSSProperties => ({
    position: glare ? "absolute" : "relative",
    inset: glare ? 0 : undefined,
    fontFamily: FONT,
    fontWeight: 800,
    fontSize: size,
    lineHeight: 1.08,
    letterSpacing: "-0.035em",
    textAlign: "center",
    whiteSpace: "nowrap",
    padding: `${size * 0.12}px ${size * 0.3}px`,
    ...(glare
      ? { textShadow: `0 0 40px ${sweepColor}, 0 0 14px ${sweepColor}` }
      : null),
  });

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        pointerEvents: "none",
      }}
    >
      <div style={{ position: "relative", transform: `scale(${scale})` }}>
        <div style={{ ...block(false), ...maskStyle(grad, x) }}>
          {lines.map((l, i) => (
            <div key={i}>{words(l, i, false)}</div>
          ))}
        </div>
        {active ? (
          <div
            style={{
              ...block(true),
              ...maskStyle(band, x),
              opacity: barOpacity * 0.9,
              mixBlendMode: "screen",
            }}
          >
            {lines.map((l, i) => (
              <div key={i}>{words(l, i, true)}</div>
            ))}
          </div>
        ) : null}
        <div
          style={{
            position: "absolute",
            inset: 0,
            overflow: "hidden",
            opacity: barOpacity,
          }}
        >
          <div
            style={{
              position: "absolute",
              top: "-10%",
              bottom: "-10%",
              left: `${barLeft}%`,
              width: Math.max(4, size * 0.06),
              marginLeft: -size * 0.03,
              background: `linear-gradient(180deg, transparent, #fff 20%, #fff 80%, transparent)`,
              boxShadow: `0 0 30px 6px ${sweepColor}`,
              transform: `skewX(${-angle}deg)`,
              filter: "blur(12px)",
              mixBlendMode: "screen",
            }}
          />
        </div>
      </div>
    </div>
  );
};
