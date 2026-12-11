# film.json

```jsonc
{
  "brand": { "bg": "#000", "surface": "#111", "text": "#fff", "muted": "#aaa",
             "primary": "#f80", "primaryLight": "#fb6", "primaryDark": "#730", "accent": "#fd7", "font": "Manrope, sans-serif",
             "headFont": "Georgia, serif",  // optional headline font for the art-directed title styles
             "fonts": [{ "family": "Geist", "file": "fonts/geist.woff2" }] },  // optional font files under public/, "weight" optional
  "look": { "grain": 0.07, "vignette": 0.45, "chroma": 0.06 },  // optional film grain, dark edges, colour fringe (these are the defaults; 0 turns one off)
  "music": "audio/music.wav",          // under public/, "" for none
  "musicVolume": 0.55,                  // optional; music also ducks under the voice and fades out at the end
  "voice": "",                          // optional voice reference wav (chatterbox only)
  "voiceName": "",                      // optional Kokoro voice name or ElevenLabs voice ID
  "scenes": [
    {
      "dur": 90,                         // frames at 30 fps
      "transition": "leak",              // into this scene: whip | iris | leak | path | sheet | dissolve | flash | blob | squeegee | cut
      "bg": "#F4EFE6",                   // optional flat background when there is no plate/image/video
      "plate": { "id": "hero", "vId": "v/hero", "frames": 90, "screens": { "SCR_Phone": "shots/home.png" } },  // vId: optional portrait render for 9:16
      "image": "shots/a.png",            // or "video": "clips/a.mp4" (use one of plate/image/video, or none for a gradient or "bg")
      "text": { "style": "mask", "lines": ["Meet Ember."], "accentWord": "Ember", "position": "bottom" },
      "say": "Meet Ember.", "emotion": 0.6,  // voice.py / own_audio.py add "vo" and stretch "dur" to fit
      "sfx": "audio/sfx/whoosh-1.wav", "sfxVolume": 0.5
    }
  ]
}
```

## Text styles

Kinetic: `mask` (words slide up), `blur` (letters sharpen), `number` (odometer, uses `from`, `to`, `lines[0]` as caption),
`split` (lines slide from opposite sides), `swap` (use `{}` in a line and give `words`), `list` (one item per line, highlighted in turn), `sweep` (light wipe).

Art-directed, each a complete look. Pick one and keep it for the whole film:

| Style | Looks like | Example |
|---|---|---|
| `editorial` | magazine headline, accent word italic with a hand-drawn underline | `examples/tallyroom.json` |
| `soft` | letters drift out of a blur, accent word glows | `examples/driftwell.json` |
| `slam` | tall capitals that hit the screen | `examples/halo-one.json` |
| `sticker` | each word pops in as a tilted sticker | `examples/zest-pop.json` |
| `friendly` | words slide up, marker highlight on the accent word | `examples/brightside.json` |

`text` fields. `lines`, `vLines`, `accentWord` and `position` work with every style; the rest only with the art-directed ones:

```jsonc
"text": {
  "style": "editorial", "lines": ["Get paid", "on time."],
  "vLines": ["Get paid", "on time."],       // optional line breaks for 9:16
  "accentWord": "paid",
  "kicker": "For freelancers",               // small label above the headline
  "sub": "Invoicing without the chasing",    // line below it
  "items": ["Send", "Remind", "Get paid"],   // check-marked cards that appear one by one
  "logo": "ui/logo.svg",                     // end card: image under public/, above the headline
  "button": "Start free",                    // end card: call-to-action button
  "size": 128,                               // headline px at 1080p; shrinks to fit
  "align": "left",                           // left | center | right (9:16 is always centred)
  "position": "bottom", "vPosition": "top",  // top | center | bottom; vPosition for 9:16
  "color": "#111111", "accent": "#E5412D",   // override brand text / accent colour
  "at": [6, 20]                              // frame each line appears (sticker: each word), to land on the voice
}
```

## Transitions

`whip` (fast pan), `iris` (circle opens), `leak` (light leak), `path` (shape wipe), `sheet` (two paper panels),
`dissolve` (soft fog), `flash` (flash cut with glitch slices), `blob` (colour circles), `squeegee` (glass wipe), `cut`.

Screen names: `SCR_Phone`, `SCR_Laptop`, `SCR_Monitor` (the keys in `public/plates/<id>/track.json`).
Screenshot sizes: phone 540x1160, laptop 1400x900, monitor 1600x900.

Render plates at the aspect ratio you render the film in: 1920x1080 for Landscape, 1080x1920 for Vertical.
To have both from one `film.json`, put the portrait renders in their own folder and name it in `plate.vId`.
