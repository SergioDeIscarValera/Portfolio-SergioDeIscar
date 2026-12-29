"""The contest: a rock and roll band with its sax, its claps and nobody sitting down."""

import sys

from levare.band import stop
from levare.breath import breathe
from levare.drums import Drums
from levare.engine import Sfz
from levare.mix import Bus, Channel, Desk, Duck, Master
from levare.score import pitch
from levare.tonewheel import organ
from theme import *

song = new("Twist", 64)
T = song.track
lead = T("lead", Sfz("EGuitarFSBS-clean bridge 20260807", fingers=3), late=3)
second = T("second", Sfz("07-black_twang"), late=8)
chop = T("chop", Sfz("emily_basic", release=0.04, fingers=3), late=4)
bass = T("bass", Sfz("05-darkblack_pluck", fingers=3), late=2)
sax = T("sax", Sfz("Tenor Saxophone - Vibrato"), late=10)
keys = T("organ", organ("886000000", "third"))
high = T("trumpets", Sfz("TrumpetStac", fingers=3), late=3)
deep = T("trombones", Sfz("TromboneStac", fingers=3), late=3)
claps = T("claps", Sfz("body.sfz", tuned=False))
drums = Drums(song, "vintage", {"kick": "jazz", "hats": "jazz", "cymbals": "jazz", "percussion": "jazz-full"})
TWO = 128


def boogie(start, bars, velocity=100):
    """Root, third, fifth, sixth and back: the bass that made people twist."""
    for beat, long, name in changes(start, bars):
        root = low(name)
        third = 3 if "m" in name else 4
        walk = [0, 0, third, third, 7, 7, 9 if "m" not in name else 10, 7]
        for i in range(int(long * 2)):
            bass.note(beat + i / 2, root + walk[i], 0.36 if i % 4 < 2 else 0.26, velocity + (8 if i % 2 == 0 else -10))


def beat(start, bars, ride=False, fill=()):
    for bar in range(bars):
        here = start + bar * BAR
        if bar in fill:
            drums.steps(here, kick="X...X...X.......", snare="....X.X.xxoxXXXX", hat="x.x.x.x.........")
            continue
        drums.steps(here, kick="X.....x.X.....x." if bar % 2 else "X.......X.x.....", snare="....X.x.....X..." if bar % 4 != 3 else "....X.x.....X.xx")
        drums.steps(here, **({"ride": "X.x.X.x.X.x.X.x."} if ride else {"hat": "X.o.x.o.X.o.x.o."}))
        drums.steps(here, tambourine="....X.......X..." if not ride else "..x.X.x...x.X.x.")
    drums.hit("crash", start, 106)


def clapped(start, bars):
    for bar in range(bars):
        for when, how in ((1, 100), (1.5, 88), (3, 104)):
            claps.note(start + bar * BAR + when, "C#4", 0.3, how)


def stabs(start, bars, hits, velocity=100):
    struck(high, start, bars, hits, velocity, 62, 79)
    for beat_, long, name in changes(start, bars):
        root = pitch("D3") + (low(name) - pitch("D1")) % 12 - (12 if (low(name) - pitch("D1")) % 12 > 7 else 0)
        for when, length, how in hits:
            if when < long:
                deep.note(beat_ + when, [root, root + 7], length, velocity + how - 4)


# Once: the guitar says it, and the sax answers where it holds its breath.
sing(lead, FIRST, 100, scoops=True)
CHOPS = ((1, 0.2, 8), (1.5, 0.18, -12), (3, 0.2, 6), (3.5, 0.18, -14))
for start in (0, TWO):
    boogie(start, CHORUS)
    struck(chop, start, CHORUS, CHOPS, 80, 53, 74, strum=8)
    held(keys, start + BRIDGE, AWAY, 90, 55, 76, most=3)
beat(0, 16, fill=(15,))
beat(BRIDGE, 8, ride=True, fill=(7,))
beat(LAST, 8, fill=(7,))
ANSWER = "-:4 | -:3.5 A4:.5 | F4:1 -:3 | -:3 E4:.5 G4:.5 | A4:1 -:3 | -:4 | -:4 | -:1.5 D4:.5 F4:.5 G4:.5 G#4:.5 A4:.5"
sax.line(SECOND, ANSWER, 88)
clapped(SECOND, 8)
clapped(LAST, 7)
stabs(BRIDGE, AWAY, ((2.5, 0.3, -6), (3, 0.5, 4)), 92)
sax.line(LAST + 24, "-:4 | -:1 D4:.5 F4:.5 A4:.5 C5:.5 D5:.5! E5:.5", 100)

# Twice: the sax takes it, the guitar runs behind, and at the end everybody.
sing(sax, TWO, 104, parts="aA..", scoops=True)
sing(lead, TWO, 106, parts="..bA", scoops=True)
for bar in (1, 3, 5, 9, 11, 13):
    for i in range(8):  # picked fast, as a string that shakes
        lead.note(TWO + bar * BAR + 2 + i / 4, ("D4", "C#4", "F4")[(bar // 2) % 3], 0.22, 62 + 3 * i)
SIXTHS = (
    "F3:.5 A3:.5 C#4:1! -:.5 B3:.5 C#4:1 | F4:3 -:1 | Bb3:.5 D4:.5 F4:1! -:.5 E4:.5 F4:1 | E4:1.5 D4:.5 C#4:1 -:1"
    "| F3:.5 A3:.5 C#4:1! -:.5 B3:.5 C#4:1 | F4:1 A4:2.5! -:.5 | F4:.5 E4:.5 D4:1! Bb3:.5 G3:.5 E3:1 | F3:3 -:1"
).replace("C#4:1! -:.5 B3:.5 C#4:1", "D4:1! -:.5 C#4:.5 D4:1")
second.line(TWO + LAST, SIXTHS, 90)
beat(TWO, 16, fill=(7, 15))
beat(TWO + BRIDGE, 8, ride=True, fill=(7,))
beat(TWO + LAST, 7, ride=True)
clapped(TWO, 15)
clapped(TWO + LAST, 7)
stabs(TWO + 32, TELL, ((0, 0.3, 0), (2.5, 0.3, -4)), 94)
stabs(TWO + BRIDGE, AWAY, ((1.5, 0.3, -6), (3, 0.3, -4), (3.5, 0.4, 4)), 96)
stabs(TWO + LAST, TELL[:7], ((0, 0.3, 4), (1.5, 0.25, -6), (3.5, 0.4, 2)), 102)
# The last bar stops dead for two beats, and the drums throw it back to the first.
end = TWO + LAST + 28
drums.steps(end, kick="X.......X.......", snare="X.......xoxxXXXX", crash="X...............", tom_low="..............X.")
high.note(end, ["F4", "A4", "D5"], 0.4, 112)
deep.note(end, ["D3", "A3"], 0.4, 108)
# Nobody plays for a moment before what matters, but who has the tune.
for start in (0, TWO):
    stop(song, start + 29, 2, but=["lead", "sax"])
    stop(song, start + BRIDGE + 29, 2.5, but=["lead"])
for track in ("lead", "sax"):
    breathe(song, track)

desk = Desk(
    {
        "lead": Channel(heard=9, fx=[fx.amp(13, 2, "Direct Cabinet N4"), fx.bell(2650, -3, 1.2), fx.shelf_high(4500, 2), fx.compress(-16, 2.5, 12, 140)], sends={"spring": -8}),
        "second": Channel(heard=6, pan=-0.4, fx=[fx.amp(9, 0, "Direct Cabinet N3")], sends={"spring": -10}),
        "chop": Channel(heard=4, pan=0.5, fx=[fx.amp(9, 3, "Direct Cabinet N4"), fx.low_cut(220)], sends={"room": -14}),
        "bass": Channel(heard=6, fx=[fx.low_cut(55), fx.compress(-20, 3, 12, 120), fx.saturate(5, 0.4), fx.bell(800, 2.5, 0.8), fx.width(0)]),
        "sax": Channel(heard=8, pan=0.1, fx=[fx.low_cut(130), fx.saturate(9, 0.6), fx.shelf_high(2500, 4), fx.compress(-16, 2.5, 10, 140)], sends={"room": -8, "spring": -16}),
        "organ": Channel(heard=2, pan=-0.25, fx=[fx.scanner("C3"), fx.saturate(6, 0.6), fx.leslie((0, "fast")), fx.low_cut(200)], sends={"room": -12}),
        "trumpets": Channel(heard=5, pan=0.3, fx=[fx.low_cut(200), fx.saturate(4, 0.3)], sends={"room": -9}),
        "trombones": Channel(heard=4, pan=-0.3, fx=[fx.low_cut(90), fx.saturate(4, 0.3)], sends={"room": -9}),
        "claps": Channel(heard=5, pan=-0.15, fx=[fx.low_cut(200), fx.double(14, 6)], sends={"room": -6}),
        "kick": Channel(heard=8, fx=[fx.bell(62, 4, 1), fx.bell(300, -3, 0.8), fx.shelf_high(2500, 8), fx.width(0)], bus="drums"),
        "snare": Channel(heard=8, fx=[fx.low_cut(120), fx.shelf_high(5000, 3)], sends={"room": -9}, bus="drums"),
        "hats": Channel(heard=4, pan=0.2, fx=[fx.low_cut(400)], bus="drums"),
        "cymbals": Channel(heard=3, fx=[fx.low_cut(300)], sends={"room": -18}, bus="drums"),
        "toms": Channel(heard=5, fx=[fx.low_cut(60)], sends={"room": -10}, bus="drums"),
        "percussion": Channel(heard=3, pan=-0.35, fx=[fx.low_cut(500)], sends={"room": -14}),
    },
    {"spring": [fx.space("spring", 12, 250, 5000)], "room": [fx.space("Nice Drum Room", 8, 180, 9000)]},
    buses={"drums": Bus([fx.compress(-10, 2, 28, 90), fx.saturate(2, 0.3)])},
    ducks={"bass": Duck("kick", 3.0, 90)},
    master=Master(-14, like="surf", drive=1.5, fx=[fx.width(0.6)]),
)

if __name__ == "__main__":
    sys.exit(finish("twist", song, desk, ("lead", "sax")))
