"""Voice-over for a film, with the engine the user picked (see references/audio.md).

Run inside a film folder:  python <skill>/scripts/voice.py --engine chatterbox|kokoro|elevenlabs
For every scene in film.json that has "say", writes public/audio/vo/NN.wav, sets "vo", and
stretches "dur" so the line always fits.

film.json options:
  "voice"      chatterbox only: reference wav to clone a voice you have the right to use
  "voiceName"  kokoro voice (default af_heart) or ElevenLabs voice ID
  scene "emotion"  0.3 (calm) .. 0.9 (hyped); kokoro ignores it

ElevenLabs reads the key from the ELEVENLABS_API_KEY environment variable only.
"""
import argparse, json, math, os, subprocess, sys, tempfile, urllib.error, urllib.parse, urllib.request

VO_DIR = "public/audio/vo"
FPS = 30


def load_film():
    if not os.path.exists("film.json"):
        sys.exit("No film.json here. Run this inside a film folder (see scripts/new.mjs).")
    with open("film.json", encoding="utf-8") as f:
        return json.load(f)


def save_film(film):
    with open("film.json", "w", encoding="utf-8") as f:
        json.dump(film, f, indent=2, ensure_ascii=False)


def spoken_scenes(film):
    return [(i, s) for i, s in enumerate(film["scenes"]) if s.get("say")]


def seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def attach(film, i):
    """Point scene i at its finished voice file, make the scene long enough, and save film.json."""
    s = film["scenes"][i]
    rel = f"audio/vo/{i:02d}.wav"
    length = seconds("public/" + rel)
    s["vo"] = rel
    s["dur"] = max(s.get("dur", 0), math.ceil(length * FPS) + s.get("voAt", 6) + 10)
    save_film(film)
    print(f"{rel}  {length:.1f}s  scene {i} = {s['dur']} frames")


def chatterbox(film):
    try:
        import torch, torchaudio
        from chatterbox.tts import ChatterboxTTS
    except ImportError as e:
        sys.exit(f"Chatterbox is not installed ({e.name} missing). pip install chatterbox-tts (see references/audio.md)")
    model = ChatterboxTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")

    def speak(s, dest):
        torch.manual_seed(s.get("seed", 21))
        kw = {"exaggeration": s.get("emotion", 0.55), "cfg_weight": 0.35}
        if film.get("voice"):
            kw["audio_prompt_path"] = film["voice"]
        torchaudio.save(dest, model.generate(s["say"], **kw), model.sr)
    return speak


def kokoro(film):
    try:
        import numpy as np, soundfile as sf
        from kokoro import KPipeline
    except ImportError as e:
        sys.exit(f'Kokoro is not installed ({e.name} missing). pip install "kokoro>=0.9.4" soundfile (see references/audio.md)')
    voice = film.get("voiceName") or "af_heart"
    pipe = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")  # first letter of a voice is its language

    def speak(s, dest):
        parts = [a.cpu().numpy() if hasattr(a, "cpu") else np.asarray(a) for _, _, a in pipe(s["say"], voice=voice)]
        sf.write(dest, np.concatenate(parts), 24000)
    return speak


def elevenlabs(film):
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        sys.exit("ELEVENLABS_API_KEY is not set. Set it in your own terminal (see references/audio.md), then run again.")
    voice = film.get("voiceName") or "JBFqnCBsd6RMkjVDRZzb"  # "George", the voice ElevenLabs uses in its quickstart
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{urllib.parse.quote(voice, safe='')}?output_format=mp3_44100_128"

    def speak(s, dest):
        stability = min(0.7, max(0.3, 1 - s.get("emotion", 0.55)))  # lower stability = more expressive
        body = json.dumps({"text": s["say"], "model_id": "eleven_multilingual_v2",
                           "voice_settings": {"stability": stability, "similarity_boost": 0.75}}).encode()
        req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
        req.add_unredirected_header("xi-api-key", key)  # never forwarded if the server redirects
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                audio = r.read()
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:300].replace(key, "***")
            sys.exit(f"ElevenLabs refused the request: HTTP {e.code} {detail}")
        except urllib.error.URLError as e:
            sys.exit(f"Could not reach ElevenLabs: {e.reason}")
        with tempfile.TemporaryDirectory() as tmp:
            mp3 = os.path.join(tmp, "line.mp3")
            with open(mp3, "wb") as f:
                f.write(audio)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, dest], check=True)
    return speak


ENGINES = {"chatterbox": chatterbox, "kokoro": kokoro, "elevenlabs": elevenlabs}


def main():
    ap = argparse.ArgumentParser(description="Generate the voice-over for the film in this folder.")
    ap.add_argument("--engine", default="chatterbox", choices=sorted(ENGINES))
    args = ap.parse_args()
    film = load_film()
    lines = spoken_scenes(film)
    if not lines:
        sys.exit('No scene in film.json has "say", so there is nothing to speak.')
    speak = ENGINES[args.engine](film)
    os.makedirs(VO_DIR, exist_ok=True)
    for i, s in lines:
        speak(s, f"{VO_DIR}/{i:02d}.wav")
        attach(film, i)


if __name__ == "__main__":
    main()
