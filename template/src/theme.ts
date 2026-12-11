/** Brand colours and font come from film.json so one file re-skins every scene. */
import film from "../film.json";

const b = film.brand;
export const C = {
  bg: b.bg, surface: b.surface, surface2: b.surface, border: b.surface,
  text: b.text, muted: b.muted, ink: b.bg,
  blue400: b.primaryLight, blue500: b.primary, blue600: b.primaryDark, blue700: b.primaryDark,
  mint: b.accent,
};
export const FPS = 30;
export const FONT = b.font;
