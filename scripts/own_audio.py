"""Build the film around the user's own recording. Needs only Python and ffmpeg.

Run inside a film folder:
  python <skill>/scripts/own_audio.py <folder>   one audio file per voice line, matched in file name order
  python <skill>/scripts/own_audio.py <file>     one recording of all lines, split where the speaker pauses

The lines are the scenes in film.json that have "say", in order. Writes the same things voice.py does:
public/audio/vo/NN.wav, "vo" on each scene, and "dur" stretched to fit.

  --list          only show the pieces and their lengths, change nothing
  --gap 0.6       shortest pause (seconds) that separates two lines in a single file
  --noise -35     level (dB) below which the recording counts as silence; try -28 for a noisy room
"""
import argparse, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice import VO_DIR, attach, load_film, seconds, spoken_scenes

AUDIO = (".wav", ".mp3", ".m4a", ".aac", ".ogg", ".opus", ".flac", ".webm", ".mp4", ".mov")
PAD = 0.12       # seconds kept around speech so first and last sounds are not clipped
MIN_PIECE = 0.25  # shorter bursts are clicks or breaths, not lines


def natural(name):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", name)]


def speech(path, noise, gap):
    """(start, end) of every stretch of sound between silences."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af",
                          f"silencedetect=noise={noise}dB:d={gap}", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    if log.returncode:
        sys.exit(f"ffmpeg could not read {path}:\n{log.stderr.strip()[-400:]}")
    total = seconds(path)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", log.stderr)]
    ends += [total] * (len(starts) - len(ends))  # file ends while still silent
    pieces, at = [], 0.0
    for a, b in zip(starts, ends):
        if a - at >= MIN_PIECE:
            pieces.append((max(0.0, at - PAD), min(total, a + PAD)))
        at = b
    if total - at >= MIN_PIECE:
        pieces.append((max(0.0, at - PAD), total))
    return pieces


def main():
    ap = argparse.ArgumentParser(description="Use your own recording as the film's voice-over.")
    ap.add_argument("source", help="audio file, or folder with one file per line")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--gap", type=float, default=0.6)
    ap.add_argument("--noise", type=float, default=-35)
    args = ap.parse_args()
    src = os.path.abspath(args.source)
    if not os.path.exists(src):
        sys.exit(f"Not found: {args.source}")
    if (os.path.normcase(src) + os.sep).startswith(os.path.normcase(os.path.abspath(VO_DIR)) + os.sep):
        sys.exit(f"{VO_DIR} is where the results go. Keep your recordings in another folder.")

    if os.path.isdir(src):
        names = sorted((n for n in os.listdir(src) if n.lower().endswith(AUDIO)), key=natural)
        pieces = [(os.path.join(src, n), None) for n in names]
    else:
        pieces = [(src, span) for span in speech(src, args.noise, args.gap)]

    def describe():
        for n, (path, span) in enumerate(pieces, 1):
            where = f"{span[0]:7.2f}s - {span[1]:7.2f}s  ({span[1] - span[0]:.1f}s)" if span else f"{seconds(path):.1f}s"
            print(f"  {n:2d}. {os.path.basename(path)}  {where}")

    if args.list:
        print(f"{len(pieces)} piece(s):")
        describe()
        return

    film = load_film()
    lines = spoken_scenes(film)
    if not lines:
        sys.exit('No scene in film.json has "say". Add the words of each recorded line as "say", in order.')
    if len(lines) == 1 and not os.path.isdir(src) and pieces:
        pieces = [(src, (pieces[0][1][0], pieces[-1][1][1]))]  # one line: pauses inside it are part of it
    if len(pieces) != len(lines):
        print(f"film.json has {len(lines)} voice line(s) but the audio has {len(pieces)} piece(s). Nothing was changed.")
        describe()
        print("Lines:")
        for n, (_, s) in enumerate(lines, 1):
            print(f"  {n:2d}. {s['say']}")
        if not os.path.isdir(src):
            print("Too many pieces: raise --gap (e.g. 1.0). Too few: lower --gap (e.g. 0.35) or raise --noise (e.g. -28).")
        sys.exit(1)

    os.makedirs(VO_DIR, exist_ok=True)
    for (i, _), (path, span) in zip(lines, pieces):
        cut = ["-ss", f"{span[0]:.3f}", "-t", f"{span[1] - span[0]:.3f}"] if span else []
        # loudnorm: phone recordings are often far quieter than the music
        subprocess.run(["ffmpeg", "-y", "-v", "error", *cut, "-i", path, "-vn", "-af", "loudnorm=I=-16:TP=-1.5",
                        "-ar", "48000", "-ac", "1", f"{VO_DIR}/{i:02d}.wav"], check=True)
        attach(film, i)


if __name__ == "__main__":
    main()
