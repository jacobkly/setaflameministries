"""Draws every scene for direction B. Run: python scripts/art/blockprint.py [name ...]"""

import re
import sys
from pathlib import Path

import numpy as np

from engrave import Block

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/assets/lab"
TOKENS = (ROOT / "src/styles/lab/b.tokens.css").read_text(encoding="utf-8")
token = lambda name: re.search(rf"--{name}: (#\w{{6}});", TOKENS).group(1)
INKS = [token("bg"), token("text"), token("accent")]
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


def night_walk(width, height, feet, size, ground, name, reach, gap=11):
    b = Block(width, height, seed=11)
    light = (feet[0] - .25 * size, feet[1] - .50 * size)
    far, far_line = b.below([(0, ground - height*.10), (width*.2, ground - height*.15), (width*.42, ground - height*.075),
                             (width*.62, ground - height*.12), (width*.85, ground - height*.05), (width, ground - height*.11)])
    near, near_line = b.below([(0, ground + height*.035), (width*.3, ground + height*.005), (feet[0], feet[1] - 5),
                               (width, ground + height*.04)])
    r = np.hypot(b.x - light[0], b.y - light[1])
    uneven = 1 + b.noise(150) * .10

    sky = ~(far | near)
    b.nicks(sky & (r > reach * .8), int(width * height / 11000), (1.4, 3.6), PAPER)
    b.burst(sky, np.clip(1.04 - (r / reach) ** .8 * uneven, 0, .92), light, FIRE, gap, 92, size * .30, reach * 1.2)

    lit = np.clip(1.05 - r / (reach * 1.15) * uneven, 0, 1)
    slope = b.y - far_line[None, :]
    b.cut(far & ~near, lit * np.clip(1.1 - slope / (height * .14), .1, 1) * .72, slope, b.x, 8.5, 66, PAPER)
    depth = np.maximum(b.y - near_line[None, :], 0)
    b.cut(near, np.clip(lit * 1.2 - depth / (height * .46), 0, 1) * .85, depth * (1 + depth / (height * .5)) ** -.35,
          b.x + depth * .4, 9.5, 84, PAPER)
    b.fill(near & (depth < 2.8 * lit) & (r < reach * 1.1), PAPER)
    b.fill(far & ~near & (slope < 1.9 * lit) & (r < reach), PAPER)

    head, body = walker(b, *feet, size)
    # The lamp burns the paper white, then throws its first cuts outward.
    b.fill(np.hypot(b.x - light[0], b.y - light[1]) < size * .135 + b.noise(7) * size * .006, PAPER)
    b.burst(~near, np.full_like(r, .85), light, PAPER, gap * .95, size * .16, size * .13, size * .27, .4)
    b.fill(head | body, 0)
    b.fill(b.rim(body, light, size * .016, .3) & ~head, PAPER)
    b.fill(b.rim(head, light, size * .007, .45) & (b.y < feet[1] - size * .855), PAPER)
    lamp(b, light[0], light[1] + size * .012, size * .064)
    b.wear()
    return b.save(OUT / name, INKS)


def flame(name, size=1500):
    """One flame with its tongues, carved in bands that follow its edge."""
    b = Block(size, size, seed=23)
    at = lambda pts, k=1, ox=0, oy=0: [(size * (.5 + (px - .5) * k + ox), size * (.94 + (py - .94) * k + oy)) for px, py in pts]
    outline = [(.50, .945), (.385, .925), (.285, .855), (.232, .74), (.235, .62), (.285, .535), (.295, .46), (.262, .385),
               (.335, .435), (.372, .515), (.385, .575), (.425, .50), (.425, .40), (.395, .30), (.405, .19), (.475, .055),
               (.468, .165), (.505, .255), (.575, .345), (.612, .435), (.612, .515), (.655, .475), (.672, .405), (.655, .33),
               (.735, .42), (.772, .53), (.765, .62), (.785, .70), (.755, .80), (.69, .88), (.61, .93)]
    body = b.polygon(at(outline), True)
    for px, py, n in ((.30, .335, .030), (.604, .25, .038), (.556, .115, .024), (.722, .285, .022), (.345, .165, .017), (.655, .145, .013)):
        b.fill(b.polygon(at([(px - n*.1, py - n), (px + n*.30, py - n*.1), (px + n*.16, py + n*.8), (px - n*.22, py + n*.25)]), True), FIRE)
    inner = [(.515, .93), (.43, .915), (.375, .86), (.36, .785), (.385, .705), (.43, .63), (.455, .555), (.45, .47), (.51, .56), (.535, .65),
             (.532, .715), (.565, .685), (.585, .63), (.625, .72), (.635, .80), (.605, .875), (.565, .915)]
    heart = b.polygon(at(inner), True)
    core = b.polygon(at([(.51, .915), (.455, .89), (.44, .83), (.468, .765), (.492, .69), (.525, .765), (.558, .83), (.552, .885)]), True)
    depth = distance(b, body)
    b.cut(body, np.clip(1.08 - depth / (size * .17), .3, .93), depth, b.y + b.x * .12, 15, 170, FIRE, .25)
    b.fill(heart, 0)
    inside = distance(b, heart)
    b.cut(heart & (inside > 5), np.clip(.5 + inside / (size * .07), 0, .93), inside - 5, b.y - b.x * .1, 15, 150, PAPER, .25)
    b.fill(core, PAPER)
    b.wear()
    return b.save(OUT / name, INKS)


def distance(b, mask):
    from scipy.ndimage import distance_transform_edt, gaussian_filter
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


def bricks(b, mask, tone, size=(44, 17), ink=PAPER, skew=None):
    """Courses of brick, each one its own cut, with dark joints."""
    y = b.y + (skew if skew is not None else 0) + b.wobble * 2
    row = np.floor(y / size[1])
    x = b.x + (row % 2) * size[0] / 2 + b.wobble * 2
    column = np.floor(x / size[0])
    from engrave import chance
    n = chance(row * 57 + column, 4)
    fx, fy = x / size[0] - column, y / size[1] - row
    joint = (np.abs(fx - .5) < .5 - 2.6 / size[0]) & (np.abs(fy - .5) < .5 - 2.6 / size[1])
    # Dim bricks keep only their lower cut.
    keep = fy > 1 - np.clip(tone * (.75 + .6 * n), 0, 1)
    b.ink[mask & joint & keep & (tone > .06)] = ink


def kiln(name, width=1600, height=1200):
    """A brick kiln at night. Its mouth is the only light."""
    b = Block(width, height, seed=31)
    mouth = (640, 840)
    r = np.hypot(b.x - mouth[0], b.y - mouth[1])
    b.nicks(b.y < 560, 90, (1.6, 3.6), PAPER)
    # Smoke leans away from the chimney in long cuts.
    top = (1075, 235)
    t = np.clip((b.x - top[0] + 40) / 640, 0, 1)
    mid = top[1] - 20 - 175 * t**.62 + np.sin(t * 9) * 16 * t
    half = 26 + 120 * t**.8
    v = (b.y - mid) / half
    smoke = (np.abs(v) < 1) & (b.x > top[0] - 26)
    b.cut(smoke, np.clip(.75 - np.abs(v + .25) * .55 - t * .35, 0, 1), v * half * (1.0) + np.sin(b.x / 46) * 5, b.x, 13, 96, PAPER)
    chimney = b.polygon([(1030, 800), (1048, 246), (1036, 246), (1036, 218), (1124, 218), (1124, 246), (1112, 246), (1136, 800)])
    b.fill(chimney, 0)
    b.cut(chimney, np.clip(.95 - (b.x - 1040) / 62, 0, .9), b.y, b.x, 13, 60, PAPER)
    wall = b.polygon([(250, 985), (330, 640), (1190, 640), (1300, 985)])
    b.fill(wall, 0)
    bricks(b, wall, np.clip(1.15 - r / 640, 0, 1))
    b.fill(b.polygon([(316, 640), (320, 620), (1200, 620), (1204, 640)]), PAPER)
    b.fill(b.polygon([(700, 640), (704, 628), (1200, 628), (1204, 640)]), 0)
    # The mouth: an arch of bricks, then fire.
    arch = lambda w, h, lift=0: (((b.x - mouth[0]) / w) ** 2 + ((b.y - 850 + lift) / h) ** 2 < 1) & (b.y < 850) | (np.abs(b.x - mouth[0]) < w) & (b.y >= 850) & (b.y < 990)
    ring, hole = arch(158, 176), arch(112, 128)
    b.fill(ring, 0)
    angle = np.arctan2(b.y - 850, b.x - mouth[0])
    wedge = np.abs((angle * 8.2) % 1 - .5) < .41
    b.fill(ring & ~arch(119, 135) & arch(152, 170) & np.where(b.y < 850, wedge, np.abs((b.y / 24) % 1 - .5) < .41), PAPER)
    b.fill(hole, FIRE)
    flames = b.polygon([(548, 996), (556, 900), (588, 830), (596, 890), (626, 800), (642, 762), (652, 830), (668, 880), (694, 820),
                        (706, 900), (728, 950), (732, 996)], True)
    b.fill(flames & hole, PAPER)
    b.cut(hole & ~flames, np.full_like(r, .3), b.x - mouth[0], b.y, 18, 60, 0)
    land = ground(b, [(0, 985), (420, 972), (860, 982), (1600, 968)], (640, 985), 900)
    # Firelight lies on the ground in front of the mouth.
    b.burst(land, np.clip(1.1 - r / 520, 0, .95), (640, 800), FIRE, 15, 80, 190, 520)
    # Stacks of unfired brick wait on both sides.
    for x0, x1, y0 in ((60, 250, 905), (1330, 1545, 880), (1390, 1500, 812)):
        stack = b.polygon([(x0, y0), (x1, y0), (x1, y0 + 92), (x0, y0 + 92)])
        b.fill(stack, 0)
        bricks(b, stack, np.clip(1.25 - r / 1100, 0, 1), (48, 23))
    for x, y, size, flipped in ((905, 1062, 300, False), (372, 1040, 262, True)):
        bearer(b, x, y, size, (640, 900), flipped)
    b.wear()
    return b.save(OUT / name, INKS)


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


def road(name, width=1600, height=1200):
    """A pastor walks out to the next village before first light."""
    b = Block(width, height, seed=47)
    sun = (1150, 640)
    r = np.hypot(b.x - sun[0], b.y - sun[1])
    b.nicks(r > 560, 120, (1.6, 3.8), PAPER)
    b.burst(b.y < 720, np.clip(1.02 - (r / 800) ** .85, 0, .92), sun, FIRE, 13, 84, 96, 900)
    disc = r < 88 + b.noise(9) * 1.2
    b.fill(disc, FIRE)
    # Mountains: the side that faces the sun is carved, the other stays uncut.
    peaks = [(0, 520), (120, 415), (235, 515), (400, 318), (545, 500), (655, 440), (800, 610), (930, 668), (1370, 668), (1440, 560),
             (1520, 470), (1600, 520)]
    xs, ys = zip(*peaks)
    crest = np.interp(b.x[0], xs, ys) + b.noise(34)[0] * 5 + b.noise(11)[0] * 2
    range_ = b.y > crest[None, :]
    b.fill(range_, 0)
    below = np.maximum(b.y - crest[None, :], 0)
    for (ax, ay), (px, py), (bx, by) in zip(peaks, peaks[1:], peaks[2:]):
        if py >= ay or py >= by:
            continue
        toward = 1 if px < sun[0] else -1
        # The edge between light and dark runs down from each peak in a crooked line.
        crook = px - toward * (np.abs(((b.y - py) / 74 + .2) % 1 - .5) * 46 - 12) * np.clip((b.y - py) / 90, 0, 1)
        far_x, far_y = (bx, by) if toward > 0 else (ax, ay)
        far_x = far_x + toward * np.maximum(b.y - far_y, 0) * .62 + b.wobble * 5
        face = range_ & ((b.x - crook) * toward > 0) & ((far_x - b.x) * toward > 0)
        b.cut(face, np.clip(1.05 - below / 250, 0, .86), b.x * .5 * toward - b.y * .86, b.y, 11, 84, PAPER)
    b.fill(range_ & (below < 3.2) & (r < 1300), PAPER)
    ground(b, [(0, 735), (300, 690), (700, 735), (1150, 700), (1600, 745)], sun, 1150, 8.5, 1.1, .3)
    near = ground(b, [(0, 850), (420, 800), (900, 842), (1600, 800)], (1050, 800), 1250, 10.5, 1.12, .62)
    # The road winds from the feet of the viewer to the sun.
    path = b.polygon([(250, 1200), (420, 1100), (640, 1010), (830, 955), (860, 915), (800, 880), (850, 846), (905, 838), (872, 876),
                      (950, 910), (950, 965), (860, 1030), (800, 1110), (790, 1200)], True) & near
    b.fill(path, PAPER)
    b.cut(path, np.full_like(r, .22), b.x * .8 - b.y * .5, b.y, 24, 110, 0)
    feet = (760, 1052)
    head, body = walker(b, *feet, 330)
    body &= ~((b.x < feet[0] - 36) & (b.y < feet[1] - 200) & (b.y > feet[1] - 240))
    # He faces the sun, so flip him; a bag hangs at his side.
    flip = lambda m: np.roll(m[:, ::-1], int(round((2 * feet[0] - width) * b.s)), axis=1)
    head, body = flip(head), flip(body)
    shadow = b.polygon([(feet[0] + 40, feet[1] - 4), (feet[0] - 40, feet[1] - 8), (feet[0] - 300, feet[1] + 96), (feet[0] - 250, feet[1] + 118)], True)
    b.fill(shadow, 0)
    b.fill(head | body, 0)
    edge = b.rim(head | body, (sun[0], sun[1] + 40), 6.5, .25)
    b.fill(edge, FIRE)
    b.wear()
    return b.save(OUT / name, INKS)


def church(name, width=1600, height=1200):
    """A one-room church with its lights on. Plain walls, tin roof, no landmark."""
    b = Block(width, height, seed=59)
    door = (655, 830)
    r = np.hypot(b.x - door[0], b.y - door[1])
    b.nicks(b.y < 700, 210, (1.8, 4.4), PAPER, seed=8)
    ground(b, [(0, 690), (300, 640), (620, 700), (1000, 655), (1330, 620), (1600, 680)], door, 1250, 8.5, 1.0, .34)
    land = ground(b, [(0, 905), (600, 890), (1150, 898), (1600, 880)], (655, 900), 1000, 10.5, 1.15, .6)
    gable, peak, eave, base = (455, 855), (655, 395), 585, 915
    front = b.polygon([(gable[0], base), (gable[0], eave), peak, (gable[1], eave), (gable[1], base)])
    side = b.polygon([(855, eave), (1265, 560), (1265, 880), (855, base)])
    roof = b.polygon([(655, 372), (1085, 362), (1290, 566), (880, 600)])
    b.fill(front | side | roof, 0)
    b.cut(front, np.clip(.98 - np.abs(b.y - 700) / 900, 0, .86), b.y + b.wobble, b.x, 12, 120, PAPER, .2)
    b.cut(side, np.full_like(r, .30), b.y + (b.x - 855) * .075, b.x, 12, 90, PAPER)
    b.cut(roof, np.full_like(r, .42), b.x - (b.y - 372) * 1.0, b.y, 22, 210, PAPER, .2)
    b.fill(b.polygon([(430, 612), (655, 362), (880, 612), (862, 628), (655, 398), (448, 628)]), PAPER)
    b.fill(b.polygon([(880, 600), (1290, 566), (1292, 578), (882, 613)]), PAPER)
    # A plain cross at the peak.
    b.fill(b.polygon([(649, 250), (662, 250), (662, 372), (649, 372)]) | b.polygon([(617, 284), (694, 284), (694, 297), (617, 297)]), PAPER)
    # Doorway and windows are solid fire with black frames.
    opening = b.polygon([(600, base), (600, 742), (710, 742), (710, base)]) | (b.ellipse(655, 742, 55, 58) & (b.y < 743))
    b.fill(b.polygon([(584, base), (584, 742), (726, 742), (726, base)]) | (b.ellipse(655, 742, 71, 74) & (b.y < 743)), 0)
    b.fill(opening, FIRE)
    for x in (505, 764):
        b.fill(b.polygon([(x - 8, 690), (x + 50, 690), (x + 50, 800), (x - 8, 800)]), 0)
        b.fill(b.polygon([(x, 698), (x + 42, 698), (x + 42, 792), (x, 792)]), FIRE)
        b.fill(b.polygon([(x + 18, 690), (x + 24, 690), (x + 24, 800), (x + 18, 800)]) | b.polygon([(x, 742), (x + 42, 742), (x + 42, 748), (x, 748)]), 0)
    for x in (930, 1040, 1150):
        lift = (x - 855) * .075
        b.fill(b.polygon([(x - 8, 672 - lift), (x + 50, 668 - lift), (x + 50, 778 - lift), (x - 8, 784 - lift)]), 0)
        b.fill(b.polygon([(x, 680 - lift), (x + 42, 677 - lift), (x + 42, 770 - lift), (x, 775 - lift)]), FIRE)
        b.fill(b.polygon([(x + 18, 672 - lift), (x + 24, 672 - lift), (x + 24, 780 - lift), (x + 18, 780 - lift)]), 0)
    # Light falls out of the door, and people come in from the dark.
    spill = b.polygon([(600, base - 6), (710, base - 6), (930, 1200), (380, 1200)]) & land
    b.fill(spill, 0)
    b.burst(spill, np.clip(1.15 - (b.y - base) / 420, 0, .96), (655, 760), FIRE, 15, 84, 150, 560)
    for x, y, size in ((640, 925, 130), (868, 990, 158), (960, 1012, 172), (905, 1015, 112), (380, 1000, 165)):
        head, body = walker(b, x, y, size)
        b.fill(head | body, 0)
        b.fill(b.rim(head | body, (655, 840), 3.4, .25), FIRE if x != 640 else 0)
    b.wear()
    return b.save(OUT / name, INKS)


SCENES = {
    "b-kiln": lambda: kiln("b-kiln.webp"),
    "b-road": lambda: road("b-road.webp"),
    "b-church": lambda: church("b-church.webp"),
    "b-flame": lambda: flame("b-flame.webp"),
    "b-night-wide": lambda: night_walk(2400, 1350, (1790, 1040), 440, 1015, "b-night-wide.webp", 1180),
    "b-night-tall": lambda: night_walk(1080, 1500, (640, 1190), 350, 1165, "b-night-tall.webp", 760),
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for scene in sys.argv[1:] or SCENES:
        SCENES[scene]()
        print(scene)
