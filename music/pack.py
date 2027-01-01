"""Takes what the bands played to the page: python music/pack.py

One file for each scene, with its loop in takes of four bars that overlap a little, and one for all the touches,
cut so that they sound the moment they are asked for. `src/tapes.json` says where each take ends.
"""

import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile

RATE = 48000
BEAT = RATE * 60 // 160
EDGE = RATE * 3 // 20  # What each take has before and after its place.
TAKE = 16 * BEAT
OUT = Path("public/sound")
SCENES = ("house", "bossa", "western", "twist", "chip", "drive", "pawn", "sky", "aloha", "gold")
LONGEST = {"open": 4.5, "clean": 3.8, "roll": 2.2}
QUIET = {"press": -8, "jump": -7, "coin": -10, "hurt": -5, "note": -3, "wipe": -5, "cut": -7, "sign": -8, "sheet": -5, "back": -4, "reload": -4, "poke": -3, "ring": -4, "whinny": -3}


def mp3(audio, quality):
    with tempfile.NamedTemporaryFile(suffix=".wav") as raw, tempfile.NamedTemporaryFile(suffix=".mp3") as made:
        soundfile.write(raw.name, audio, RATE)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw.name, "-map_metadata", "-1", "-c:a", "libmp3lame", "-q:a", quality, made.name], check=True)
        return Path(made.name).read_bytes()


def store(name, takes):
    """One file with all the takes, one after another. Gives where each one ends."""
    takes = list(takes)
    (OUT / f"{name}.mp3").write_bytes(b"".join(takes))
    return np.cumsum([len(take) for take in takes]).tolist()


tapes = {}
OUT.mkdir(parents=True, exist_ok=True)
for name in SCENES:
    audio, rate = soundfile.read(f"out/music/{name}/{name}.wav")
    assert rate == RATE
    # The file is one turn and its first four bars again, that carry what still rang.
    head = 16 * BEAT
    turn = len(audio) // (128 * BEAT) * 128 * BEAT
    fade = RATE // 25
    curve = np.linspace(0, np.pi / 2, fade)[:, None]
    again, rest = audio[turn : turn + head].copy(), audio[head:turn]
    again[-fade:] = again[-fade:] * np.cos(curve) + audio[head - fade : head] * np.sin(curve)
    loop = np.concatenate([again, rest])
    # In takes of four bars, so that the page keeps in memory the one that sounds and not the whole song.
    round_ = np.concatenate([loop[-EDGE:], loop, loop[:EDGE]])
    with ThreadPoolExecutor() as pool:
        tapes[name] = store(name, pool.map(lambda at: mp3(round_[at : at + TAKE + 2 * EDGE], "5"), range(0, turn, TAKE)))
    jump = np.abs(np.diff(loop, axis=0)).max(1)
    seams = [np.abs(loop[0] - loop[-1]).max(), jump[head - fade - 2 : head + 2].max()]
    print(f"{name:8} {turn // BEAT // 4} bars, steps at the seams {seams[0]:.3f} {seams[1]:.3f}, and {np.quantile(jump, 0.999):.3f} in the music, {(OUT / f'{name}.mp3').stat().st_size // 1024} KB")

touches, pieces = {}, []
for file in sorted(Path("out/music/touches/cues").glob("*.wav")):
    name = file.stem
    audio, rate = soundfile.read(file)
    assert rate == RATE
    level = np.abs(audio).max(1)
    first = max(0, int(np.argmax(level > level.max() * 0.03)) - 96)
    audio, level = audio[first:], level[first:]
    last = min(len(level) - int(np.argmax(level[::-1] > level.max() * 0.006)), int(LONGEST.get(name, 1.6) * RATE))
    audio = audio[:last].copy()
    tail = min(len(audio) // 3, RATE // 2)
    audio[-tail:] *= np.linspace(1, 0, tail)[:, None] ** 2
    # As loud as each other in their loudest tenth of a second, but for the ones that come often.
    window = RATE // 10
    power = np.convolve((audio**2).mean(1), np.ones(window) / window, "same").max()
    gain = 10 ** ((-15 + QUIET.get(name, 0)) / 20) / np.sqrt(power)
    audio *= min(gain, 0.89 / np.abs(audio).max())
    touches[name] = round(len(audio) / RATE, 3)
    print(f"{name:8} {first / RATE * 1000:5.0f} ms of silence cut, {len(audio) / RATE:.2f} s")
    pieces.append(mp3(np.concatenate([np.zeros((EDGE, 2)), audio, np.zeros((EDGE, 2))]), "3"))
ends = store("touches", pieces)
index = {"tapes": tapes, "touches": {name: [end, long] for (name, long), end in zip(touches.items(), ends)}}
Path("src/tapes.json").write_text(json.dumps(index) + "\n")
print("touches", (OUT / "touches.mp3").stat().st_size // 1024, "KB")
