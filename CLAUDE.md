# CLAUDE.md

Guidance for Claude Code in this repo.

## Project

The new setaflameministries.org: a static, story-first Astro site that turns visitors into donors, sponsors and prayer partners. Jacob builds and maintains it alone, for $0.

- [.claude/DESIGN.md](.claude/DESIGN.md): tokens, type, motion, imagery and banned patterns.
- [.claude/CONTENT.md](.claude/CONTENT.md): voice, names, places, privacy levels, photo review and funding discretion.
- `docs/` is local and not in git. `docs/prd.md` is the source of truth. If it's silent or unclear, ask.

**Now:** the style is picked (block print) and every page is built. The leaders' answers and photos are in, and so are the first three stories. Only a country without a story and the missing testimony still show a note. Next: the points in `docs/double-check.txt`, the leaders' review of the photos, the last Zeffy and Mailchimp forms, and launch. The site stays `noindex` until launch.

## Commands

```bash
npm run dev             # http://localhost:4321
npm run build           # types, contrast, astro build, privacy check
npm run preview         # serve the built site
npm test                # schema and privacy tests (node --test)
npm run check:contrast -- --table   # print every ratio
npm run check:launch    # list every TODO that's left. Fails until launch
npm run check:pages     # open every built page in Chrome and check it, needs a build
npm run check:pages -- /give --shots   # one page, with pictures in docs/screens/
```

## Rules

- Read `.claude/DESIGN.md` and `.claude/CONTENT.md` before writing any UI or copy.
- Use tokens only. No raw hex values, font names or pixel radii outside the tokens file.
- Never invent a name, a place or a quote. Use the content files or write a `TODO:` there. Made-up numbers are allowed until launch, only with `sample: true`.
- Every new image goes through `media` with a privacy level and an origin.
- Every component gets built for 375, 768 and 1440 px (phones first), keyboard use and with the animations off before it's done.
- No new runtime dependencies without a note below explaining why.
- Plain Astro components and TypeScript. No React, no Next.js.
- Static first. The only runtime piece is the Zeffy modal. No live totals and no click counting. The site doesn't list churches being built: nobody keeps that up to date.
- $0. Free tools, self-hosted fonts with free licenses, no paid APIs or services.
- No names and no places below country level for anyone in the field, unless the content files allow it. Faces are fine: the leaders said yes to all of them in December 2026.
- About money, the site says what a gift accomplishes and nothing about how it's handled.
- No third-party trackers. No secrets in the repo. The site doesn't need any.

## Content

- Schemas are in `src/content/schemas.ts`. References between files are checked in `src/content/integrity.ts`, which the base layout runs on every page.
- JSON collections are objects keyed by id, not arrays.
- `TODO: …` is allowed while building. An empty or missing field never is. `check:launch` lists them all. Only a missing story, testimony or its picture shows a note on the page. Anything else is left out until it's known, or the page offers an email.
- A new story starts as a copy of `src/content/stories/_template.md`. A file that starts with `_` never shows.
- `sample: true` marks a made-up number. A page never shows one as real: the church part prices stay hidden until theirs is gone. `check:launch` fails on it.

## Prints

Every picture in `src/assets/prints/` and `src/assets/portraits/` is made by our own scripts. Change the script and run it again, don't edit the picture.

```bash
python scripts/art/prints.py              # all of them
python scripts/art/prints.py kiln door    # only these
python scripts/art/portraits.py           # the leaders' photos from docs/photos/leaders/originals/, in color
```

To add one: draw it in a `scenes_*.py` file, name it in `SCENES` in `prints.py`, give it an entry in `src/content/media.json` and say where its light is in `src/lib/art.ts`.

A portrait is the leader's own photo from `docs/photos/leaders/originals/`, named after the leader's file. `portraits.py` cuts it to the same 4:5 frame (its place is in `FRAMES`) and saves it at 960 × 1200 in its own colors, with its own background and light. Nothing else is changed. Danny Karcha's original is black and white itself. `--engrave` still cuts the grey cut-outs in `docs/photos/leaders/` into prints, if that's ever wanted again.

## Icons

The browser and home screen icons are in `public/`. `node scripts/icons.ts` makes the PNGs and the `.ico` from `public/favicon.svg`. Phones can't use the SVG.

## Photos

The leaders' photos from the field and from the US are in `src/assets/photos/`, in their own colors. Each one is a finished crop. The originals, with their camera data and file names, never go into the repo.

- Only crop. Never redraw, recolor or retouch a person. Words that give away a place or a church are smoothed over, and nothing else is.
- Keep crops loose and the file as large as the original allows, up to 3840 px wide for a photo across the whole screen. `check:pages` fails on a photo shown larger than its own pixels.
- Name the file after what it shows, never after who or where.
- Give it an entry in `src/content/media.json`, and a focus in `src/lib/art.ts` if a screen may cut it.
- A person checks every field photo before launch, and their name and date go in `media.json`. Until then the photo can be on the site, because the leaders look at it there: `npm run build` lists the ones that wait, and `check:launch` fails on them. Never fill in a name without that person's word.

The repo holds only pictures the site shows. Spares, old versions and tries stay in `docs/`: the build fails on a picture in `src/assets/` that no page uses.

The scripts need `numpy`, `scipy` and `Pillow`. The site build doesn't need Python: it draws the church (`src/lib/church-drawing.ts`) and the map (`src/lib/map.ts`) itself.

## Packages

| Package | Why |
| --- | --- |
| `astro`, `gsap`, `lenis` | Named in the PRD. The only runtime dependencies |
| `typescript` 6 | `@astrojs/check` doesn't support 7 yet |
| `@astrojs/check` | Type-checks `.astro` files |
| `sharp` | Reads image metadata in the privacy check. Astro uses it too |
| `@astrojs/sitemap` | Writes the sitemap |
| `d3-geo`, `topojson-client`, `world-atlas` | Draw the map at build time from public-domain data. Nothing of them reaches the browser |
| `axe-core` | Accessibility checks in `check:pages` |

## Giving

`GiveForm.astro` opens Zeffy's form in our own `<dialog>`. We don't use Zeffy's embed script: it loads every form on the page before anyone clicks, lets the link open too, and never moves keyboard focus.

Zeffy blocks automated browsers, so `check:pages` checks the pop-up with Zeffy's address blocked. Look at the real form in a normal browser.

## Deploy

The same way as jacobkly.com. Jacob pushes and runs the server.

1. A push to `main` runs `.github/workflows/image.yml`: tests, build, then the image goes to `ghcr.io/jacobkly/setaflame-web`.
2. The server runs `deploy/docker-compose.yml` on the shared `edge` network. Watchtower pulls each new image, and the Cloudflare tunnel reaches it at `http://setaflame-web:8080`.

The built site is plain files, so nginx serves them inside the container (`deploy/nginx.conf`). Redirects from the old site are in there too.

Cloudflare can serve the site too, for when the server is down. It runs `npm run build` and then `npx wrangler deploy`, which reads `wrangler.jsonc`. Without that file Wrangler adds its own Astro adapter and the build fails. Its redirects are in `public/_redirects` and its caching in `public/_headers`: change a redirect there and in `deploy/nginx.conf`.

## Git

- Commit in small steps. One line, Conventional Commits: `<type>(<scope>): <subject>`.
- No body, no `Co-Authored-By` trailer and no "Generated with" line.
- Never push unless asked.
