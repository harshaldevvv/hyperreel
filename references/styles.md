# Art styles

`--style` for `blender/stage.py`, plus matching `film.json` brand colours. Replace `primary` with the user's brand colour when they have one.

| Style | Feel | bg | text | primary | accent | Motion |
|---|---|---|---|---|---|---|
| luxury | warm black, gold rings | #0B0806 | #FFF6EA | #E8863A | #FFD27A | slow orbit, light leaks, blur text |
| neon | tech night, cyan and magenta | #05030F | #F4F7FF | #7C5CFF | #35F0FF | whip pans, mask text, fast cuts |
| pastel | soft pink studio, floating spheres | #F4C9D6 | #3A1F2B | #E46A93 | #3F86D9 | reveal move, iris transitions |
| minimal | gallery white | #E9E9E6 | #111111 | #111111 | #E5412D | push in, split text, lots of space |
| noir | black, hard rim light | #020202 | #FFFFFF | #BBBBBB | #FFFFFF | rise move, sweep text |
| sunset | plum and orange | #3A1233 | #FFF1E6 | #FF6A3D | #FFE08A | orbit, path wipes |
| clay | playful matte lavender | #C8B6FF | #2A1B4A | #7A52E0 | #FF6F59 | bouncy, word swap |

Light backgrounds need dark `text`. Check contrast on the contact sheet.

## Styles beyond the presets

Add an entry to `STYLES` in `blender/stage.py` (colours, floor, light power). For flat 2D looks (collage, hand-drawn, retro), skip Blender: use `image` or `video` scenes and the text styles over them.
