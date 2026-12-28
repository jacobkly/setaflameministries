# DESIGN.md

The style is **block print**: two flat inks on black that look cut by hand, and light made by cutting the black away. This file says what it is, where it came from and how each part is made, so anyone can carry it on or build it again.

## How it was chosen

In December 2026 one page, the home page, was built in three styles:

- **A · Afterglow:** light as atmosphere. Wide type over a slow, soft fire.
- **B · Block print:** light as a cut. Two flat inks on black, and the orange grows from one lamp until it fills the picture.
- **C · Vigil:** light as a point. Black, one column of quiet type, and a single small flame.

B won. It felt made by a person, not a template, and it has no gradients or glows, so it can't drift into the look every AI-made site has. Everything since has been checked against one question: could this have been cut into a block of wood and printed?

## The idea

- **A flame in the darkest of places.** Every page starts dark and gets warmer as you scroll. Light is never painted on. It's what's left where the black was cut away.
- **One light per picture:** a lamp, a fire, the sun, a door. The orange spreads out from it in rays, and the rays always fit the picture because they start at its light.
- **The words are the picture too.** Titles are set huge and heavy, like wood type, and lie over the prints.

## References

| Reference | Used for |
| --- | --- |
| Woodcuts, linocuts and wood engravings | The prints: gouge strokes, two inks, light made by how wide the cuts are |
| Wood type posters | Titles: tall, heavy, tightly set, the size of the picture |
| [The Spark](https://spark.ethanchiu.io/) | Home |
| [A life in storeys](https://javaee.solutions/) | Church builder |
| [Holodomor 1932–1933](https://holodomorhall.org/) | Freedom |
| [sakazuki](https://sakazuki.io/) | Palette and type |

## Fixed inputs

- **Palette:** black and fire orange. Warm near-black backgrounds, off-white text, and one flat fire orange. No gradients and no glows. Every text pair passes WCAG AA.
- **Shape:** sharp, not rounded. Corner radius 0 to 2 px, crisp rules, angular cuts. No pill buttons.
- **Type:** Big Shoulders at its heaviest for titles and numbers, set like wood type. Piazzolla for text. Free licenses only, self-hosted, at most 4 font files on first load.
- **Breakpoints:** 375, 768, 1024 and 1440 px. Phone, tablet and desktop each get their own composition. Phones come first: most visitors use one.

## Tokens

All of them are in `src/styles/tokens.css`, and nothing outside it holds a raw color, font name or radius. The print scripts read their three inks from there too, so after changing `--bg`, `--text` or `--accent` the prints have to be drawn again.

| Token | What it's for |
| --- | --- |
| `--bg` | The black of the block. Every page starts on it |
| `--text` | The paper. Text, and the white ink of the prints |
| `--accent` | The fire orange. One ink, never a tint or a gradient |
| `--text-muted`, `--border` | Notes, sources and rules |
| `--on-accent`, `--on-warm` | Near-black text on orange. Off-white on orange fails AA |
| `--flame` | The small flame shape, used as a mark |
| `--ease-move` | `steps(6)`: motion moves in pulls, never glides |

- Orange sections (`.fire`, `--bg-warm`) are for the gift or the next step. One or two on a page.
- A new text and background pair goes into `PAIRS` in `scripts/check-contrast.ts` first.

## Layout

- Titles are big enough to be the picture. They're sized from their longest word (`longestWord`), so a word never runs out of its column.
- A title can sit close to the line under it, but not on it. The tails of y, p and g, with their black edge, reach a quarter of the title's size below its line, so a title with a line right under it gets room for them (0.17em on Our work).
- A story's title fills about 95% of its side, on every screen and however long it is: `titleWidth` in `src/lib/content.ts` works out its longest line. Short texts are balanced, so one word never stands alone on the last line.
- Numbered steps (`Stages.astro`) have their numbers centred in their own column, with the fuse running down through the middle.
- **The church builder** (`Builder.astro`): on computers, once the church is all apart it stops under the header with the size picker and the parts list still beside it, and the heading above when the screen is tall enough for that. On a short screen the parts sit closer and the church gets smaller, so nothing leaves the screen.
- The first screen shows the title, what the page is about and the picture. No print or map is ever taller than the screen, however wide it is. A print is cropped around its light, so the light stays put at any size.
- Titles lie over the pictures, on phones as much as on computers. Words on a print or a photo get an uncut black strip behind them (`.on-print`), like the key block of a real print, so they stay readable.
- Edges between black and orange are cut, never straight. The shapes come from `src/lib/cuts.ts`, from a seed, so they stay the same on every build.
- No cards and no boxes around content. Thin rules and space separate things.
- A title that's a link carries an arrow (`WithArrow.astro`), so people see it opens something without hovering over it.
- A dashed box means something is still missing. Don't use dashes for anything else.

## Finding your way

Many pages look alike, so the site always says where you are.

- **Header:** "Set Aflame Ministries" top left, Give top right, always. It hides as you scroll down and comes back as you scroll up.
- **Trail** (`Trail.astro`): under the header on phones and tablets. A back link to the page above, and where you are, with a small flame. On computers the main links underline the section you're in.
- **Menu** (`Menu.astro`): on phones, an orange sheet torn down its left side that slides in from the right, with the figure carrying the lamp cut out at the bottom and the page you're on marked by a flame.
- **Sideways links** (`Others.astro`): at the end of a ministry, country or story, the others of the same kind.

## Panels

All panels are popovers or dialogs, so they work with the keyboard and close with Escape, and the page behind goes dark. Every one closes with the same X at its top right, cut like the arrows (`.x-mark` in `base.css`), with "Close" as its name for screen readers.

- **Drawers** (`Sheet.astro`): on phones they come up from the bottom, with a grab line you can pull down to close. On computers they're a pop-up in the middle. Used for countries on the map and the leaders' stories. On computers a leader's photo stays put and only the words beside it scroll: when the whole card scrolled, the photo moved a fraction of a pixel at the end and a line of orange showed under it.
- **Drop-down** (`Choice.astro`): an orange sheet that hangs from its button with a torn lower edge.
- **Give** (`GiveForm.astro`): Zeffy's form in our own black dialog, so only Zeffy's form is white. Zeffy's colours can't be changed. One close at a time: our X while the form loads, then Zeffy's own X once the form is there. See CLAUDE.md.

## Motion

- GSAP with ScrollTrigger for scroll scenes. Lenis for smooth scroll on computers with a mouse.
- Motion carries meaning: light spreading, a wall rising, a church being built, a counter reaching a real number. No fade-up on every section.
- Things happen where people are looking, not at the bottom edge of the screen. A print below the top of a page comes into view dark. The moment all of it is on the screen, under the header (one taller than that: once it's in the middle), the orange spreads from its light in twelve pulls over 1.5 s, and that happens once. Tying the light to scrolling always failed somewhere: a picture nearly as tall as the screen was half lit before its bottom came into view, or finished in one turn of the wheel. A print that shows on hover, as on Our work on computers, lights each time it shows. The print at the top of a page lights as soon as its picture is there. A number waits at 0 until it's 70% down the screen, then counts.
- On Freedom the wall opens over two screens of scrolling, and on computers the chapters follow each other closely, because the wall shows beside them. A screen per chapter left big empty gaps on wide screens. The section after the wall is at least a screen tall, because the wall's picture stays behind it until both leave, and on 16:9 and 16:10 screens its bottom showed behind the steps.
- Motion is stepped, like pulls of a print: `--ease-move` and `steps()`, with `--duration-quick` for hovers, `--duration-panel` for panels and `--duration-scene` for scenes.
- **Animations play for everyone**, also when the computer asks for less motion, because the site is the story. The footer has a button to turn them off. It sets `localStorage.motion = "off"`, and `<html data-still>` then stops every animation and transition. Lenis alone still follows the system setting, because it moves the whole page.
- Build the finished state first. Scenes start only through `startMotion()` in `src/lib/motion.ts`. Without JavaScript or with the animations off, every page shows its finished state.

## Loading

Nothing waits behind a grey bar or a spinner.

- Pages are fetched ahead when their links come into view, so most open at once.
- Between pages the new one is pulled up over the old one with a torn edge and a line of orange ink (a cross-document view transition in `base.css`).
- While something is still on its way, a flame catches and grows (`.kindling`, frames in `src/lib/flame.ts`): grey first, then the orange climbs up through it, and it flickers until it's done. It burns at a print's light until the picture arrives, in the Give dialog until Zeffy's form is there, and over the page when the next page takes longer than 350 ms.

## Imagery

- **Prints** are drawn by our own scripts in `scripts/art/`. `engrave.py` is a small wood engraver: every mark is a gouge stroke along a direction field, with tapered ends and a hand wobble, and light is only how wide and close the cuts are. Each scene is in a `scenes_*.py` file. The orange ink is printed by growing rays from the light, so the page can print it in front of you.
- **People** in the prints are silhouettes. No faces, and nothing that could point to a place. The four country prints are the exception: each shows one thing the whole country is known for, such as the Taj Mahal, and never anything near the work.
- **Portraits** of the US team are their own photos, because the leaders asked for that. `portraits.py` cuts them all to the same frame, and that's all it does. They keep their own colors, light and background, like every other photo on the site: no cut-out, no orange and no toning.
- **The map and the church** are drawn while the site builds (`src/lib/map.ts`, `src/lib/church-drawing.ts`), in the same strokes.
- **Captions:** a print that stays is just a picture, with no label. Only a print that stands in for a real person or their story says so: "Illustration", or "Still to add: a photo for the real story".
- **Photos** are the leaders' own, from the field and from the US (`Photo.astro`). They keep their own colors. They are only cropped: no duotone, no grain, no ink and no animation. Words that give away a place or a church are smoothed over, and nothing else is changed. The review is in CONTENT.md.
- **Sharpness:** keep as much of a photo as you can, because a deep crop turns soft. A photo across the whole screen comes from a large original and is saved at up to 3840 px, so it stays sharp on a big monitor. A small original goes in a small place. The crusade photo is the one exception: it's only 1600 px wide, until the leaders find the original.

### Prints and photos together

The print tells the part we can't show, and the photo answers with what really happened: the kiln at night, then a family riding away from it.

- The home page keeps its prints. In its three chapters a photo steps in over the corner of the print, with a thin black edge like a second sheet laid on the first. The freedom and pastors chapters mirror each other. Between the opening and the first chapter, two photos of the big gatherings get a whole section: the night of lights across the full screen, then the crowd with a note about it.
- The top of each ministry page, Pray and Go is a photo, and the widest places get the best ones. Freedom keeps its wall, because the wall is the story. Home, About and Stories keep their prints. So do the countries, for good: one print of one thing the country is known for, with nothing laid over it and no note.
- Pick a photo for what the words next to it say: prayer next to Pray, a church next to Build a Church. A photo that only fills a gap stays out.
- Every story has a picture of its own, on its page and in every list: a photo, or a print until there is one (`StoryPicture.astro`, `Stories.astro`).
- A title never covers a face. It goes in the sky or the dark part of the photo, on one line if two would reach the people (`line` on `Opening`), on the side with nobody in it (`side`). On phones the photo can start behind the last line of the title instead of the first (`low`).
- A photo under a section title (`.aside`) stays in view with it while the steps go by.
- Never say or hint which country a photo is from. The leaders haven't told us, and it could point to someone.
- Only a missing story, testimony or its picture shows a note: one short line in caption size (`tag="missing"` on `Print`). It never moves the layout and never covers a title. Say "a photo for the real story", never "a photo to draw from".

## Tried and dropped

- Engraved portraits. They looked good, but the leaders wanted their real photos. Flat ones with fewer lines lost the likeness.
- Grey photos cut out on orange. They matched the prints, but they'd have stood out next to the raw photos from the field.
- The leaders' photos in black and white. That fit while the site had only prints. Once the photos from the field were in, in color, the leaders were the only grey ones.
- One look for every photo from the field (duotone, grain, hands and backs only). That was the plan while faces had to stay hidden. Now they don't, and the leaders' colors say more.
- An "Illustration" tag on every print. It read as if a picture was still missing.
- Grey loading bars and skeletons. The growing flame replaced them.
- The Give dialog on paper. Next to Zeffy's white form the paper looked yellowish grey, and our Close showed beside Zeffy's X.
- "Close" written out on panels. Zeffy's form closes with an X, so the X became the one close everywhere.
- Animations that stopped whenever the computer asked for less motion. Most visitors never saw them.

## Banned patterns

Inter as the only font, purple-to-blue gradients, a centered hero with a pill badge and two buttons, rows of identical rounded cards, glassmorphism, the same fade-up on every section, vague headlines, invented or unsourced numbers, stock-photo people, emoji icons, and the “second wave” defaults (cream and terracotta, near-black with neon, all-caps eyebrow labels everywhere).
