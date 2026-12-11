import { Easing, interpolate, spring } from "remotion";
export const flow = Easing.bezier(0.65, 0, 0.35, 1);
export const out = Easing.bezier(0.2, 0, 0, 1);
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
/** ease between a..b frames, 0..1 */
export const prog = (f: number, a: number, b: number, e = flow) =>
  e(clamp01((f - a) / Math.max(1, b - a)));
/** soft spring 0..1 starting at frame `at` */
export const sp = (f: number, at: number, fps = 30, damping = 18, stiffness = 90) =>
  spring({ frame: f - at, fps, config: { damping, stiffness, mass: 1 } });
type V3 = [number, number, number];
export type Key = { f: number; p: V3; t: V3 };
/** camera path: ease between successive keys */
export function camAt(frame: number, keys: Key[]): { p: V3; t: V3 } {
  if (frame <= keys[0].f) return { p: keys[0].p, t: keys[0].t };
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (frame <= b.f) {
      const k = interpolate(frame, [a.f, b.f], [0, 1], { easing: flow });
      const l = (x: V3, y: V3): V3 => [x[0] + (y[0] - x[0]) * k, x[1] + (y[1] - x[1]) * k, x[2] + (y[2] - x[2]) * k];
      return { p: l(a.p, b.p), t: l(a.t, b.t) };
    }
  }
  const z = keys[keys.length - 1];
  return { p: z.p, t: z.t };
}
