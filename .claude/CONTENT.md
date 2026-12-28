# CONTENT.md

Rules for every word, name, number and picture on the site.

## Voice

- Plain, warm and direct. Written the way the leaders talk, edited only for grammar.
- One person before a statistic. Open with a person or a family, then give the number as context.
- Say what a gift does: “Free a family”, “Stand with a pastor”.
- Tell hard things truthfully and with restraint. State harm in measured words. Never describe an assault, and never illustrate or reenact abuse.
- Show people with dignity. Every “before” is paired with an “after”.
- No warnings in front of a story. It's told in measured words, so it doesn't need one.
- Say it once and keep it short. Explain more only when someone needs it to act, to trust us or to stay safe. If another page already says it, link to that page. Stories are the exception: they take their time.
- The beliefs page shows all 15 points of the leaders' statement of faith, one short line each. Their words are the official ones.

## Facts

- Never invent a name, a place or a quote.
- Never invent a number either, with one exception until launch: a made-up number that holds its place, marked `sample: true`. A page hides it or says it's made up, and `npm run check:launch` fails until it's gone. The prices of the church parts are hidden.
- An unknown fact is written as `TODO: what is missing` in the content files. `npm run check:launch` lists them all. The page leaves it out, or offers an email when someone would need it (giving to a church, the newsletter). Only a missing story, testimony or its picture shows a note.
- Every stat needs a `source` and an `asOf` date. The leaders gave the ministry's own figures in December 2026. Check the others at their source before changing them.
- The ministry isn't ECFA accredited, so never imply it.

## Stories

We want as many real stories as we can get. Each one is a small file in `src/content/stories/`, and there is no database: the file becomes its own page and shows up on Stories, its ministry and its country by itself.

To add one: copy `_template.md`, name the copy after the story and fill it in. The template explains every field, and the build says what's wrong.

- Tell only what the leaders told us, and only with that person's consent. Never write a made-up story that reads like a real one. Lorem ipsum gets `placeholder: true`.
- A story is a real read: 250 words or more, in short paragraphs. Make the first one two or three lines long, because it starts with a big letter and the home page shows it.
- When we know little, give the background: how a family like this one lives, or how a pastor like this one starts a church. Use only facts the site already has, and word them so nobody takes them for facts about this person. Never fill a gap with a made-up detail, a feeling or a quote.
- Leave the hardest parts of one family's story to them. The freedom page says in general what families face.
- The home page shows the newest story.
- Every story names a picture in `mediaIds`: a photo, or a print until there is one. A photo never looks like it shows the person when it doesn't.

## Names

- The ministry is **Set Aflame Ministries**, or **Set Aflame** for short. The line is “Setting a flame in the darkest of places”.
- Leaders' names follow `src/content/leaders/`. Open spellings have a TODO there.
- Pastors, partners, converts and freed families never appear under their real names unless their content file allows it. No surnames, and no church names for them.
- Mark a changed name with an asterisk and add: “Names marked \* have been changed for security reasons.”

## Places

The site names four countries: Pakistan, India, Nepal and Bhutan. Nothing below country level, not even a region. The build checks `scripts/blocked-places.json`. That file holds public geography only. Never add a place where the ministry works, because the repo would then leak it.

## Privacy levels

Pick the most protective level that's true. When in doubt, use `anonymous`.

| Level | Use for | What the page shows |
| --- | --- | --- |
| `public` | The US team only | Name and photo |
| `name-changed` | Someone in the field who agreed to be shown | A changed name with an asterisk, plus the note above |
| `anonymous` | Everyone else | No name. A photo may show their face |

Faces may be shown. The leaders said yes to any and all of them in December 2026, so every photo they sent has `consent: true`. Names and places stay as strict as before: a face never comes with a real name, a church name, a town or a region. Anything but `anonymous` still needs recorded consent.

## Photo review checklist

Every image and video goes through `src/content/media.json`. Before launch a person checks every field photo and adds their name as `privacyReviewedBy` with the date. Until then the leaders look at the photos on the live site, which search engines are told to skip.

- [ ] It came from the leaders, so its faces are fine
- [ ] No flag, sign, shop name, school name, uniform, landmark or license plate
- [ ] Nothing readable that points to a person, a church or a place, including papers, badges, screens and T-shirts
- [ ] Nothing in a window or background that gives away the place
- [ ] Its own colors and a clean crop. Words that have to go are smoothed over, never pixelated
- [ ] The file name says nothing about who or where
- [ ] The caption doesn't hint at the place
- [ ] A photo staged in the US is marked `us-shoot` and never captioned as a field photo

The build strips nothing by itself. It fails if a built image still holds EXIF, XMP, IPTC or GPS data, or if a video holds a location. Images imported from `src/assets/` through Astro are re-encoded clean. Files in `public/` are copied as they are.

## Giving

- Say what a gift accomplishes, and nothing about how it's handled.
- “100% goes to the mission” has to be literally true.
- The church builder shows what a gift pays for, not which building it goes to. Someone who wants to give to one church writes to us or says so in the note with the gift: the leaders said yes to that in December 2026.
