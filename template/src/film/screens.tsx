/** What shows on a device screen inside a Blender plate: your screenshot, or a branded idle gradient. */
import React from "react";
import { Img, staticFile } from "remotion";
import { C } from "../theme";

export const Idle: React.FC<{ f: number; w: number; h: number; image?: string }> = ({ f, w, h, image }) =>
  image ? (
    <Img src={staticFile(image)} style={{ width: w, height: h, objectFit: "cover" }} />
  ) : (
    <div style={{ width: w, height: h, background: `linear-gradient(${120 + f}deg, ${C.blue600}, ${C.bg} 55%, ${C.mint})` }} />
  );
