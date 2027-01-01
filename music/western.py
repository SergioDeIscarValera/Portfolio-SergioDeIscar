"""The boss by the pool: a recorder that whistles, a guitar from the desert, and somebody who comes at a gallop."""

import sys

from levare.breath import breathe
from levare.drums import Drums
from levare.engine import Sfz
from levare.mix import Bus, Channel, Desk, Master
from theme import *

song = new("Western")
T = song.track
whistle = T("whistle", Sfz("Baroque Alto Recorder - SusVib"), late=8)
twang = T("twang", Sfz("07-black_twang"), late=6)
spanish = T("spanish", Sfz("SpanishClassicalGuitar", fingers=3), late=3)
bass = T("bass", Sfz("d_smolken_rubner_bass_pizz"), late=4)
high = T("trumpets", Sfz("TrumpetSusVib", fingers=2), late=8)
bells = T("bells", Sfz("TubularBells"))
hooves = T("hooves", Sfz("Struck Idiophones/Woodblock.sfz"), late=2)
drums = Drums(song, "jazz-full")

sing(whistle, 0, 96, parts="a..A", up=12, scoops=True)
sing(twang, 0, 100, parts=".A..", up=-12)
sing(twang, LAST, 84, parts="A", up=-12)
sing(high, BRIDGE, 82, parts="b", gate=0.9)
for start in (4, 20, LAST + 4, LAST + 20):  # the guitar answers in the hole of the tune
    twang.line(start, "-:2 D3:.5 F3:.5 A3:1", 92)
for start in (SECOND + 4, SECOND + 20):
    whistle.line(start, "-:2 D5:.5 F5:.5 A5:1", 84)
struck(spanish, 0, CHORUS, ((1, 0.3, 4), (1.5, 0.2, -14), (2, 0.3, -6), (3, 0.3, 6), (3.5, 0.2, -12)), 86, 50, 69, most=4, strum=14)
for beat, long, name in changes():
    root = low(name) + 12
    bass.note(beat, root, 0.9, 104)
    if long == 4:
        bass.note(beat + 2, root + (7 if root < 38 else -5), 0.9, 94)
for beat in (0, SECOND, BRIDGE, LAST):
    bells.note(beat, ["D4"], 6, 92)
for beat in (BRIDGE + 16, LAST + 16):
    bells.note(beat, ["D4"], 4, 76)
for bar in range(32):
    at = bar * BAR
    for beat in range(4):  # one horse, two knocks and a rest
        hooves.note(at + beat, "C4", 0.2, 96 if beat % 2 == 0 else 84)
        hooves.note(at + beat + 0.5, "D4", 0.2, 68)
        hooves.note(at + beat + 0.75, "D4", 0.2, 80)
    if bar >= 8:
        drums.steps(at, 0.25, snare="g.ggo.ggg.ggo.gg" if bar % 8 != 7 else "g.ggo.ggo.oox.xX")
        drums.steps(at, 1, kick="x.x.")
    if bar % 4 == 3:
        drums.steps(at, 0.5, tambourine="....x.xx")
drums.hit("crash", BRIDGE, 84)
drums.hit("crash", LAST, 92)
breathe(song, "whistle")
breathe(song, "trumpets")

desk = Desk(
    {
        "whistle": Channel(heard=9, pan=0.05, fx=[fx.low_cut(300)], sends={"desert": -7}),
        "twang": Channel(heard=8, pan=-0.25, fx=[fx.amp(9, 0, "Direct Cabinet N3"), fx.tremolo(6.5, 0.35), fx.low_cut(90)], sends={"spring": -5, "desert": -13}),
        "spanish": Channel(heard=6, pan=0.35, fx=[fx.low_cut(130)], sends={"desert": -15}),
        "trumpets": Channel(heard=7, pan=-0.15, fx=[fx.low_cut(200), fx.high_cut(7000)], sends={"desert": -7}),
        "bass": Channel(heard=8, fx=[fx.low_cut(40), fx.width(0)]),
        "bells": Channel(heard=5, pan=0.2, fx=[fx.low_cut(120)], sends={"desert": -8}),
        "hooves": Channel(heard=5, pan=0.3, fx=[fx.low_cut(250)], sends={"desert": -14}),
        "kick": Channel(heard=6, fx=[fx.width(0)], bus="drums"),
        "snare": Channel(heard=6, pan=-0.1, fx=[fx.low_cut(150)], sends={"desert": -15}, bus="drums"),
        "cymbals": Channel(heard=3, fx=[fx.low_cut(300)], bus="drums"),
        "percussion": Channel(heard=3, pan=-0.35, sends={"desert": -12}),
    },
    {"desert": [fx.space("Scala Milan Opera Hall", 30, 250, 7000)], "spring": [fx.space("spring", 12, 250, 5000)]},
    buses={"drums": Bus([fx.saturate(3, 0.3)])},
    master=Master(-15, genre="country", match=0.3),
)

if __name__ == "__main__":
    sys.exit(finish("western", song, desk, ("whistle", "twang", "trumpets")))
