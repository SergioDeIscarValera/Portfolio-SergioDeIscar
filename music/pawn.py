"""The pawnshop: a beat that weighs, a bass from the cellar, a guitar with the amplifier broken."""

import sys

from levare.breath import breathe
from levare.drums import Drums
from levare.engine import Sfz
from levare.mix import Bus, Channel, Desk, Duck, Master
from theme import *

song = new("Pawn")
T = song.track
lead = T("lead", Sfz("Heavy Single L", fingers=3), late=10)
under = T("under", Sfz("Heavy Single R", fingers=3), late=16)
bass = T("bass", Sfz("d_smolken_rubner_bass_pizz"), late=8)
sub = T("sub", Sfz("808 Bass"))
stab = T("stab", Sfz("07-black_twang", release=0.1), late=6)
bells = T("bells", Sfz("Vibraphone - Hard Mallets", release=0.4), late=10)
drums = Drums(song, "vintage", {"kick": "909", "hats": "jazz"}, late=4)

# Felt at 80: a bar of the beat is two of the tune.
for pair in range(16):
    here = pair * 8
    last = pair % 4 == 3
    drums.steps(here, 0.5, kick="X....x..X.X.....", snare="....X.......X..." if not last else "....X.....g.X.xx", hat="x.o.x.o.x.o.x.oo")
    if not last:
        drums.steps(here, 0.25, snare="..............g...........g.....")
drums.layer("snare", "909", gain=0.5)
for i, (beat, long, name) in enumerate(changes()):
    root = low(name)
    if i % 2 == 0 or long < 4 or i % 8 == 7:
        bass.note(beat, root + 12, 1.4 if long == 4 else 0.9, 104)
        sub.note(beat, root, min(long, 2.5), 100)
    if long == 4:
        bass.note(beat + 2.5, root + (12 if i % 2 else 15 if "m" in name else 16), 0.45, 84)
        bass.note(beat + 3, root + 12, 0.8, 92)
struck(stab, 0, CHORUS, ((1, 0.5, 0),), 88, 50, 67, strum=10)
sing(lead, 0, 100, parts="aAbA", scoops=True)
sing(under, 0, 92, up=-12, parts="aAbA")
for start in (4, 20, 36, 52, LAST + 4, LAST + 20):
    bells.line(start, "-:2 D5:.5 C#5:.5 D5:1", 72)
breathe(song, "lead")

desk = Desk(
    {
        "lead": Channel(heard=9, fx=[fx.high_gain(26, 90, 0), fx.high_cut(5200)], sends={"room": -8, "spring": -12}),
        "under": Channel(heard=5, pan=-0.25, fx=[fx.high_gain(14, 90, -4), fx.high_cut(3500)], sends={"room": -10}),
        "bass": Channel(heard=8, fx=[fx.low_cut(45), fx.saturate(6, 0.5), fx.width(0)]),
        "sub": Channel(heard=4, fx=[fx.high_cut(120), fx.width(0)]),
        "stab": Channel(heard=5, pan=-0.35, fx=[fx.amp(10, 0, "Direct Cabinet N3"), fx.tremolo(2, 0.5), fx.low_cut(180)], sends={"spring": -7}),
        "bells": Channel(heard=4, pan=0.35, fx=[fx.high_cut(5000)], sends={"spring": -8}),
        "kick": Channel(heard=9, fx=[fx.width(0)], bus="drums"),
        "snare": Channel(heard=8, fx=[fx.low_cut(120)], sends={"room": -10}, bus="drums"),
        "snare_909": Channel(heard=5, fx=[fx.high_cut(7000)], bus="drums"),
        "hats": Channel(heard=4, pan=0.15, fx=[fx.low_cut(400)], bus="drums"),
    },
    {"room": [fx.space("Nice Drum Room", 8, 200, 7000)], "spring": [fx.space("spring", 14, 250, 4500)]},
    buses={"drums": Bus([fx.sampler(2), fx.saturate(4, 0.4)])},
    ducks={"bass": Duck("kick", 4, 120), "sub": Duck("kick", 5, 140)},
    master=Master(-14, genre="hiphop", match=0.4, fx=[fx.vinyl(-38)]),
)

if __name__ == "__main__":
    sys.exit(finish("pawn", song, desk, "lead"))
