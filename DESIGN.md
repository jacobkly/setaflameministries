# DESIGN.md

The style is **block print**: two flat inks on black that look cut by hand, and light made by cutting the black away. It was picked from three in December 2026.

## Fixed inputs

- **Idea:** a flame in the darkest of places. The site starts dark and warms as the visitor scrolls.
- **Palette:** black and fire orange. Warm near-black backgrounds, off-white text, and one flat fire orange. No gradients and no glows. Every text pair passes WCAG AA.
- **Shape:** sharp, not rounded. Corner radius 0 to 2 px, crisp rules, angular cuts. No pill buttons.
- **Type:** one expressive display face plus one text face, both sharp. Big Shoulders at its heaviest for titles and numbers, set like wood type. Piazzolla for text. Free licenses only, self-hosted, at most 4 font files on first load.
- **Breakpoints:** 375, 768, 1024 and 1440 px. Phone, tablet and desktop each get their own composition.

## Anchor references

| Reference | Used for |
| --- | --- |
| [The Spark](https://spark.ethanchiu.io/) | Home |
| [A life in storeys](https://javaee.solutions/) | Church builder |
| [Holodomor 1932–1933](https://holodomorhall.org/) | Freedom |
| [sakazuki](https://sakazuki.io/) | Palette and type |

## Tokens

All of them are in `src/styles/tokens.css`. The print scripts read their three inks from there too, so after changing `--bg`, `--text` or `--accent` the prints have to be drawn again.

- Buttons on the accent use `--on-accent` (near-black). Off-white on orange fails AA.
- Orange sections use `--bg-warm` with `--on-warm` text. Use one or two on a page, for the gift or the next step.
- A new text and background pair goes into `PAIRS` in `scripts/check-contrast.ts` first.

## Layout

- Titles are big enough to be the picture. They're sized from their longest word (`longestWord`), so a word never runs out of its column.
- Phones come first. The first screen shows the title, what it's about and the picture. No print or map is ever taller than the screen, however wide it is.
- A title that's a link carries an arrow (`WithArrow.astro`), so people see it opens something without hovering over it.
- Edges between black and orange are cut, never straight. The shapes come from `src/lib/cuts.ts`.
- Words that sit on a print get an uncut black strip behind them, like the key block of a real print.
- No cards and no boxes around content. Thin rules and space separate things.
- A dashed box means something is still missing. Don't use dashes for anything else, except parts of a church that aren't paid for yet.

## Motion

- GSAP with ScrollTrigger for scroll scenes. Lenis for smooth scroll on desktop only.
- Motion carries meaning: light spreading, a building rising, a counter reaching a real number. No generic fade-up on every section.
- `prefers-reduced-motion` turns off Lenis, scroll scenes and counters, and shows final states.
- Without JavaScript, every page shows its final state too.
- Motion is stepped, like pulls of a print: `--ease-move`, with `--duration-quick` for hovers and `--duration-scene` for scenes.
- Build the finished state first. Scenes start only through `startMotion()` in `src/lib/motion.ts`.

## Imagery

- The prints are drawn by our own scripts in `scripts/art/`. Each one has a single light (a lamp, a fire, the sun, a door), and the orange ink spreads out from it in rays.
- People in the prints are silhouettes. No faces, and no landmark that could point to a place. The four country pictures are the exception: each shows one thing the whole country is known for, such as the Taj Mahal, and never anything near the work.
- Only the US team has faces: portraits cut from their own photos as flat shapes, black and paper on flat orange.
- One photo treatment (crop, grade, grain) for all field photos. Sensitive photos get a duotone or a crop to hands, backs or landscape.
- US shoots provide flame and ember video loops, material textures, and hands and objects.
- AI illustration is allowed only for scenes, textures and landscapes, never as a realistic depiction of a real beneficiary, and is always captioned “Illustration”.

## Banned patterns

Inter as the only font, purple-to-blue gradients, a centered hero with a pill badge and two buttons, rows of identical rounded cards, glassmorphism, the same fade-up on every section, vague headlines, invented or unsourced numbers, stock-photo people, emoji icons, and the “second wave” defaults (cream and terracotta, near-black with neon, all-caps eyebrow labels everywhere).
