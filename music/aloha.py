"""Breakfast from the islands: a ukulele, a steel drum and hands on the table. Somebody at the table is not hungry."""

import sys

from levare.breath import breathe
from levare.drums import Drums
from levare.engine import Sfz
from levare.mix import Channel, Desk, Master
from levare.score import voiced
from theme import *

song = new("Aloha")
SWING = 1.35
T = lambda name, sound, **more: song.track(name, sound, swing=SWING, **more)
steel = T("steel", Sfz("jSteelDrum.sfz", release=0.4, fingers=3), late=4)
slide = T("slide", Sfz("emily_clean", glide=90), late=8)
uke = T("ukulele", Sfz("Ukulele", release=0.12, fingers=3), late=3)
bass = T("bass", Sfz("d_smolken_rubner_bass_pizz"), late=3)
hands = T("hands", Sfz("body.sfz", tuned=False))
drums = Drums(song, "jazz-full", swing=SWING)

near = []
for i, (beat, long, name) in enumerate(changes()):
    near = voiced(name, near, 60, 76, most=4)
    for when, mark in ((0, "D"), (1, "d"), (1.5, "u"), (2.5, "u"), (3, "d"), (3.5, "u")):
        if when < long:
            uke.strum(beat + when, near, 0.35 if mark != "D" else 0.5, {"D": 92, "d": 80, "u": 66}[mark], ms=12, up=mark == "u")
    root = low(name)
    bass.note(beat, root + (12 if root < 33 else 0), 0.7, 96)
    if long == 4:
        bass.note(beat + 2, root + (7 if root >= 33 else 7), 0.7, 86)
for bar in range(32):
    here = bar * BAR
    drums.steps(here, shaker="x.o.X.o.x.o.X.o.", bongo_high="....x.x.....x.x." if bar % 2 else "....x.......x.x.", bongo_low="x.......x.x.....")
    for when, key in ((1, "C4"), (3, "C4")):
        hands.note(here + when, key, 0.2, 84)
    if bar % 8 == 7:
        drums.steps(here + 2, bongo_high="xx.xx...", bongo_low="..x..xxx")
sing(steel, 0, 90, parts="aA.A")
sing(slide, 0, 96, parts="..b.", gate=1.0)
for start in (4, 20, 36, 52, LAST + 4, LAST + 20):
    slide.line(start, "-:2 A4:.5~ F4:.5~ D4:1", 70)
for track in ("steel", "slide"):
    breathe(song, track)

desk = Desk(
    {
        "steel": Channel(heard=9, pan=0.1, fx=[fx.low_cut(180), fx.bell(2600, -2)], sends={"room": -9}),
        "slide": Channel(heard=8, pan=-0.15, fx=[fx.amp(4, 0, "Direct Cabinet N3"), fx.compress(-20, 3), fx.low_cut(140), fx.tremolo(2, 0.2)], sends={"spring": -7}),
        "ukulele": Channel(heard=6, pan=-0.3, fx=[fx.low_cut(200)], sends={"room": -12}),
        "bass": Channel(heard=7, fx=[fx.low_cut(38), fx.width(0)]),
        "hands": Channel(heard=4, pan=0.2, fx=[fx.low_cut(200)], sends={"room": -9}),
        "percussion": Channel(heard=5, pan=0.3, fx=[fx.low_cut(150)], sends={"room": -12}),
    },
    {"room": [fx.space("Masonic Lodge", 8, 200, 10000)], "spring": [fx.space("spring", 12, 250, 5000)]},
    master=Master(-16, genre="folk", match=0.4),
)

if __name__ == "__main__":
    sys.exit(finish("aloha", song, desk, ("steel", "slide")))
