import React from "react";
import { Composition } from "remotion";
import "@fontsource/manrope/700.css";
import "@fontsource/manrope/800.css";
import { Film, total } from "./Film";

export const Root: React.FC = () => (
  <>
    <Composition id="Landscape" component={Film} durationInFrames={total} fps={30} width={1920} height={1080} />
    <Composition id="Vertical" component={Film} durationInFrames={total} fps={30} width={1080} height={1920} />
    <Composition id="Square" component={Film} durationInFrames={total} fps={30} width={1080} height={1080} />
  </>
);
