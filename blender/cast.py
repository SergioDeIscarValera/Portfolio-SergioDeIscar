"""The cast. Everybody faces -Y, stands on z = 0, and keeps the head and the acting arms apart."""

from kit import Part

JACKET = [(0.80, .212, .138), (0.98, .188, .125), (1.18, .214, .138), (1.36, .240, .142), (1.45, .205, .118), (1.50, .100, .080)]


def front(z, rings=JACKET):
    for (z0, _, d0), (z1, _, d1) in zip(rings, rings[1:]):
        if z0 <= z <= z1:
            return -(d0 + (d1 - d0) * (z - z0) / (z1 - z0))
    return -rings[-1][2]


def suit(name, cloth="suit", lapel="suit_light", tie="long"):
    """A suit, a white shirt and a thin black tie, or the red bow tie of the house."""
    body = Part(name)
    body.loft(cloth, [(0, 0, z, w, d) for z, w, d in JACKET])
    for side in (-1, 1):
        body.tube("navy" if cloth == "navy" else "suit", [(side * .098, 0, .86), (side * .104, -.01, .48), (side * .108, .005, .07)], [.098, .078, .066])
        body.hull("shoe", [(side * .108 + dx, dy, dz) for dx in (-.05, .05) for dy, dz in ((.08, 0), (.07, .09), (-.05, .09), (-.17, .045), (-.19, 0))])
    f = lambda z, out=.006: front(z) - out
    # `hull` closes the shirt and the tie as thin wedges lying on the chest.
    body.hull("shirt", [(-.072, f(1.49, .012), 1.50), (.072, f(1.49, .012), 1.50), (-.078, f(1.40, .012), 1.42), (.078, f(1.40, .012), 1.42), (-.064, f(1.36, .010), 1.36), (.064, f(1.36, .010), 1.36),
                       (-.024, f(1.18, .010), 1.18), (.024, f(1.18, .010), 1.18), (0, f(1.08), 1.08), (0, -.05, 1.3)])
    if tie == "long":
        body.hull("ink", [(-.021, f(1.47, .03), 1.485), (.021, f(1.47, .03), 1.485), (-.013, f(1.445, .032), 1.445), (.013, f(1.445, .032), 1.445), (0, -.08, 1.46)])
        body.hull("ink", [(-.012, f(1.44, .026), 1.45), (.012, f(1.44, .026), 1.45), (-.018, f(1.36, .022), 1.36), (.018, f(1.36, .022), 1.36), (-.022, f(1.16, .018), 1.17), (.022, f(1.16, .018), 1.17), (0, f(1.10, .016), 1.11), (0, -.08, 1.3)])
    else:
        for side in (-1, 1):
            body.hull("red", [(side * x, y, z) for x, z in ((.008, 1.475), (.008, 1.455), (.082, 1.505), (.082, 1.425)) for y in (-.150, -.128)])
        body.box("red", (.030, .034, .034), (0, -.142, 1.465), .005)
    for side in (-1, 1):
        body.hull(lapel, [(side * x, f(z, out), z) for x, z, out in ((.070, 1.50, .02), (.125, 1.44, .012), (.142, 1.36, .014), (.112, 1.345, .016), (.012, 1.05, .010), (.004, 1.07, .010), (.080, 1.41, .014))])
        body.hull("shirt", [(side * x, y, z) for x, y, z in ((.012, -.118, 1.492), (.080, -.095, 1.535), (.090, -.02, 1.54), (.070, -.116, 1.474), (.075, -.02, 1.50))])
    body.box("ink", (.012, .012, .012), (.004, f(1.0, .004), 1.0))
    return body


def hanging_arms(part, skin, sides=(-1, 1), z=1.41, cloth="suit"):
    for side in sides:
        part.tube(cloth, [(side * .232, 0, z), (side * .282, .015, 1.12), (side * .272, -.05, .84)], [.074, .062, .052])
        part.tube("shirt", [(side * .272, -.05, .845), (side * .270, -.056, .815)], [.046, .046])
        part.hull(skin, [(side * .270 + dx, -.062 + dy, z0) for dx, dy, z0 in ((-.03, -.035, .82), (.03, -.035, .82), (.03, .035, .82), (-.03, .035, .82), (-.026, -.04, .72), (.02, .03, .70), (.02, -.04, .71))])


def hand(part, skin, at, size=.040):
    x, y, z = at
    part.hull(skin, [(x + dx * size, y + dy * size, z + dz * size) for dx in (-.8, .8) for dy, dz in ((-1.2, -.6), (-1, .8), (.9, .9), (.9, -.9))])


def acting_arm(name, side, cloth, skin, points):
    """An arm hung at the shoulder, its points relative to it."""
    part = Part(name, (side * .232, 0, 1.41))
    part.tube(cloth, points, [.076, .062, .050])
    part.tube("shirt", [points[-1], tuple(a + (b - c) * .10 for a, b, c in zip(points[-1], points[-1], points[-2]))], [.045, .045])
    tip = tuple(a + (b - c) * .24 for a, b, c in zip(points[-1], points[-1], points[-2]))
    hand(part, skin, tip)
    return part


def hen_head():
    head = Part("hen_head", (0, 0, 1.52))
    skull = [(.080, -.055, -.03), (.115, .055, -.03), (.0, .115, -.03), (.125, .03, .08), (.128, -.055, .16), (.108, .085, .17), (.075, -.115, .22), (.080, -.02, .285),
                       (.060, .10, .27), (.050, -.13, .12), (.06, -.06, .30), (.0, .14, .18)]
    head.hull("gold", skull, mirror=True)
    for z, y, reach, wide in ((.21, .10, .24, .055), (.12, .11, .27, .075), (.03, .09, .24, .085)):
        head.hull("gold", [(wide, y, z + .05), (-wide, y, z + .05), (wide, y, z - .05), (-wide, y, z - .05), (0, reach, z - .055), (0, y - .06, z)])
    for side in (-1, 1):
        for z, y in ((.03, .03), (.0, -.03)):
            head.hull("gold", [(side * .09, y - .05, z + .05), (side * .09, y + .06, z + .05), (side * .10, y, z - .03), (side * .172, y + .03, z - .055)])
    head.hull("gold_dim", [(.050, -.115, .185), (.046, -.115, .120), (0, -.12, .205), (0, -.30, .118), (.018, -.24, .125)], mirror=True)
    head.hull("gold_dim", [(.036, -.11, .118), (.030, -.11, .085), (0, -.215, .095), (0, -.12, .075)], mirror=True)
    # The comb: a root and three points, each of them convex.
    for outline in ([(.105, .235), (.075, .325), (-.015, .340), (-.070, .315), (-.135, .285), (-.095, .225)], [(.105, .235), (.150, .375), (.075, .325)],
                    [(.075, .325), (.045, .435), (-.015, .340)], [(-.015, .340), (-.075, .405), (-.070, .315)]):
        head.hull("red", [(x, y, z) for x in (-.026, .026) for y, z in outline])
    head.pair("red", [(.016, -.150, .088), (.050, -.115, .092), (.052, -.100, -.01), (.022, -.140, -.035), (.014, -.105, .03), (.040, -.128, .02)])
    head.patch("ink", skull, [(.050, .212), (.108, .252), (.112, .224), (.064, .178)], .006, -.02)
    head.patch("cream", skull, [(.076, .206), (.098, .218), (.098, .202), (.080, .192)], .010, -.02)
    return head


def hen():
    body = suit("hen")
    hanging_arms(body, "gold", sides=(1,))
    parts = [body, hen_head()]

    point = Part("hen_arm_point", (-.232, 0, 1.41))
    point.tube("suit", [(0, .01, 0), (-.012, -.27, -.012), (0, -.50, .028)], [.078, .064, .053])
    point.tube("shirt", [(0, -.495, .027), (0, -.525, .031)], [.047, .047])
    point.hull("gold", [(dx, dy, .034 + dz) for dx in (-.034, .034) for dy, dz in ((-.52, -.036), (-.52, .034), (-.60, -.040), (-.60, .030))])
    point.hull("gold", [(dx, dy, dz) for dx, dy, dz in ((-.018, -.59, .070), (.018, -.59, .070), (-.018, -.59, .034), (.018, -.59, .034), (0, -.76, .062))])
    point.hull("gold", [(.020, -.54, .06), (.034, -.58, .05), (.030, -.55, .03), (.052, -.60, .130), (.034, -.57, .125)])
    parts.append(point)
    return parts


def wolf_head():
    head = Part("wolf_head", (0, 0, 1.52))
    head.hull("gold", [(.085, -.05, -.03), (.095, .06, -.03), (.150, -.02, .10), (.140, .09, .12), (.125, -.055, .225), (.095, .10, .25), (.050, -.105, .245), (.050, .02, .305), (.075, -.115, .10), (.0, .14, .14)], mirror=True)
    head.hull("gold", [(.074, -.085, .175), (.080, -.08, .06), (.034, -.265, .128), (.036, -.262, .070), (.030, -.13, .205), (.040, -.08, .02)], mirror=True)
    head.pair("gold", [(.045, -.03, .285), (.128, -.01, .225), (.070, .075, .27), (.150, .02, .455), (.132, -.02, .30)])
    head.pair("gold_dim", [(.074, -.040, .292), (.122, -.030, .262), (.142, .002, .415), (.10, 0, .29)])
    for z, y, out in ((.175, .0, .225), (.095, .01, .215), (.025, .02, .165)):
        head.pair("gold", [(.115, y - .045, z + .045), (.110, y + .07, z + .045), (.110, y - .02, z - .04), (.100, y + .07, z - .04), (out, y + .035, z - .035)])
    head.hull("ink", [(.026, -.262, .138), (.022, -.285, .128), (.0, -.288, .098), (.028, -.262, .112), (0, -.25, .142)], mirror=True)
    head.pair("ink", [(.030, -.128, .178), (.102, -.084, .218), (.108, -.076, .188), (.052, -.120, .148), (.07, -.07, .18)])
    head.pair("cream", [(.058, -.122, .176), (.078, -.106, .188), (.080, -.106, .172), (.064, -.118, .164), (.07, -.09, .175)])
    return head


def wolf():
    parts = [suit("wolf"), wolf_head()]

    case = Part("wolf_arms_case")
    for side in (-1, 1):
        case.tube("suit", [(side * .232, 0, 1.41), (side * .345, -.07, 1.12), (side * .270, -.325, 1.03)], [.074, .062, .052])
        case.tube("shirt", [(side * .270, -.325, 1.03), (side * .267, -.352, 1.027)], [.046, .046])
        case.hull("gold", [(side * .264 + dx, y, 1.012 + dz) for dx in (-.026, .026) for y, dz in ((-.35, .034), (-.35, -.034), (-.44, .028), (-.445, -.022))])
    parts.append(case)
    return parts


def seated(name, top, trousers, skin, wide=1.0):
    """Sitting, hips at z = 0.50, knees toward -Y."""
    body = Part(name)
    body.loft(top, [(0, 0, z, w * wide, d * wide) for z, w, d in ((.46, .205, .150), (.62, .215, .160), (.84, .222, .150), (.98, .225, .135), (1.06, .185, .105), (1.10, .095, .080))])
    for side in (-1, 1):
        body.tube(trousers, [(side * .11, -.02, .53), (side * .135, -.44, .52), (side * .13, -.45, .08)], [.100, .086, .066])
        body.hull("shoe", [(side * .13 + dx, -.45 + dy, dz) for dx in (-.05, .05) for dy, dz in ((.08, 0), (.07, .09), (-.05, .09), (-.18, .045), (-.19, 0))])
    return body


def arm(part, sleeve, skin, points, radii=(.072, .062, .052)):
    part.tube(sleeve, points, radii)
    tip = points[-1]
    part.ball(skin, .050, tip, (1, 1.15, .8))


def pig():
    body = seated("pig", "denim", "khaki", "pig", 1.16)
    body.hull("shirt", [(-.06, -.115, 1.09), (.06, -.115, 1.09), (0, -.182, .93), (0, -.05, 1.0)])
    body.pair("denim_dark", [(.012, -.135, 1.10), (.105, -.09, 1.125), (.115, -.13, 1.03), (.06, -.05, 1.10)])
    for z in (.86, .74, .62):
        body.box("shirt", (.014, .012, .014), (.012, -.187, z))
    arm(body, "denim", "pig", [(.262, 0, 1.00), (.345, -.20, .80), (.170, -.44, .84)])
    head = Part("pig_head", (0, -.01, 1.13))
    head.loft("pig", [(0, 0, -.05, .110, .095), (0, -.01, .02, .178, .150), (0, -.01, .13, .192, .160), (0, 0, .24, .160, .140), (0, .01, .30, .080, .075)], sides=10, power=2.4)
    head.cylinder("pig_dark", .078, .070, .085, (0, -.185, .095), 8, (1.5708, 0, 0))
    head.pair("ink", [(.014, -.234, .110), (.036, -.234, .108), (.032, -.234, .078), (.016, -.234, .080), (.025, -.20, .095)])
    head.pair("ink", [(.052, -.150, .176), (.094, -.138, .176), (.092, -.138, .140), (.054, -.150, .140), (.07, -.10, .16)])
    head.pair("cream", [(.060, -.158, .172), (.074, -.154, .172), (.072, -.154, .158), (.060, -.158, .158), (.066, -.13, .165)])
    head.pair("pig_dark", [(.060, -.055, .275), (.165, -.035, .235), (.185, -.115, .335), (.200, -.150, .225), (.11, -.02, .25)])
    # The side parting of a frightened young man.
    head.hull("ink", [(-.13, .10, .22), (.13, .10, .22), (-.12, -.09, .285), (.10, -.10, .275), (0, .13, .16), (-.06, -.08, .345), (.07, -.03, .34), (0, .08, .335)])
    burger = Part("pig_arm", (-.262, 0, 1.00))
    arm(burger, "denim", "pig", [(0, 0, 0), (-.090, -.19, -.17), (.095, -.42, -.05)])
    burger.cylinder("bun", .070, .074, .024, (.105, -.47, -.028), 10)
    burger.cylinder("lettuce", .084, .080, .010, (.105, -.47, -.011), 9)
    burger.cylinder("meat", .076, .076, .022, (.105, -.47, .005), 10)
    burger.cylinder("cheese", .080, .078, .008, (.105, -.47, .020), 4)
    burger.ball("bun", .078, (.105, -.47, .026), (1, 1, .62), 2)
    return [body, head, burger]


def tomato():
    body = Part("tomato")
    body.loft("purple", [(0, 0, z, w, d) for z, w, d in ((.86, .175, .125), (1.05, .175, .120), (1.28, .205, .130), (1.38, .190, .110), (1.43, .080, .070))])
    for side in (-1, 1):
        body.tube("khaki", [(side * .09, 0, .90), (side * .10, -.01, .48), (side * .10, 0, .07)], [.092, .074, .064])
        body.hull("shoe", [(side * .10 + dx, dy, dz) for dx in (-.05, .05) for dy, dz in ((.08, 0), (.07, .09), (-.05, .09), (-.17, .045), (-.19, 0))])
        body.tube("purple", [(side * .20, 0, 1.33), (side * .262, .0, 1.17)], [.070, .066])
        body.tube("tomato", [(side * .258, 0, 1.18), (side * .270, -.02, 1.06), (side * .20, -.20, 1.10)], [.042, .040, .036])
        body.ball("tomato", .046, (side * .19, -.22, 1.11))
    head = Part("tomato_head", (0, 0, 1.45))
    head.loft("tomato", [(0, 0, -.02, .080, .080), (0, 0, .04, .178, .168), (0, 0, .14, .208, .196), (0, 0, .24, .172, .164), (0, 0, .275, .070, .070)], sides=11, power=2.1)
    for k in range(5):
        from math import cos, pi, sin
        a = 2 * pi * k / 5 + .3
        head.hull("leaf", [(.03 * cos(a + 1.5), .03 * sin(a + 1.5), .285), (.03 * cos(a - 1.5), .03 * sin(a - 1.5), .285), (.10 * cos(a), .10 * sin(a), .315), (.185 * cos(a), .185 * sin(a), .255), (0, 0, .27)])
    head.tube("leaf", [(0, 0, .28), (.012, 0, .36)], [.018, .014], 6)
    head.pair("ink", [(.045, -.190, .182), (.090, -.172, .182), (.090, -.180, .130), (.048, -.196, .130), (.065, -.13, .155)])
    head.pair("cream", [(.052, -.202, .178), (.070, -.196, .178), (.068, -.200, .160), (.054, -.204, .160), (.06, -.17, .17)])
    head.pair("ink", [(.040, -.186, .222), (.092, -.176, .200), (.092, -.176, .190), (.040, -.190, .210), (.06, -.14, .2)])
    head.hull("ink", [(-.018, -.200, .088), (.018, -.200, .088), (.034, -.186, .062), (-.034, -.186, .062), (0, -.15, .075)])
    return [body, head]


def cloud():
    body = seated("cloud", "shirt_teal", "denim_dark", "cloud")
    body.hull("shirt", [(-.05, -.10, 1.09), (.05, -.10, 1.09), (0, -.155, .97), (0, -.05, 1.0)])
    for side in (-1, 1):
        arm(body, "shirt_teal", "cloud_dark", [(side * .232, 0, 1.00), (side * .330, -.02, .76), (side * .210, -.27, .64)])
    head = Part("cloud_head", (0, 0, 1.13))
    for x, y, z, r in ((0, 0, .10, .135), (-.12, .01, .08, .100), (.125, .01, .085, .105), (-.06, .02, .20, .105), (.065, .02, .215, .115), (0, -.05, .05, .11)):
        head.ball("cloud", r, (x, y, z), detail=2)
    head.pair("ink", [(.034, -.150, .125), (.076, -.138, .125), (.076, -.140, .075), (.036, -.154, .075), (.055, -.09, .10)])
    head.hull("ink", [(-.03, -.166, .035), (.03, -.166, .035), (.02, -.155, .018), (-.02, -.155, .018), (0, -.11, .03)])
    return [body, head]


def horse():
    """The boss of the house: one word on the phone, and it is decided."""
    body = seated("horse", "sweater", "ink", "gold")
    body.loft("sweater", [(0, -.005, z, w, d) for z, w, d in ((1.06, .140, .115), (1.13, .122, .134), (1.165, .124, .136))], sides=10, power=2.2)
    for side in (-1, 1):
        body.hull("red", [(side * x, y, z) for x, z in ((.008, 1.130), (.008, 1.106), (.082, 1.160), (.082, 1.076)) for y in (-.152, -.128)])
    body.box("red", (.030, .036, .034), (0, -.142, 1.118), .005)
    body.tube("sweater", [(.232, 0, 1.01), (.335, -.13, .80), (.150, -.33, .88)], [.078, .066, .054])
    body.tube("gold", [(.150, -.33, .88), (.095, -.375, .905)], [.044, .042])
    body.tube("ink", [(.095, -.375, .905), (.050, -.41, .925)], [.046, .052])

    head = Part("horse_head", (0, .01, 1.065))
    head.loft("gold", [(0, .005, -.03, .100, .112), (0, .022, .12, .092, .128), (0, .018, .28, .084, .128)], sides=10, power=2.2)
    head.hull("gold", [(.050, .110, .40), (.072, .100, .22), (.086, .02, .130), (.100, -.05, .33), (.074, -.05, .450), (.040, .07, .460), (.084, -.17, .30), (.060, -.15, .410), (.070, -.15, .150)], mirror=True)
    head.hull("gold", [(.060, -.12, .415), (.078, -.12, .30), (.068, -.12, .145), (.044, -.36, .245), (.054, -.36, .17), (.046, -.36, .085)], mirror=True)
    head.hull("gold_dim", [(.047, -.340, .258), (.060, -.345, .165), (.050, -.335, .072), (.042, -.435, .215), (.054, -.440, .150), (.040, -.430, .082), (.0, -.455, .15)], mirror=True)
    head.pair("ink", [(.038, -.445, .196), (.054, -.418, .192), (.058, -.420, .160), (.046, -.448, .164), (.036, -.39, .175)])
    for side in (-1, 1):
        head.tube("ink", [(side * .0500, -.430, .112), (side * .0620, -.345, .114), (side * .0640, -.255, .135)], [.005, .005, .003], 5)
        # Round glasses, one on each side of the face, and the red eye behind them.
        aim = (1.5708, 0, side * 1.10)
        head.cylinder("ink", .064, .064, .030, (side * .098, -.120, .322), 16, aim)
        head.cylinder("gold_dim", .055, .055, .006, (side * .1120, -.1300, .322), 16, aim)
        head.cylinder("ink", .050, .050, .006, (side * .1180, -.1332, .322), 16, aim)
        head.tube("ink", [(side * .108, -.070, .335), (side * .102, .04, .350)], [.007, .006], 5)
        head.hull("gold", [(side * x, y, z) for x, y, z in ((.016, .015, .43), (.080, .020, .42), (.045, .070, .42), (.066, .010, .575), (.050, -.025, .44))])
        head.hull("gold_dim", [(side * x, y, z) for x, y, z in ((.030, -.022, .452), (.068, -.014, .448), (.0655, -.002, .545), (.048, .016, .46))])
    head.tube("ink", [(-.066, -.168, .350), (-.040, -.185, .398), (.040, -.185, .398), (.066, -.168, .350)], [.008] * 4, 5)
    # The mane: a row of points down the neck, and a tuft over the brow.
    for k in range(6):
        z, y = .475 - k * .080, .095 + .022 * min(k, 2)
        head.hull("mane", [(s * w, y + dy, z + dz) for s in (-1, 1) for w, dy, dz in ((.030, -.045, .050), (.030, -.045, -.075), (.012, .140, .060))])
    head.hull("mane", [(-.036, .03, .462), (.036, .03, .462), (-.034, -.07, .452), (.036, -.07, .450), (.016, -.165, .402), (0, -.03, .520)])

    arm = Part("horse_arm_phone", (-.232, 0, 1.01))
    arm.tube("sweater", [(0, 0, 0), (-.150, -.190, -.075), (.010, -.150, .185)], [.078, .064, .052])
    arm.tube("gold", [(.010, -.150, .185), (.034, -.135, .240)], [.044, .042])
    arm.tube("ink", [(.034, -.135, .240), (.052, -.122, .292)], [.046, .052])
    parts = [body, head, arm]

    phone = Part("phone", (-.158, -.105, 1.385))
    phone.box("suit_light", (.052, .075, .235), (0, 0, 0), .008)
    phone.box("ink", (.062, .086, .062), (0, 0, -.090), .006)
    phone.box("chrome", (.008, .050, .050), (-.028, 0, .045), .003)
    for i in range(3):
        for j in range(3):
            phone.box("cream", (.006, .012, .010), (-.028, -.020 + i * .020, -.020 - j * .018))
    phone.tube("ink", [(0, .024, .11), (0, .024, .30)], [.008, .005], 6)
    phone.ball("gold", .010, (0, .024, .30))
    parts.append(phone)
    return parts


def stand(parts, at, turn=0.0, lean=0.0):
    """Builds a character, hangs its parts on the body and puts it in its place."""
    body = parts[0].build()
    for part in parts[1:]:
        part.parent = body
        part.build()
    body.location = at
    body.rotation_euler = (lean, 0, turn)
    return body
