# CLAUDE.md

Guidance for Claude Code in this repo.

## Project

The new setaflameministries.org: a static, story-first Astro site that turns visitors into donors, sponsors and prayer partners. Jacob builds and maintains it alone, for $0.

- [DESIGN.md](DESIGN.md): tokens, type, motion, imagery and banned patterns.
- [CONTENT.md](CONTENT.md): voice, names, places, privacy levels, photo review and funding discretion.
- `docs/` is local and not in git. `docs/prd.md` is the source of truth. If it's silent or unclear, ask.

**Now:** M1, art direction. The home page exists in three styles at `/lab/a`, `/lab/b` and `/lab/c`. Build no real pages until the leaders pick one.

## Commands

```bash
npm run dev             # http://localhost:4321
npm run build           # types, contrast, astro build, privacy check
npm run preview         # serve the built site
npm test                # schema and privacy tests (node --test)
npm run check:contrast -- --table   # print every ratio
npm run check:launch    # list every TODO that's left. Fails until launch
npm run lab:shots       # check and screenshot the lab pages, needs Chrome and a build
```

## Rules

- Read DESIGN.md and CONTENT.md before writing any UI or copy.
- Use tokens only. No raw hex values, font names or pixel radii outside the tokens file.
- Never invent a number, a name, a place or a quote. Use the content files or leave a visible TODO.
- Every new image goes through `media` with a privacy level and an origin.
- Every component gets built for 375, 768 and 1440 px, keyboard use and reduced motion before it's done.
- No new runtime dependencies without a note below explaining why.
- Plain Astro components and TypeScript. No React, no Next.js.
- Static first. The only runtime pieces are the Zeffy modal and, from M3, the small totals service.
- $0. Free tools, self-hosted fonts with free licenses, no paid APIs or services.
- No names, faces or places below country level for anyone in the field, unless the content files allow it.
- The site never describes how money physically reaches the field.
- No third-party trackers. No secrets in the repo, only `.env.example`.

## Content

- Schemas are in `src/content/schemas.ts`. References between files are checked in `src/content/integrity.ts`, which the base layout runs on every page.
- JSON collections are objects keyed by id, not arrays.
- `TODO: …` is allowed while building. An empty or missing field never is.

## Lab art

The pictures in `src/assets/lab/` are drawn by scripts. Change the script and run it again, don't edit the picture.

```bash
python scripts/art/fire.py          # A: fire video and stills, needs ffmpeg
python scripts/art/blockprint.py    # B: prints
python scripts/art/candle.py        # C: candle parts
node scripts/art/vigil.ts           # C: stills. Run it after changing src/lab/vigil.ts
```

The Python scripts need `numpy`, `scipy` and `Pillow`. The site build doesn't need Python.

## Packages

| Package | Why |
| --- | --- |
| `astro`, `gsap`, `lenis` | Named in the PRD. The only runtime dependencies |
| `typescript` 6 | `@astrojs/check` doesn't support 7 yet |
| `@astrojs/check` | Type-checks `.astro` files |
| `sharp` | Reads image metadata in the privacy check. Astro uses it too |
| `axe-core` | Accessibility checks on the lab pages |

## Deploy

`Dockerfile` builds the site and serves it with nginx on port 8080. `deploy/docker-compose.yml` joins the shared `edge` network, where the tunnel already runs. Jacob deploys.

## Git

- Commit in small steps. One line, Conventional Commits: `<type>(<scope>): <subject>`.
- No body, no `Co-Authored-By` trailer and no "Generated with" line.
- Never push unless asked.
