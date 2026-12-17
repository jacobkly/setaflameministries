"""Cuts the leaders' portraits from photos. Run: python scripts/art/portraits.py [name ...]

The photos are in portraits/, in grey and already cut out of their background, all with the same crop.
The face itself is never redrawn: the script only evens out the light and turns the tones into flat shapes.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, maximum

from engrave import Block
from prints import INKS, ROOT

PHOTOS = Path(__file__).resolve().parent / "portraits"
OUT = ROOT / "src/assets/portraits"
BLACK, PAPER, FIRE = 0, 1, 2

# Where each face is: left, top, right, bottom.
FACES = {
    "mark-andriyuk": [(290, 300, 600, 660)],
    "nazar-emily-pekhotin": [(270, 190, 490, 420), (460, 440, 610, 700)],
    "jacob-kuchmiy": [(340, 220, 650, 590)],
    "samuel-borovets": [(340, 210, 560, 470)],
    "danny-karcha": [(260, 260, 600, 740)],
    "ruvim-kravchuk": [(320, 340, 640, 660)],
    "eric-antonyuk": [(320, 220, 610, 620)],
    "david-esther-borishkevich": [(200, 220, 440, 500), (570, 400, 740, 620)],
}


# How dark a tone has to be to print black, in the face and in the clothes, where the usual 0.36 and 0.42 don't suit.
DARK = {
    "nazar-emily-pekhotin": (0.36, 0.54),
    "ruvim-kravchuk": (0.23, 0.44),
}


def cut(name, seed):
    block = Block(960, 1200, seed)
    photo = Image.open(PHOTOS / f"{name}.webp").resize((block.W, block.H), Image.LANCZOS)
    grey = np.asarray(photo.getchannel("R")).astype(np.float32) / 255
    person = np.asarray(photo.getchannel("A")) > 127
    tone = light(block, grey, person, FACES[name])

    face, size = np.zeros_like(tone), np.mean([x1 - x0 for x0, _, x1, _ in FACES[name]]) / 300
    for x0, y0, x1, y1 in FACES[name]:
        far = np.hypot((block.x - (x0 + x1) / 2) / (x1 - x0), (block.y - (y0 + y1) / 2) / (y1 - y0))
        face = np.maximum(face, np.clip((1.05 - far) / 0.3, 0, 1))

    # Faces keep small shapes, clothes only the big ones. The edge is darker so light hair gets no white rim.
    shapes = simplify(tone, 2.6 * size, 11 * size, 1.5, block.s) * face + simplify(tone, 9, 30, 0.8, block.s) * (1 - face)
    edge = distance_transform_edt(person) / block.s
    shapes -= 0.45 * np.exp(-((edge / 9) ** 2))
    dark = DARK.get(name, (0.36, 0.42))
    lit = gaussian_filter((shapes > dark[0] * face + dark[1] * (1 - face)).astype(np.float32), 2 * block.s) > 0.5
    lit = drop_specks(lit, (300 * face + 1800 * (1 - face)) * block.s**2 * size)

    block.fill(~person, FIRE)
    block.fill(person & lit, PAPER)
    block.fill(person & (edge < 4.2 + block.noise(30) * 0.8), BLACK)
    block.wear(0.8)
    return block


def simplify(tone, fine, wide, boost, s):
    soft = gaussian_filter(tone, fine * s)
    return soft + (soft - gaussian_filter(tone, wide * s)) * boost


def drop_specks(shape, smallest):
    """Removes every patch smaller than the limit where it sits, in both inks."""
    for ink in (True, False):
        patches, count = label(shape == ink)
        limit = maximum(smallest, patches, np.arange(count + 1))
        small = np.bincount(patches.ravel(), minlength=count + 1) < limit
        small[0] = False
        shape = shape ^ small[patches]
    return shape


def light(block, grey, person, faces):
    """Gives every face the same light, whatever room the photo was taken in."""
    s, total, weights = block.s, 0, 0
    for x0, y0, x1, y1 in faces:
        area = np.s_[y0 * s : y1 * s, x0 * s : x1 * s]
        low, middle, high = np.percentile(grey[area][person[area]], [3, 55, 97])
        low *= 0.85
        level = np.clip((grey - low) / (high - low), 0, 1.6)
        power = np.log(0.68) / np.log(np.clip((middle - low) / (high - low), 0.05, 0.95))
        far = ((block.x - (x0 + x1) / 2) / (x1 - x0)) ** 2 + ((block.y - (y0 + y1) / 2) / (y1 - y0)) ** 2
        weight = 1 / (far + 0.02) ** 2
        total, weights = total + level**power * weight, weights + weight
    tone = total / weights
    tone = np.where(tone > 0.8, 0.8 + 0.4 * (1 - np.exp(-(tone - 0.8) / 0.4)), tone)

    share = gaussian_filter(person.astype(np.float32), 45 * s) + 1e-3
    around = gaussian_filter(np.where(person, tone, 0), 45 * s) / share
    tone = tone - (around - 0.55) * np.where(around > 0.55, 0.42, 0.25)
    tone = tone + (gaussian_filter(tone, 1.1 * s) - gaussian_filter(tone, 5 * s)) * 1.5
    return gaussian_filter(tone, 0.7 * s)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or FACES:
        cut(name, list(FACES).index(name) + 3).save(OUT / f"{name}.webp", INKS)
        print(name)
