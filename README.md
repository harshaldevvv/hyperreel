<div align="center">

# 🎬 HyperReel

**Your AI motion designer. One skill that turns Claude into a promo video studio.**

Describe your product. Get a finished launch video: real 3D shots in Blender, kinetic typography,
cinematic transitions, an emotional voice-over and original music.

![A product film made with HyperReel](assets/demo.gif)

</div>

## Made with this pipeline

The [FlowLink](https://flowlink.harshal.dev) launch film, built with Claude and Blender. HyperReel is that pipeline, packaged.

![FlowLink promo highlights](assets/flowlink.gif)

## Install

macOS / Linux:

```bash
git clone https://github.com/harshaldevvv/hyperreel ~/.claude/skills/hyperreel
```

Windows (PowerShell):

```powershell
git clone https://github.com/harshaldevvv/hyperreel "$HOME\.claude\skills\hyperreel"
```

Then open Claude Code in your project and say:

> Make a promo video for my product.

## What you need

| | |
|---|---|
| [Claude Code](https://claude.com/claude-code) | the director |
| [Blender](https://www.blender.org/download/) 4.2+ | 3D product shots |
| [Node.js](https://nodejs.org) 20+ | editing and rendering with [Remotion](https://remotion.dev) |
| [ffmpeg](https://ffmpeg.org) | audio and review sheets |
| Python 3.10 or 3.11 with `pip install chatterbox-tts` | optional voice-over, runs on your computer |

A GPU makes Blender and the voice much faster. No paid APIs are required.

## Any product, any art style

![Three art styles rendered by HyperReel](assets/styles.jpg)

- **Styles:** luxury, neon, pastel, minimal, noir, sunset, clay, or add your own
- **Products:** phone and laptop apps (with your real screenshots on screen), cans, bottles, boxes, or any `.glb` 3D model
- **Formats:** 16:9, 9:16 for Reels / Shorts / TikTok, and 1:1
- **Text:** seven kinetic type styles and four transitions, never a boring fade
- **Audio:** local expressive voice-over, plus music and sound effects generated from code, so there is nothing to license

## How it works

```
your product ─▶ Claude writes the script ─▶ Blender renders the 3D shots
             ─▶ film.json (scenes, text, voice) ─▶ Remotion edits and renders ─▶ video.mp4
```

Everything is plain code and one config file, so you can ask Claude to change any second of the video.

Try the 3D stage on its own:

```bash
blender -b --factory-startup -P blender/stage.py -- --product can --style luxury --label EMBER --out shot --still 45
```

## Licence

[MIT](LICENSE). Videos you make are yours. Remotion has its [own licence](https://www.remotion.dev/license)
(free for individuals and small teams; larger companies need a paid one).

Made by [Harshal](https://harshal.dev). If HyperReel saves you an editor's invoice, leave a ⭐.
