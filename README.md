<div align="center">

# 🎬 HyperReel

**Your AI motion designer. One skill that turns Claude into a promo video studio.**

Describe your product. Get a finished launch video: real 3D shots in Blender, kinetic typography,
cinematic transitions, an emotional voice-over and original music.

**[hyperreel.harshal.dev](https://hyperreel.harshal.dev)**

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

## It asks before it writes

HyperReel reads your repo or website first, tells you what it understood, and asks a few questions: who it is for,
what makes it better, what the viewer should do, where you will post it, and how you want the voice.
No script is written until you answer.

## Pick your voice

| | |
|---|---|
| **Free, on your computer** | [Chatterbox](https://github.com/resemble-ai/chatterbox) (expressive) or [Kokoro](https://github.com/hexgrad/kokoro) (small and fast). Claude walks you through the install. |
| **Your ElevenLabs key** | Set `ELEVENLABS_API_KEY` in your terminal. It is read from there only, never written to a file. |
| **Your own voice** | Record on your phone and send one file per line, or one file with pauses. The video is timed to your recording. |

Or no voice at all: kinetic text and music. Details in [references/audio.md](references/audio.md).

## For any kind of business

Each has its own playbook for style, shots, pacing and script angle:
SaaS, mobile apps, developer tools, physical products, food and drink, beauty, restaurants, local services,
agencies and consultants, courses, real estate, nonprofits and events.
See [references/products.md](references/products.md).

## What you need

| | |
|---|---|
| [Claude Code](https://claude.com/claude-code) | the director |
| [Blender](https://www.blender.org/download/) 4.2+ | 3D product shots |
| [Node.js](https://nodejs.org) 20+ | editing and rendering with [Remotion](https://remotion.dev) |
| [ffmpeg](https://ffmpeg.org) | audio and review sheets |
| Python 3.10 or 3.11 | only for a voice-over |

A GPU makes Blender and the voice much faster. No paid APIs are required.

## Any product, any art style

![Three art styles rendered by HyperReel](assets/styles.jpg)

- **Styles:** luxury, neon, pastel, minimal, noir, sunset, clay, or add your own
- **Products:** phone and laptop apps (with your real screenshots on screen), cans, bottles, boxes, or any `.glb` 3D model
- **Formats:** 16:9, 9:16 for Reels / Shorts / TikTok, and 1:1
- **Text:** twelve title styles (seven kinetic, five art-directed) and nine transitions, never a boring fade
- **Audio:** your choice of voice (above), plus music and sound effects generated from code, so there is nothing to license

## How it works

```
your product ─▶ Claude asks, then writes the script ─▶ Blender renders the 3D shots
             ─▶ film.json (scenes, text, voice) ─▶ Remotion edits and renders ─▶ video.mp4
```

Everything is plain code and one config file, so you can ask Claude to change any second of the video.

## Examples

Five showcase films for made-up brands, each with its own art direction. Every one is a `film.json` plus the
Blender script that models its shots, so Claude (or you) can start from the closest one.

| Brand (fictional) | Business | Look | Files in [`examples/`](examples) |
|---|---|---|---|
| Tallyroom | invoicing software | editorial paper desk | `tallyroom.json`, `tallyroom.py` |
| Driftwell | sleep app | soft night sky | `driftwell.json`, `driftwell.py` |
| Halo One | wireless headphones | studio product film | `halo-one.json`, `halo-one.py` |
| Zest Pop | sparkling soda | pop colour, stickers | `zest-pop.json`, `zest-pop.py` |
| Brightside Home | home cleaning | friendly isometric room | `brightside.json`, `brightside.py` |

Each `.py` file starts with its render command and the images it expects. Their music comes from `examples/music.mjs`.

Try the 3D stage on its own:

```bash
blender -b --factory-startup -P blender/stage.py -- --product can --style luxury --label EMBER --out shot --still 45
```

## Licence

[MIT](LICENSE). Videos you make are yours. Remotion has its [own licence](https://www.remotion.dev/license)
(free for individuals and small teams; larger companies need a paid one).

Made by [Harshal](https://harshal.dev). If HyperReel saves you an editor's invoice, leave a ⭐.
