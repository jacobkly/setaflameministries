"""The leaders' portraits, from their photos. Run: python scripts/art/portraits.py [--engrave] [name ...]

The photos are in docs/photos/leaders/, which git ignores. They are grey and already cut out of their
background, all with the same crop.
By default each one stays a photo: the same light for all, toned from black to paper, on flat orange.
With --engrave they're cut into block prints instead.
The face itself is never redrawn either way.
"""

import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

from engrave import Block, hex_rgb
from prints import INKS, ROOT

PHOTOS = ROOT / "docs/photos/leaders"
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


def engrave(name, seed):
    block = Block(960, 1200, seed)
    block.wobble *= 0.5
    photo = Image.open(PHOTOS / f"{name}.webp").resize((block.W, block.H), Image.LANCZOS)
    grey = np.asarray(photo.getchannel("R")).astype(np.float32) / 255
    person = np.asarray(photo.getchannel("A")) > 127

    tone, around = light(block, grey, person, FACES[name])
    form = gaussian_filter(np.where(person, tone, around), 18 * block.s)
    across = block.y * 0.94 + block.x * 0.34 + form * 26
    along = block.x * 0.94 - block.y * 0.34
    cuts = np.clip((tone - 0.145) / 0.615, 0, 1)

    block.fill(~person, FIRE)
    block.cut(person, cuts, across, along, 6, 190, PAPER, jitter=0.08)
    block.fill(person & (cuts > 0.95), PAPER)
    edge = distance_transform_edt(person) / block.s
    block.fill(person & (edge < 2.8 + block.noise(30) * 0.7), BLACK)
    block.wear(0.8)
    return block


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
    return gaussian_filter(tone, 0.7 * s), around


def photo(name):
    """The photo itself on orange, with a dark edge like the prints have."""
    image = np.asarray(Image.open(PHOTOS / f"{name}.webp").convert("RGBA")).astype(np.float32) / 255
    grey, cover = image[..., 0], image[..., 3]
    person = cover > 0.5

    # The same light for every face: the darkest and brightest parts of the faces set the range,
    # and the middle of the faces lands on the same grey.
    face = np.zeros_like(person)
    for x0, y0, x1, y1 in FACES[name]:
        face[y0:y1, x0:x1] = True
    low, middle, high = np.percentile(grey[face & person], [2, 50, 99.5])
    tone = np.clip((grey - low) / (high - low), 0, 1)
    tone = tone ** (np.log(0.5) / np.log(np.clip((middle - low) / (high - low), 0.05, 0.95)))

    black, paper, fire = (np.array(hex_rgb(ink), np.float32) / 255 for ink in INKS)
    colour = black + (paper - black) * tone[..., None]
    edge = gaussian_filter((distance_transform_edt(person) < 3).astype(np.float32), 0.7)
    colour = colour + (black - colour) * (edge * person)[..., None]
    out = fire + (colour - fire) * cover[..., None]
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGB")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    engraved = "--engrave" in sys.argv
    for name in [arg for arg in sys.argv[1:] if not arg.startswith("--")] or FACES:
        path = OUT / f"{name}.webp"
        if engraved:
            engrave(name, list(FACES).index(name) + 3).save(path, INKS)
        else:
            photo(name).save(path, quality=88, method=6)
        print(name)
