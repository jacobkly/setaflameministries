# Set Aflame Ministries

The website of Set Aflame Ministries, a Christian ministry that plants churches, stands with pastors and frees families in Pakistan, India, Nepal and Bhutan.

*Setting a flame in the darkest of places.*

> Almost ready to launch. The pages are done, and the last giving and email forms are being set up. You can look at it on [setaflame.jacobkly.com](https://setaflame.jacobkly.com). It stays hidden from search engines until launch.

## The site

- **The story comes first.** It starts in the dark and gets warmer as you scroll: what life there is like, what the ministry does about it, and how to give, pray or go.
- **Every illustration is a block print, drawn by code.** Two inks on black, and one light in each picture. The map and the church you can take apart are drawn while the site builds.
- **The photos are real.** They come from the ministry's own trips and gatherings, in their own colors. Nobody in them is redrawn or retouched.
- **It protects people.** No names, and no places smaller than a country, for anyone in the field. The build stops if a picture still holds location data.
- **It's light and quiet.** Plain pages with no backend, no tracking and no cookies, readable without JavaScript, and every animation can be turned off at the bottom of each page.

Built with [Astro](https://astro.build), TypeScript and [GSAP](https://gsap.com). Set in Big Shoulders and Piazzolla.

## Running it

Needs Node 24.

```sh
npm ci
npm run dev    # http://localhost:4321
```

The words and numbers are in `src/content/`, the pages in `src/pages/`. To add a story, copy `src/content/stories/_template.md` and fill it in.

## Prints

The finished prints are in `src/assets/prints/`, so the site builds without drawing them again. To draw them yourself:

```sh
pip install numpy scipy Pillow
python scripts/art/prints.py              # all of them
python scripts/art/prints.py kiln door    # only these
```

## License

The code is under the [MIT License](LICENSE). The texts, logo, photos and prints belong to Set Aflame Ministries and aren't covered by it. Both fonts are open source, under the [SIL Open Font License](src/assets/fonts/).
