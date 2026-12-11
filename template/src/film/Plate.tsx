import React, { useEffect, useState } from "react";
import { AbsoluteFill, Img, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Pt, matrix3dFor } from "./homography";
import { Idle } from "./screens";

type Track = { fps: number; w: number; h: number; frames: Array<Record<string, Pt[]>> };
export type Box = { x: number; y: number; w: number; h: number };
export type ScreenFn = (f: number, w: number, h: number) => React.ReactNode;

function useTrack(id: string): Track | null {
  const [track, setTrack] = useState<Track | null>(null);
  const [handle] = useState(() => delayRender("track " + id));
  useEffect(() => {
    fetch(staticFile(`plates/${id}/track.json`))
      .then((r) => r.json())
      .then((t: Track) => {
        setTrack(t);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [id, handle]);
  return track;
}

const canvasFor = (name: string): [number, number] =>
  /Android|Andr|iPhone|iPh|Phone/.test(name) ? [540, 1160] : /Laptop|MacBook|MacPC/.test(name) ? [1400, 900] : [1600, 900];

export const Plate: React.FC<{
  id: string;
  frames: number;
  screens: Record<string, ScreenFn>;
  box?: Box;
  speed?: number;
  startAt?: number;
  screenFrame?: (localF: number) => number;
  overlay?: (f: number, quads: Record<string, Pt[]>, box: Box) => React.ReactNode;
  children?: React.ReactNode;
}> = ({ id, frames, screens, box, speed = 1, startAt = 0, screenFrame, overlay, children }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const b = box ?? { x: 0, y: 0, w: width, h: height };
  const track = useTrack(id);
  const pos = Math.min(Math.max(0, frames - 1), Math.max(0, startAt + f * speed));
  const lo = Math.floor(pos);
  const hi = Math.ceil(pos);
  const frac = pos - lo;
  const sf = screenFrame ? screenFrame(f) : f;
  const quads: Record<string, Pt[]> = {};
  if (track) {
    const rawNear = track.frames[Math.round(pos)] ?? {};
    const rawLo = track.frames[lo];
    const rawHi = track.frames[hi];
    for (const [k, qNear] of Object.entries(rawNear)) {
      const qLo = rawLo?.[k];
      const qHi = rawHi?.[k];
      const q =
        frac > 0 && qLo && qHi && qLo.length === qHi.length
          ? qLo.map(([x0, y0], idx) => [x0 + (qHi[idx][0] - x0) * frac, y0 + (qHi[idx][1] - y0) * frac] as Pt)
          : qNear;
      quads[k] = q.map(([x, y]) => [(x * b.w) / track.w + b.x, (y * b.h) / track.h + b.y] as Pt);
    }
  }
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img
        src={staticFile(`plates/${id}/${String(lo + 1).padStart(4, "0")}.jpg`)}
        style={{ position: "absolute", left: b.x, top: b.y, width: b.w, height: b.h }}
      />
      {speed !== 1 && (
        <Img
          src={staticFile(`plates/${id}/${String(hi + 1).padStart(4, "0")}.jpg`)}
          style={{ position: "absolute", left: b.x, top: b.y, width: b.w, height: b.h, opacity: frac }}
        />
      )}
      {Object.entries(quads).map(([name, q]) => {
        const [w, h] = canvasFor(name);
        const fn: ScreenFn = screens[name] ?? ((ff, ww, hh) => <Idle f={ff} w={ww} h={hh} />);
        return (
          <div
            key={name}
            style={{ position: "absolute", left: 0, top: 0, width: w, height: h, transformOrigin: "0 0", transform: matrix3dFor(w, h, q) }}
          >
            {fn(sf, w, h)}
            <div
              style={{
                position: "absolute",
                inset: 0,
                pointerEvents: "none",
                background: "linear-gradient(120deg, rgba(255,255,255,0.07) 0%, rgba(255,255,255,0) 40%)",
              }}
            />
          </div>
        );
      })}
      {track && overlay?.(f, quads, b)}
      {children}
    </AbsoluteFill>
  );
};
