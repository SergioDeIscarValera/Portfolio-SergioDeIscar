"""The house band: a walking bass, brushes, fingers that snap. What sounds when nobody asks for anything."""

import sys

from levare.breath import breathe
from levare.drums import Drums
from levare.engine import Sfz
from levare.mix import Bus, Channel, Desk, Master
from levare.score import pitch
from theme import *

song = new("House", 64)
SWING = 1.7
T = lambda name, sound, **more: song.track(name, sound, swing=SWING, **more)
guitar = T("guitar", Sfz("EGuitarFSBS-clean bridge 20260807", fingers=3), late=8)
cellar = T("cellar", Sfz("emily_clean", fingers=3), late=8)
vibes = T("vibes", Sfz("Vibraphone - Hard Mallets", release=0.6), late=8)
chords = T("chords", Sfz("Shinyguitar/Programs/main.sfz", release=0.08), late=6)
bass = T("bass", Sfz("d_smolken_rubner_bass_pizz"), late=4)
strings = song.track("strings", Sfz("ViolinEnsSusVib"))
snaps = song.track("snaps", Sfz("body.sfz", tuned=False))
drums = Drums(song, "brushes", swing=SWING)
TWO = 128

roots = list(changes(0, CHORUS + CHORUS))
for i, (beat, long, name) in enumerate(roots):
    root, after = low(name), low(roots[(i + 1) % len(roots)][2])
    third = root + (3 if "m" in name else 4)
    five = root + 7 if root + 7 < pitch("C3") else root - 5
    near = after + (1 if (five if long == 4 else root) >= after else -1)
    if near < pitch("E1"):
        near = after + 1
    walk = [root, third, five, near] if i % 2 == 0 else [root, five, root + 12 if root < pitch("A1") else third, near]
    if beat < TWO and long == 4:  # In two until everybody has sat down.
        bass.note(beat, root, 1.7, 96)
        bass.note(beat + 2, five, 1.4, 84)
        bass.note(beat + 3.5, near, 0.4, 66)
        continue
    for j, key in enumerate(walk if long == 4 else [root, near]):
        bass.note(beat + j, key, 0.86, 92 + (8 if j == 0 else 0) - 6 * (j % 2))
    if i % 8 == 5:
        bass.note(beat + 3.5, near, 0.3, 62)

for bar in range(64):
    here = bar * BAR
    drums.stir(here, 4, every=2, velocity=52)
    drums.steps(here, hat_pedal="....x.......x...", ride="x...x.o.x...x.o." if bar >= 32 else "................", kick="o.......g......." if bar % 4 else "o.......g.....g.")
    for when in (1, 3):
        snaps.note(here + when, "G#3" if when == 1 else "A3", 0.3, 88 if bar % 8 != 7 else 70)
    if bar % 8 == 7:
        drums.steps(here + 2, snare="g.oog.ox")

CHOPS = ((1.5, 0.35, 0), (3.5, 0.4, -8))
struck(chords, 0, CHORUS, CHOPS, 62, 53, 72, JAZZ, strum=14)
struck(chords, TWO, CHORUS, ((0.5, 0.3, -6), (2.5, 0.8, 0)), 60, 53, 72, JAZZ, strum=14)

# The low guitar first, an octave under; then the vibraphone, with the strings a long way behind.
sing(guitar, FIRST, 92, parts="aA.A", scoops=True)
sing(cellar, FIRST, 84, up=-12, parts="aA.A", scoops=True)
sing(vibes, BRIDGE, 80, parts="b")
sing(vibes, TWO, 86, parts="aA..")
sing(guitar, TWO, 92, parts="..b.", scoops=True)
sing(vibes, TWO, 88, parts="...A")
for start in (4, 12, 20, 36, 44, 52, LAST + 4, LAST + 12):  # the drop after each long note
    vibes.line(start, "-:2 D6:.5? C6:.5? A5:1?" if (start // 4) % 4 == 1 else "-:3 E5:.5? G5:.5?", 60)
for start in (TWO + 4, TWO + 20, TWO + 36, TWO + 52):
    cellar.line(start, "-:2 A3:.5 G#3:.5 G3:.5 F3:.5", 74)
held(strings, TWO + BRIDGE, AWAY + TELL[:7], 54, 57, 76, JAZZ, most=3)
for track in ("guitar", "vibes"):
    breathe(song, track, style="jazz", much=0.6)

desk = Desk(
    {
        "cellar": Channel(heard=5, pan=-0.1, fx=[fx.amp(6, 0, "Direct Cabinet N3"), fx.low_cut(90)], sends={"spring": -9}),
        "guitar": Channel(heard=9, fx=[fx.amp(5, 0, "Direct Cabinet N3"), fx.low_cut(120), fx.tremolo(1.5, 0.3), fx.compress(-18, 2.5)], sends={"spring": -7}),
        "vibes": Channel(heard=8, pan=0.2, fx=[fx.low_cut(180), fx.tremolo(1, 0.2)], sends={"hall": -9}),
        "chords": Channel(heard=4, pan=-0.35, fx=[fx.low_cut(160), fx.high_cut(5000)], sends={"room": -10}),
        "bass": Channel(heard=7, fx=[fx.low_cut(36), fx.compress(-18, 3, 15, 120), fx.width(0)], sends={"room": -20}),
        "strings": Channel(heard=3, fx=[fx.low_cut(250), fx.high_cut(6000)], sends={"hall": -5}),
        "snaps": Channel(heard=5, pan=0.1, fx=[fx.low_cut(300), fx.double(11, 5)], sends={"hall": -8}),
        "kick": Channel(heard=4, fx=[fx.width(0)]),
        "snare": Channel(heard=4, fx=[fx.low_cut(150)], sends={"room": -10}),
        "hats": Channel(heard=3, pan=0.25, sends={"room": -14}),
        "cymbals": Channel(heard=3, pan=-0.15, fx=[fx.low_cut(400)], sends={"room": -14}),
    },
    {"spring": [fx.space("spring", 14, 250, 5000)], "room": [fx.space("Masonic Lodge", 10, 200, 9000)], "hall": [fx.space("Musikvereinsaal", 30, 250, 8000)]},
    master=Master(-16, genre="jazz", match=0.5),
)

if __name__ == "__main__":
    sys.exit(finish("house", song, desk, ("guitar", "vibes")))
