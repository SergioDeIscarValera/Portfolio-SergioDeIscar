"""The gold console: two square waves, a bass and noise. Nothing else fits in the cartridge."""

import sys

from levare.engine import Surge
from levare.mix import Channel, Desk, Master
from levare.score import chord
from theme import *

song = new("Chip")
T = song.track
DRY = (("a_amp_eg_attack", 0.0), ("a_amp_eg_release", 0.1))
SQUARE = "patches_3rdparty/Dan Maurer/Synths/Square Wave"
one = T("one", Surge(SQUARE, set=DRY))
two = T("two", Surge(SQUARE, set=DRY))
echo = T("echo", Surge(SQUARE, set=DRY))
bass = T("bass", Surge("patches_factory/Basses/Sub 2"))
kick = T("kick", Surge("patches_3rdparty/Luna/Drums/NES Kick"))
snare = T("snare", Surge("patches_3rdparty/Emu/Drums/T9 Snare", tuned=False))
hat = T("hat", Surge("patches_3rdparty/Cybersoda/Drums/Old Hat", tuned=False))

sing(one, 0, 98, up=12, gate=0.8)
for note in [n for n in one.notes if n.length >= 0.7]:  # their echo: the same voice, late and soft
    echo.note(note.start + 0.5, note.pitch, note.length - 0.4, 58)
for i, (beat, long, name) in enumerate(changes()):
    keys = [n + 60 for n in sorted((k - 60) % 12 for k in chord(name, 4)[:3])]
    for step in range(int(long * 4)):  # a chord that one voice plays
        two.note(beat + step / 4, keys[step % 3] + (12 if step % 6 > 2 else 0), 0.2, 64 if step % 4 else 80)
    root = low(name, "D2")
    for half in range(int(long * 2)):
        bass.note(beat + half / 2, root + 12 * (half % 2), 0.32, 100)
for bar in range(32):
    here = bar * BAR
    for when in (0, 2, 2.5) if bar % 2 else (0, 1.5, 2):
        kick.note(here + when, "C2", 0.2, 110)
    for when in (1, 3) if bar % 8 != 7 else (1, 2, 2.5, 3, 3.25, 3.5, 3.75):
        snare.note(here + when, "C3", 0.1, 100)
    for half in range(8):
        hat.note(here + half / 2, "C4", 0.05, 86 if half % 2 else 58)

desk = Desk(
    {
        "one": Channel(heard=9, pan=-0.1, fx=[fx.high_cut(9000)]),
        "echo": Channel(heard=4, pan=0.5, fx=[fx.high_cut(6000)]),
        "two": Channel(heard=4, pan=0.25, fx=[fx.low_cut(200), fx.high_cut(7000)]),
        "bass": Channel(heard=7, fx=[fx.saturate(6, 0.5), fx.width(0)]),
        "kick": Channel(heard=7, fx=[fx.width(0)]),
        "snare": Channel(heard=6, fx=[fx.width(0)]),
        "hat": Channel(heard=3, pan=0.15),
    },
    master=Master(-15, genre="electronic", match=0.3),
)

if __name__ == "__main__":
    sys.exit(finish("chip", song, desk, "one"))
