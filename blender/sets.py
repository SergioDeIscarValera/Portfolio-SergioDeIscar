"""Builds the sets of the projects: blender -b --factory-startup -P blender/sets.py -- NAME out.glb

Each one repeats the framing of a scene of the film. Metres, Z up, the camera at -Y.
"""

import math
import random
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cast  # noqa: E402
from kit import Part, export  # noqa: E402

RIGHT_ANGLE = math.pi / 2


def kitchen():
    """Half past eight in the morning, somebody else's kitchen, and coffee."""
    s = Part("set")
    s.box("tile", (6, 5, .06), (0, 0, -.03))
    s.box("ceiling", (6, 5, .06), (0, 0, 2.68))
    # The back wall, open at the window.
    for x0, x1, z0, z1 in ((-3, .22, 0, 2.65), (1.42, 3, 0, 2.65), (.22, 1.42, 0, 1.08), (.22, 1.42, 2.12, 2.65)):
        s.box("wallpaper", (x1 - x0, .1, z1 - z0), ((x0 + x1) / 2, 1.70, (z0 + z1) / 2))
    for i in range(13):
        for j in range(6):
            x, z = -2.8 + i * .24 + (j % 2) * .12, 1.16 + j * .24
            behind = -2.6 < x < -1.4 and z > 1.5  # The cupboard.
            if x < .14 and not behind and math.hypot(x + 1.03, z - 2.12) > .2 and math.hypot(x + 1.05, z - 1.62) > .2:
                s.box("panel", (.045, .012, .045), (x, 1.647, z), 0, (0, math.pi / 4, 0))
    s.box("wallpaper", (.1, 5, 2.65), (-2.6, 0, 1.32))
    # Out of the window: the garden and the neighbour's wall.
    s.box("sky", (3.4, .02, 2.2), (.9, 3.6, 1.7))
    s.box("terracotta", (1.2, .04, .75), (1.25, 3.3, 1.35))
    s.box("plaster", (1.3, .05, .10), (1.25, 3.26, 1.76))
    for x, z, r in ((.30, 1.25, .34), (.52, 1.62, .30), (.18, 1.75, .28), (.70, 1.15, .25)):
        s.ball("leaves", r, (x, 2.7, z), detail=1)
    for x in (.22, .82, 1.42):
        s.box("plaster", (.055, .10, 1.10), (x, 1.66, 1.60))
    for z in (1.07, 2.13):
        s.box("plaster", (1.28, .12, .06), (.82, 1.65, z))
    # Units along the wall.
    s.box("wood", (3.2, .62, .86), (-1.2, 1.32, .43), .01)
    s.box("wood", (2.6, .62, .86), (1.7, 1.32, .43), .01)
    s.box("trim", (6, .68, .05), (0, 1.31, .885), .01)
    s.box("wood_dark", (1.1, .40, .95), (-2.0, 1.45, 2.02), .012)
    for x in (-2.27, -1.73):
        s.box("wood", (.48, .02, .85), (x, 1.236, 2.02), .012)
        s.ball("gold_dim", .02, (x + (.18 if x < -2 else -.18), 1.22, 1.68))
    # The clock and the round yellow mirror.
    s.cylinder("ink", .185, .185, .04, (-1.02, 1.63, 2.12), 24, (RIGHT_ANGLE, 0, 0))
    s.cylinder("shirt", .160, .160, .056, (-1.02, 1.62, 2.12), 24, (RIGHT_ANGLE, 0, 0))
    for k in range(12):
        a = 2 * math.pi * k / 12
        s.box("ink", (.010, .008, .030), (-1.02 + .128 * math.sin(a), 1.588, 2.12 + .128 * math.cos(a)), 0, (0, a, 0))
    s.cylinder("gold", .185, .185, .05, (-1.05, 1.62, 1.62), 22, (RIGHT_ANGLE, 0, 0))
    s.cylinder("wall_dark", .135, .135, .06, (-1.05, 1.61, 1.62), 22, (RIGHT_ANGLE, 0, 0))
    # On the units: a blender, the green bowl, the coffee machine.
    s.cylinder("steel", .09, .075, .12, (-2.05, 1.28, .97), 10)
    s.cylinder("sky", .06, .09, .24, (-2.05, 1.28, 1.15), 10)
    s.cylinder("ink", .09, .09, .03, (-2.05, 1.28, 1.285), 10)
    s.cylinder("bowl_green", .085, .15, .13, (-1.62, 1.18, .975), 14)
    s.box("ink", (.24, .26, .36), (-.02, 1.38, 1.09), .012)
    s.box("steel", (.20, .02, .10), (-.02, 1.245, 1.19), .005)
    s.cylinder("sky", .075, .085, .14, (-.02, 1.22, .985), 12)
    s.cylinder("meat", .079, .087, .08, (-.02, 1.22, .957), 12)
    # The cooker hood that cuts into the frame, and the island under it.
    s.hull("steel", [(x, y, z) for x, z in ((1.02, 1.83), (2.6, 1.83), (1.02, 1.96), (2.6, 1.96)) for y in (-.35, .55)] + [(1.55, .0, 2.65), (2.6, .0, 2.65), (1.55, .4, 2.65), (2.6, .4, 2.65)])
    for k in range(12):
        s.cylinder("plaster", .032, .032, .92, (1.06 + k * .065, .10, 1.825), 8, (RIGHT_ANGLE, 0, 0))
    s.box("wood", (1.9, .72, .86), (1.55, -.02, .43), .01)
    s.box("trim", (2.0, .80, .05), (1.55, -.02, .885), .01)
    s.cylinder("red", .08, .165, .11, (.86, .10, .965), 14)
    for x, y in ((.80, .06), (.90, .05), (.86, .15), (.94, .13), (.78, .15)):
        s.ball("tomato", .055, (x, y, 1.03), detail=1)
    s.cylinder("steel", .085, .085, .19, (1.20, .02, 1.0), 12)
    for k, (dx, tall, colour) in enumerate(((-.05, .30, "wood"), (-.02, .36, "steel"), (.02, .33, "bamboo"), (.05, .38, "ink"), (.0, .27, "wood_dark"))):
        s.tube(colour, [(1.20 + dx * .6, .02, 1.05), (1.20 + dx * 1.7, .02 + (k % 2) * .03, 1.02 + tall)], [.009, .011], 6)
        s.ball(colour, .034, (1.20 + dx * 1.8, .02 + (k % 2) * .03, 1.05 + tall), (1, .4, 1.4), 1)
    s.tube("wood", [(1.47, -.02, .905), (1.47, -.02, 1.16), (1.47, -.02, 1.20), (1.47, -.02, 1.40)], [.048, .030, .040, .026], 10)
    s.ball("wood_dark", .036, (1.47, -.02, 1.43))
    for k in range(4):
        s.cylinder("sky", .038, .038, .10, (1.05 + k * .10, -.27, .96), 9)
        s.cylinder("ink", .040, .040, .02, (1.05 + k * .10, -.27, 1.02), 9)
    s.build()
    for name, long, wide in (("clock_hour", .075, .016), ("clock_minute", .118, .011)):
        needle = Part(name, (-1.02, 1.578 if wide < .013 else 1.584, 2.12))
        needle.box("red" if wide < .013 else "ink", (wide, .006, long), (0, 0, long / 2 - .012))
        needle.build()

    # What went wrong before he came. Each piece leaves on its own.
    dice = random.Random(8)
    spill = [(-1.35, 1.12), (-.62, 1.16), (.42, 1.10), (.72, -.24), (1.62, -.28), (-1.05, 1.02), (.55, .02), (.16, 1.05)]
    for k, (x, y) in enumerate(spill):
        m = Part(f"mess_{k}", (x, y, .912))
        if k % 3 == 0:
            m.cylinder("shirt", .040, .046, .10, (0, 0, .045), 11, (RIGHT_ANGLE, 0, .6 + k))
            m.cylinder("meat", .11, .11, .006, (.10, -.06, .002), 11)
        elif k % 3 == 1:
            m.hull("shirt", [(dice.uniform(-.09, .09), dice.uniform(-.08, .08), dice.uniform(0, .13)) for _ in range(12)])
            m.hull("chair_stripe", [(.10 + dice.uniform(-.06, .06), dice.uniform(-.06, .06), dice.uniform(0, .09)) for _ in range(10)])
        else:
            for j in range(3):
                m.cylinder("cream", .105 - j * .008, .115 - j * .008, .014, (j * .02, j * .012, .012 + j * .022), 13, (.05 * j, .09 * j, 0))
            m.cylinder("red", .05, .05, .006, (.04, .02, .066), 9)
        m.build()
    for k, (x, z, r) in enumerate(((-.60, 1.55, .13), (-.25, 1.95, .10), (-1.42, 1.38, .11))):
        m = Part(f"mess_{len(spill) + k}", (x, 1.638, z))
        m.cylinder("red", r, r, .012, (0, 0, 0), 9, (RIGHT_ANGLE, 0, 0))
        for j in range(5):
            a = j * 1.3 + k
            m.cylinder("red", r * .24, r * .24, .012, (math.cos(a) * r * 1.35, 0, math.sin(a) * r * 1.35), 7, (RIGHT_ANGLE, 0, 0))
        m.build()

    body = cast.suit("wolf", tie="bow")
    body.hull("shirt", [(.148, -.150, 1.33), (.196, -.128, 1.33), (.152, -.150, 1.362), (.172, -.142, 1.380), (.194, -.124, 1.358), (.170, -.090, 1.33), (.170, -.090, 1.36)])
    mug = cast.acting_arm("wolf_arm_mug", -1, "suit", "gold", [(0, 0, 0), (-.085, -.05, -.25), (.105, -.27, -.17)])
    mug.cylinder("cream", .040, .043, .095, (.175, -.345, -.125), 12)
    mug.cylinder("red", .0445, .0445, .014, (.175, -.345, -.105), 12)
    mug.cylinder("red", .0445, .0445, .014, (.175, -.345, -.140), 12)
    mug.cylinder("meat", .036, .036, .006, (.175, -.345, -.0755), 12)
    hold = cast.acting_arm("wolf_arm_rest", 1, "suit", "gold", [(0, 0, 0), (.075, -.02, -.27), (-.085, -.20, -.24)])
    cast.stand([body, cast.wolf_head(), mug, hold], (-.42, -.10, 0), .10)


def twist():
    """The dance floor of a fifties diner."""
    s = Part("set")
    s.box("ink", (16, 14, .06), (0, 2, -.03))
    s.cylinder("stage_dark", 3.06, 3.06, .24, (0, 0, .12), 48)
    s.cylinder("stage", 3.0, 3.0, .02, (0, 0, .25), 48)
    s.cylinder("stage_dark", 1.02, 1.02, .012, (0, 0, .262), 36)
    s.cylinder("red", .52, .52, .012, (0, 0, .270), 30)
    for k in range(40):
        a = math.pi * 2 * k / 40
        long = .34 if k % 5 == 0 else .16
        s.box("red" if k % 5 == 0 else "stage_dark", (.045, long, .008), (2.62 * math.sin(a), -2.62 * math.cos(a), .262), 0, (0, 0, a))
    # The roof: two blue slopes on slanted beams.
    s.hull("beam_dark", [(-6.5, y, z) for y, z in ((-1, 3.0), (7.4, 3.0), (-1, 3.1), (7.4, 3.1))] + [(0, y, z) for y, z in ((-1, 4.15), (7.4, 4.15), (-1, 4.25), (7.4, 4.25))])
    s.hull("beam_dark", [(6.5, y, z) for y, z in ((-1, 3.0), (7.4, 3.0), (-1, 3.1), (7.4, 3.1))] + [(0, y, z) for y, z in ((-1, 4.15), (7.4, 4.15), (-1, 4.25), (7.4, 4.25))])
    for y in (3.2, 5.4):
        for side in (-1, 1):
            s.hull("beam", [(side * x, y + dy, z) for dy in (-.12, .12) for x, z in ((5.6, 2.75), (5.6, 3.15), (0, 3.85), (0, 4.13))])
    for side in (-1, 1):
        s.hull("beam", [(side * x, y, z) for y in (1.9, 2.25) for x, z in ((2.55, 1.0), (2.95, 1.0), (4.15, 4.0), (4.75, 4.0))])
    # Walls, red below and blue above, and the bar.
    s.box("bar", (13, .12, 1.9), (0, 7.4, .95))
    s.box("beam_dark", (13, .12, 2.6), (0, 7.42, 3.1))
    for x in (-4.1, 4.1):
        s.box("terracotta", (1.5, .06, 1.55), (x, 7.3, .85))
    s.box("wood_dark", (3.3, .5, 1.05), (0, 6.2, .52), .02)
    s.box("trim", (3.5, .62, .06), (0, 6.2, 1.08), .01)
    s.box("lamp", (2.9, .04, .85), (0, 7.28, 1.62))
    for row in (0, 1):
        s.box("trim", (3.0, .22, .03), (0, 7.12, 1.28 + row * .42))
        for k in range(20):
            colour = ("bottle", "red", "gold", "sky", "wood")[(k * 7 + row * 3) % 5]
            s.cylinder(colour, .040, .034, .22, (-1.38 + k * .145, 7.10, 1.41 + row * .42), 7)
            s.cylinder(colour, .014, .012, .09, (-1.38 + k * .145, 7.10, 1.56 + row * .42), 6)
    # Rough stone pillars.
    dice = random.Random(3)
    for side in (-1, 1):
        for level in range(9):
            for column in range(4):
                w = dice.uniform(.24, .34)
                s.box("stone" if dice.random() > .4 else "stone_dark", (w, dice.uniform(.4, .55), dice.uniform(.18, .24)),
                      (side * (3.25 + column * .27 - level * .022) + dice.uniform(-.03, .03), 2.75 + dice.uniform(-.06, .06), .12 + level * .215), .03, (0, dice.uniform(-.09, .09), dice.uniform(-.15, .15)))
    # Round lamps, tables and the public.
    for x, y, z in ((-2.05, 5.0, 2.0), (2.05, 5.0, 2.0), (-3.3, 6.4, 2.05), (3.3, 6.4, 2.05)):
        s.tube("ink", [(x, y, z), (x, y, 3.6)], [.010, .010], 5)
        s.ball("lamp", .115, (x, y, z), detail=2)
    for x, y in ((-2.7, 4.6), (2.7, 4.6), (-4.4, 4.9), (4.4, 4.9), (-1.75, 4.2), (1.85, 4.25)):
        s.cylinder("shirt", .40, .40, .04, (x, y, .74), 14)
        s.cylinder("ink", .04, .05, .72, (x, y, .36), 7)
        s.cylinder("lamp", .035, .035, .09, (x, y, .81), 8)
    for k in range(26):
        x = -5.2 + k * .42 + dice.uniform(-.1, .1)
        y = dice.uniform(4.7, 5.8)
        if abs(x) < .8:
            continue
        tall = dice.choice((1.02, 1.08, 1.5, 1.6))
        colour = dice.choice(("crowd", "crowd_red", "navy", "crowd", "stage_dark", "wood_dark"))
        s.loft(colour, [(x, y, 0, .15, .12), (x, y, tall * .62, .19, .13), (x, y, tall * .80, .21, .12), (x, y, tall * .86, .07, .06)], 8)
        s.ball(dice.choice(("wood", "bun", "stone")), .105, (x, y, tall * .95), (1, 1, 1.15), 1)
        s.ball(dice.choice(("ink", "wood_dark", "gold_dim")), .112, (x, y + .025, tall * .975), (1, 1, 1.02), 1)
    s.build()
    tubes = Part("neon")
    for side in (-1, 1):
        tubes.tube("neon", [(side * 2.72, 1.86, 1.0), (side * 4.42, 1.86, 4.0)], [.026, .026], 6)
    tubes.build()

    # The machine that keeps the time, on its own stand.
    m = Part("metronome", (0, 3.35, .30))
    m.box("stage_dark", (1.15, .70, .32), (0, 0, -.14), .02)
    m.hull("gold", [(x, y, z) for x, y, z in ((-.46, -.26, .02), (.46, -.26, .02), (-.46, .26, .02), (.46, .26, .02), (-.16, -.12, 1.34), (.16, -.12, 1.34), (-.16, .12, 1.34), (.16, .12, 1.34))])
    m.hull("ink", [(x, y, z) for x, y, z in ((-.27, -.232, .45), (.27, -.232, .45), (-.115, -.150, 1.22), (.115, -.150, 1.22), (0, -.1, .8))])
    for side in (-1, 1):
        m.hull("red", [(side * x, y, z) for x, z in ((.045, .69), (.055, .655), (.175, .76), (.165, .795)) for y in (-.225, -.195)])
        m.hull("red", [(side * x, y, z) for x, z in ((.02, .255), (.02, .205), (.16, .315), (.16, .145)) for y in (-.285, -.24)])
    m.box("red", (.06, .06, .075), (0, -.27, .23), .01)
    m.build()
    arm = Part("metronome_arm", (0, 3.35 - .26, .72))
    arm.box("cream", (.026, .018, .98), (0, 0, .47))
    arm.hull("cream", [(x, y, z) for x, z in ((-.085, .72), (.085, .72), (-.058, .56), (.058, .56)) for y in (-.03, .02)])
    arm.build()

    left = cast.suit("hen", "shirt", "chair_stripe")
    cast.stand([left, cast.hen_head(),
                cast.acting_arm("hen_arm_left", -1, "shirt", "gold", [(0, 0, 0), (-.06, -.19, -.17), (.05, -.42, -.03)]),
                cast.acting_arm("hen_arm_right", 1, "shirt", "gold", [(0, 0, 0), (.07, -.17, -.18), (-.03, -.40, -.06)])], (-.66, 0, .26), RIGHT_ANGLE - .45)
    cast.stand([cast.suit("wolf"), cast.wolf_head(),
                cast.acting_arm("wolf_arm_left", -1, "suit", "gold", [(0, 0, 0), (-.10, -.15, -.20), (.04, -.40, -.13)]),
                cast.acting_arm("wolf_arm_right", 1, "suit", "gold", [(0, 0, 0), (.09, -.20, -.12), (.0, -.42, .06)])], (.66, 0, .26), -RIGHT_ANGLE + .45)


def console():
    """The speech: somebody in uniform hands you the one thing that was kept safe for years."""
    s = Part("set")
    s.box("floor", (8, 7, .06), (0, 1.5, -.03))
    s.box("ceiling", (8, 7, .06), (0, 1.5, 2.55))
    s.box("kitchen", (8, .1, 2.6), (0, 4.6, 1.3))
    s.box("wallpaper", (.1, 6, 2.6), (-2.7, 1.6, 1.3))
    s.box("wallpaper", (.1, 6, 2.6), (3.0, 1.6, 1.3))
    # A pass-through full of light at the back.
    s.box("lamp", (1.7, .04, .62), (-1.05, 4.52, 1.42))
    s.box("trim", (1.86, .10, .07), (-1.05, 4.50, 1.08))
    s.box("trim", (1.86, .10, .07), (-1.05, 4.50, 1.76))
    # The butterfly on the left wall.
    s.box("wood_dark", (.03, .66, .78), (-2.63, 2.1, 1.62), .006)
    s.box("cream", (.02, .58, .70), (-2.61, 2.1, 1.62))
    for a, b, w, h, c in ((-.13, .10, .12, .13, "red"), (.13, .10, .12, .13, "red"), (-.10, -.11, .085, .10, "terracotta"), (.10, -.11, .085, .10, "terracotta")):
        s.box(c, (.012, w * 1.7, h * 1.7), (-2.595 if c == "red" else -2.589, 2.1 + a, 1.62 + b), .004, (.5 if a * b > 0 else -.5, 0, 0))
    s.box("ink", (.016, .035, .36), (-2.582, 2.1, 1.62), .004)
    # The dining corner: a round table, flowers, bamboo chairs.
    s.cylinder("bamboo", .56, .56, .04, (-1.25, 2.7, .74), 18)
    s.cylinder("cream", .50, .50, .012, (-1.25, 2.7, .768), 18)
    for a in range(4):
        s.tube("bamboo", [(-1.25, 2.7, .72), (-1.25 + math.cos(a * RIGHT_ANGLE + .6) * .33, 2.7 + math.sin(a * RIGHT_ANGLE + .6) * .33, 0)], [.03, .024], 6)
    s.cylinder("sky", .05, .07, .15, (-1.22, 2.62, .85), 10)
    for k in range(9):
        a = k * 2.4
        s.tube("leaves", [(-1.22, 2.62, .90), (-1.22 + math.cos(a) * .12, 2.62 + math.sin(a) * .09, 1.02 + (k % 3) * .04)], [.006, .006], 5)
        s.ball(("red", "cream", "pig")[k % 3], .036, (-1.22 + math.cos(a) * .13, 2.62 + math.sin(a) * .10, 1.04 + (k % 3) * .04))
    for x, y, turn in ((-1.95, 2.25, .9), (-.62, 2.95, -1.9), (-1.35, 3.45, 3.0)):
        c, n = math.cos(turn), math.sin(turn)
        at = lambda u, v, z: (x + u * c - v * n, y + u * n + v * c, z)
        s.cylinder("cream", .22, .22, .06, (x, y, .45), 10)
        for u in (-.18, .18):
            s.tube("bamboo", [at(u, -.16, .44), at(u * 1.1, -.18, 0)], [.018, .016], 6)
            s.tube("bamboo", [at(u * 1.1, .20, 0), at(u, .20, .45), at(u * .95, .25, .95)], [.018, .018, .016], 6)
        for z in (.62, .78, .94):
            s.tube("bamboo", [at(-.17, .22 + (z - .45) * .1, z), at(.17, .22 + (z - .45) * .1, z)], [.014, .014], 6)
    # The counter on the right, its curved canopy, and shelves of glass.
    s.box("panel", (1.9, .5, 1.02), (1.95, 2.9, .51), .02)
    s.box("trim", (2.05, .62, .05), (1.95, 2.88, 1.045), .01)
    s.hull("panel", [(x, y, z) for x, y in ((.80, 2.62), (3, 2.24), (.80, 4.6), (3, 4.6), (1.13, 2.34)) for z in (2.26, 2.54)])
    s.hull("trim", [(x, y, z) for x, y in ((.75, 2.6), (3, 2.2), (.75, 4.6), (3, 4.6), (1.1, 2.3)) for z in (2.20, 2.27)])
    for row in range(4):
        s.box("trim", (1.35, .20, .03), (2.25, 4.42, 1.20 + row * .28))
        for k in range(8):
            colour = ("bottle", "sky", "red", "gold_dim", "steel", "cream")[(k * 5 + row * 7) % 6]
            s.cylinder(colour, .045, .038, .13 + (k * 3 % 4) * .02, (1.68 + k * .162, 4.40, 1.285 + row * .28), 8)
    s.cylinder("steel", .08, .08, .22, (1.55, 2.85, 1.18), 12)
    s.cylinder("tomato", .06, .06, .16, (1.80, 2.85, 1.15), 10)
    # The striped armchair with an ochre cushion.
    s.box("cream", (.80, .74, .30), (1.62, 1.55, .32), .05)
    s.box("cream", (.80, .20, .62), (1.62, 1.92, .66), .06, (-.12, 0, 0))
    for k in range(6):
        s.box("chair_stripe", (.045, .015, .54), (1.30 + k * .128, 1.80, .68), 0, (-.12, 0, 0))
        s.box("chair_stripe", (.045, .015, .24), (1.30 + k * .128, 1.175, .32))
    for x in (1.20, 2.04):
        s.box("bamboo", (.09, .74, .08), (x, 1.52, .60), .02)
        s.tube("bamboo", [(x, 1.20, .58), (x, 1.20, 0)], [.028, .024], 6)
    s.box("gold_dim", (.42, .16, .38), (1.70, 1.70, .66), .06, (-.25, .2, 0))
    # The television of the boy, seen from behind: an upright screen shows the legs, and they do not reach this floor.
    s.box("wood_dark", (1.30, .34, .36), (-.24, -.42, .23), .02)
    s.box("wood_dark", (1.36, .40, .04), (-.24, -.42, .425), .01)
    s.box("ink", (.62, .03, .24), (-.24, -.60, .24), .01)
    for k in range(5):
        s.box("steel", (.50, .012, .012), (-.24, -.62, .16 + k * .04))
    for x in (-.80, .32):
        for y in (-.54, -.30):
            s.cylinder("bamboo", .022, .03, .06, (x, y, .03), 6)
    s.build()

    body = cast.suit("hen", "navy", "navy_light")
    for row, colours in enumerate((("red", "gold", "sky", "red"), ("gold", "shirt", "red", "leaves"))):
        for k, colour in enumerate(colours):
            body.box(colour, (.021, .026, .014), (.112 + k * .022, -.148 + k * .007, 1.300 - row * .017))
    body.hull("gold", [(.098, -.166, 1.345), (.190, -.138, 1.357), (.190, -.138, 1.343), (.145, -.158, 1.322), (.145, -.110, 1.345), (.110, -.120, 1.345), (.185, -.100, 1.345)])
    for side in (-1, 1):
        body.box("navy_light", (.11, .10, .014), (side * .180, 0, 1.468), .004, (0, side * .30, 0))
        body.box("gold", (.012, .07, .016), (side * .205, 0, 1.464), 0, (0, side * .30, 0))
    give = cast.acting_arm("hen_arm_give", 1, "navy", "gold", [(0, 0, 0), (.13, -.13, -.27), (.225, -.40, -.215)])
    rest = cast.acting_arm("hen_arm_rest", -1, "navy", "gold", [(0, 0, 0), (-.10, -.09, -.26), (.045, -.31, -.24)])
    cast.stand([body, cast.hen_head(), give, rest], (-.30, .10, -.28), .20, .10)

    g = Part("gadget", (.40, -.50, .985))
    g.box("gold", (.350, .030, .190), (0, 0, .118), .010)
    g.box("gold", (.350, .030, .190), (0, -.004, -.104), .010)
    g.cylinder("gold_dim", .017, .017, .320, (0, .004, .008), 10, (0, RIGHT_ANGLE, 0))
    g.box("ink", (.272, .012, .164), (0, -.0145, .118), .002)
    g.box("ink", (.186, .012, .142), (0, -.0185, -.100), .002)
    g.cylinder("ink", .017, .017, .010, (-.130, -.020, -.062), 12, (RIGHT_ANGLE, 0, 0))
    for w, h in ((.034, .012), (.012, .034)):
        g.box("ink", (w, .008, h), (-.130, -.020, -.116))
    for dx, dz, colour in ((0, .016, "ink"), (0, -.016, "ink"), (-.016, 0, "ink"), (.016, 0, "red")):
        g.cylinder(colour, .0075, .0075, .010, (.130 + dx, -.020, -.070 + dz), 10, (RIGHT_ANGLE, 0, 0))
    for side in (-1, 1):
        g.hull("red", [(side * x, y, z) for x, z in ((.006, .016), (.006, .000), (.048, .031), (.048, -.015)) for y in (-.030, -.014)])
    g.box("red", (.018, .020, .022), (0, -.024, .008), .003)
    g.build()


def trunk():
    """Seen from inside the boot of the car, looking up."""
    s = Part("set")
    # The boot: its rim below, the open lid across a corner.
    s.box("ink", (3.2, .10, .30), (0, .50, .46))
    s.box("black", (3.2, 1.2, .05), (0, -.1, .20))
    s.hull("ink", [(-1.5, .42, 1.62), (-1.6, .30, 1.10), (-.30, .52, 2.10), (-.42, .40, 2.30), (-1.7, .30, 2.4), (-1.45, .50, 1.60), (-.25, .60, 2.16)])
    s.tube("suit_light", [(-1.42, .48, 1.56), (-.80, .56, 1.86), (-.26, .60, 2.12)], [.026, .022, .026], 7)
    # The white building with its tiles.
    s.hull("plaster", [(x, y, z) for x, y in ((-4.4, 3.4), (-1.55, 4.4), (-4.4, 7), (-1.55, 7)) for z in (0, 4.15)])
    for k in range(13):
        t = k / 12
        s.cylinder("terracotta", .15, .15, .5, (-4.4 + t * 2.9, 3.4 + t * 1.0 - .02, 4.22), 7, (RIGHT_ANGLE - .3, 0, .33))
    s.box("wall_dark", (.42, .06, .34), (-2.42, 4.06, 3.35), 0, (0, 0, .34))
    for k in range(5):
        s.box("trim", (.42, .07, .02), (-2.42, 4.045, 3.22 + k * .065), 0, (0, 0, .34))
    for x, y, z, r in ((2.9, 5.2, 2.7, .8), (3.6, 5.0, 3.5, .7), (3.3, 5.6, 1.9, .8)):
        s.ball("leaves", r, (x, y, z), detail=1)
    s.build()

    d = Part("drone", (.06, 1.95, 3.35))
    d.box("gold", (.30, .40, .11), (0, 0, 0), .035)
    d.box("gold_dim", (.18, .22, .05), (0, .02, .07), .015)
    d.ball("ink", .058, (0, -.17, -.055), detail=2)
    d.cylinder("red", .024, .024, .02, (0, -.215, -.070), 10, (RIGHT_ANGLE, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.tube("gold_dim", [(sx * .12, sy * .15, 0), (sx * .36, sy * .31, .035)], [.028, .020], 7)
            d.cylinder("ink", .035, .035, .06, (sx * .36, sy * .31, .06), 9)
            d.tube("ink", [(sx * .30, sy * .27, .02), (sx * .32, sy * .28, -.12)], [.010, .008], 5)
        d.box("red", (.05, .014, .020), (sx * .09, .203, 0))
    root = d.build()
    k = 0
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = Part(f"prop_{k}", (sx * .36, sy * .31, .098), parent=root)
            p.box("cream", (.40, .034, .006), (0, 0, 0))
            p.ball("red", .016, (0, 0, .004))
            p.build()
            k += 1

    wolf = [cast.suit("wolf"), cast.wolf_head()]
    cast.hanging_arms(wolf[0], "gold")
    cast.stand(wolf, (-.42, 1.18, 0), .22, .20)
    hen = [cast.suit("hen"), cast.hen_head(), cast.acting_arm("hen_arm_pad", -1, "suit", "gold", [(0, 0, 0), (-.08, -.03, -.30), (.05, -.27, -.40)])]
    cast.hanging_arms(hen[0], "gold", sides=(1,))
    # The remote, where the film has a gun.
    pad = hen[2]
    pad.box("ink", (.20, .11, .035), (.10, -.37, -.40), .010)
    for x in (.045, .155):
        pad.cylinder("steel", .010, .010, .035, (x, -.37, -.37), 7)
    pad.tube("ink", [(.03, -.33, -.39), (.01, -.29, -.26)], [.007, .006], 5)
    pad.tube("ink", [(.17, -.33, -.39), (.19, -.29, -.26)], [.007, .006], 5)
    cast.stand(hen, (.56, 1.02, 0), -.42, .20)


def car():
    """The back seat. The two in front talk, and the signs of the road go by."""
    s = Part("set")
    # Body: roof, pillars, doors, floor, dashboard.
    s.box("vinyl", (2.0, 2.3, .06), (0, .45, 1.80), .02)
    s.box("vinyl_dark", (1.9, .10, .09), (0, 1.52, 1.75), .02)
    s.box("black", (2.0, 3.2, .06), (0, .6, .22))
    for side in (-1, 1):
        s.hull("vinyl_dark", [(side * x, y, z) for x, y, z in ((.90, 1.50, 1.78), (.97, 1.50, 1.78), (.92, 1.62, 1.74), (.90, 2.02, .98), (1.0, 2.02, .98), (.97, 2.10, .98))])
        s.hull("vinyl_dark", [(side * x, y, z) for x in (.92, 1.0) for y, z in ((.22, .98), (.36, .98), (.24, 1.80), (.34, 1.80))])
        s.box("dash", (.08, 3.0, .76), (side * .97, .6, .60), .02)
        s.box("chrome", (.05, 2.9, .035), (side * .94, .6, .985))
        s.box("vinyl", (.05, .55, .05), (side * .91, .95, .74), .015)
        s.tube("chrome", [(side * .90, 1.15, .82), (side * .86, 1.20, .82), (side * .86, 1.31, .80)], [.012, .010, .014], 6)
    s.hull("dash", [(x, y, z) for x in (-.95, .95) for y, z in ((1.42, .62), (1.46, .93), (1.60, 1.0), (2.05, 1.0), (2.05, .62))])
    s.box("chrome", (1.82, .02, .03), (0, 1.435, .80))
    s.box("ink", (.46, .02, .12), (-.45, 1.44, .89), .004, (-.13, 0, 0))
    for x in (-.56, -.40):
        s.cylinder("lamp", .045, .045, .02, (x, 1.43, .89), 14, (RIGHT_ANGLE - .13, 0, 0))
    s.box("ink", (.24, .02, .09), (.08, 1.44, .88), .004, (-.13, 0, 0))
    for x in (.0, .16):
        s.cylinder("chrome", .018, .018, .04, (x, 1.42, .86), 8, (RIGHT_ANGLE, 0, 0))
    # The bonnet.
    s.hull("dash", [(x, y, z) for x, y, z in ((-.9, 2.1, .96), (.9, 2.1, .96), (-.8, 3.4, .84), (.8, 3.4, .84), (-.8, 3.4, .5), (.8, 3.4, .5), (-.9, 2.1, .5), (.9, 2.1, .5))])
    s.box("chrome", (.03, .12, .06), (0, 3.36, .89), .008)
    # The front bench and the mirror.
    s.box("vinyl", (1.80, .20, .66), (0, .46, .62), .05, (-.10, 0, 0))
    for k in range(9):
        s.box("vinyl_dark", (.014, .012, .56), (-.8 + k * .2, .350, .60), 0, (-.10, 0, 0))
    s.box("vinyl_dark", (1.80, .10, .05), (0, .49, .955), .02)
    s.tube("chrome", [(0, 1.50, 1.74), (0, 1.42, 1.735)], [.010, .010], 6)
    s.box("ink", (.26, .035, .060), (0, 1.40, 1.725), .010)
    s.box("sky", (.235, .006, .040), (0, 1.380, 1.725))
    s.build()
    wheel = Part("wheel", (-.50, 1.20, .96))
    points = [(math.cos(a * math.pi / 9) * .20, .045 * math.sin(a * math.pi / 9), math.sin(a * math.pi / 9) * .195) for a in range(19)]
    wheel.tube("ink", points, [.014] * 19, 6)
    wheel.box("ink", (.38, .018, .030), (0, 0, 0), .006)
    wheel.cylinder("chrome", .045, .045, .03, (0, -.01, 0), 12, (RIGHT_ANGLE, 0, 0))
    wheel.build()
    cast.stand([cast.suit("hen"), cast.hen_head(),
                cast.acting_arm("hen_arm_left", 1, "suit", "gold", [(0, 0, 0), (.08, -.14, -.24), (.03, -.40, -.12)]),
                cast.acting_arm("hen_arm_right", -1, "suit", "gold", [(0, 0, 0), (-.08, -.12, -.25), (.02, -.38, -.12)])], (-.52, .74, -.36), math.pi)
    cast.stand([cast.suit("wolf"), cast.wolf_head(),
                cast.acting_arm("wolf_arm_left", 1, "suit", "gold", [(0, 0, 0), (.08, -.10, -.26), (-.06, -.28, -.33)]),
                cast.acting_arm("wolf_arm_right", -1, "suit", "gold", [(0, 0, 0), (-.08, -.12, -.25), (.05, -.32, -.20)])], (.52, .74, -.36), math.pi)

    # Outside: a straight road, and what passes.
    r = Part("road")
    r.box("asphalt", (9, 130.4, .04), (0, 60, -.02))
    r.box("verge", (90, 130, .03), (0, 60, -.05))
    for side in (-1, 1):
        r.box("plaster", (.22, 130, .10), (side * 4.6, 60, .04))
    r.build()
    lines = Part("lines")
    for k in range(18):
        lines.box("lane", (.14, 2.6, .012), (-1.9, k * 7.0 + 3, .008))
        lines.box("lane", (.14, 2.6, .012), (1.9, k * 7.0 + 3, .008))
    lines.build()
    dice = random.Random(5)
    for k in range(10):
        side = -1 if k % 2 else 1
        p = Part(f"palm_{k}", (side * dice.uniform(6.2, 7.4), k * 11, 0))
        tall = dice.uniform(6.5, 9)
        lean = dice.uniform(-.5, .5)
        p.tube("wood_dark", [(0, 0, 0), (lean * .3, 0, tall * .5), (lean, 0, tall)], [.20, .15, .12], 6)
        for j in range(9):
            a = j * .70 + k
            c, n = math.cos(a), math.sin(a)
            p.hull("palm", [(lean + c * u - n * v, c * v + n * u, tall + z) for u, v, z in ((0, 0, .12), (.9, .24, .32), (.9, -.24, .32), (.95, 0, .44), (2.1, 0, -.62), (2.0, 0, -.50))])
        p.build()
    for k in range(8):
        side = 1 if k % 2 else -1
        h = Part(f"house_{k}", (side * dice.uniform(11, 13), k * 14 + 4, 0))
        w, d, t = dice.uniform(6, 8), dice.uniform(7, 10), dice.choice((3.0, 3.4, 6.0))
        h.box(dice.choice(("plaster", "wallpaper", "terracotta", "kitchen")), (w, d, t), (0, 0, t / 2))
        h.box(dice.choice(("terracotta", "bar", "wood_dark")), (w + .5, d + .5, .3), (0, 0, t + .1))
        for j in range(3):
            for z in ([1.7] if t < 5 else [1.7, 4.4]):
                h.box("denim_dark", (.08, 1.2, 1.2), (-side * w / 2, -d / 3 + j * d / 3, z))
                h.box("denim_dark", (1.2, .08, 1.2), (-w / 3 + j * w / 3, -d / 2, z))
        h.build()
    for k in range(6):
        b = Part(f"sign_{k}", (0, 20 + k * 40, 0))
        for side in (-1, 1):
            b.box("steel", (.24, .24, 6.4), (side * 5.0, .3, 1.8), .03)
        b.box("steel", (10.4, .26, .26), (0, .3, 4.5), .03)
        b.box("steel", (10.4, .20, .20), (0, .3, 1.2), .03)
        b.box("ink", (6.3, .16, 4.16), (0, .05, 2.85), .04)
        b.build()


def shop():
    """The pawnshop: five shelves of tools, and the one on the wall that he came back for."""
    s = Part("set")
    s.box("floor_dark", (8, 6, .06), (0, 0, -.03))
    s.box("shop", (8, .1, 3.4), (0, 1.95, 1.7))
    for side in (-1, 1):
        s.box("shop", (.1, 6, 3.4), (side * 3.3, -.6, 1.7))
    s.box("shelf_dark", (8, 6, .06), (0, 0, 3.35))
    # The shelves.
    for z in (.62, 1.04, 1.46, 1.88, 2.30, 2.72):
        s.box("shelf", (4.28, .46, .035), (0, 1.62, z))
        s.box("shelf_dark", (4.32, .03, .075), (0, 1.385, z - .005))
    for x in (-2.15, 2.15):
        s.box("shelf_dark", (.06, .48, 2.80), (x, 1.62, 1.40))
    # The katana above them, on its rack.
    for x in (-.55, .55):
        s.box("wood_dark", (.05, .16, .16), (x, 1.60, 2.86))
    s.tube("shirt", [(-.10, 1.52, 2.955), (.55, 1.52, 2.965), (1.12, 1.52, 3.02)], [.017, .017, .005], 5)
    s.cylinder("gold", .055, .055, .014, (-.12, 1.52, 2.955), 10, (0, RIGHT_ANGLE, 0))
    s.tube("red", [(-.13, 1.52, 2.955), (-.52, 1.52, 2.965)], [.021, .023], 6)
    for k in range(5):
        s.box("ink", (.022, .05, .05), (-.18 - k * .075, 1.52, 2.957), 0, (.7, 0, 0))
    # Guitars on the left, over the amplifiers.
    for k, colour in enumerate(("red", "gold", "wood")):
        x, y = -2.55 - k * .19, 1.50 - k * .62
        s.loft(colour, [(x, y, z, w, .035) for z, w in ((1.10, .10), (1.16, .19), (1.32, .20), (1.44, .13), (1.56, .16), (1.64, .13), (1.68, .05))], 12, 2)
        s.box("wood_dark", (.045, .035, .66), (x, y - .026, 1.98))
        s.box("ink", (.075, .03, .14), (x, y - .021, 2.36), .01)
        s.box("ink", (.07, .012, .10), (x, y - .04, 1.34))
    for k in range(3):
        s.box("ink", (.58, .40, .50), (-2.72 - k * .12, 1.45 - k * .6, .28), .02)
        s.cylinder("shelf_dark", .17, .17, .02, (-2.72 - k * .12, 1.24 - k * .6, .28), 14, (RIGHT_ANGLE, 0, 0))
    # On the right, more goods: a television, speakers, a clover.
    s.box("shelf", (.9, .5, .04), (2.72, 1.55, .80))
    s.box("wood_dark", (.62, .42, .46), (2.72, 1.55, 1.06), .02)
    s.box("glass", (.42, .02, .32), (2.66, 1.33, 1.07), .01)
    s.box("ink", (.40, .36, .52), (2.76, 1.6, .30), .02)
    s.box("steel", (.52, .34, .14), (2.74, 1.55, 1.37), .01)
    # The glass counter, and on it what he turned down: the bat and the chainsaw.
    s.box("shelf_dark", (5.6, .62, .10), (0, -.25, .05))
    s.box("glass", (5.4, .52, .30), (0, -.25, .25))
    s.box("steel", (5.6, .62, .035), (0, -.25, .42), .008)
    s.tube("bamboo", [(-1.75, -.36, .48), (-1.25, -.30, .485), (-.78, -.24, .49)], [.020, .026, .042], 9)
    s.ball("bamboo", .030, (-1.77, -.362, .48))
    s.box("red", (.34, .20, .20), (1.32, -.25, .545), .025)
    s.box("steel", (.46, .022, .085), (.92, -.25, .52), .012)
    s.box("ink", (.475, .012, .105), (.92, -.25, .52), .012)
    s.tube("ink", [(1.22, -.25, .64), (1.26, -.25, .72), (1.42, -.25, .72), (1.46, -.25, .62)], [.016, .016, .016, .016], 6)
    s.box("steel", (.34, .30, .20), (0, -.22, .53), .015)
    s.box("ink", (.30, .02, .10), (0, -.335, .69), .01, (-.3, 0, 0))
    s.build()
    # The goods: one box for each tool. The page prints the labels.
    rows = (9, 9, 7, 7, 8)
    colours = ("cream", "gold", "bar", "cream", "beam", "gold", "cream", "bottle", "gold")
    k = 0
    for row, many in enumerate(rows):
        for column in range(many):
            b = Part(f"tool_{k}", ((column - (many - 1) / 2) * .455, 1.52, 2.30 - row * .42 + .175))
            b.box("ink", (.315, .20, .315), (0, 0, 0), .012)
            b.box(colours[(k * 4 + row) % 9], (.32, .015, .030), (0, -.096, -.142))
            b.build()
            k += 1


def balcony():
    """The boss takes a call by the pool, over the hills. This one lives on a balcony."""
    s = Part("set")
    for i in range(12):
        for j in range(7):
            s.box("terracotta" if (i + j) % 2 else "chair", (.49, .49, .04), (-2.75 + i * .5, -2.0 + j * .5, -.02), .006)
    # The rail of the balcony: posts, bars and diamonds.
    y = 1.05
    s.box("cream", (6.2, .10, .05), (0, y, .965), .012)
    s.box("cream", (6.2, .07, .05), (0, y, .12), .008)
    for k in range(5):
        s.box("cream", (.09, .09, 1.04), (-2.9 + k * 1.45, y, .52), .01)
        s.ball("gold", .060, (-2.9 + k * 1.45, y, 1.055), detail=2)
    for k in range(41):
        x = -2.9 + k * .145
        if k % 10 == 0:
            continue
        s.cylinder("cream", .011, .011, .82, (x, y, .54), 6)
        if k % 5 == 2 or k % 5 == 3:
            for z in (.50, .62):
                s.hull("cream", [(x - .042, y, z), (x + .042, y, z), (x, y, z - .058), (x, y, z + .058), (x, y - .022, z), (x, y + .022, z)])
    # The pool, its border and the far wall with the plants.
    s.box("pool", (5.4, 6.4, .04), (4.1, 5.4, .50))
    for k, (x, d, w) in enumerate(((2.3, 3.4, .9), (3.1, 4.3, 1.3), (2.6, 5.5, 1.1), (3.9, 6.6, 1.6), (2.5, 7.4, .8), (4.6, 5.0, 1.0))):
        s.box("pool_light", (w, .05, .006), (x, d, .524))
    s.box("cream", (.34, 6.9, .30), (1.25, 5.4, .44), .02)
    s.box("cream", (5.8, .34, .30), (4.1, 2.05, .44), .02)
    s.box("stone", (3.4, .6, .62), (4.9, 8.9, .72), .03)
    s.box("cream", (3.6, .7, .07), (4.9, 8.9, 1.06), .02)
    for k in range(7):
        s.ball("leaf" if k % 2 else "leaves", .42 + .12 * (k * 5 % 3), (3.5 + k * .55, 9.6, 1.05 + .15 * (k * 3 % 4)), (1.1, .8, .9), 1)
    # A table with its cloth, and what is left of lunch.
    s.box("shirt", (1.90, .72, .035), (.10, -.72, .735), .010)
    s.box("cream", (1.90, .012, .20), (.10, -1.078, .640), .004)
    for x in (-.68, .88):
        s.tube("chrome", [(x, -.72, .72), (x, -.72, 0)], [.03, .03], 8)
    s.cylinder("cup", .185, .135, .022, (-.36, -.82, .764), 22)
    s.cylinder("shirt", .130, .130, .006, (-.36, -.82, .778), 22)
    for k, (dx, dy, a) in enumerate(((-.050, .010, .5), (.030, .035, -.4), (.040, -.045, 1.3))):
        ax, ay = math.cos(a), math.sin(a)
        s.tube("carrot", [(-.36 + dx - ax * .055, -.82 + dy - ay * .055, .800), (-.36 + dx + ax * .065, -.82 + dy + ay * .065, .796)], [.020, .005], 7)
        s.hull("leaf", [(-.36 + dx - ax * r + ay * w, -.82 + dy - ay * r - ax * w, .800 + h) for r, w, h in ((.050, 0, .008), (.050, 0, -.008), (.110, .026, .012), (.120, 0, .020), (.110, -.026, .004))])
    s.box("chrome", (.012, .17, .006), (-.60, -.82, .757), 0, (0, 0, .12))
    # The chair he sits on.
    s.box("wood", (.56, .50, .05), (0, .02, .43), .01)
    s.box("wood", (.60, .05, .10), (0, .30, .88), .012)
    for x in (-.27, .27):
        s.box("wood", (.05, .05, .92), (x, .30, .46), .008)
        s.box("wood", (.05, .05, .42), (x, -.20, .21), .008)
    s.build()

    far = Part("hills")
    def ridge(colour, y, low, heights, x0, step, deep):
        for k, (a, b) in enumerate(zip(heights, heights[1:])):
            x = x0 + k * step
            far.hull(colour, [(x, y, low), (x + step, y, low), (x, y, a), (x + step, y, b), (x, y + deep, low), (x + step, y + deep, low), (x, y + deep, a), (x + step, y + deep, b)])
    ridge("haze", 46, -6, [3.2, 4.0, 3.6, 5.2, 6.4, 5.6, 7.2, 8.0, 7.0, 7.6, 6.2, 6.8, 5.4], -38, 6.4, 1.0)
    near = [1.2, 1.8, 1.6, 2.6, 3.4, 4.4, 4.8, 5.4, 5.0, 5.6, 5.2, 4.6, 4.4]
    ridge("hill", 30, -6, near, -26, 4.4, 1.0)
    ridge("hill_dark", 19, -6, [-.2, .3, .1, .7, .4, 1.1, .9, 1.6, 1.3, 1.9, 1.5], -18, 3.6, 1.0)
    for k in range(40):
        u = (k * .618034) % 1 * 11.9
        i = int(u)
        x, z = -26 + u * 4.4, near[i] + (near[i + 1] - near[i]) * (u - i)
        size = .55 + .5 * ((k * 7) % 5) / 5
        if k % 4 == 1:
            far.cylinder("hill_dark", size * .55, .05, size * 3.2, (x, 29.6, z + size * 1.1), 7)
        else:
            far.ball("hill_dark" if k % 3 else "hill", size, (x, 29.7, z + size * .35), (1.25, .6, .9), 1)
    for k in range(18):
        x = -17 + k * 1.95 + .5 * math.sin(k * 2.3)
        far.ball("hill" if k % 3 == 0 else "hill_dark", .55 + .16 * (k * 5 % 4), (x, 18.7, .25 + .085 * k + .2 * math.sin(k * 1.7)), (1.3, .6, .9), 1)
    for x, z, h in ((-10.5, .2, 3.4), (-9.2, .3, 2.7)):
        far.tube("wood_dark", [(x, 18, z), (x + .15, 18, z + h)], [.08, .06], 6)
        for j in range(7):
            a = j * .9
            far.hull("hill_dark", [(x + .15, 18, z + h + .05), (x + .15, 18.1, z + h - .05), (x + .15 + .55 * math.cos(a), 18 + .3 * math.sin(a), z + h + .22), (x + .15 + 1.05 * math.cos(a), 18 + .5 * math.sin(a), z + h - .25)])
    far.build()

    m = Part("machine", (.405, -.66, .753), -.13)
    m.hull("red", [(x, y, z) for x in (-.235, .235) for y, z in ((-.13, .008), (.13, .008), (.13, .245), (.02, .300), (-.05, .300), (-.13, .02))])
    m.box("ink", (.50, .285, .020), (0, 0, .010), .004)
    for k in range(5):
        m.box("ink", (.012, .100, .008), (-.17 + k * .025, .065, .283), 0, (-.463, 0, 0))
    m.cylinder("gold", .022, .022, .016, (.14, .065, .285), 12, (-.463, 0, 0))
    m.build()
    cast.stand(cast.horse(), (0, 0, 0))
    # The phone goes where the arm goes.
    phone, arm = bpy.data.objects["phone"], bpy.data.objects["horse_arm_phone"]
    phone.location = phone.location - arm.location
    phone.parent = arm


name, out = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
{"kitchen": kitchen, "twist": twist, "console": console, "trunk": trunk, "car": car, "shop": shop, "balcony": balcony}[name]()
export(out)
