"""People on their way: the night walk and the road."""

import numpy as np

from engrave import Block
from figures import FIRE, PAPER, ground, lamp, walker


def night_walk(width, height, feet, size, ground, reach, gap=11):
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
    return b


def road(width=1600, height=1200):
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
    return b
