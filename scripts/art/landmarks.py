"""What a country is known for: one national landmark each, never anything that points to where the work is.

Everything stands on (x, y). `size` is the width of a building or the height of the tower.
"""

import numpy as np

from figures import FIRE, PAPER, mirrored, shape

BLACK = 0


def outline(b, mask, width):
    """A strip of uncut black around a shape, so it stands clear of the cuts behind it."""
    grown = np.zeros_like(mask)
    for angle in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        dy, dx = round(np.sin(angle) * width * b.s), round(np.cos(angle) * width * b.s)
        moved = np.roll(mask, (dy, dx), (0, 1))
        # What rolls out on one side must not come back on the other.
        moved[: max(dy, 0)] = moved[b.H + min(dy, 0) :] = False
        moved[:, : max(dx, 0)] = moved[:, b.W + min(dx, 0) :] = False
        grown |= moved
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
