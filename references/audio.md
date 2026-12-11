# Audio: three routes for the voice

Offer all three during intake and let the user choose. Music and sound effects are always generated from code
(`scripts/music.mjs`, `scripts/sfx.mjs`), whichever route they pick. "No voice, just text and music" is also fine:
leave `say` out of every scene and skip this file.

| Route | Cost | Best when | Command (inside the film folder) |
|---|---|---|---|
| A. Free local model | free | they want it automatic and private | `python $SKILL/scripts/voice.py --engine chatterbox` or `--engine kokoro` |
| B. Their ElevenLabs key | their ElevenLabs plan | they already pay for it, or want its voices without installing a model | `python $SKILL/scripts/voice.py --engine elevenlabs` |
| C. They record it | free | a founder or owner voice, another language, a real person sells better | `python $SKILL/scripts/own_audio.py <file-or-folder>` |

All three write `public/audio/vo/NN.wav`, set `vo` on the scene and stretch `dur` so the line fits.
All three need ffmpeg.

## A. Free local model

Ask before installing: both download PyTorch and model weights (several GB for Chatterbox).
Use a virtual environment so nothing else on their computer changes:

```bash
python -m venv .venv
# macOS / Linux:  source .venv/bin/activate
# Windows:        .venv\Scripts\activate
```

**Chatterbox** (expressive, can clone a voice; Python 3.10 or 3.11; MIT; a GPU helps a lot):

```bash
pip install chatterbox-tts
python $SKILL/scripts/voice.py --engine chatterbox
```

`emotion` per scene sets the energy (0.3 calm to 0.9 hyped). `"voice": "ref.wav"` in `film.json` clones a voice;
only use a recording of someone who agreed to it. Chatterbox adds an inaudible watermark to its audio.

**Kokoro** (small, fast, fine on a laptop CPU; Python 3.10 to 3.12; Apache 2.0):

```bash
pip install "kokoro>=0.9.4" soundfile
python $SKILL/scripts/voice.py --engine kokoro
```

Kokoro also uses [espeak-ng](https://github.com/espeak-ng/espeak-ng/releases) for unusual words
(`apt-get install espeak-ng`, `brew install espeak-ng`, or the `.msi` on Windows).
Set the voice with `"voiceName"` in `film.json`: `af_heart` (default), `af_bella`, `am_michael`, `bm_george`, ...
It ignores `emotion`.

The first run downloads the model weights, so it needs internet once.

## B. ElevenLabs

The key is read from the `ELEVENLABS_API_KEY` environment variable and nowhere else.

Ask the user to set it themselves, in the terminal, before starting Claude Code:

```bash
export ELEVENLABS_API_KEY=...          # macOS / Linux
$env:ELEVENLABS_API_KEY = "..."        # Windows PowerShell
```

- Never ask them to paste the key into the chat. Never write it into `film.json`, `.env` or any other file, and never print it.
- Check it is set without showing it: `python -c "import os; print(bool(os.environ.get('ELEVENLABS_API_KEY')))"`.
- Each run sends the voice lines to ElevenLabs and uses their character quota, so get the script approved first.
- `"voiceName"` in `film.json` is the voice ID (copy it from their voice library). Without it, a stock voice is used.

## C. They record it

First give them the approved script as a numbered list, one line per voice scene, with these tips:
quiet room, phone about 20 cm from the mouth, smile on the happy lines, pause a full second between lines.

They send either:

- **one file per line**, named so they sort in order (`1.m4a`, `2.m4a`, ... `10.m4a`), in one folder, or
- **one file with every line**, with a clear pause between them. It is split at the pauses.

Any common format works (wav, mp3, m4a, ogg, flac, mp4, mov).

```bash
python $SKILL/scripts/own_audio.py recording.m4a --list    # show the pieces, change nothing
python $SKILL/scripts/own_audio.py recording.m4a
python $SKILL/scripts/own_audio.py my-lines/               # folder, one file per line
```

If the number of pieces and lines differ, nothing is changed and both are listed. Adjust `--gap` (shortest pause
that splits, default 0.6 s) or `--noise` (silence level, default -35 dB; use -28 in a noisy room). Retakes or
false starts: ask for one file per line instead.

### Audio first, video second

If they already have a finished voice-over, or recorded their own words instead of yours, build the film around it:

1. `own_audio.py <file> --list` to see how many lines there are and how long each is.
2. Get the words (ask them, or transcribe with a local tool such as Whisper).
3. Write one scene per line in `film.json`, with their words in `say` and a short `dur` such as 30.
4. Run `own_audio.py`: every scene stretches to its line. Then cut the pictures and on-screen text to match.

Silent scenes (a logo, a final call to action) simply have no `say`.
