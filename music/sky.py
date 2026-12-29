"""Over the roofs: a bass that gallops, a saw that opens while it holds, and a lot of air."""

import sys

from levare.drums import Drums
from levare.engine import Surge
from levare.mix import Channel, Desk, Duck, Master
from levare.score import chord
from theme import *

song = new("Sky")
T = song.track
F, L = "patches_factory/", "patches_3rdparty/"
DRY = (("a_amp_eg_release", 0.35), ("send_fx_1_return", 0.0), ("send_fx_2_return", 0.0))
lead = T("lead", Surge(F + "Leads/Moogy Saw", glide=70))
pluck = T("pluck", Surge(F + "Plucks/Cuto", set=DRY))
bass = T("bass", Surge(L + "Luna/Basses/Chonky Analog Bass 1"))
pad = T("pad", Surge(F + "Polysynths/Juno-60 Strings"))
air = T("air", Surge(L + "Jacky Ligon/Pads/String Machine 2"))
drums = Drums(song, "eighties")

for pair in range(16):  # felt at 80
    here = pair * 8
    drums.steps(here, 0.5, kick="X.....x.X.......", snare="....X.......X...", hat="x.o.x.o.x.o.x.oo")
    if pair % 4 == 3:
        drums.steps(here + 6, 0.5, tom_high="xx..", tom_mid="..x.", tom_low="...X")
for beat, long, name in changes():
    root = low(name) + (12 if low(name) < 33 else 0)
    keys = sorted(chord(name, 4)[:3]) + [chord(name, 5)[0]]
    for half in range(int(long * 2)):
        bass.note(beat + half / 2, root, 0.36, 104 if half % 2 else 90)
        pluck.note(beat + half / 2, keys[(0, 2, 1, 3, 2, 1, 3, 2)[half % 8]] + 12, 0.4, 88 if half % 4 == 0 else 72)
held(pad, 0, CHORUS, 78, 50, 69)
air.line(BRIDGE, "F5:4 | A5:4 | G5:4 | F5:4 | F5:4 | A5:4 | G#5:4 | G5:4", 84)
air.line(LAST, "A5:4~ | A5:4 | Bb5:4 | A5:4 | A5:4 | F5:4 | G5:2 E5:2 | D5:3 -:1", 78)
sing(lead, 0, 104, parts="aAbA", gate=0.98)
opens = [point for bar in (1, 5, 9, 13, 16, 20, 25, 29) for point in ((bar * 4, 1500), (bar * 4 + 2.4, 7500), (bar * 4 + 3.4, 2600))]

desk = Desk(
    {
        "lead": Channel(heard=8, fx=[fx.sweep((0, 2600), *opens, resonance=0.4), fx.chorus(0.6), fx.low_cut(200)], sends={"hall": -9, "echo": -13}),
        "pluck": Channel(heard=5, pan=0.3, fx=[fx.low_cut(250), fx.high_cut(6000)], sends={"echo": -9, "hall": -14}),
        "bass": Channel(heard=7, fx=[fx.low_cut(38), fx.high_cut(1800, 1), fx.width(0)]),
        "pad": Channel(heard=4, fx=[fx.low_cut(180), fx.chorus(0.5)], sends={"hall": -10}),
        "air": Channel(heard=4, fx=[fx.low_cut(300), fx.width(1.4)], sends={"hall": -6}),
        "kick": Channel(heard=8, fx=[fx.width(0)]),
        "snare": Channel(heard=8, sends={"gate": -4}),
        "hats": Channel(heard=4, pan=-0.15, sends={"hall": -18}),
        "toms": Channel(heard=6, sends={"gate": -4}),
    },
    {"hall": [fx.space("Musikvereinsaal", 30, 280, 9000)], "gate": [fx.space("Large Wide Echo Hall", gate=0.25)], "echo": [fx.echo(1.5, 0.35), fx.low_cut(400), fx.high_cut(5000)]},
    ducks={"pad": Duck("kick", 4, 180), "bass": Duck("kick", 3, 110)},
    master=Master(-15, genre="electronic", match=0.5),
)

if __name__ == "__main__":
    sys.exit(finish("sky", song, desk, "lead"))
