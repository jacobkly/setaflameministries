"""The work itself: the kiln and the church."""

import numpy as np

from engrave import Block
from figures import FIRE, PAPER, bearer, bricks, ground, walker


def kiln(width=1600, height=1200):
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
    return b


def church(width=1600, height=1200):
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
    return b
