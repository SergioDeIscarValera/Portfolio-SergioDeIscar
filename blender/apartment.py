"""Builds the apartment and its cast: blender -b --factory-startup -P blender/apartment.py -- out.glb

The room follows the camera set-ups of the breakfast scene. Metres, Z up, the hallway at -Y.
"""

import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cast  # noqa: E402
from kit import Part, export  # noqa: E402

LEFT, RIGHT, FRONT, BAR, BACK = -1.6, 2.9, -3.2, 1.9, 4.3
HIGH = 2.75
ENTRY = 0.70  # The middle of the entrance door.


def wall_x(part, colour, y, x0, x1, holes=(), thick=0.12, high=HIGH):
    """A wall along X with holes given as (x0, x1, z0, z1)."""
    x = x0
    for a, b, low, top in sorted(holes):
        if a > x:
            part.box(colour, (a - x, thick, high), ((a + x) / 2, y, high / 2))
        if low > 0:
            part.box(colour, (b - a, thick, low), ((a + b) / 2, y, low / 2))
        if top < high:
            part.box(colour, (b - a, thick, high - top), ((a + b) / 2, y, (high + top) / 2))
        x = b
    if x1 > x:
        part.box(colour, (x1 - x, thick, high), ((x + x1) / 2, y, high / 2))


def panelled(part, colour, dark, wide, high, at, depth=0.045, along="x"):
    """A door leaf with one tall recessed panel."""
    x, y, z = at
    turn = (0, 0, 0) if along == "x" else (0, 0, math.pi / 2)
    part.box(colour, (wide, depth, high), (x, y, z + high / 2), .006, turn)
    for off, size in ((-1, (wide - .20, .012, .03)), (1, (wide - .20, .012, .03))):
        for face in (-1, 1):
            shift = face * (depth / 2 + .004)
            spot = (x, y + shift, z + high / 2 + off * (high / 2 - .14)) if along == "x" else (x + shift, y, z + high / 2 + off * (high / 2 - .14))
            part.box(dark, size, spot, 0, turn)
    for off in (-1, 1):
        for face in (-1, 1):
            shift = face * (depth / 2 + .004)
            side = off * (wide / 2 - .11)
            spot = (x + side, y + shift, z + high / 2) if along == "x" else (x + shift, y + side, z + high / 2)
            part.box(dark, (.03, .012, high - .28), spot, 0, turn)


def frame(part, colour, wide, high, at, along="x", proud=.17):
    x, y, _ = at
    turn = (0, 0, 0) if along == "x" else (0, 0, math.pi / 2)
    for off in (-1, 1):
        side = off * (wide / 2 + .045)
        spot = (x + side, y, high / 2) if along == "x" else (x, y + side, high / 2)
        part.box(colour, (.09, proud, high), spot, .008, turn)
    part.box(colour, (wide + .22, proud + .02, .11), (x, y, high + .055), .01, turn)


def room():
    s = Part("set")
    depth, wide = BAR - FRONT, RIGHT - LEFT
    middle = (LEFT + RIGHT) / 2
    # Boards, laid in two browns.
    boards = 15
    for k in range(boards):
        w = wide / boards
        s.box("floor" if k % 2 else "floor_dark", (w, BACK - FRONT, .06), (LEFT + w * (k + .5), (BACK + FRONT) / 2, -.03))
    s.box("ceiling", (wide + .2, BACK - FRONT + .2, .06), (middle, (BACK + FRONT) / 2, HIGH + .03))
    wall_x(s, "wall", FRONT, LEFT, RIGHT, [(ENTRY - .50, ENTRY + .50, 0, 2.11)])
    s.box("wall", (.12, depth, HIGH), (LEFT - .06, (FRONT + BAR) / 2, HIGH / 2))
    s.box("wall", (.12, depth, HIGH), (RIGHT + .06, (FRONT + BAR) / 2, HIGH / 2))
    # The opening to the kitchen, with its bar and the pillar beside it.
    wall_x(s, "wall", BAR, LEFT, RIGHT, [(-1.25, 1.55, .88, 2.22), (1.74, 2.70, 0, 2.22)])
    s.box("trim", (2.98, .46, .05), (.15, BAR + .06, .905), .008)
    s.box("trim", (2.98, .16, .09), (.15, BAR, 2.255), .008)
    s.box("trim", (.08, .18, 1.34), (-1.275, BAR, 1.58), .008)
    s.box("trim", (.06, .18, 2.24), (1.76, BAR, 1.12), .008)
    s.box("trim", (1.02, .16, .09), (2.24, BAR, 2.255), .008)
    # Doors and trims.
    frame(s, "trim", .92, 2.08, (ENTRY, FRONT, 0))
    frame(s, "trim", .86, 2.08, (LEFT + .02, -1.95, 0), "y", .10)
    panelled(s, "door", "trim", .86, 2.06, (LEFT + .03, -1.95, 0), .04, "y")
    s.ball("gold_dim", .032, (LEFT + .10, -2.28, 1.0))
    for y in (FRONT + .075, BAR - .075):
        s.box("trim", (wide, .04, .07), (middle, y, HIGH - .035))
    for x in (LEFT + .02, RIGHT - .02):
        s.box("trim", (.04, depth - .04, .07), (x, (FRONT + BAR) / 2, HIGH - .035))
    s.box("trim", (LEFT * -1 + ENTRY - .55, .03, .12), ((LEFT + ENTRY - .55) / 2, FRONT + .075, .06))
    s.box("trim", (RIGHT - ENTRY - .55, .03, .12), ((RIGHT + ENTRY + .55) / 2, FRONT + .075, .06))
    s.box("cream", (.075, .015, .12), (1.52, FRONT + .07, 1.12), .004)
    s.box("trim", (.014, .02, .03), (1.52, FRONT + .08, 1.12))
    # A wall lamp, the plant of the frame.
    s.cylinder("gold_dim", .03, .05, .10, (2.05, FRONT + .10, 1.62), 8)
    for a in (-.6, 0, .6):
        s.tube("gold_dim", [(2.05, FRONT + .10, 1.66), (2.05 + a * .16, FRONT + .20, 1.70), (2.05 + a * .20, FRONT + .22, 1.80)], [.012, .010, .008], 5)
    return s


def kitchen():
    k = Part("kitchen")
    k.box("kitchen", (4.6, .1, HIGH), (.65, BACK + .05, HIGH / 2))
    k.box("kitchen", (.1, BACK - BAR, HIGH), (LEFT - .05, (BACK + BAR) / 2, HIGH / 2))
    for x0, x1, z0, z1 in ((RIGHT, RIGHT + .1, 0, .95), (RIGHT, RIGHT + .1, 2.15, HIGH)):
        k.box("kitchen", (.1, BACK - BAR, z1 - z0), ((x0 + x1) / 2, (BACK + BAR) / 2, (z0 + z1) / 2))
    k.box("kitchen", (.1, .97, 1.2), (RIGHT + .05, BAR + .485, 1.55))
    k.box("kitchen", (.1, .22, 1.2), (RIGHT + .05, BACK - .11, 1.55))
    # The window and its ochre blind.
    k.box("sky", (.02, 1.3, 1.25), (RIGHT + .12, 3.48, 1.55))
    k.box("blind", (.02, 1.16, .55), (RIGHT + .03, 3.48, 1.87))
    for y in (2.87, 3.48, 4.08):
        k.box("trim", (.06, .05, 1.2), (RIGHT + .02, y, 1.55))
    for z in (.95, 1.55, 2.15):
        k.box("trim", (.07, 1.26, .05), (RIGHT + .02, 3.48, z))
    # The round-shouldered fridge.
    k.box("fridge", (.78, .66, 1.62), (1.12, 3.90, .86), .09)
    k.box("trim", (.59, .02, .012), (1.12, 3.565, 1.22))
    for z in (1.36, 1.10):
        k.box("chrome", (.20, .05, .03), (1.32, 3.545, z), .008)
    k.box("chrome", (.17, .015, .05), (.92, 3.56, 1.42), .006)
    # Cooker, sink unit, wall cupboards.
    k.box("fridge", (.80, .62, .92), (.18, 3.95, .46), .04)
    k.box("fridge", (.80, .07, .20), (.18, 4.23, 1.03), .02)
    k.box("black", (.52, .02, .34), (.18, 3.635, .44), .01)
    for x in (-.02, .10, .26, .38):
        k.cylinder("ink", .026, .026, .03, (x, 3.63, .78), 8, (math.pi / 2, 0, 0))
    for x in (.0, .36):
        k.cylinder("chrome", .10, .10, .02, (x, 3.92, .93), 10)
    k.cylinder("red", .10, .12, .13, (.36, 3.92, 1.01), 10)
    k.tube("ink", [(.27, 3.92, 1.05), (.27, 3.92, 1.15), (.45, 3.92, 1.15), (.45, 3.92, 1.05)], [.009] * 4, 5)
    k.box("tile", (1.35, .60, .90), (-.92, 3.96, .45), .01)
    k.box("trim", (1.40, .64, .04), (-.92, 3.95, .92), .008)
    for x in (-1.24, -.60):
        k.box("trim", (.56, .02, .66), (x, 3.65, .44), .01)
        k.ball("gold_dim", .02, (x + .20, 3.63, .62))
    k.box("tile", (1.6, .34, .62), (-.78, 4.12, 1.93), .01)
    for x in (-1.30, -.78, -.26):
        k.box("trim", (.48, .02, .54), (x, 3.945, 1.93), .01)
        k.ball("gold_dim", .018, (x + .18, 3.925, 1.72))
    k.tube("chrome", [(-.92, 4.18, .94), (-.92, 4.18, 1.18), (-.92, 4.00, 1.18), (-.92, 4.00, 1.12)], [.014] * 4, 6)
    # On the bar: the takeaway bag, a cup, the desk lamp.
    k.hull("paper", [(-.98 + dx, 1.98 + dy, .93 + dz) for dx, dy, dz in ((-.13, -.07, 0), (.13, -.07, 0), (.13, .07, 0), (-.13, .07, 0), (-.13, -.05, .30), (.14, -.05, .34), (.12, .05, .31), (-.13, .05, .33))])
    k.cylinder("cup_stripe", .034, .045, .12, (-.70, 1.95, .99), 9)
    k.tube("chrome", [(-.52, 2.02, .93), (-.62, 2.02, 1.22), (-.46, 1.98, 1.34)], [.011] * 3, 6)
    k.cylinder("chrome", .085, .03, .11, (-.40, 1.96, 1.30), 9, (0, -.9, 0))
    k.cylinder("chrome", .07, .07, .015, (-.52, 2.02, .938), 10)
    # The hanging lamp.
    k.tube("gold_dim", [(1.05, 2.9, HIGH), (1.05, 2.9, 2.20)], [.008, .008], 5)
    k.cylinder("cream", .16, .05, .14, (1.05, 2.9, 2.13), 9)
    return k


def furniture():
    f = Part("furniture")
    # The low table and breakfast.
    f.box("wood_dark", (1.05, .56, .045), (-.45, -.74, .70), .01)
    for x in (-.90, 0):
        for y in (-.96, -.52):
            f.tube("wood_dark", [(x, y, .69), (x + (x + .45) * .06, y, 0)], [.024, .017], 6)
    f.cylinder("cup", .050, .068, .185, (-.80, -.72, .816), 12)
    f.cylinder("cream", .073, .073, .016, (-.80, -.72, .916), 12)
    f.tube("cream", [(-.795, -.72, .91), (-.770, -.715, 1.06)], [.007, .007], 6)
    f.hull("paper", [(-.27 + dx, -.72 + dy, .724 + dz) for dx, dy, dz in ((-.17, -.10, 0), (.15, -.12, .005), (.17, .10, 0), (-.13, .12, .004), (-.10, -.04, .075), (.06, .05, .09), (.11, -.05, .05), (-.02, .10, .06))])
    for k in range(9):
        f.box("cheese", (.011, .011, .085), (-.24 + (k % 3) * .022, -.76 + (k // 3) * .022, .80 + (k * 7 % 5) * .006), 0, ((k * 3 % 5 - 2) * .10, (k % 4 - 1.5) * .12, 0))
    f.box("red", (.082, .082, .055), (-.218, -.738, .775), .004)
    # Two handheld things of the old days: the pocket dex.
    f.box("red", (.115, .165, .022), (-.52, -.86, .735), .006, (0, 0, .35))
    f.box("ink", (.090, .070, .006), (-.531, -.832, .747), 0, (0, 0, .35))
    f.box("sky", (.076, .056, .010), (-.531, -.832, .749), 0, (0, 0, .35))
    f.cylinder("cream", .020, .020, .008, (-.532, -.915, .748), 12)
    f.cylinder("sky", .014, .014, .016, (-.532, -.915, .749), 12)
    for dx, dy in ((0, 0), (.016, 0), (-.016, 0), (0, .016), (0, -.016)):
        f.box("ink", (.016, .016, .007), (-.482 + dx, -.892 + dy, .748))
    for k, colour in enumerate(("gold", "leaf")):
        f.cylinder(colour, .007, .007, .008, (-.508 + k * .022, -.925 + k * .008, .748), 8)
    # The chair of the interrogated, seen from behind in the wide shot.
    f.box("chair", (.52, .50, .09), (-.50, .06, .43), .02)
    f.box("chair", (.52, .075, .78), (-.50, .335, .86), .025, (-.13, 0, 0))
    for x in (-.71, -.29):
        for y in (-.14, .28):
            f.tube("chrome", [(x, y, .40), (x + (x + .5) * .12, y + (y - .06) * .2, 0)], [.014, .012], 6)
    # Bar stools.
    for x in (-.85, .85):
        f.box("cream", (.38, .36, .07), (x, 1.48, .64), .02)
        f.box("cream", (.36, .05, .30), (x, 1.30, .90), .015)
        for sx in (-1, 1):
            f.tube("chrome", [(x + sx * .15, 1.30, .66), (x + sx * .15, 1.30, .80)], [.012, .012], 6)
            for sy in (-1, 1):
                f.tube("chrome", [(x + sx * .14, 1.48 + sy * .13, .62), (x + sx * .20, 1.48 + sy * .19, 0)], [.013, .012], 6)
        for sy in (-1, 1):
            f.tube("chrome", [(x - .18, 1.48 + sy * .17, .26), (x + .18, 1.48 + sy * .17, .26)], [.010, .010], 5)
    # The sofa along the right wall.
    f.box("sofa", (.86, 1.95, .26), (2.42, -.75, .27), .04)
    f.box("sofa", (.24, 1.95, .60), (2.74, -.75, .62), .06)
    for y in (-1.78, .28):
        f.box("sofa_dark", (.88, .20, .56), (2.42, y, .34), .05)
    for y in (-1.22, -.28):
        f.box("sofa_dark", (.62, .90, .12), (2.32, y, .44), .035)
    # A poster of the weather over the sofa.
    f.box("wood_dark", (.03, .78, .98), (RIGHT - .03, -.95, 1.62), .006)
    f.box("cream", (.02, .70, .90), (RIGHT - .045, -.95, 1.62))
    f.cylinder("gold", .19, .19, .012, (RIGHT - .058, -1.05, 1.76), 18, (0, math.pi / 2, 0))
    for y, z, r in ((-1.08, 1.50, .10), (-.94, 1.54, .13), (-.80, 1.49, .10)):
        f.cylinder("cloud_dark", r, r, .012, (RIGHT - .066, y, z), 14, (0, math.pi / 2, 0))
    f.box("cloud_dark", (.012, .30, .10), (RIGHT - .066, -.94, 1.45))
    for k in range(4):
        f.box("red", (.012, .018, .10), (RIGHT - .060, -1.06 + k * .08, 1.31), 0, (.35, 0, 0))
    f.box("floor_dark", (2.6, 1.9, .010), (.35, -1.15, .003))
    f.box("red", (2.45, 1.75, .010), (.35, -1.15, .008))
    f.box("wall_dark", (2.1, 1.4, .010), (.35, -1.15, .013))
    return f


def entry_door():
    # Hinged on its left jamb, as seen from the hallway; the leaf runs toward +X.
    d = Part("door", (ENTRY - .47, FRONT, 0))
    d.box("wood", (.94, .024, 2.09), (.47, -.012, 1.045))
    d.box("door", (.94, .024, 2.09), (.47, .012, 1.045))
    for x in (.14, .77):
        d.box("wood_dark", (.022, .012, 1.72), (x, -.028, 1.03))
        d.box("trim", (.03, .012, 1.76), (x, .028, 1.03))
    for z in (.17, 1.89):
        d.box("wood_dark", (.652, .012, .022), (.455, -.028, z))
        d.box("trim", (.66, .012, .03), (.455, .028, z))
    for y in (-.06, .06):
        d.ball("gold_dim", .034, (.845, y, 1.0))
    return d


CASE = (.10, 1.99, .931)


def briefcase():
    wide, deep, high, wall = .46, .30, .085, .012
    base = Part("case", CASE)
    base.box("black", (wide, deep, .010), (0, 0, .005))
    for x in (-1, 1):
        base.box("black", (wall, deep, high), (x * (wide - wall) / 2, 0, high / 2))
    for y in (-1, 1):
        base.box("black", (wide, wall, high), (0, y * (deep - wall) / 2, high / 2))
    glow = Part("case_glow", (CASE[0], CASE[1], CASE[2] + .055))
    glow.box("glow", (wide - .03, deep - .03, .004))
    # The lid is hinged on the camera's side, so it hides what is inside.
    lid = Part("case_lid", (CASE[0], CASE[1] - deep / 2, CASE[2] + high))
    lid.box("black", (wide, deep, .012), (0, deep / 2, .040))
    for x in (-1, 1):
        lid.box("black", (wall, deep, .046), (x * (wide - wall) / 2, deep / 2, .023))
    for y in (wall / 2, deep - wall / 2):
        lid.box("black", (wide, wall, .046), (0, y, .023))
    lid.box("suit_light", (wide - .05, deep - .05, .004), (0, deep / 2, .047))
    for x in (-1, 1):
        for y in (0, deep):
            lid.box("gold", (.036, .036, .030), (x * (wide / 2 - .014), y + (.014 if y == 0 else -.014), .036), .005)
    latches = []
    for name, x in (("latch_left", -.15), ("latch_right", .15)):
        latch = Part(name, (CASE[0] + x, CASE[1] + deep / 2 - .004, CASE[2] + high + .020))
        latch.box("gold", (.050, .010, .038), (0, .004, 0), .003)
        latch.box("gold_dim", (.026, .016, .014), (0, .010, .008), .002)
        latches.append(latch)
    return [base, glow, lid, *latches]


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for part in (room(), kitchen(), furniture(), entry_door(), *briefcase()):
        part.build()
    for build, at, turn in ((cast.hen, (.95, -2.45, 0), math.pi + .85), (cast.wolf, (.10, 2.53, 0), 0), (cast.pig, (-.50, .02, 0), 0),
                            (cast.tomato, (-.72, -2.62, 0), math.pi - .25), (cast.cloud, (2.34, -.72, 0), -math.pi / 2)):
        cast.stand(build(), at, turn)
    # The latches ride on the lid.
    lid = bpy.data.objects["case_lid"]
    for name in ("latch_left", "latch_right"):
        latch = bpy.data.objects[name]
        latch.location = latch.location - lid.location
        latch.parent = lid
    export(out)


main(sys.argv[sys.argv.index("--") + 1])
