# DESIGN.md

Skeleton. The leaders pick one of three directions from `/lab/a`, `/lab/b` and `/lab/c`. Then its tokens move to `src/styles/tokens.css`, the two open sections below get filled in, and the lab is deleted.

## Fixed inputs

These don't change with the direction.

- **Idea:** a flame in the darkest of places. The site starts dark and warms as the visitor scrolls.
- **Palette:** black and fire orange. Deep warm near-black backgrounds, off-white text, and one ember-to-flame accent. Every text pair passes WCAG AA.
- **Shape:** sharp, not rounded. Corner radius 0 to 2 px, crisp rules, angular cuts. No pill buttons.
- **Type:** one expressive display face plus one text face, both sharp. Free licenses only, self-hosted, at most 4 font files on first load.
- **Breakpoints:** 375, 768, 1024 and 1440 px. Phone, tablet and desktop each get their own composition.

## Anchor references

| Reference | Used for |
| --- | --- |
| [The Spark](https://spark.ethanchiu.io/) | Home |
| [A life in storeys](https://javaee.solutions/) | Church builder |
| [Holodomor 1932–1933](https://holodomorhall.org/) | Freedom |
| [sakazuki](https://sakazuki.io/) | Palette and type |

## Tokens

Open until a direction is picked. The three candidates are in `src/styles/lab/` and share one set of token names, so switching between them changes values and not code.

- Buttons on the accent use `--on-accent` (near-black). Off-white on orange fails AA.
- A new text and background pair goes into `PAIRS` in `scripts/check-contrast.ts` first.

## Motion

- GSAP with ScrollTrigger for scroll scenes. Lenis for smooth scroll on desktop only.
- Motion carries meaning: light spreading, a building rising, a counter reaching a real number. No generic fade-up on every section.
- `prefers-reduced-motion` turns off Lenis, scroll scenes and counters, and shows final states.
- Without JavaScript, every page shows its final state too.
- Durations and easing: open until a direction is picked.

## Imagery

- One photo treatment (crop, grade, grain) for all field photos. Sensitive photos get a duotone or a crop to hands, backs or landscape.
- US shoots provide flame and ember video loops, material textures, hands and objects, and leader portraits on one plain dark wall with the same window light.
- AI illustration is allowed only for scenes, textures and landscapes, never as a realistic depiction of a real beneficiary, and is always captioned “Illustration”.

## Banned patterns

Inter as the only font, purple-to-blue gradients, a centered hero with a pill badge and two buttons, rows of identical rounded cards, glassmorphism, the same fade-up on every section, vague headlines, invented or unsourced numbers, stock-photo people, emoji icons, and the “second wave” defaults (cream and terracotta, near-black with neon, all-caps eyebrow labels everywhere).
