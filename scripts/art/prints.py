"""Draws the prints. Run: python scripts/art/prints.py [name ...]"""

import re
import sys
from pathlib import Path

import scenes_journey as journey
import scenes_land as land
import scenes_light as light
import scenes_people as people
import scenes_wall as walls
import scenes_work as work

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/assets/prints"
TOKENS = (ROOT / "src/styles/tokens.css").read_text(encoding="utf-8")
INKS = [re.search(rf"--{name}: (#\w{{6}});", TOKENS).group(1) for name in ("bg", "text", "accent")]

SCENES = {
    "night-wide": lambda: journey.night_walk(2400, 1350, (1790, 1040), 440, 1015, 1180),
    "night-tall": lambda: journey.night_walk(1080, 1500, (680, 1250), 480, 1215, 860),
    "flame": light.flame,
    "kiln": work.kiln,
    "road": journey.road,
    "church": work.church,
    "wall-wide": lambda: walls.wall(2400, 1350, (1560, 1120), 290, 760, 430, False),
    "wall-open-wide": lambda: walls.wall(2400, 1350, (1560, 1120), 290, 760, 430, True),
    "wall-tall": lambda: walls.wall(1080, 1500, (540, 1290), 215, 600, 330, False),
    "wall-open-tall": lambda: walls.wall(1080, 1500, (540, 1290), 215, 600, 330, True),
    "table": people.table,
    "gathering": people.gathering,
    "meal": people.meal,
    "prayer": people.prayer,
    "sending": people.sending,
    "pastor-1": lambda: people.portrait(1),
    "pastor-2": lambda: people.portrait(2),
    "pastor-3": lambda: people.portrait(3),
    "letter": light.letter,
    "lamp": light.lone_lamp,
    "door": light.door,
    "book": light.book,
    "hill": land.hill,
    "pakistan": land.plain,
    "india": land.coast,
    "nepal": land.terraces,
    "bhutan": land.forest,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or SCENES:
        SCENES[name]().save(OUT / f"{name}.webp", INKS)
        print(name)
