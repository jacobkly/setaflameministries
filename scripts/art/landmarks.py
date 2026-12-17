"""What a country is known for: one national landmark each, never anything that points to where the work is.

Everything stands on (x, y). `size` is the width of a building, the height of the tower and the length of the truck.
"""

import numpy as np

from figures import FIRE, PAPER, mirrored, shape

BLACK = 0


def outline(b, mask, width):
    """A strip of uncut black around a shape, so it stands clear of the cuts behind it."""
    grown = np.zeros_like(mask)
    for angle in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        dy, dx = round(np.sin(angle) * width * b.s), round(np.cos(angle) * width * b.s)
        grown |= np.roll(mask, (dy, dx), (0, 1))
    b.fill(grown & ~mask, BLACK)


def arch(left, right, bottom, top, rise):
    """A pointed arch, with the point `rise` above the sides."""
    middle, half = (left + right) / 2, (right - left) / 2
    side = [(1, 0), (.93, .34), (.72, .64), (.38, .86), (0, 1)]
    curve = [(middle + half * x, top - rise * y) for x, y in side]
    return [(right, bottom)] + curve + [(2 * middle - x, y) for x, y in reversed(curve[:-1])] + [(left, bottom)]


def onion(half, bottom, top):
    """Half of a dome that swells out over its base and ends in a point."""
    tall = top - bottom
    return [(x * half, bottom + y * tall) for x, y in ((0, 1), (.07, .93), (.3, .82), (.66, .66), (.92, .47), (1, .3), (.95, .13), (.82, 0))]


def taj(b, x, y, size):
    """The Taj Mahal, in white with black arches. Returns its shape, for the reflection."""
    put = lambda points, smooth=False: shape(b, points, x, y, size, smooth=smooth)
    body = [put([(-.5, -.07), (-.5, -.46), (.5, -.46), (.5, -.07)]), put([(-.17, -.07), (-.17, -.56), (.17, -.56), (.17, -.07)]),
            put([(-.94, 0), (-.94, -.07), (.94, -.07), (.94, 0)]), put(mirrored([(.14, -.68), (.14, -.46)])),
            put(mirrored(onion(.195, -.66, -1.02)), True), put(mirrored([(.008, -1.13), (.01, -1.0)]))]
    for side in (-1, 1):
        cx = side * .31
        body += [put([(cx - .075, -.46), (cx - .075, -.6), (cx + .075, -.6), (cx + .075, -.46)]),
                 put([(cx + px, py) for px, py in mirrored(onion(.085, -.59, -.75))], True)]
        mx = side * .83
        body.append(put([(mx - .036, -.07), (mx - .026, -.8), (mx + .026, -.8), (mx + .036, -.07)]))
        body += [put([(mx - .046, -h), (mx - .046, -h - .022), (mx + .046, -h - .022), (mx + .046, -h)]) for h in (.3, .54, .79)]
        body.append(put([(mx + px, py) for px, py in mirrored(onion(.036, -.8, -.92))], True))
    whole = np.logical_or.reduce(body)
    outline(b, whole, 5)
    b.fill(whole, PAPER)

    for side in (-1, 1):
        for left, right in ((.205, .335), (.365, .47)):
            for bottom, top in ((-.1, -.21), (-.28, -.385)):
                b.fill(put([(px * side, py) for px, py in arch(left, right, bottom, top, .045)]), BLACK)
        cx = side * .31
        for k in (-.045, 0, .045):
            b.fill(put(arch(cx + k - .014, cx + k + .014, -.475, -.54, .025)), BLACK)
        b.fill(put([(side * .5, -.46), (side * .484, -.46), (side * .484, -.07), (side * .5, -.07)]), BLACK)
    # The great door, with a light inside.
    b.fill(put(arch(-.118, .118, -.07, -.36, .13)), BLACK)
    b.fill(put(arch(-.05, .05, -.07, -.2, .06)), FIRE)
    for half in (.152, .5):
        b.fill(put([(-half, -.448), (-half, -.438), (half, -.438), (half, -.448)]) & ~put([(-.15, 0), (-.15, -1), (.15, -1), (.15, 0)]), BLACK)
    b.fill(put([(-.14, -.645), (-.14, -.657), (.14, -.657), (.14, -.645)]), BLACK)
    # The side away from the light is cut back to black.
    shade = body[4] & (b.x > x + size * .05)
    b.cut(shade, np.clip((b.x - x) / size * 5 - .1, 0, .75), b.y + (b.x - x) * .3, b.x, 10, 60, BLACK)
    return whole


def minar(b, x, y, size):
    """The Minar-e-Pakistan: a fluted tower that opens out of stone petals."""
    put = lambda points, smooth=False: shape(b, points, x, y, size, smooth=smooth)
    steps = put(mirrored([(.15, -.045), (.15, -.02), (.2, -.02), (.2, 0)]))
    shaft = put(mirrored([(.026, -.86), (.032, -.6), (.04, -.35), (.056, -.16), (.06, -.045)]))
    top = put(mirrored([(.038, -.9), (.038, -.855), (.026, -.84)])) | put([(px, py) for px, py in mirrored(onion(.031, -.9, -.985))], True)
    pin = put(mirrored([(.004, -1.04), (.005, -.96)]))
    ring = put(mirrored([(.06, -.335), (.06, -.31), (.042, -.29)]))
    petals = [put([(c + w * px, py) for px, py in ((0, -h), (.55, -h * .72), (1, -h * .42), (.86, -.04), (-.86, -.04), (-1, -h * .42), (-.55, -h * .72))], True)
              for c, w, h in ((-.095, .045, .16), (.095, .045, .16), (-.05, .045, .21), (.05, .045, .21), (0, .045, .24))]
    whole = np.logical_or.reduce([steps, shaft, top, pin, ring, *petals])
    outline(b, whole, 5)
    b.fill(whole, PAPER)
    for k in (-.5, 0, .5):
        b.fill(shaft & (np.abs(b.x - x - k * size * (.028 + (y - b.y) / size * -.012) * 1.5) < 1.9) & (b.y < y - size * .24), BLACK)
    for petal in petals:
        outline(b, petal, 3)
        b.fill(petal, PAPER)
        b.fill(b.rim(petal, (x - size, y), 5, .2), BLACK)
    b.fill(put(mirrored([(.042, -.862), (.042, -.852)])) | put(mirrored([(.062, -.318), (.062, -.31)])), BLACK)


def flower(b, x, y, size, petals, heart):
    """A painted flower: eight petals around a dot."""
    angle, r = np.arctan2(b.y - y, b.x - x), np.hypot(b.x - x, b.y - y)
    b.fill(r < size * (.72 + .28 * np.cos(angle * 8)), petals)
    b.fill(r < size * .34, 0)
    b.fill(r < size * .2, heart)


def truck(b, x, y, size):
    """A painted truck, as they are all over Pakistan: a carved crown over the cab, and flowers on every panel."""
    put = lambda points, smooth=False: shape(b, points, x, y, size, smooth=smooth)
    cab = put([(-.5, -.1), (-.5, -.28), (-.475, -.46), (-.27, -.46), (-.27, -.1)])
    crown = put([(-.25, -.46), (-.25, -.74), (-.33, -.80), (-.43, -.80), (-.55, -.86), (-.6, -.76), (-.565, -.6), (-.49, -.46)])
    box = put([(-.25, -.12), (-.25, -.62), (.5, -.62), (.5, -.12)])
    floor = put([(-.53, -.085), (-.53, -.145), (.52, -.145), (.52, -.085)])
    wheels = [b.ellipse(x + c * size, y - .083 * size, .083 * size, .083 * size) for c in (-.385, .2, .375)]
    scallops = [b.ellipse(x + (-.215 + i * .0755) * size, y - .62 * size, .038 * size, .045 * size) for i in range(10)]
    whole = np.logical_or.reduce([cab, crown, box, floor, *wheels, *scallops])
    outline(b, whole, 7)
    b.fill(whole, BLACK)

    for mask in scallops:
        b.fill(mask & (b.y < y - .628 * size), PAPER)
    for i in range(10):
        b.fill(b.ellipse(x + (-.215 + i * .0755) * size, y - .634 * size, .015 * size, .017 * size), FIRE)
    width = .1425
    for i in range(5):
        left = -.2375 + i * (width + .0035)
        b.fill(put([(left, -.2), (left, -.6), (left + width - .006, -.6), (left + width - .006, -.2)]), PAPER if i % 2 == 0 else FIRE)
        inner = put(arch(left + .012, left + width - .018, -.215, -.52, .06))
        b.fill(inner, BLACK)
        cx, cy = x + (left + width / 2 - .003) * size, y - .4 * size
        flower(b, cx, cy, .052 * size, FIRE if i % 2 == 0 else PAPER, PAPER if i % 2 == 0 else FIRE)
        for dy in (-.1, .115):
            b.fill(np.abs(b.x - cx) / (.026 * size) + np.abs(b.y - cy - dy * size) / (.036 * size) < 1, PAPER if i % 2 == 0 else FIRE)
    for i in range(21):
        left = -.24 + i * .0352
        b.fill(put([(left, -.186), (left + .0176, -.162), (left + .0352, -.186)]), FIRE if i % 2 else PAPER)
    # The cab: window, crown, lamp and the chains along the bumper.
    b.fill(put([(-.475, -.3), (-.455, -.43), (-.385, -.43), (-.385, -.3)]) | put([(-.37, -.3), (-.37, -.43), (-.295, -.43), (-.295, -.3)]), PAPER)
    b.fill(put([(-.482, -.17), (-.482, -.265), (-.29, -.265), (-.29, -.17)]), FIRE)
    b.fill(put([(-.47, -.182), (-.47, -.253), (-.302, -.253), (-.302, -.182)]), BLACK)
    flower(b, x - .386 * size, y - .218 * size, .032 * size, PAPER, FIRE)
    b.fill(put([(-.275, -.49), (-.275, -.725), (-.335, -.77), (-.435, -.77), (-.54, -.82), (-.57, -.75), (-.54, -.61), (-.475, -.49)]), FIRE)
    b.fill(put([(-.29, -.505), (-.29, -.715), (-.34, -.752), (-.44, -.752), (-.53, -.795), (-.552, -.745), (-.525, -.615), (-.465, -.505)]), BLACK)
    flower(b, x - .4 * size, y - .625 * size, .068 * size, PAPER, FIRE)
    for cx, cy in ((-.5, -.72), (-.325, -.69), (-.325, -.545), (-.47, -.545)):
        b.fill(np.abs(b.x - x - cx * size) + np.abs(b.y - y - cy * size) < .019 * size, PAPER)
    b.fill(floor & (b.y < y - .128 * size), PAPER)
    for i in range(30):
        cx = -.525 + i * .036
        if all(abs(cx - c) > .1 for c in (-.385, .2, .375)):
            b.fill(put([(cx - .005, -.085), (cx + .005, -.085), (cx + .002, -.035 - .012 * (i % 2))]), PAPER)
    for c, wheel in zip((-.385, .2, .375), wheels):
        r = np.hypot(b.x - x - c * size, b.y - y + .083 * size) / size
        b.fill((r < .083) & (r > .074), PAPER)
        b.fill(r < .046, PAPER)
        b.fill(r < .03, BLACK)
        b.fill(r < .014, FIRE)


def dzong(b, x, y, size):
    """A dzong, the white fortress every valley in Bhutan has: leaning walls, rows of windows and wide roofs."""
    put = lambda points, smooth=False: shape(b, points, x, y, size, smooth=smooth)

    def block(cx, half, bottom, top, rows, count):
        lean = half * .93
        wall = put([(cx - half, -bottom), (cx - lean, -top), (cx + lean, -top), (cx + half, -bottom)])
        outline(b, wall, 4)
        b.fill(wall, PAPER)
        # A dark band runs around under the roof, with a white disc between every two windows.
        b.fill(wall & (b.y < y - (top - .052) * size) & (b.y > y - (top - .012) * size), BLACK)
        for i in range(count):
            at = cx + (i - (count - 1) / 2) * 2 * lean / count
            b.fill(b.ellipse(x + at * size, y - (top - .032) * size, .0095 * size, .0095 * size), PAPER)
            for row in range(rows):
                low = top - .125 - row * .085
                b.fill(put([(at - .0135, -low), (at - .0105, -low - .048), (at + .0105, -low - .048), (at + .0135, -low)]), BLACK)
                if (i * 5 + row * 3 + count) % 7 == 0:
                    b.fill(put([(at - .0075, -low - .006), (at - .0065, -low - .04), (at + .0065, -low - .04), (at + .0075, -low - .006)]), FIRE)

    def roof(cx, half, bottom, top, ridge):
        eaves = put([(cx - half, -bottom + .006), (cx - half * 1.03, -bottom - .006), (cx - ridge, -top), (cx + ridge, -top), (cx + half * 1.03, -bottom - .006), (cx + half, -bottom + .006)])
        outline(b, eaves, 4)
        b.fill(eaves, FIRE)
        b.cut(eaves & (b.y < y - (bottom + .012) * size), np.full_like(b.x, .42), b.x - (b.x - x - cx * size) * .1, b.y, 10, 400, BLACK, .1)

    block(0, .16, .3, .66, 3, 5)
    roof(0, .235, .66, .73, .1)
    block(0, .075, .73, .785, 0, 3)
    roof(0, .125, .785, .845, .022)
    pin = put(mirrored([(.004, -.93), (.014, -.88), (.007, -.868), (.016, -.845)]))
    outline(b, pin, 4)
    b.fill(pin, FIRE)
    for side in (-1, 1):
        block(side * .385, .095, .2, .42, 1, 3)
        roof(side * .385, .145, .42, .475, .05)
    block(0, .5, 0, .28, 2, 15)
    roof(0, .535, .28, .325, .46)
    gate = put([(-.045, 0), (-.036, -.15), (.036, -.15), (.045, 0)])
    b.fill(gate, BLACK)
    b.fill(put([(-.022, 0), (-.018, -.105), (.018, -.105), (.022, 0)]), FIRE)
