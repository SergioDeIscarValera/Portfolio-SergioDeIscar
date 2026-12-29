"""Very quiet, and something about to pop: plucked strings, a bassoon and a clock."""

import sys

from levare.breath import breathe
from levare.drums import Drums
from levare.engine import Sfz
from levare.mix import Channel, Desk, Master
from theme import *

song = new("Tiptoe")
T = song.track
clarinet = T("clarinet", Sfz("ClarinetSus", short="ClarinetStac"), late=6)
bells = T("bells", Sfz("Struck Idiophones/Glockenspiel.sfz"))
violins = T("violins", Sfz("SViolinPizz", fingers=3), late=3)
second = T("second", Sfz("ViolinEnsPizz", fingers=3), late=3)
violas = T("violas", Sfz("ViolaEnsPizz", fingers=3), late=3)
cellos = T("cellos", Sfz("ContrabassPizz", fingers=3), late=3)
bassoon = T("bassoon", Sfz("BassoonStac", fingers=3), late=4)
clock = T("clock", Sfz("Clock", tuned=False))
drums = Drums(song, "jazz-full")

sing(violins, 0, 100, up=12, parts="a..A")
sing(second, 0, 88, parts="a..A")
sing(clarinet, 0, 90, parts=".A..")
sing(clarinet, 0, 92, parts="..b.")
sing(bells, 0, 62, up=24, parts="...A")
for bar in (1, 3, 7, 17, 19, 21, 25, 27):  # who comes behind, on the tips of the feet
    bassoon.line(bar * BAR, "-:1 A2:.5 G#2:.5 A2:.5 -:.5 D3:.5 -:.5" if bar % 4 != 3 else "-:1 E3:.5 C#3:.5 Bb2:.5 -:.5 A2:.5 -:.5", 88)
struck(violas, 0, CHORUS, ((1, 0.3, 4), (3, 0.3, 0)), 82, 53, 69)
struck(second, SECOND, TELL + AWAY, ((1.5, 0.3, -8), (3.5, 0.3, -12)), 78, 65, 81, most=2)
for i, (beat, long, name) in enumerate(changes()):
    root = low(name)
    cellos.note(beat, root + 12, 0.6, 100)
    if long == 4:
        cellos.note(beat + 2, root + (19 if root < 33 else 7), 0.6, 90)
        if i % 4 == 3:
            cellos.line(beat + 3, "C#3:.5? E3:.5?", 84)
for bar in range(32):
    for half in range(4):
        clock.note(bar * BAR + half, "C4" if half % 2 == 0 else "D4", 0.4, 100 if half == 0 else 84)
    if bar % 4 == 3:
        drums.steps(bar * BAR, triangle="........x.......")
    if bar % 8 == 7:
        drums.steps(bar * BAR + 2, sidestick="x.x.xxx.")
for track in ("clarinet",):
    breathe(song, track)

desk = Desk(
    {
        "violins": Channel(heard=9, pan=-0.2, fx=[fx.low_cut(200)], sends={"hall": -9}),
        "second": Channel(heard=4, pan=0.35, fx=[fx.low_cut(200)], sends={"hall": -9}),
        "clarinet": Channel(heard=9, pan=0.1, fx=[fx.low_cut(140)], sends={"hall": -9}),
        "bells": Channel(heard=5, pan=0.3, sends={"hall": -8}),
        "violas": Channel(heard=5, pan=0.25, fx=[fx.low_cut(150)], sends={"hall": -9}),
        "cellos": Channel(heard=7, pan=0.05, fx=[fx.low_cut(40), fx.width(0.5)], sends={"hall": -12}),
        "bassoon": Channel(heard=6, pan=-0.3, fx=[fx.low_cut(60)], sends={"hall": -10}),
        "clock": Channel(heard=4, pan=0.15, fx=[fx.low_cut(500)], sends={"hall": -14}),
        "snare": Channel(heard=4, sends={"hall": -10}),
        "percussion": Channel(heard=3, pan=-0.4, sends={"hall": -8}),
    },
    {"hall": [fx.space("Scala Milan Opera Hall", 18, 220, 8000)]},
    master=Master(-17, genre="classical", match=0.3),
)

if __name__ == "__main__":
    sys.exit(finish("tiptoe", song, desk, ("violins", "clarinet")))
