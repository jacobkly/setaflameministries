# Set Aflame Ministries

The website of Set Aflame Ministries, a Christian ministry that plants churches, stands with pastors and frees families in Pakistan, India, Nepal and Bhutan.

It's a static site with no backend, built with [Astro](https://astro.build) and TypeScript. Every illustration is a block print drawn by code in this repo.

> Still being built. Numbers and churches marked as made up are placeholders, and the site stays hidden from search engines until launch.

## Development

Needs Node 24.

```sh
npm ci
npm run dev          # http://localhost:4321
npm run build        # types, contrast, site, privacy check
npm run preview      # serve the built site
npm test             # content rules
npm run check:pages  # open every built page in Chrome and check it
npm run check:launch # list everything that's still missing
```

## Where things are

| Folder | What's in it |
| --- | --- |
| `src/content/` | Every word, number and picture entry. Most changes happen here |
| `src/pages/`, `src/components/` | Pages and their parts |
| `src/styles/tokens.css` | Colors, type and spacing |
| `scripts/` | The checks, and the scripts that draw the prints |
| `deploy/` | What the server runs |
| `.claude/` | The rules for design and content |
| `docs/` | Plans and source photos. Local only, never in git |

## Prints

```sh
pip install numpy scipy Pillow
python scripts/art/prints.py              # all of them
python scripts/art/prints.py kiln door    # only these
```

The finished pictures are committed, so the site builds without Python.

## Deployment

1. A push to `main` runs [`image.yml`](.github/workflows/image.yml). It tests and builds the site, then pushes `ghcr.io/jacobkly/setaflame-web` as `:latest` and `:sha-xxxxxxx`.
2. On the server, [`deploy/docker-compose.yml`](deploy/docker-compose.yml) runs that image on the shared `edge` Docker network, with no open ports.
3. Watchtower sees the new `:latest` within a minute and restarts the container.
4. The Cloudflare tunnel sends the site's address to `http://setaflame-web:8080`.

To try the image on your own computer:

```sh
docker build -t setaflame-web .
docker run --rm -p 8099:8080 setaflame-web   # http://localhost:8099
```

## License

The code is under the [MIT License](LICENSE). The texts, logo, portraits and prints belong to Set Aflame Ministries and aren't covered by it. The fonts come with their own licenses in [`src/assets/fonts/`](src/assets/fonts/).
