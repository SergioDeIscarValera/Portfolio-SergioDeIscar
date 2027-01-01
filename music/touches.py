"""What answers when something is touched. All of it in the key of the tune, so that it never argues with the band."""

import sys

from levare import fx
from levare.drums import Drums
from levare.engine import Sfz, Surge
from levare.mix import Channel, Desk, Master
from levare.score import Song
from levare.session import produce
from theme import BPM

NAMES = ["cut", "press", "sheet", "open", "shut", "note", "wipe", "ask", "yes", "no", "clean", "jump", "reload", "hurt", "coin",
         "ring", "whinny", "take", "back", "roll", "pig", "tomato", "cloud", "poke", "card", "on", "off", "sign", "horn"]  # fmt: skip
song = Song("Touches", BPM, "D minor")
at = song.form(*((name, 2 if name in ("open", "clean", "roll", "off") else 1) for name in NAMES))
T = song.track
DRY = (("a_amp_eg_attack", 0.0), ("a_amp_eg_release", 0.08), ("send_fx_1_return", 0.0), ("send_fx_2_return", 0.0))
whoosh = T("whoosh", Sfz("Whoosh", tuned=False))
door = T("door", Sfz("Door Slam", tuned=False))
body = T("body", Sfz("body.sfz", tuned=False))
marimba = T("marimba", Sfz("Struck Idiophones/Marimba.sfz"))
pizz = T("pizz", Sfz("SViolinPizz"))
harp = T("harp", Sfz("Concert Harp"))
bells = T("bells", Sfz("Struck Idiophones/Glockenspiel.sfz"))
vibes = T("vibes", Sfz("Vibraphone - Soft Mallets", release=0.6))
bassoon = T("bassoon", Sfz("BassoonStac"))
tuba = T("tuba", Sfz("TubaStac"))
guitar = T("guitar", Sfz("EGuitarFSBS-clean bridge 20260807"))
high = T("trumpets", Sfz("TrumpetStac"))
whinny = T("whinny", Sfz("TrumpetStraightMuteSus"))
deep = T("trombones", Sfz("TromboneStac"))
square = T("square", Surge("patches_3rdparty/Dan Maurer/Synths/Square Wave", set=DRY))
motor = T("motor", Surge("patches_3rdparty/Dan Maurer/Synths/Square Wave", set=DRY, glide=200))
crackle = T("crackle", Sfz("Record Crackle", tuned=False))
band = T("band", Sfz("Shinyguitar/Programs/main.sfz"))
drums = Drums(song, "jazz-full")
hit = drums.hit

whoosh.note(at["cut"], "F4", 0.8, 96)
hit("tom_low", at["cut"] + 0.5, 62)
body.note(at["press"], "A3", 0.2, 104)
hit("claves", at["press"], 60)
pizz.line(at["sheet"], "D5:.25 A5:.5", 96)
hit("cabasa", at["sheet"], 90)
# Two latches, and the light.
hit("sidestick", at["open"], 112)
hit("sidestick", at["open"] + 0.4, 104)
harp.line(at["open"] + 0.8, "D3:.125 A3:.125 D4:.125 F4:.125 A4:.125 C#5:.125 D5:.125 F5:.125 A5:.125 D6:2", 88)
bells.line(at["open"] + 1.9, "A6:.25 D7:1.5", 66)
vibes.note(at["open"] + 1.8, ["D4", "A4", "F5"], 2.5, 70)
hit("sidestick", at["shut"], 108)
door.note(at["shut"], "F4", 1, 96)
marimba.note(at["note"], "D5", 0.5, 104)
pizz.note(at["note"], "D5", 0.4, 90)
hit("cabasa", at["wipe"], 104)
hit("cabasa", at["wipe"] + 0.35, 92)
hit("cabasa", at["wipe"] + 0.7, 80)
bassoon.line(at["ask"], "D3:.5 A3:.5 G#3:.5!", 100)
pizz.note(at["yes"], ["D4", "A4", "F5"], 0.5, 104)
hit("tambourine", at["yes"], 80)
bassoon.line(at["no"], "A2:.5 D2:.75", 104)
# The tune in a hurry, and the whole band on its last note.
guitar.line(at["clean"], "D4:.25 F4:.25 A4:.5! G#4:.25 A4:.25 D5:2.5!", 108)
for when in (0, 0.5, 1, 1.5):
    hit("snare", at["clean"] + when, 60 + 24 * when)
hit("crash", at["clean"] + 1.5, 100)
hit("kick", at["clean"] + 1.5, 112)
high.note(at["clean"] + 1.5, ["F4", "A4", "D5"], 0.6, 108)
deep.note(at["clean"] + 1.5, ["D3", "A3"], 0.6, 104)
square.note(at["jump"], "D5", 0.4, 96)
square.bend((at["jump"], 0), (at["jump"] + 0.35, 12), (at["jump"] + 0.45, 0))
square.line(at["reload"], "D5:.125 F5:.125 A5:.125 D6:.125 F6:.125 A6:.35", 92)
square.note(at["hurt"], "A4", 0.8, 96)
square.bend((at["hurt"], 0), (at["hurt"] + 0.75, -14), (at["hurt"] + 0.9, 0))
square.line(at["coin"], "A5:.15 D6:.5", 78)
for k in range(16):  # two bells, and a hammer between them
    bells.note(at["ring"] + k * 0.1, "A6" if k % 2 == 0 else "C#7", 0.12, 96 if k % 2 == 0 else 84)
whinny.note(at["whinny"], "D5", 2.2, 108)
whinny.bend((at["whinny"], -3), (at["whinny"] + 0.25, 2), *((at["whinny"] + 0.25 + k * 0.11, 2 - k * 0.55 + (0.9 if k % 2 else -0.9)) for k in range(1, 17)), (at["whinny"] + 2.4, 0))
hit("claves", at["take"], 88)
bells.line(at["take"] + 0.1, "A6:.15 D7:.8", 82)
hit("conga_mute", at["back"], 104)
marimba.note(at["back"], "D4", 0.3, 84)
whoosh.note(at["roll"], "C4", 2.5, 104)
motor.line(at["roll"], "D4:.6~ A4:.8~ D4:.8", 62)
tuba.line(at["pig"], "D2:.3! D2:.25? A1:.6!", 112)
pizz.line(at["tomato"], "D5:.25 Bb4:.25 G#4:.4!", 104)
hit("guiro", at["tomato"], 90)
harp.line(at["cloud"], "D6:.15 A5:.15 F5:.15 D5:.15 A4:.8", 80)
whoosh.note(at["cloud"], "F4", 1, 60)
square.line(at["poke"], "D5:.2 A5:.2 G#5:.2 A5:.5", 88)
hit("cabasa", at["card"], 84)
bells.note(at["card"], "A6", 0.6, 76)
vibes.note(at["card"], ["D5", "A5"], 0.8, 74)
crackle.note(at["on"], "C4", 1.6, 100)
hit("rimshot", at["on"], 70)
guitar.note(at["on"] + 0.3, "D3", 1.2, 104)
guitar.bend((at["on"] + 0.3, -5), (at["on"] + 1.0, 0))
band.note(at["off"], ["D3", "A3", "F4", "C5"], 2.5, 100)
band.bend((at["off"], 0), (at["off"] + 0.5, 0), (at["off"] + 2.4, -20), (at["off"] + 3.5, 0))
hit("sidestick", at["off"], 90)
for when, long in ((0, 0.25), (0.5, 0.8)):  # the horn of the car
    high.note(at["horn"] + when, ["A4", "C#5"], long, 104)
    deep.note(at["horn"] + when, ["A3"], long, 100)
whoosh.note(at["sign"], "D4", 1.2, 92)

ROOM = {"room": -12}
HALL = {"hall": -9}
desk = Desk(
    {
        "whoosh": Channel(-6, fx=[fx.low_cut(120)]),
        "door": Channel(-5, fx=[fx.low_cut(50)], sends=ROOM),
        "body": Channel(-7, fx=[fx.low_cut(200)], sends=ROOM),
        "marimba": Channel(-5, sends=ROOM),
        "pizz": Channel(-6, sends=ROOM),
        "harp": Channel(-7, sends=HALL),
        "bells": Channel(-13, sends=HALL),
        "vibes": Channel(-9, sends=HALL),
        "bassoon": Channel(-5, sends=ROOM),
        "tuba": Channel(-4, fx=[fx.saturate(5, 0.4)], sends=ROOM),
        "guitar": Channel(-5, fx=[fx.amp(8, 0, "Direct Cabinet N3")], sends={"spring": -8}),
        "trumpets": Channel(-8, sends=ROOM),
        "whinny": Channel(-6, fx=[fx.low_cut(250)], sends=ROOM),
        "trombones": Channel(-9, sends=ROOM),
        "square": Channel(-11, fx=[fx.high_cut(8000)]),
        "motor": Channel(-16, fx=[fx.high_cut(2500), fx.tremolo(12, 0.6)]),
        "crackle": Channel(-12),
        "band": Channel(-6, fx=[fx.high_cut(5000)], sends=ROOM),
        "kick": Channel(-7), "snare": Channel(-9, sends=ROOM), "toms": Channel(-8, sends=ROOM),
        "cymbals": Channel(-14, sends=ROOM), "percussion": Channel(-8, fx=[fx.low_cut(150)], sends=ROOM),
    },
    {"room": [fx.space("Masonic Lodge", 5, 200, 9000)], "hall": [fx.space("Musikvereinsaal", 20, 250, 9000)], "spring": [fx.space("spring", 8, 250, 5000)]},
    master=Master(-16, genre="pop", match=0),
)

if __name__ == "__main__":
    sys.exit(not produce(song, desk, "out/music/touches", cues=True))
