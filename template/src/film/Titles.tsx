/** Art-directed title styles: editorial, soft, slam, sticker, friendly. Each can also draw an end card or a card list. */
import React from "react";
import { AbsoluteFill, Img, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT, HEAD_FONT } from "../theme";
import { clamp01 } from "../ease";
import { expoOut, ramp, stripPunct } from "./fx/util";

export type Look = "editorial" | "soft" | "slam" | "sticker" | "friendly";
export type TitleSpec = {
  style: Look;
  lines: string[];
  vLines?: string[];
  accentWord?: string;
  kicker?: string;
  sub?: string;
  /** headline size in px at 1920x1080 */
  size?: number;
  align?: "left" | "center" | "right";
  position?: "top" | "center" | "bottom";
  vPosition?: "top" | "center" | "bottom";
  color?: string;
  accent?: string;
  /** numbered cards under the headline */
  items?: string[];
  /** frames at which each line (sticker: each word) appears, to land on the voice */
  at?: number[];
  /** end card: logo (file under public/) above the name, call-to-action button below */
  logo?: string;
  button?: string;
};

// average glyph width as a share of font size, for auto-fit
const WIDTH: Record<Look, number> = { editorial: 0.52, soft: 0.42, slam: 0.45, sticker: 0.68, friendly: 0.57 };
const BASE: Record<Look, number> = { editorial: 128, soft: 120, slam: 210, sticker: 150, friendly: 108 };

export const Titles: React.FC<{ t: TitleSpec; dur: number; hold?: boolean }> = ({ t, dur, hold }) => {
  const f = useCurrentFrame();
  const { width: W, height: H, fps } = useVideoConfig();
  const vertical = H > W;
  const u = Math.min(W, H) / 1080;
  const lines = vertical ? (t.vLines ?? t.lines) : t.lines;
  const align = vertical ? "center" : (t.align ?? "center");
  const position = (vertical ? t.vPosition ?? t.position : t.position) ?? "center";
  const color = t.color ?? C.text;
  const accent = t.accent ?? C.mint;
  const maxW = vertical ? W * 0.86 : align === "center" ? W * 0.86 : W * 0.46;
  const longest = Math.max(1, ...lines.map((l) => l.length));
  const size = Math.min((t.size ?? BASE[t.style]) * u * (vertical ? 0.95 : 1), maxW / (longest * WIDTH[t.style]));
  const exit = hold ? 0 : ramp(f, dur - 8, 8, (x) => x * x);
  const target = t.accentWord ? stripPunct(t.accentWord).toLowerCase() : "";
  const isAccent = (w: string) => target !== "" && target.split(" ").includes(stripPunct(w).toLowerCase());
  const lineAt = (i: number) => t.at?.[i] ?? 4 + i * (t.style === "slam" ? 9 : 7);
  const pop = (at: number, damping = 12) => spring({ frame: f - at, fps, config: { damping, stiffness: 150, mass: 0.7 } });
  const flex = align === "left" ? "flex-start" : align === "right" ? "flex-end" : "center";

  let word = 0;
  let letter = 0;
  const headline = lines.map((line, li) => {
    const words = line.split(/\s+/).filter(Boolean);
    const at = lineAt(li);
    if (t.style === "slam") {
      const k = ramp(f, at, 10);
      const acc = words.some(isAccent);
      return (
        <div key={li} style={{ opacity: clamp01((f - at) / 3), transform: `scale(${1 + 0.55 * (1 - k)}) skewX(${-10 * (1 - k)}deg)`, filter: `blur(${14 * (1 - k)}px)`, transformOrigin: `${align === "left" ? "0%" : "50%"} 50%`, color: acc ? accent : color }}>
          {line}
        </div>
      );
    }
    return (
      <div key={li} style={{ display: "flex", flexWrap: "wrap", justifyContent: flex, columnGap: size * (t.style === "sticker" ? 0.16 : 0.25), rowGap: size * 0.12 }}>
        {words.map((w, wi) => {
          const n = word++;
          const acc = isAccent(w);
          if (t.style === "sticker") {
            const wat = t.at?.[n] ?? 3 + n * 6;
            const k = pop(wat, 9);
            const tilt = [-5, 3.5, -2.5, 4.5][n % 4];
            return (
              <span key={wi} style={{ display: "inline-block", padding: `${size * 0.02}px ${size * 0.22}px ${size * 0.08}px`, borderRadius: size * 0.22, background: acc ? accent : color, color: C.bg, boxShadow: `${size * 0.07}px ${size * 0.08}px 0 rgba(60,20,0,0.35)`, transform: `scale(${k}) rotate(${tilt * (2 - k)}deg)`, opacity: clamp01((f - wat) / 2) }}>
                {w}
              </span>
            );
          }
          if (t.style === "soft") {
            return (
              <span key={wi} style={{ display: "inline-block", fontStyle: acc ? "italic" : "normal", color: acc ? accent : color, textShadow: acc ? `0 0 ${size * 0.35}px ${accent}88` : `0 2px 30px rgba(5,8,30,0.7)`, whiteSpace: "nowrap" }}>
                {Array.from(w).map((ch, ci) => {
                  const k = ramp(f, at + letter++ * 1.1, 24);
                  return (
                    <span key={ci} style={{ display: "inline-block", opacity: k, filter: `blur(${16 * (1 - k)}px)`, transform: `translateY(${size * 0.25 * (1 - k)}px)` }}>{ch}</span>
                  );
                })}
              </span>
            );
          }
          const wat = at + wi * 3;
          const k = ramp(f, wat, 18);
          if (t.style === "editorial") {
            const draw = ramp(f, wat + 10, 16);
            return (
              <span key={wi} style={{ position: "relative", display: "inline-block", opacity: k, transform: `translateY(${size * 0.35 * (1 - k)}px) rotate(${3 * (1 - k)}deg)`, fontStyle: acc ? "italic" : "normal", color: acc ? accent : color }}>
                {w}
                {acc && (
                  <svg viewBox="0 0 300 24" preserveAspectRatio="none" style={{ position: "absolute", left: 0, bottom: -size * 0.08, width: "100%", height: size * 0.17, overflow: "visible" }}>
                    <path d="M4 15 C 70 4, 190 2, 296 11 M 40 21 C 110 14, 190 13, 250 17" fill="none" stroke={accent} strokeWidth={5} strokeLinecap="round" strokeDasharray={600} strokeDashoffset={600 * (1 - draw)} />
                  </svg>
                )}
              </span>
            );
          }
          // friendly: slide up, marker highlight behind the accent word
          const mark = ramp(f, wat + 8, 14);
          return (
            <span key={wi} style={{ position: "relative", display: "inline-block", opacity: k, transform: `translateY(${size * 0.55 * (1 - pop(wat, 13))}px)` }}>
              {acc && <span style={{ position: "absolute", left: -size * 0.1, right: -size * 0.1, top: size * 0.1, bottom: 0, background: accent, borderRadius: size * 0.16, transform: `scaleX(${mark}) rotate(-1.5deg)`, transformOrigin: "0 50%" }} />}
              <span style={{ position: "relative" }}>{w}</span>
            </span>
          );
        })}
      </div>
    );
  });

  const headStyle: React.CSSProperties = {
    fontFamily: HEAD_FONT,
    fontSize: size,
    lineHeight: t.style === "slam" ? 0.9 : t.style === "sticker" ? 1.22 : 1.1,
    color,
    display: "flex",
    flexDirection: "column",
    alignItems: flex,
    textAlign: align,
    gap: t.style === "sticker" ? size * 0.14 : 0,
    ...(t.style === "editorial" && { fontWeight: 700, letterSpacing: "-0.025em" }),
    ...(t.style === "soft" && { fontWeight: 400, letterSpacing: "-0.01em" }),
    ...(t.style === "slam" && { fontWeight: 700, fontStretch: "75%", textTransform: "uppercase", letterSpacing: "-0.005em", textShadow: "0 8px 40px rgba(0,0,0,0.6)" }),
    ...(t.style === "sticker" && { fontWeight: 1000, textTransform: "uppercase", letterSpacing: "-0.02em" }),
    ...(t.style === "friendly" && { fontWeight: 800, letterSpacing: "-0.035em" }),
  };

  const small = Math.max(30 * u, Math.min(46 * u, size * 0.34));
  const kk = ramp(f, 2, 18);
  // friendly sits on light backgrounds, where a bright accent is unreadable as small text
  const kickerColor = t.style === "friendly" ? C.blue500 : accent;
  const sk = ramp(f, 16, 20);
  const bk = pop(26, 11);
  const cardAt = (i: number) => 14 + i * Math.max(10, Math.floor((dur - 40) / Math.max(1, t.items?.length ?? 1)));

  return (
    <AbsoluteFill
      style={{
        justifyContent: position === "top" ? "flex-start" : position === "bottom" ? "flex-end" : "center",
        alignItems: flex,
        padding: vertical ? `${H * 0.12}px ${W * 0.07}px ${H * 0.17}px` : `${H * 0.09}px ${W * 0.065}px`,
        fontFamily: FONT,
        opacity: 1 - exit,
        transform: `translateY(${-30 * u * exit}px)`,
        pointerEvents: "none",
      }}
    >
      {t.logo && (
        <Img src={staticFile(t.logo)} style={{ height: 170 * u, marginBottom: 28 * u, transform: `scale(${pop(0, 10)}) rotate(${(1 - pop(0, 14)) * -40}deg)` }} />
      )}
      {t.kicker && (
        <div style={{ display: "flex", alignItems: "center", gap: 16 * u, fontSize: small * 0.78, fontWeight: 700, letterSpacing: t.style === "slam" ? "0.42em" : "0.16em", textTransform: "uppercase", color: kickerColor, marginBottom: 24 * u, opacity: kk }}>
          <span style={{ width: 56 * u * kk, height: 4 * u, background: kickerColor, borderRadius: 4 }} />
          {t.kicker}
        </div>
      )}
      <div style={headStyle}>{headline}</div>
      {t.sub && (
        <div style={{ fontSize: small, fontWeight: t.style === "sticker" ? 900 : 600, color, ...(t.style === "sticker" && { background: C.bg, color: "#fff", padding: `${10 * u}px ${28 * u}px`, borderRadius: 999 }), opacity: t.style === "sticker" ? sk : sk * 0.9, transform: `translateY(${18 * u * (1 - sk)}px)`, marginTop: 28 * u, maxWidth: maxW, textAlign: align, letterSpacing: t.style === "slam" ? "0.18em" : 0, textTransform: t.style === "slam" ? "uppercase" : "none" }}>
          {t.sub}
        </div>
      )}
      {t.button && (
        <div style={{ marginTop: 44 * u, padding: `${22 * u}px ${52 * u}px`, borderRadius: t.style === "slam" ? 6 * u : 999, background: accent, color: C.ink, fontSize: small, fontWeight: 800, transform: `scale(${bk * (1 + 0.025 * Math.sin(Math.max(0, f - 40) / 6))})`, boxShadow: `0 ${14 * u}px ${44 * u}px ${accent}55` }}>
          {t.button}
        </div>
      )}
      {t.items && (
        <div style={{ display: "flex", flexDirection: "column", alignItems: flex, gap: 22 * u, marginTop: 46 * u }}>
          {t.items.map((item, i) => {
            const k = pop(cardAt(i), 12);
            return (
              <div key={item} style={{ display: "flex", alignItems: "center", gap: 24 * u, background: C.surface, color: C.text, padding: `${20 * u}px ${38 * u}px ${20 * u}px ${20 * u}px`, borderRadius: 999, fontSize: small * 1.15, fontWeight: 700, opacity: clamp01((f - cardAt(i)) / 3), transform: `translateX(${(1 - k) * -90 * u}px) scale(${0.8 + 0.2 * k})`, boxShadow: `0 ${16 * u}px ${40 * u}px rgba(0,0,0,0.16)` }}>
                <span style={{ width: small * 1.5, height: small * 1.5, borderRadius: "50%", background: accent, display: "grid", placeItems: "center", fontWeight: 800, color: C.ink }}>
                  <svg viewBox="0 0 24 24" width={small} height={small}>
                    <path d="M5 13l4.5 4.5L19 7" fill="none" stroke="currentColor" strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={26} strokeDashoffset={26 * (1 - ramp(f, cardAt(i) + 6, 12, expoOut))} />
                  </svg>
                </span>
                {item}
              </div>
            );
          })}
        </div>
      )}
    </AbsoluteFill>
  );
};
