"""Coffee in somebody else's kitchen: a nylon guitar, a stick on the rim, a vibraphone that hums."""

import sys

from levare.breath import breathe
from levare.drums import Drums
from levare.engine import Sfz
from levare.mix import Channel, Desk, Master
from theme import *

song = new("Bossa")
T = song.track
vibes = T("vibes", Sfz("Vibraphone - Hard Mallets", release=0.45), late=8)
hum = T("hum", Sfz("Shinyguitar/Programs/main.sfz", fingers=3), late=10)
flute = T("flute", Sfz("FluteSusVib", short="FluteStac"), late=8)
nylon = T("nylon", Sfz("SpanishClassicalGuitar", fingers=3), late=5)
bass = T("bass", Sfz("d_smolken_rubner_bass_pizz"), late=4)
drums = Drums(song, "brushes", {"percussion": "jazz-full"})
rim = Drums(song, "jazz")

near = []
from levare.score import voiced  # noqa: E402

for i, (beat, long, name) in enumerate(changes(0, CHORUS, JAZZ)):
    near = voiced(name, near, 55, 72, most=3)
    root = low(name)
    five = root + 7 if root < 34 else root - 5
    # Thumb on one and three, fingers on the two bars of the clave.
    for when, key, how in ((0, root, 92), (1.5, root if long == 4 else root, 66), (2, five, 88), (3.5, five, 64)):
        if when < long:
            bass.note(beat + when, key, 1.3 if when in (0, 2) else 0.4, how)
    for when in ((0, 1, 2.5, 3.5) if (beat // 4) % 2 == 0 else (0.5, 1.5, 3)):
        if when < long:
            nylon.note(beat + when, near, 0.4, 66 + (8 if when in (1, 1.5) else 0))
    nylon.note(beat, root + 12, 1.6, 74)
for bar in range(32):
    here = bar * BAR
    rim.steps(here, sidestick="x.....x.....x..." if bar % 2 == 0 else "....x.....x.....")
    drums.steps(here, shaker="x.o.x.o.x.o.x.o.", kick="o.....g.o.....g.")
    if bar % 8 == 7:
        drums.steps(here + 2, conga="..o.x.xo", conga_low="x..x....")

sing(vibes, 0, 88, parts="aA.A")
sing(hum, 0, 88, parts="aA.A", scoops=True)
sing(flute, 0, 84, parts="..b.")
flute.line(SECOND + 4, "-:1.5 A5:.5 F5:.5 D5:1.5 | -:4 | -:1 G5:.5 E5:.5 C#5:2 | -:4 | -:4", 70)
flute.line(LAST + 4, "-:1.5 A5:.5 F5:.5 D5:1.5 | -:4 | -:1 G5:.5 E5:.5 C#5:2", 70)
for track in ("vibes", "flute", "hum"):
    breathe(song, track)

desk = Desk(
    {
        "vibes": Channel(heard=8, pan=0.12, fx=[fx.low_cut(160)], sends={"room": -8}),
        "hum": Channel(heard=7, pan=0.05, fx=[fx.low_cut(100)], sends={"room": -10}),
        "flute": Channel(heard=8, pan=-0.12, fx=[fx.low_cut(250)], sends={"room": -8}),
        "nylon": Channel(heard=6, pan=-0.25, fx=[fx.low_cut(90)], sends={"room": -12}),
        "bass": Channel(heard=7, fx=[fx.low_cut(36), fx.width(0)]),
        "snare": Channel(heard=4, pan=0.2, fx=[fx.low_cut(200)], sends={"room": -10}),
        "percussion": Channel(heard=4, pan=0.35, fx=[fx.low_cut(200)], sends={"room": -14}),
        "kick": Channel(heard=4, fx=[fx.width(0)]),
    },
    {"room": [fx.space("Masonic Lodge", 10, 200, 9000)]},
    master=Master(-16, genre="latin", match=0.5),
)

if __name__ == "__main__":
    sys.exit(finish("bossa", song, desk, ("vibes", "flute")))
