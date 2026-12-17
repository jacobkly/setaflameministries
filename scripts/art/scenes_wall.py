"""The wall of bricks a family is held behind, and the day it opens."""

import numpy as np

from engrave import Block
from figures import FIRE, PAPER, bricks, child, courses, figure, ground, man, woman


def wall(width, height, foot, half, tall, size, opened):
    """Both states share a seed, so every brick stays where it was."""
    b = Block(width, height, seed=71)
    brick = (size * .30, size * .115)
    floor = foot[1]
    row, column, _, _ = courses(b, brick)
    # A brick is gone when its own middle lies inside the gap, so the edge steps.
    cx, cy = (column + .5 - (row % 2) / 2) * brick[0], (row + .5) * brick[1]
    top = floor - tall
    gap = (np.abs(cx - foot[0]) < half * np.clip(.35 + (cy - top) / (tall * .42), 0, 1)) & (cy > top) & (b.y < floor + 4)
    light = (foot[0], floor - tall * .40)
    r = np.hypot(b.x - light[0], b.y - light[1])
    if opened:
        tone = np.clip(1.12 - (r - half) / (width * .30), .16, 1)
    else:
        tone = np.clip(.42 - np.abs(b.y - floor) / (height * 2.2) + b.noise(220) * .08, .14, .5)
    bricks(b, (b.y < floor) & ~(gap & opened), tone, brick)
    land = ground(b, [(0, floor), (width * .3, floor - 4), (width * .6, floor + 3), (width, floor)], (foot[0], floor), width * (.42 if opened else 2),
                  10, 1.1 if opened else .34, .6)
    if opened:
        sky = gap & (b.y < floor)
        b.fill(sky, FIRE)
        b.burst(sky, np.full_like(r, .8), light, 0, 22, size * .34, size * .62, height)
        b.fill((r < size * .46) & sky, PAPER)
        b.burst(sky, np.full_like(r, .9), light, PAPER, 18, size * .2, size * .45, size * .80, .4)
        # Light falls through the gap towards us.
        spill = b.polygon([(foot[0] - half * .97, floor - 4), (foot[0] + half * .97, floor - 4), (foot[0] + half * 2.3, height + 10), (foot[0] - half * 2.3, height + 10)]) & land
        b.fill(spill, 0)
        b.burst(spill, np.clip(1.12 - (b.y - floor) / (height - floor) * .75, 0, .96), (foot[0], floor - tall * .30), FIRE, 15, 90, tall * .28, height)
        people = ((man, -.20, 1), (woman, .17, .93), (child, -.005, .56))
        for draw, dx, k in people:
            x, y = foot[0] + dx * size, floor + size * (.13 if draw is child else .09)
            wide = .15 * size * k
            b.fill(b.polygon([(x - wide * .7, y - 3), (x + wide * .7, y - 3), (x + dx * size * 1.2 + wide * 1.5, height + 10), (x + dx * size * 1.2 - wide * 1.5, height + 10)]), 0)
        for draw, dx, k in people:
            figure(b, draw(b, foot[0] + dx * size, floor + size * (.13 if draw is child else .09), size * k), light, size * .012, PAPER)
    b.wear()
    return b
