"""People together: a house church, a gathering, a shared meal, prayer, a team setting out."""

import numpy as np

from engrave import Block
from figures import (FIRE, PAPER, child, distance, figure, glow, ground, kneeler, lamp, man, shape, singer, sitter, sitter_back, walker, woman)


def table(width=1800, height=1200):
    """A church that meets in a room, around one lamp and one open book."""
    b = Block(width, height, seed=83)
    light, floor = (900, 690), 800
    r = np.hypot(b.x - light[0], b.y - light[1])
    wall = b.y < floor
    glow(b, wall, light, 62, 900, 12)
    land = ground(b, [(0, floor), (600, floor - 3), (1200, floor + 2), (width, floor)], (light[0], floor), 900, 10, 1.15, .7)
    # A woven mat, in rings around the lamp.
    mat = b.ellipse(light[0], 905, 560, 150) & land
    b.fill(mat, 0)
    ring = np.hypot((b.x - light[0]) / 560, (b.y - 905) / 150)
    b.cut(mat & (ring < .97), np.clip(1.05 - ring * .55, 0, .9), ring * 150, np.arctan2(b.y - 905, b.x - light[0]) * 300, 15, 56, PAPER, .25)
    b.fill(b.ellipse(light[0], 808, 74, 18), 0)
    lamp(b, light[0], light[1] + 34, 58)
    for x, y, size, flip, shawl in ((590, 862, 290, True, False), (1215, 862, 290, False, True), (405, 990, 375, True, True), (1395, 990, 375, False, False)):
        figure(b, sitter(b, x, y, size, flip, shawl), light, 7)
    # An open book on the mat.
    b.fill(b.polygon([(748, 906), (900, 926), (1052, 906), (1082, 994), (900, 1020), (718, 994)]), 0)
    for side in (-1, 1):
        page = b.polygon([(900 + side * 5, 934), (900 + side * 142, 915), (900 + side * 166, 984), (900 + side * 5, 1007)])
        b.fill(page, PAPER)
        lines = page & (np.abs(b.x - 900) > 22) & (np.abs(b.x - 900) < 138) & (b.y + np.abs(b.x - 900) * .14 > 948) & (b.y + np.abs(b.x - 900) * .14 < 996)
        b.cut(lines, np.full_like(r, .42), b.y + np.abs(b.x - 900) * .14, b.x, 12, 46, 0)
    for x, size, shawl in ((470, 480, False), (1330, 470, True)):
        figure(b, sitter_back(b, x, 1290, size, shawl), (light[0], 700), 8)
    b.wear()
    return b


def gathering(width=1800, height=1200):
    """A field of young people around a fire."""
    b = Block(width, height, seed=97)
    fire = (900, 700)
    r = np.hypot(b.x - fire[0], b.y - fire[1])
    b.nicks(r > 620, 130, (1.6, 4), PAPER)
    b.burst(b.y < 830, np.clip(1.05 - (r / 900) ** .8, 0, .92), fire, FIRE, 13, 92, 150, 1080)
    ground(b, [(0, 812), (500, 800), (900, 806), (1300, 800), (width, 815)], (900, 830), 1000, 10, 1.1, .8)
    flames = [(-.50, 0), (-.56, -.30), (-.36, -.62), (-.38, -.95), (-.20, -.72), (-.16, -1.12), (-.02, -1.62), (.06, -1.16), (.10, -.80),
              (.28, -1.16), (.33, -.74), (.52, -.50), (.54, -.22), (.46, 0)]
    b.fill(b.polygon([(fire[0] + x * 230, 845 + y * 230) for x, y in flames], True), 0)
    b.fill(b.polygon([(fire[0] + x * 208, 842 + y * 212) for x, y in flames], True), FIRE)
    b.fill(b.polygon([(fire[0] + x * 122, 842 + y * 138) for x, y in flames], True), PAPER)
    for a, c in (((-150, 872), (120, 826)), ((150, 874), (-120, 826))):
        b.fill(b.polygon([(900 + a[0], a[1]), (900 + a[0], a[1] - 24), (900 + c[0], c[1] - 18), (900 + c[0], c[1] + 8)]), 0)
    light = (900, 720)
    # Far side of the circle, small and lit.
    for i, x in enumerate((470, 555, 640, 715, 1090, 1165, 1250, 1335)):
        figure(b, (singer if i % 3 else woman)(b, x, 850 + (i % 2) * 10, 165 + (i * 37) % 24), light, 4, PAPER)
    middle = ((250, singer, 1.0), (395, woman, .95), (520, singer, 1.04), (1295, singer, 1.0), (1425, man, 1.02), (1560, singer, .97))
    for x, draw, k in middle:
        figure(b, draw(b, x, 1010, 290 * k), light, 5, PAPER)
    front = ((120, man, 1), (330, singer, 1.05), (560, woman, .98), (745, singer, .94), (1010, woman, .93), (1200, singer, 1.06), (1440, man, 1.04),
             (1660, singer, 1.0))
    for x, draw, k in front:
        figure(b, draw(b, x, 1360, 500 * k), light, 9)
    b.wear()
    return b


def meal(width=1800, height=1200):
    """One pot, and enough for everyone."""
    b = Block(width, height, seed=101)
    fire = (900, 905)
    r = np.hypot(b.x - fire[0], b.y - fire[1])
    b.nicks((b.y < 620) & (r > 760), 110, (1.6, 3.8), PAPER)
    b.burst(b.y < 960, np.clip(1.04 - (r / 1120) ** .85, 0, .92), fire, FIRE, 13, 90, 190, 1150)
    ground(b, [(0, 930), (500, 918), (900, 924), (1300, 918), (width, 932)], (900, 940), 950, 10, 1.15, .8)
    # Steam in long cuts.
    lift = np.clip((640 - b.y) / 460, 0, 1)
    middle = 900 + np.sin(b.y / 78) * 44 * lift + 60 * lift
    half = 92 + 70 * lift
    steam = (np.abs(b.x - middle) < half) & (b.y < 640)
    b.fill(steam & (np.abs(b.x - middle) < half * .9 * np.clip(1.5 - lift * 1.6, 0, 1)), 0)
    b.cut(steam, np.clip(.86 - np.abs(b.x - middle) / half * .45 - lift * .86, 0, 1), b.x - middle, b.y, 19, 120, PAPER)
    pot = b.polygon([(690, 655), (1110, 655), (1122, 700), (1098, 800), (1030, 868), (900, 884), (770, 868), (702, 800), (678, 700)], True)
    b.fill(b.polygon([(728, 940), (752, 850), (782, 850), (770, 940)]) | b.polygon([(1072, 940), (1048, 850), (1018, 850), (1030, 940)]), 0)
    b.fill(pot, 0)
    b.cut(pot & (b.y > 690), np.clip((b.y - 690) / 260, 0, .8), b.y - ((b.x - 900) / 210) ** 2 * -26, b.x, 13, 88, FIRE)
    b.fill(b.ellipse(900, 655, 232, 33), PAPER)
    b.fill(b.ellipse(900, 655, 214, 24), 0)
    b.cut(b.ellipse(900, 657, 206, 20), np.full_like(r, .6), b.y, b.x, 9, 70, PAPER)
    flames = [(-.9, 0), (-.86, -.5), (-.62, -.3), (-.5, -.82), (-.3, -.4), (-.1, -1), (.1, -.44), (.34, -.86), (.5, -.36), (.74, -.62), (.9, 0)]
    b.fill(b.polygon([(900 + x * 168, 962 + y * 82) for x, y in flames], True), FIRE)
    b.fill(b.polygon([(900 + x * 100, 962 + y * 44) for x, y in flames], True), PAPER)
    light = (900, 880)
    # The cook stands behind the rim and serves with a long spoon.
    cook = woman(b, 1195, 985, 480) | shape(b, [(-.05, -.76), (-.14, -.70), (-.37, -.76), (-.40, -.71), (-.16, -.60), (-.04, -.60)], 1195, 985, 480, smooth=True)
    b.fill(b.polygon([(1018, 620), (1004, 612), (948, 668), (962, 676)]), 0)
    figure(b, cook, light, 8)
    queue = ((632, 1010, 440, man), (470, 1000, 270, child), (330, 1030, 450, woman), (150, 1050, 470, man), (1455, 1030, 290, child), (1600, 1060, 470, woman))
    for x, y, size, draw in queue:
        figure(b, draw(b, x, y, size), light, 8)
    # Each one holds a bowl.
    for x, y, flip in ((692, 742, False), (510, 830, False), (1412, 845, True)):
        bowl = b.polygon([(x - 34, y), (x + 34, y), (x + 20, y + 26), (x - 20, y + 26)])
        b.fill(bowl, PAPER)
    b.wear()
    return b


def prayer(width=1800, height=1200):
    """One person on their knees beside a lamp, long before morning."""
    b = Block(width, height, seed=107)
    light, floor = (760, 742), 905
    glow(b, b.y < floor, light, 66, 1050, 12)
    r = np.hypot(b.x - light[0], b.y - light[1])
    b.nicks((r > 1000) & (b.y < 800), 70, (1.6, 3.8), PAPER)
    ground(b, [(0, floor + 8), (500, floor - 3), (1000, floor + 2), (width, floor + 12)], (light[0], floor), 980, 10.5, 1.15, .8)
    b.fill(b.polygon([(668, 905), (668, 842), (852, 842), (852, 905)]), 0)
    b.cut(b.polygon([(676, 905), (676, 850), (844, 850), (844, 905)]), np.full_like(r, .5), b.y, b.x, 13, 90, PAPER)
    lamp(b, light[0], light[1] + 18, 64)
    body = kneeler(b, 1120, 985, 560)
    b.fill(b.polygon([(1040, 975), (1500, 965), (1800, 1030), (1800, 1110), (1180, 1010)], True), 0)
    figure(b, body, light, 10)
    b.wear()
    return b


def sending(width=1800, height=1200):
    """A team sets out, each with a light."""
    b = Block(width, height, seed=113)
    line = ((1500, 792, 150), (1330, 826, 180), (1130, 872, 220), (880, 935, 280), (530, 1030, 380))
    lights = [(x - .25 * s, y - .50 * s, s) for x, y, s in line]
    sky, crest = b.below([(0, 800), (400, 745), (800, 790), (1200, 700), (1500, 640), (width, 690)])
    b.nicks(b.y < 560, 170, (1.6, 4), PAPER)
    ground(b, [(0, 800), (400, 745), (800, 790), (1200, 700), (1500, 640), (width, 690)], (700, 840), 1250, 8.5, .95, .34)
    near = ground(b, [(0, 1010), (500, 1020), (880, 930), (1330, 820), (1560, 775), (width, 800)], (620, 930), 1250, 10.5, 1.15, .7)
    # Every patch of sky belongs to the nearest lamp, so the rays never cross.
    away = np.array([np.hypot(b.x - lx, b.y - ly) / s for lx, ly, s in lights])
    owner = away.argmin(0)
    for i, (lx, ly, s) in enumerate(lights):
        r = np.hypot(b.x - lx, b.y - ly)
        reach = s * 2.2
        b.burst(~near & (owner == i), np.clip(1.06 - (r / reach) ** .9, 0, .92), (lx, ly), FIRE, 7 + s * .015, 30 + s * .16, s * .30, reach)
    for (x, y, s), (lx, ly, _) in zip(line, lights):
        r = np.hypot(b.x - lx, b.y - ly)
        b.fill(r < s * .135, PAPER)
        b.burst(~near, np.full_like(r, .85), (lx, ly), PAPER, 5 + s * .012, s * .16, s * .13, s * .27, .4)
        head, body = walker(b, x, y, s)
        figure(b, head | body, (lx, ly), 2 + s * .012, PAPER)
        lamp(b, lx, ly + s * .012, s * .064)
    b.wear()
    return b


def portrait(number, size=1200):
    """A pastor with the light behind. A shape only: it is nobody's likeness."""
    b = Block(size, size, seed=120 + number)
    light = {1: (820, 400), 2: (360, 470), 3: (760, 250)}[number]
    r = np.hypot(b.x - light[0], b.y - light[1])
    b.burst(np.ones_like(r, bool), np.clip(1.08 - (r / 900) ** .9, 0, .92), light, FIRE if number != 2 else PAPER, 14, 92, 60, 1200)
    b.fill(r < 66 + b.noise(9), PAPER if number != 2 else FIRE)
    head = {1: [(-.155, -.60), (-.165, -.75), (-.10, -.865), (0, -.89), (.10, -.865), (.165, -.75), (.155, -.60), (.10, -.49), (0, -.45), (-.10, -.49)],
            2: [(-.17, -.60), (-.175, -.74), (-.20, -.765), (-.165, -.86), (-.06, -.91), (.06, -.91), (.165, -.86), (.20, -.765), (.175, -.74), (.17, -.60), (.11, -.48), (0, -.44), (-.11, -.48)],
            3: [(-.20, -.48), (-.215, -.70), (-.15, -.87), (0, -.94), (.15, -.87), (.215, -.70), (.20, -.48), (.12, -.38), (-.12, -.38)]}[number]
    at = lambda pts: [(600 + px * 1000, 1240 + py * 1000) for px, py in pts]
    body = b.polygon(at([(-.085, -.56), (-.095, -.42), (-.20, -.365), (-.36, -.31), (-.44, -.20), (-.48, .1), (.48, .1), (.44, -.20), (.36, -.31), (.20, -.365),
                         (.095, -.42), (.085, -.56)]), True)
    shadow = b.polygon(at(head), True) | body
    if number == 3:
        shadow |= b.polygon(at([(-.20, -.56), (-.27, -.42), (-.42, -.27), (-.5, .1), (.5, .1), (.46, -.25), (.30, -.42), (.20, -.56)]), True)
    b.fill(shadow, 0)
    ink = PAPER if number != 2 else FIRE
    # Folds of cloth, and the edge of the head, catch the light.
    depth = distance(b, shadow)
    reach = np.where(b.y > 1240 - 440, 150, 62)
    facing = b.rim(shadow, light, 400, .02)
    b.cut(facing & (depth > 9), np.clip(.80 - depth / reach, 0, .7), depth + b.noise(120) * 5, b.x + b.y * .4, 13, 120, ink)
    b.fill(b.rim(shadow, light, 8, .05), ink)
    b.wear()
    return b
