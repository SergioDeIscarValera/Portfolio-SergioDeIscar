"""The radio of the car: a band that leans back, a sax over the road, a guitar with its foot on the pedal."""

import sys

from levare.breath import breathe
from levare.drums import Drums
from levare.engine import Sfz
from levare.mix import Bus, Channel, Desk, Duck, Master
from levare.tonewheel import organ
from theme import *

song = new("Drive", 64)
T = song.track
sax = T("sax", Sfz("Tenor Saxophone - Vibrato"), late=12)
right = T("right", organ("888400000", "third"))
pad = T("pad", organ("848000000"))
wah = T("wah", Sfz("emily_basic", release=0.03, fingers=3), late=4)
bass = T("bass", Sfz("04-babyblue_warm", fingers=3), late=6)
drums = Drums(song, "vintage", {"kick": "jazz", "hats": "jazz", "cymbals": "jazz", "percussion": "jazz-full"}, late=3)
TWO = 128

# Felt at 80, in sixteenths: two bars of the tune are one of the street, and its third beat is empty.
for pair in range(32):
    here = pair * 8
    last = pair % 4 == 3
    drums.steps(here, 0.5, kick="X..x..x.........", snare="....X..g.g..X..." if not last else "....X..g.g..X.xX", hat="x.oxx.o.x.oxx.o.")
    drums.steps(here, 0.5, hat_open="......x.......x." if last else "......x.........")
    if pair >= 16:
        drums.steps(here, 0.5, conga="..o..xo...o..xo.", conga_low="x.......x.......", tambourine="....X.......X...")
drums.hit("crash", 0, 88)
drums.hit("crash", TWO, 100)
for i, (beat, long, name) in enumerate(changes(0, CHORUS + CHORUS)):
    root = low(name) + (12 if low(name) < 30 else 0)
    ten = root + (10 if name != "Bb" and name != "F" else 9)
    if long < 4:
        bass.line(beat, "-:2", 90)
        bass.note(beat, root, 0.7, 102)
        bass.note(beat + 1.5, root + 7, 0.3, 84)
    elif i % 2 == 0:
        for when, key, length, how in ((0, root, 0.7, 108), (1.5, root, 0.35, 88), (2.5, ten, 0.35, 92), (3, root + 12, 0.6, 100)):
            bass.note(beat + when, key, length, how)
    else:
        for when, key, length, how in ((1, root, 0.4, 92), (1.5, root + 7, 0.35, 86), (2.5, root + 12, 0.35, 98), (3, ten, 0.35, 90), (3.5, root + 7, 0.3, 82)):
            bass.note(beat + when, key, length, how)
struck(wah, 0, CHORUS + CHORUS, ((0.5, 0.15, -14), (1, 0.18, -4), (1.5, 0.15, -16), (2, 0.3, 8), (3.5, 0.15, -10)), 84, 55, 74, strum=6)
held(pad, BRIDGE, AWAY, 90, 53, 72, JAZZ, most=3)
held(pad, TWO, CHORUS, 90, 53, 72, JAZZ, most=3)

sing(sax, FIRST, 100, parts="aAbA", scoops=True)
sing(right, TWO, 100, up=12, parts="aA..", gate=0.9)
sing(sax, TWO, 104, parts="..bA", scoops=True)
for start in (TWO + 4, TWO + 20, TWO + 36, TWO + 52):
    sax.line(start, "-:2 D5:.5 C5:.5 A4:1", 82)
for start in (4, 20, 36, 52, LAST + 4, LAST + 20, TWO + LAST + 4, TWO + LAST + 20):
    right.line(start, "-:2 A5:.25~ C6:.25~ D6:.5 C6:.25~ A5:.75", 90)
breathe(song, "sax")

desk = Desk(
    {
        "sax": Channel(heard=9, pan=0.05, fx=[fx.low_cut(130), fx.saturate(6, 0.5), fx.shelf_high(3000, 3), fx.compress(-16, 2.5, 10, 140)], sends={"room": -8}),
        "right": Channel(heard=7, pan=-0.2, bus="speaker"),
        "pad": Channel(heard=3, pan=-0.2, fx=[fx.low_cut(180)], bus="speaker"),
        "wah": Channel(heard=5, pan=0.4, fx=[fx.wah(rock=1), fx.amp(6, 2, "Direct Cabinet N3"), fx.low_cut(220)], sends={"room": -14}),
        "bass": Channel(heard=8, fx=[fx.low_cut(36), fx.compress(-18, 3, 12, 110), fx.saturate(5, 0.4), fx.width(0)]),
        "kick": Channel(heard=8, fx=[fx.bell(62, 4, 1), fx.shelf_high(2500, 5), fx.width(0)], bus="drums"),
        "snare": Channel(heard=8, fx=[fx.low_cut(120)], sends={"room": -11}, bus="drums"),
        "hats": Channel(heard=4, pan=0.2, fx=[fx.low_cut(400)], bus="drums"),
        "cymbals": Channel(heard=3, fx=[fx.low_cut(300)], bus="drums"),
        "percussion": Channel(heard=4, pan=-0.35, fx=[fx.low_cut(150)], sends={"room": -14}),
    },
    {"room": [fx.space("Masonic Lodge", 8, 200, 9000)]},
    buses={"drums": Bus([fx.saturate(3, 0.3)]), "speaker": Bus([fx.scanner("C3"), fx.saturate(6, 0.6), fx.leslie((0, "slow"), (TWO, "fast"), (TWO + BRIDGE, "slow"))])},
    ducks={"bass": Duck("kick", 3, 100)},
    master=Master(-15, genre="funk", match=0.5),
)

if __name__ == "__main__":
    sys.exit(finish("drive", song, desk, ("sax", "right")))
