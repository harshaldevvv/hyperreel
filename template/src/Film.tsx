/** Data-driven film: every scene, transition and sound comes from film.json. */
import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import film from "../film.json";
import { C, FONT } from "./theme";
import { Plate } from "./film/Plate";
import { Idle } from "./film/screens";
import { FilmLook } from "./film/fx/FilmLook";
import { MeshGradient } from "./film/fx/bg/MeshGradient";
import { T1MaskSlide } from "./film/fx/T1MaskSlide";
import { T2LetterBlur } from "./film/fx/T2LetterBlur";
import { T4Odometer } from "./film/fx/T4Odometer";
import { T5SplitSlide } from "./film/fx/T5SplitSlide";
import { T6WordSwap } from "./film/fx/T6WordSwap";
import { T7ListSweep } from "./film/fx/T7ListSweep";
import { T8LightSweep } from "./film/fx/T8LightSweep";
import { IrisCircle, LightLeak, PathWipe, WhipPan } from "./film/fx/transitions";
import { Blob, Dissolve, Flash, Sheet, Squeegee } from "./film/transitions2";
import { Look, TitleSpec, Titles } from "./film/Titles";

export type Scene = {
  dur: number;
  transition?: "whip" | "iris" | "leak" | "path" | "sheet" | "dissolve" | "flash" | "blob" | "squeegee" | "cut";
  /** flat background colour for scenes without a picture */
  bg?: string;
  /** Blender plate folder under public/plates */
  /** vId: folder with plates rendered in portrait, used by the Vertical composition */
  plate?: { id: string; vId?: string; frames: number; screens?: Record<string, string> };
  /** still image or video under public/ */
  image?: string;
  video?: string;
  text?: Omit<TitleSpec, "style"> & { style: "mask" | "blur" | "number" | "split" | "swap" | "list" | "sweep" | Look; words?: string[]; from?: string; to?: string };
  /** voice line under public/, plays `voAt` frames into the scene */
  vo?: string;
  voAt?: number;
  sfx?: string;
  sfxVolume?: number;
};

export const scenes = film.scenes as Scene[];
export const total = scenes.reduce((n, s) => n + s.dur, 0);

const LOOKS = ["editorial", "soft", "slam", "sticker", "friendly"];
const TRANSITIONS = { whip: WhipPan, iris: IrisCircle, leak: LightLeak, path: PathWipe, sheet: Sheet, dissolve: Dissolve, flash: Flash, blob: Blob, squeegee: Squeegee };
const extra = film as { look?: { grain?: number; vignette?: number; chroma?: number }; musicVolume?: number };

const Text: React.FC<{ t: NonNullable<Scene["text"]>; dur: number; hold?: boolean }> = ({ t, dur, hold }) => {
  if (LOOKS.includes(t.style)) return <Titles t={t as TitleSpec} dur={dur} hold={hold} />;
  const p = { lines: t.lines, vLines: t.vLines, accentWord: t.accentWord, dur };
  switch (t.style) {
    case "mask": return <T1MaskSlide {...p} />;
    case "blur": return <T2LetterBlur {...p} />;
    case "number": return <T4Odometer from={t.from ?? "0"} to={t.to ?? "100"} caption={t.lines[0]} dur={dur} />;
    case "split": return <T5SplitSlide {...p} />;
    case "swap": return <T6WordSwap {...p} words={t.words ?? []} />;
    case "list": return <T7ListSweep lines={t.lines} dur={dur} />;
    case "sweep": return <T8LightSweep {...p} />;
    default: return null;
  }
};

const SceneView: React.FC<{ s: Scene; hold?: boolean }> = ({ s, hold }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const zoom = interpolate(f, [0, s.dur], [1, 1.08]);
  const shift = s.text?.position === "bottom" ? height * 0.3 : s.text?.position === "top" ? -height * 0.3 : 0;
  const hasPicture = s.plate || s.image || s.video;
  const art = s.text && LOOKS.includes(s.text.style);
  return (
    <AbsoluteFill style={{ background: s.bg ?? C.bg, fontFamily: FONT }}>
      {s.plate ? (
        <Plate
          id={height > width && s.plate.vId ? s.plate.vId : s.plate.id}
          frames={s.plate.frames}
          speed={Math.min(1, s.plate.frames / s.dur)}
          screens={Object.fromEntries(Object.entries(s.plate.screens ?? {}).map(([k, image]) => [k, (ff: number, w: number, h: number) => <Idle f={ff} w={w} h={h} image={image} />]))}
        />
      ) : s.video ? (
        <OffthreadVideo muted src={staticFile(s.video)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      ) : s.image ? (
        <Img src={staticFile(s.image)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
      ) : s.bg ? null : (
        <MeshGradient />
      )}
      {s.text && art && <Text t={s.text} dur={s.dur} hold={hold} />}
      {s.text && !art && (
        <AbsoluteFill style={{ transform: `translateY(${shift}px)` }}>
          {hasPicture && <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 28% at center, rgba(0,0,0,0.55), transparent 100%)" }} />}
          <Text t={s.text} dur={s.dur} />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

const TR = 16;

export const Film: React.FC = () => {
  let at = 0;
  const starts = scenes.map((s) => { const a = at; at += s.dur; return a; });
  const voRanges = scenes.flatMap((s, i) => (s.vo ? [[starts[i] + (s.voAt ?? 6), starts[i] + s.dur] as const] : []));
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      {scenes.map((s, i) => {
        const cur = <SceneView s={s} hold={i === scenes.length - 1} />;
        const prev = scenes[i - 1];
        const kind = s.transition ?? "cut";
        let node = cur;
        if (prev && kind !== "cut") {
          const a = <Sequence from={-prev.dur}><SceneView s={prev} /></Sequence>;
          const p = { a, b: cur, at: 0, dur: TR };
          const T = TRANSITIONS[kind];
          node = <T {...p} />;
        }
        return (
          <Sequence key={i} from={starts[i]} durationInFrames={s.dur}>
            {node}
            {s.vo && <Sequence from={s.voAt ?? 6}><Audio src={staticFile(s.vo)} /></Sequence>}
            {s.sfx && <Audio src={staticFile(s.sfx)} volume={s.sfxVolume ?? 0.5} />}
          </Sequence>
        );
      })}
      {film.music && (
        <Audio
          src={staticFile(film.music)}
          loop
          volume={(f) => {
            // duck under the voice with an 8-frame ramp, fade out over the last second
            const gap = Math.min(...voRanges.map(([a, b]) => Math.max(a - f, f - b, 0)), 8);
            const full = extra.musicVolume ?? 0.55;
            return (full * 0.36 + full * 0.64 * (gap / 8)) * Math.min(1, Math.max(0, (total - f) / 30));
          }}
        />
      )}
      <FilmLook {...extra.look} />
    </AbsoluteFill>
  );
};
