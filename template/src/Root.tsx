import React from "react";
import { Composition, continueRender, delayRender, staticFile } from "remotion";
import "@fontsource/manrope/700.css";
import "@fontsource/manrope/800.css";
import { Film, total } from "./Film";
import { FONT_FILES } from "./theme";

if (typeof document !== "undefined" && FONT_FILES.length) {
  const handle = delayRender("fonts");
  Promise.all(
    FONT_FILES.map(async (f) => {
      const face = new FontFace(f.family, `url(${staticFile(f.file)})`, { weight: f.weight ?? "100 1000" });
      (document.fonts as unknown as Set<FontFace>).add(await face.load());
    }),
  )
    // a missing font file should not kill the render: the fallback font in the family list is used
    .catch((e) => console.warn("font not loaded:", e))
    .then(() => continueRender(handle));
}

export const Root: React.FC = () => (
  <>
    <Composition id="Landscape" component={Film} durationInFrames={total} fps={30} width={1920} height={1080} />
    <Composition id="Vertical" component={Film} durationInFrames={total} fps={30} width={1080} height={1920} />
    <Composition id="Square" component={Film} durationInFrames={total} fps={30} width={1080} height={1080} />
  </>
);
