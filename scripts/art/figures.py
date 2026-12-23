"""People and objects that more than one print uses.

A figure stands on (x, y) and is `size` tall. Nobody has a face, and nothing names a place.
"""

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

from engrave import chance

PAPER, FIRE = 1, 2


def walker(b, x, y, size):
    """Someone in a shawl and long tunic, walking left, holding a lamp out ahead."""
    at = lambda pts: [(x + px * size, y + py * size) for px, py in pts]
    head = b.polygon(at([(-.052, -.915), (-.048, -.955), (-.02, -.99), (.022, -.995), (.055, -.965), (.066, -.91),
                         (.062, -.85), (.085, -.80), (-.03, -.80), (-.034, -.842), (-.05, -.855), (-.054, -.88),
                         (-.066, -.893)]), True)
    body = b.polygon(at([(-.035, -.82), (.05, -.83), (.10, -.79), (.125, -.68), (.13, -.55), (.15, -.40), (.175, -.22),
                         (.09, -.205), (-.01, -.215), (-.095, -.195), (-.09, -.36), (-.075, -.52), (-.08, -.68),
                         (-.065, -.78)]), True)
    tail = b.polygon(at([(.07, -.80), (.13, -.72), (.17, -.58), (.235, -.46), (.175, -.47), (.12, -.52)]), True)
    front = b.polygon(at([(-.088, -.24), (.01, -.24), (-.045, -.13), (-.105, -.035), (-.175, -.005), (-.198, -.022),
                          (-.145, -.055), (-.12, -.14)]))
    back = b.polygon(at([(.045, -.24), (.165, -.24), (.165, -.15), (.215, -.055), (.205, -.018), (.155, .0),
                         (.135, -.028), (.145, -.06), (.095, -.14)]))
    arm = b.polygon(at([(-.03, -.765), (-.03, -.665), (-.13, -.628), (-.235, -.655), (-.262, -.672), (-.258, -.698),
                        (-.225, -.700), (-.13, -.695)]), True)
    return head, body | tail | front | back | arm


def bearer(b, x, y, size, light, flipped):
    """Someone bent under a load of bricks carried on the head."""
    k = -1 if flipped else 1
    at = lambda pts: [(x + px * size * k, y + py * size) for px, py in pts]
    head = b.polygon(at([(-.135, -.80), (-.125, -.85), (-.085, -.872), (-.04, -.85), (-.028, -.79), (-.05, -.735), (-.10, -.728), (-.128, -.755)]), True)
    body = b.polygon(at([(-.085, -.745), (.0, -.755), (.075, -.69), (.115, -.56), (.11, -.42), (.135, -.24), (.02, -.215), (-.09, -.23),
                         (-.07, -.38), (-.075, -.50), (-.10, -.62)]), True)
    front = b.polygon(at([(-.085, -.26), (.02, -.26), (-.035, -.14), (-.075, -.035), (-.15, -.004), (-.172, -.02), (-.125, -.055), (-.115, -.15)]))
    back = b.polygon(at([(.02, -.26), (.13, -.26), (.135, -.15), (.18, -.05), (.168, -.014), (.115, .0), (.10, -.03), (.11, -.06), (.06, -.15)]))
    arm = b.polygon(at([(.045, -.70), (.085, -.66), (.075, -.80), (.005, -.925), (-.03, -.915), (.025, -.80)]))
    figure = head | body | front | back | arm
    board = b.polygon(at([(-.24, -.895), (.06, -.905), (.06, -.885), (-.24, -.872)]))
    b.fill(figure | board, 0)
    b.fill(b.rim(figure, light, size * .02, .25), FIRE)
    for row, (n, start) in enumerate(((4, -.23), (4, -.23), (3, -.19))):
        for i in range(n):
            x0, y0 = start + i * .073, -.90 - row * .042
            b.fill(b.polygon(at([(x0 - .004, y0 - .042), (x0 + .072, y0 - .044), (x0 + .072, y0 + .002), (x0 - .004, y0 + .004)])), 0)
            b.fill(b.polygon(at([(x0 + .003, y0 - .036), (x0 + .065, y0 - .038), (x0 + .065, y0 - .004), (x0 + .003, y0 - .002)])), PAPER)


def shape(b, points, x, y, size, flip=False, smooth=True):
    """A polygon in figure units, put on the block. `flip` turns it around."""
    side = -1 if flip else 1
    return b.polygon([(x + px * size * side, y + py * size) for px, py in points], smooth)


def mirrored(points):
    """The right half of a shape seen from behind, with its left half added."""
    return points + [(-px, py) for px, py in reversed(points)]


def man(b, x, y, size):
    """Standing, seen from behind, in a long shirt."""
    head = shape(b, mirrored([(.012, -1), (.042, -.98), (.05, -.935), (.04, -.885), (.022, -.862)]), x, y, size)
    body = shape(b, mirrored([(.028, -.875), (.05, -.845), (.115, -.818), (.142, -.76), (.152, -.60), (.158, -.45),
                              (.132, -.435), (.135, -.33), (.095, -.325), (.088, -.15), (.085, -.03), (.10, 0), (.03, 0), (.012, -.29)]), x, y, size, smooth=False)
    return head | body


def woman(b, x, y, size):
    """Standing, seen from behind, with a shawl over her head."""
    return shape(b, mirrored([(.02, -1), (.052, -.975), (.066, -.92), (.07, -.865), (.122, -.80), (.15, -.66), (.156, -.47),
                              (.125, -.42), (.148, -.22), (.17, -.045), (.07, -.03), (.06, 0), (.02, 0)]), x, y, size)


def child(b, x, y, size):
    head = shape(b, mirrored([(.02, -1), (.07, -.965), (.085, -.89), (.065, -.81), (.03, -.775)]), x, y, size)
    body = shape(b, mirrored([(.035, -.80), (.13, -.75), (.165, -.62), (.17, -.42), (.145, -.40), (.15, -.27), (.10, -.26),
                              (.095, -.03), (.11, 0), (.035, 0), (.012, -.25)]), x, y, size, smooth=False)
    return head | body


def singer(b, x, y, size, left=1.0, right=1.0):
    """Standing with both hands up. `left` and `right` open each arm."""
    arm = lambda k: [(.02, -.865), (.085, -.85), (.14, -.895), (.15 + .03 * k, -1.04), (.165 + .05 * k, -1.14), (.20 + .05 * k, -1.16),
                     (.21 + .05 * k, -1.11), (.20 + .035 * k, -1.02), (.205 + .02 * k, -.87), (.16, -.765), (.115, -.67), (.04, -.68)]
    body = shape(b, mirrored([(.028, -.875), (.05, -.845), (.09, -.83), (.118, -.74), (.112, -.60), (.13, -.40), (.095, -.39),
                              (.09, -.15), (.085, -.03), (.10, 0), (.03, 0), (.012, -.37)]), x, y, size, smooth=False)
    head = shape(b, mirrored([(.012, -1), (.042, -.98), (.05, -.935), (.04, -.885), (.022, -.862)]), x, y, size)
    return head | body | shape(b, arm(right), x, y, size) | shape(b, arm(left), x, y, size, True)


def kneeler(b, x, y, size, flip=False):
    """On their knees, facing left, with a bowed head and folded hands."""
    head = shape(b, [(-.235, -.82), (-.235, -.90), (-.18, -.965), (-.09, -.965), (-.035, -.90), (-.03, -.80), (.02, -.70), (-.10, -.69),
                     (-.14, -.755), (-.205, -.755)], x, y, size, flip)
    body = shape(b, [(-.12, -.73), (-.03, -.80), (.07, -.755), (.155, -.60), (.18, -.40), (.245, -.25), (.42, -.145), (.60, -.085), (.65, -.02),
                     (.60, 0), (-.13, 0), (-.165, -.05), (-.10, -.24), (-.10, -.45), (-.13, -.60)], x, y, size, flip)
    arm = shape(b, [(-.03, -.70), (.03, -.58), (-.04, -.45), (-.15, -.43), (-.25, -.54), (-.315, -.69), (-.29, -.715), (-.255, -.66),
                    (-.20, -.58), (-.14, -.55)], x, y, size, flip)
    return head | body | arm


def lamp(b, cx, cy, s):
    """A hurricane lantern: hook, cap, glass, foot, flame."""
    box = lambda x0, y0, x1, y1, k=0: b.polygon([(cx + x0*s, cy + y0*s), (cx + x1*s, cy + y0*s), (cx + (x1+k)*s, cy + y1*s), (cx + (x0-k)*s, cy + y1*s)])
    glass = b.polygon([(cx + px*s, cy + py*s) for px, py in [(-.42, -.75), (.42, -.75), (.66, -.1), (.5, .72), (-.5, .72), (-.66, -.1)]], True)
    b.fill(glass, PAPER)
    b.fill(box(-.22, -1.28, .22, -1.08) | box(-.3, -1.08, .3, -.74, .3) | box(-.56, .66, .56, .84) | box(-.7, .84, .7, 1.24, .08), 0)
    ring = b.ellipse(cx, cy - 1.05*s, .8*s, 1.05*s) & ~b.ellipse(cx, cy - 1.02*s, .68*s, .93*s) & (b.y < cy - .9*s)
    b.fill(ring | box(-.82, -.95, -.7, .9) | box(.7, -.95, .82, .9), 0)
    b.fill(b.polygon([(cx - .02*s, cy - .6*s), (cx + .2*s, cy + .02*s), (cx + .16*s, cy + .5*s),
                      (cx - .16*s, cy + .5*s), (cx - .22*s, cy + .05*s)], True), FIRE)


def distance(b, mask):
    """How deep each spot lies inside a shape, smoothed."""
    return gaussian_filter(distance_transform_edt(mask) / b.s, 2 * b.s)


def ground(b, points, light, reach, gap=9.5, strength=1.2, fade=.5):
    """A hill carved in long flat cuts, brightest near the light."""
    mask, line = b.below(points)
    depth = np.maximum(b.y - line[None, :], 0)
    lit = np.clip(strength - np.hypot(b.x - light[0], (b.y - light[1]) * 1.3) / reach * (1 + b.noise(150) * .1), 0, 1)
    b.fill(mask, 0)
    b.cut(mask, np.clip(lit - depth / (b.h * fade) * .6, 0, 1) * .85, depth, b.x + depth * .4, gap, 80, PAPER)
    b.fill(mask & (depth < 2.8 * lit), PAPER)
    return mask


def glow(b, mask, light, radius, reach, gap=11, rays=.92):
    """A lamp in the dark: bare paper at its heart, white cuts around it, then fire."""
    r = np.hypot(b.x - light[0], b.y - light[1])
    b.burst(mask, np.clip(1.04 - (r / reach) ** .8 * (1 + b.noise(150) * .1), 0, rays), light, FIRE, gap, 92, radius * 2.2, reach * 1.2)
    b.fill((r < radius * (1 + b.noise(7) * .04)) & mask, PAPER)
    b.burst(mask, np.full_like(r, .85), light, PAPER, gap * .95, radius * 1.2, radius * .97, radius * 2, .4)


def figure(b, mask, light, width=5, ink=FIRE, spread=.25):
    """Someone in the dark, with one lit edge."""
    b.fill(mask, 0)
    b.fill(b.rim(mask, light, width, spread), ink)


def courses(b, size):
    """The brick every spot lies in: its row and column, and where in the brick."""
    y = b.y + b.wobble * 2
    row = np.floor(y / size[1])
    x = b.x + (row % 2) * size[0] / 2 + b.wobble * 2
    column = np.floor(x / size[0])
    return row, column, x / size[0] - column, y / size[1] - row


def bricks(b, mask, tone, size=(44, 17), ink=PAPER):
    """Courses of brick, each one its own cut, with dark joints."""
    row, column, fx, fy = courses(b, size)
    n = chance(row * 57 + column, 4)
    joint = (np.abs(fx - .5) < .5 - 2.6 / size[0]) & (np.abs(fy - .5) < .5 - 2.6 / size[1])
    # Dim bricks keep only their lower cut.
    keep = fy > 1 - np.clip(tone * (.75 + .6 * n), 0, 1)
    b.ink[mask & joint & keep & (tone > .06)] = ink
