"""What is inside the case. Nobody says it: they look, and it shines."""

import sys

from levare.breath import breathe
from levare.engine import Sfz
from levare.mix import Channel, Desk, Master
from levare.score import chord
from theme import *

song = new("Gold")
T = song.track
bowed = T("bowed", Sfz("Vibraphone - Bowed", release=0.5))
bells = T("bells", Sfz("Vibraphone - Soft Mallets"), late=6)
harp = T("harp", Sfz("Concert Harp"))
hang = T("hang", Sfz("Hang-D", fingers=1), late=4)
high = T("violins", Sfz("ViolinEnsSusVib"))
deep = T("cellos", Sfz("CelloEnsSusVib"))
floor = T("floor", Sfz("ContrabassSusVB"))
star = T("star", Sfz("Struck Idiophones/Glockenspiel.sfz"))

OWN = [57, 62, 64, 65, 67, 69, 70, 72, 74]  # the nine notes of a hang
SOFT = JAZZ | {"A7": "A7", "E7": "E7"}  # the ninth of that chord would rub against all that rings
for beat, long, name in changes(0, CHORUS, SOFT):
    tones = {k % 12 for k in chord(name)}
    mine = [k for k in OWN if k % 12 in tones]
    order = (0, 2, 1, 3, 2, 4, 3, 1)
    for half in range(int(long * 2)):
        if half % 8 in (0, 3, 6) or (half % 8 == 4 and beat % 8):
            hang.note(beat + half / 2, mine[order[half % 8] % len(mine)], 0.9, 84 if half == 0 else 64)
    keys = sorted(chord(name, 3)[:4])
    for j, key in enumerate(keys + [k + 12 for k in keys]):
        if j / 2 < long:
            harp.note(beat + j / 2, key, long - j / 2, 58 + 2 * j)
    root = low(name)
    floor.note(beat, root, long * 0.98, 62)
held(high, 0, CHORUS, 60, 62, 81, None, most=3, share=1.0)
held(deep, 0, CHORUS, 62, 45, 62, None, most=2, share=1.0)
sing(bells, 0, 92, parts="aAbA")
sing(star, 0, 54, up=24, parts="...A")
sing(bowed, 0, 80, parts="..bA", gate=1.0)
for start in (4, 20, 36, 52, BRIDGE + 28, LAST + 4, LAST + 20):
    star.line(start, "-:2 D7:.5? A6:.5? F6:1?", 60)
for track in ("bells",):
    breathe(song, track)

desk = Desk(
    {
        "bells": Channel(heard=9, fx=[fx.low_cut(160)], sends={"hall": -6}),
        "bowed": Channel(heard=4, fx=[fx.low_cut(200), fx.compress(-20, 3)], sends={"hall": -4}),
        "harp": Channel(heard=6, pan=0.15, fx=[fx.low_cut(70)], sends={"hall": -8}),
        "hang": Channel(heard=6, pan=-0.2, fx=[fx.low_cut(100)], sends={"hall": -8}),
        "violins": Channel(heard=5, pan=-0.1, fx=[fx.low_cut(250), fx.swell((0, -6), (BRIDGE, -2), (BRIDGE + 24, 2), (LAST, -2), (128, -6))], sends={"hall": -4}),
        "cellos": Channel(heard=4, pan=0.1, fx=[fx.low_cut(70)], sends={"hall": -6}),
        "floor": Channel(heard=5, fx=[fx.low_cut(34), fx.width(0.3)], sends={"hall": -12}),
        "star": Channel(heard=3, pan=0.35, sends={"hall": -3}),
    },
    {"hall": [fx.space("Musikvereinsaal", 35, 220, 8000, decay=1.6)]},
    master=Master(-17, genre="ambient", match=0.3),
)

if __name__ == "__main__":
    sys.exit(finish("gold", song, desk, "bells"))
