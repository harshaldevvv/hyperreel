"""Emotional voice-over with Chatterbox (open source, runs locally; `pip install chatterbox-tts`).

Run inside a film folder:  python <skill>/scripts/voice.py
For every scene in film.json that has "say", writes public/audio/vo/NN.wav, sets "vo", and
stretches "dur" so the line always fits. Per-scene "emotion" 0.3 (calm) .. 0.9 (hyped).
Optional film.json "voice": "ref.wav" clones a voice you have the right to use.
"""
import json, os, torch, torchaudio
from chatterbox.tts import ChatterboxTTS

film = json.load(open("film.json", encoding="utf-8"))
device = "cuda" if torch.cuda.is_available() else "cpu"
model = ChatterboxTTS.from_pretrained(device=device)
os.makedirs("public/audio/vo", exist_ok=True)
for i, s in enumerate(film["scenes"]):
    if not s.get("say"):
        continue
    torch.manual_seed(s.get("seed", 21))
    kw = {"exaggeration": s.get("emotion", 0.55), "cfg_weight": 0.35}
    if film.get("voice"):
        kw["audio_prompt_path"] = film["voice"]
    wav = model.generate(s["say"], **kw)
    rel = f"audio/vo/{i:02d}.wav"
    torchaudio.save("public/" + rel, wav, model.sr)
    s["vo"] = rel
    frames = int(wav.shape[-1] / model.sr * 30) + s.get("voAt", 6) + 10
    s["dur"] = max(s["dur"], frames)
    print(rel, f"{wav.shape[-1] / model.sr:.1f}s")
json.dump(film, open("film.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
