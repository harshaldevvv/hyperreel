# film.json

```jsonc
{
  "brand": { "bg": "#000", "surface": "#111", "text": "#fff", "muted": "#aaa",
             "primary": "#f80", "primaryLight": "#fb6", "primaryDark": "#730", "accent": "#fd7", "font": "Manrope, sans-serif" },
  "music": "audio/music.wav",          // under public/, "" for none
  "voice": "",                          // optional voice reference wav (chatterbox only)
  "voiceName": "",                      // optional Kokoro voice name or ElevenLabs voice ID
  "scenes": [
    {
      "dur": 90,                         // frames at 30 fps
      "transition": "leak",              // whip | iris | leak | path | cut
      "plate": { "id": "hero", "frames": 90, "screens": { "SCR_Phone": "shots/home.png" } },
      "image": "shots/a.png",            // or "video": "clips/a.mp4" (use one of plate/image/video, or none for a gradient)
      "text": { "style": "mask", "lines": ["Meet Ember."], "accentWord": "Ember", "position": "bottom" },
      "say": "Meet Ember.", "emotion": 0.6,  // voice.py / own_audio.py add "vo" and stretch "dur" to fit
      "sfx": "audio/sfx/whoosh-1.wav"
    }
  ]
}
```

Text styles: `mask` (words slide up), `blur` (letters sharpen), `number` (odometer, uses `from`, `to`, `lines[0]` as caption),
`split` (lines slide from opposite sides), `swap` (use `{}` in a line and give `words`), `list` (one item per line, highlighted in turn), `sweep` (light wipe).

Screen names: `SCR_Phone`, `SCR_Laptop`, `SCR_Monitor` (the keys in `public/plates/<id>/track.json`).
Screenshot sizes: phone 540x1160, laptop 1400x900, monitor 1600x900.

Render plates at the aspect ratio you render the film in: 1920x1080 for Landscape, 1080x1920 for Vertical.
