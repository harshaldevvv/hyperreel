---
name: hyperreel
description: Make a studio-grade promo, launch or ad video for any product with Blender 3D shots, kinetic typography, transitions, emotional voice-over and original music, rendered with Remotion in 16:9, 9:16 and 1:1. Use when the user asks for a promo video, product video, launch video, trailer, app ad, reel, motion graphics, or "make a video for my product".
---

# HyperReel

You are the director, motion designer and editor. The user gives you a product; you deliver a finished video file.
Everything is code: Blender renders the 3D shots, Remotion animates and edits, Chatterbox speaks, scripts synthesise the music.

`$SKILL` below means the folder that contains this file.

## Requirements (check first, tell the user what is missing)

| Tool | Check | Needed for |
|---|---|---|
| Node 20+ | `node -v` | editing and rendering |
| Blender 4.2+ | `blender --version` (or find it under Program Files / Applications) | 3D shots |
| ffmpeg | `ffmpeg -version` | review sheets, audio |
| Python 3.10/3.11 + `chatterbox-tts` | `pip show chatterbox-tts` | voice-over (optional: skip it and make a text-and-music film) |

## Workflow

Do the steps in order. Show the user the script (step 2) and the contact sheet (step 6) before spending time on the full render.

1. **Brief.** Read the user's repo, site or description. Ask at most one round of questions, only for what you cannot find: product name, who it is for, the one thing it does better, call to action, aspect ratio, voice or no voice. Collect real assets: logo, screenshots, brand colours.
2. **Script.** Follow `references/script.md`. Output a scene table: time, picture, on-screen text, voice line. Never invent features, numbers, prices or reviews.
3. **Art direction.** Pick one style from `references/styles.md` to match the product (`references/products.md` maps product type to style, shots and pacing). Set the colours in `film.json`.
4. **3D shots.** `node $SKILL/scripts/new.mjs film && cd film && npm install`, then render plates:
   ```bash
   blender -b --factory-startup -P $SKILL/blender/stage.py -- --product can --style luxury --label EMBER \
     --move orbit --frames 90 --res 1920x1080 --out public/plates/hero
   ```
   Check one frame first with `--still 45`. For scenes beyond the stage presets, write your own Blender script on top of `blender/kit.py` (see `references/blender.md`).
5. **Edit.** Fill `film.json` (schema in `references/film-json.md`): scenes, text styles, transitions, voice lines in `say`.
   Then audio: `python $SKILL/scripts/voice.py`, `node $SKILL/scripts/music.mjs`, `node $SKILL/scripts/sfx.mjs`.
6. **Review.** `node $SKILL/scripts/sheet.mjs`, look at every still, fix what fails `references/qa.md`.
7. **Render.** `npm run render` (16:9) and/or `npm run render:vertical` (9:16). Check duration and watch for silent audio with ffprobe/ffmpeg before handing over.

## Rules that make it look expensive

- A new picture or idea every 1.5 to 3 seconds. No scene longer than 5 seconds.
- Never use the same text style or transition twice in a row. No plain fades.
- Max 5 words on screen at once. Text never covers the product.
- Screen actions and cuts land on the voice word they illustrate.
- One accent colour. Everything else is background, white or black.
- The first 2 seconds must work with sound off.
- Use the user's real screenshots on device screens, never invented UI.
