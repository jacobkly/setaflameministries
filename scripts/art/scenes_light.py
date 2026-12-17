"""Light close up: one flame, and the rooms it fills."""

import numpy as np

from engrave import Block, chance
from figures import FIRE, PAPER, child, distance, figure, glow, ground, lamp, woman


def flame(size=1500):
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
    return b


def letter(width=1800, height=1200):
    """A letter, held shut with a seal that burns."""
    b = Block(width, height, seed=157)
    seal = (900, 640)
    r = np.hypot(b.x - seal[0], b.y - seal[1])
    b.burst(np.ones_like(r, bool), np.clip(1.04 - (r / 980) ** .9, 0, .9), seal, FIRE, 13, 92, 300, 1200)
    tilt = np.radians(-5)
    u = (b.x - seal[0]) * np.cos(tilt) + (b.y - seal[1]) * np.sin(tilt)
    v = -(b.x - seal[0]) * np.sin(tilt) + (b.y - seal[1]) * np.cos(tilt)
    u, v = u + b.wobble * 2, v + b.wobble * 2
    half, up, down = 470, 250, 330
    sheet = (np.abs(u) < half) & (v > -up) & (v < down)
    b.fill((np.abs(u) < half + 16) & (v > -up - 16) & (v < down + 16), 0)
    b.fill(sheet, PAPER)
    # The folds: two sides, the bottom, and the flap on top.
    fold = lambda y0, slope: y0 + np.abs(u) * slope
    flap = v < fold(26, -.587)
    lower = v > fold(-20, .745)
    b.cut(sheet & flap, np.clip(.22 + (v + up) / 900, 0, .5), v * .8 + np.abs(u) * .47, u, 15, 130, 0)
    b.cut(sheet & ~flap & ~lower, np.clip(.62 - np.abs(u) / 1300, 0, .6), np.abs(u), v, 14, 110, 0)
    b.cut(sheet & lower, np.full_like(r, .16), v, u, 19, 150, 0)
    for edge in (np.abs(v - fold(26, -.587)), np.where(flap, 99, np.abs(v - fold(-20, .745)))):
        b.fill(sheet & (edge < 6), 0)
    wax = 104 + b.noise(46) * 5 + b.noise(150) * 4
    b.fill(r < wax + 9, 0)
    b.fill(r < wax, FIRE)
    b.fill((np.abs(r - 80) < 3.4), 0)
    tongue = [(0, -1), (.22, -.52), (.5, -.12), (.46, .42), (.2, .66), (-.2, .66), (-.47, .4), (-.44, -.02), (-.24, -.28), (-.12, -.1), (-.06, -.6)]
    b.fill(b.polygon([(seal[0] + x * 62, seal[1] + 8 + y * 62) for x, y in tongue], True), 0)
    b.fill(b.polygon([(seal[0] + x * 25, seal[1] + 26 + y * 28) for x, y in tongue], True), PAPER)
    b.wear()
    return b


def lone_lamp(width=1800, height=1200):
    """A lamp left burning in the middle of nowhere."""
    b = Block(width, height, seed=163)
    light, floor = (1180, 800), 880
    r = np.hypot(b.x - light[0], b.y - light[1])
    b.nicks((b.y < floor) & (r > 420), 260, (1.6, 4.2), PAPER)
    glow(b, b.y < floor, light, 50, 400, 10)
    ground(b, [(0, floor + 26), (500, floor + 6), (1180, floor), (width, floor + 18)], (light[0], floor), 620, 10, 1.15, .6)
    lamp(b, light[0], light[1] + 16, 52)
    b.wear()
    return b


def door(width=2000, height=1300):
    """A door opens at night, and two people walk into the light."""
    b = Block(width, height, seed=211)
    left, right, top, floor = 1270, 1560, 370, 985
    light = ((left + right) / 2, 700)
    r = np.hypot(b.x - light[0], b.y - light[1])
    # The front of the house is boards, and only the ones near the door catch light.
    board = np.floor(b.y / 54)
    b.cut((b.y < floor) & (np.abs(b.y % 54 - 27) < 23), np.clip(.92 - r / 1150, .05, .8) * (.75 + .5 * chance(board, 3)), b.y, b.x + board * 83, 11, 170, PAPER)
    land = ground(b, [(0, floor + 4), (700, floor - 3), (width, floor + 3)], (light[0], floor), 900, 10, .9, .6)
    frame = b.polygon([(left - 44, floor + 6), (left - 44, top - 44), (right + 44, top - 44), (right + 44, floor + 6)])
    b.fill(frame, 0)
    b.fill(b.polygon([(left - 30, floor), (left - 30, top - 30), (right + 30, top - 30), (right + 30, floor)]), PAPER)
    inside = b.polygon([(left - 12, floor), (left - 12, top - 12), (right + 12, top - 12), (right + 12, floor)])
    b.fill(inside, 0)
    opening = b.polygon([(left, floor), (left, top), (right, top), (right, floor)])
    b.fill(opening, FIRE)
    b.burst(opening, np.full_like(r, .8), light, 0, 22, 70, 190, 700)
    b.fill((r < 128 + b.noise(40) * 5) & opening, PAPER)
    b.burst(opening, np.full_like(r, .9), light, PAPER, 17, 46, 130, 250, .4)
    # The door itself swings towards us.
    leaf = b.polygon([(right + 14, top - 8), (right + 190, top - 86), (right + 190, floor + 92), (right + 14, floor + 2)])
    b.fill(b.polygon([(right + 8, top - 14), (right + 204, top - 102), (right + 204, floor + 112), (right + 8, floor + 8)]), 0)
    b.cut(leaf & (np.abs((b.x - right - 14) % 59 - 29) < 25), np.clip(.95 - (b.x - right) / 260, .2, .9), b.x, b.y, 12, 150, FIRE)
    b.fill(b.ellipse(right + 166, 715, 10, 13), PAPER)
    # Light falls on the ground in front of the house.
    spill = b.polygon([(left, floor - 4), (right, floor - 4), (right + 300, height + 10), (left - 420, height + 10)]) & land
    b.fill(spill, 0)
    b.burst(spill, np.clip(1.15 - (b.y - floor) / (height - floor) * .8, 0, .96), (light[0], floor - 190), FIRE, 15, 90, 170, height)
    # Someone with a child by the hand, and their shadows on the ground.
    y = floor + 46
    people = woman(b, light[0] - 34, y, 440) | child(b, light[0] + 66, y - 4, 262)
    people |= b.polygon([(light[0] + 22, y - 218), (light[0] + 46, y - 138), (light[0] + 32, y - 130), (light[0] + 6, y - 206)])
    for x, half in ((light[0] - 34, 66), (light[0] + 66, 32)):
        lean = (x - light[0]) * 1.5
        b.fill(b.polygon([(x - half, y - 12), (x + half, y - 12), (x + half * 1.7 + lean, height + 10), (x - half * 1.9 + lean, height + 10)]) & spill, 0)
    figure(b, people, light, 5, PAPER)
    b.wear()
    return b


def book(width=2000, height=1300):
    """An open Bible that lights the room."""
    b = Block(width, height, seed=223)
    middle, spine = 1260, 900
    light = (middle, spine - 70)
    r = np.hypot(b.x - light[0], b.y - light[1])
    glow(b, b.y < spine + 60, light, 70, 520, 12)
    ground(b, [(0, spine + 96), (middle, spine + 80), (width, spine + 100)], (middle, spine + 80), 760, 10, 1.1, .6)
    span, deep = 520, 250
    u = (b.x - middle) / span
    side = np.abs(u)
    # Each page rises from the spine, then falls away to its outer edge.
    rise = 74 * np.sin(np.clip(side, 0, 1) ** .62 * np.pi * .86)
    v = (b.y - (spine - rise)) / deep
    skew = side - np.clip(v, 0, 1) * .10
    cover = (skew < 1.045) & (v > -.05) & (v < 1.20)
    page = (skew < 1) & (v > 0) & (v < 1)
    b.fill((skew < 1.07) & (v > -.10) & (v < 1.27), 0)
    b.fill(cover, FIRE)
    b.fill((skew < 1.02) & (v > -.02) & (v < 1.10), 0)
    for edge in (1.025, 1.06, 1.09):
        b.fill((skew < 1.005) & (np.abs(v - edge) < .008), PAPER)
    b.fill(page, PAPER)
    # Lines of text in two columns a page, with ragged ends. None of it can be read.
    line = np.floor((v - .12) / .072)
    within = np.abs((v - .12) / .072 - line - .5) < .2
    column = np.floor((skew - .10) / .42)
    along = (skew - .10) / .42 - column
    key = line * 17 + column * 5 + np.sign(u) * 3
    ends = .88 - .34 * (chance(key, 4) > .72) * chance(key, 5)
    word = np.abs((along * 9 + chance(key, 6) * 3) % 1 - .5) < .42
    b.fill(page & within & word & (along > .04) & (along < ends) & (v > .12) & (v < .90) & (skew > .10) & (skew < .94), 0)
    b.fill(page & (side < .012 + .02 * v), 0)
    ribbon = b.polygon([(middle + 12, spine + 4), (middle + 26, spine + 4), (middle + 64, spine + 336), (middle + 44, spine + 322), (middle + 30, spine + 340)])
    b.fill(ribbon, FIRE)
    b.wear()
    return b
