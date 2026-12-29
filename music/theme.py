"""The tune, its chords and the hands that all the bands share."""

from levare import fx
from levare.score import Song, chord, pitch, voiced

BPM = 160
BAR = 4

A = (
    "D4:.5 F4:.5 A4:1! -:.5 G#4:.5 A4:1 | D5:3 -:1 | G4:.5 Bb4:.5 D5:1! -:.5 C#5:.5 D5:1 | C#5:1.5 Bb4:.5 A4:1 -:1"
    "| D4:.5 F4:.5 A4:1! -:.5 G#4:.5 A4:1 | D5:1 F5:2.5! -:.5 | {end}"
)
OPEN = "D5:.5 C5:.5 Bb4:1! A4:.5 Bb4:.5 G4:1 | A4:3 -:1"
CLOSED = "D5:.5 C5:.5 Bb4:1! G4:.5 E4:.5 C#4:1 | D4:3 -:1"
B = (
    "D5:3 F5:1 | C5:3 -:1 | Bb4:1.5! A4:.5 Bb4:1 D5:1 | A4:3 -:1"
    "| D5:3 F5:1 | A5:2! F5:1 C5:1 | B4:1.5! G#4:.5 B4:1 D5:1 | C#5:2.5 -:1.5"
)
FIRST, SECOND, BRIDGE, LAST = 0, 32, 64, 96  # the beats where the four parts begin

ASK = ["Dm", "Dm", "Gm", "A7", "Dm", "Bb", "Gm", "A7"]
TELL = ["Dm", "Dm", "Gm", "A7", "Dm", "Bb", "Gm A7", "Dm"]
AWAY = ["Bb", "F", "Gm", "Dm", "Bb", "F", "E7", "A7"]
CHORUS = ASK + TELL + AWAY + TELL

JAZZ = {"Dm": "Dm9", "Gm": "Gm9", "A7": "A7b9", "Bb": "Bbmaj7", "F": "Fmaj7", "E7": "E7b9"}


def new(title, bars=32, **more):
    song = Song(title, BPM, "D minor", **more)
    song.form(("loop", bars))
    return song


def changes(start=0, bars=CHORUS, names=None):
    """The beat, the length and the name of each chord."""
    for i, bar in enumerate(bars):
        parts = bar.split()
        for j, name in enumerate(parts):
            yield start + i * BAR + j * BAR / len(parts), BAR / len(parts), (names or {}).get(name, name)


def sing(track, start=0, velocity=94, up=0, gate=0.95, parts="aAbA", scoops=False):
    """The tune, a letter for each eight bars: `a` asks, `A` closes, `b` is the bridge, a dot is a part that somebody else sings."""
    said = {"a": A.format(end=OPEN), "A": A.format(end=CLOSED), "b": B}
    for i, part in enumerate(parts):
        if part == ".":
            continue
        track.line(start + i * 32, said[part], velocity, gate=gate, up=up)
        if scoops:
            for bar in (1, 3, 5) if part != "b" else (0, 5):
                track.scoop(start + i * 32 + bar * BAR, by=-1, over=0.14)


def low(name, floor="E1"):
    """The root in the octave of a bass."""
    root = chord(name)[0] % 12 + 24
    while root < pitch(floor):
        root += 12
    return root


def fifth(name, root):
    return root + (6 if "b5" in name else 7) - (12 if root + 7 > pitch("C3") else 0)


def held(track, start, bars, velocity, bottom, top, names=None, most=None, share=0.97):
    """Chords that last, each voice moving as little as it can."""
    near = []
    for beat, long, name in changes(start, bars, names):
        near = voiced(name, near, bottom, top, **({"most": most} if most else {}))
        track.note(beat, near, long * share, velocity)


def struck(track, start, bars, hits, velocity, bottom, top, names=None, most=3, strum=0):
    """Chords cut short at the beats of `hits`: (beat, length, strength)."""
    near, now = [], {}
    for beat, long, name in changes(start, bars, names):
        near = voiced(name, near, bottom, top, most=most)
        for when, length, how in hits:
            if when < BAR and beat <= start + BAR * ((beat - start) // BAR) + when < beat + long:
                at = start + BAR * ((beat - start) // BAR) + when
                if strum:
                    track.strum(at, near, length, velocity + how, ms=strum, up=how < 0)
                else:
                    track.note(at, near, length, velocity + how)


def finish(name, song, desk, lead):
    from levare.session import produce

    return not produce(song, desk, f"out/music/{name}", lead=lead, loop="loop")


__all__ = ["A", "ASK", "AWAY", "B", "BAR", "BPM", "BRIDGE", "CHORUS", "CLOSED", "FIRST", "JAZZ", "LAST", "OPEN", "SECOND", "TELL",
           "changes", "fifth", "finish", "fx", "held", "low", "new", "sing", "struck"]
