# Generative Immersion

Website of the Generative Immersion initiative: AI-generated immersive situations as research instruments for the behavioral sciences.
Live at **https://generative-immersion.com** (GitHub Pages, custom domain in `CNAME`; www redirects to it).

Promoters: Ranran Li (Max Planck Institute for the Study of Crime, Security and Law) and Botao Amber Hu (University of Oxford). Collaborators: Jean-Louis van Gelder (Director, Head of MAXLab Freiburg, Max Planck Institute for the Study of Crime, Security and Law) and Misha Sra (University of California, Santa Barbara; University of Oxford).

## Pages

| Address | File | What it is |
|---|---|---|
| `/` | `index.html` | Main page: 01 About, 02 Technology (three strands side by side since 2 Dec 2026: Video generation; Interactive environments, with 3D scenes and real-time world models; Virtual humans and conversational agents; and a Follow AI advances button), 03 Promise (since 12 Dec 2026 before Ongoing research), 04 Ongoing research (perspective paper, two studies, journal outlets link), 05 People & connect (Promoters, Collaborators, Get involved) |
| `/AI-advances/` | `AI-advances/index.html` + `items.json` | AI advances in five horizontal strands (like the Exhibition page on ranranli.net, turned on its side), under the dusk sky. `#strand-video`, `#strand-world`, `#strand-3d`, `#strand-people` and `#strand-device` open the page at that strand |
| `/research-landscape/` | `research-landscape/index.html` + `studies.json` + `research-landscape/assets/` | Research landscape: studies that place people in situations built by generative AI, as a sortable, filterable table (`assets/applications.js` loads `studies.json`). It keeps its own copy of the site styles and scripts (`research-landscape/assets/site.css`, `site.js`, fonts, sky images), so edit those, not the shared `assets/`, to change this page. Moved here from ranranli.net on 18 Dec 2026; ranranli.net must not link to it or to Generative Immersion |
| `/position-paper/` | `position-paper/index.html` + `assets/position-paper.js` | Position paper: a password lock (as on ranranli.net/projects/scalable-immersion), then the paper's title, authors and a preview of the Google Doc |
| `/journals/` | `journals/index.html` | Forwards to the Generative Immersion Journal Atlas on ranranli.net |
| any missing page | `404.html` | Glass "not found" page |

Addresses are case-sensitive: `/AI-advances/` works, `/ai-advances/` does not.

The navigation has five sections. Small links hang beneath two of them: AI advances, Applications and Research landscape beneath Technology, and Journal outlets beneath Research (`.nav-group` > `.nav-sub` > `.nav-subitem`). On wider screens they hang below the capsule as small glass tags on a thread and fade once the page scrolls (`site.js` sets `.nav-quiet` on `<html>`); hovering or tabbing into the capsule brings them back. On phones they sit in the row after their section. On a subpage, mark its small link with `aria-current="page"`; the white thumb then sits on the section it hangs from.

The position paper page has had no tab since 12 Dec 2026 (Ranran's request). It still opens at `/position-paper/` for those who have the address.

### Position paper lock

What appears after the lock opens (label, title, subtitle, authors, document title and the Google Doc link) is stored only in encrypted form in `assets/position-paper.js` (`SEALED`): AES-GCM with a 256-bit key derived from the password by PBKDF2-SHA-256 with 250,000 rounds, a random 16-byte salt and 12-byte IV, all base64; the plain text is the JSON of those fields. The password is not in this repository. To change the content or the password, encrypt a new JSON with Node's `crypto.webcrypto` using the same settings and replace `SEALED`. The Google Doc preview is the document's `/preview` address in an iframe, so its Google Drive sharing settings decide who can see and edit it.

## Look

Liquid glass in the style of the launch pad on ranranli.net: blue-tinted glass (`--glass`, `backdrop-filter: blur(22px) saturate(165%)`) over "Last light" (`assets/sky-day.webp`, 2560x1600): snow peaks rendered in 3D from a heightmap, where only the summits catch the last pink sun and the slopes fall into lavender shadow.
The hero's "What we mean" panel, the perspective paper card and the Promise ledger add `.glass-sheer`: barely tinted, lightly blurred, with the backdrop dimmed (`brightness(.78)`) instead of tinted, so the peaks show through while white text keeps its contrast. The dashed "what has to hold" box is clearer still.
As the page scrolls to People, the sky turns to the ranranli.net night: the same peaks by moonlight (`assets/peaks-night.webp`, transparent sky), stars drawn on a canvas in `assets/site.js`, and the contact cards use the homepage's clearer glass (`.glass-clear`).
Both images are `background-size: cover` at `72% 100%`, so the main summit stays in view on phones. The earlier pastel illustrations (`assets/peaks.svg`, `assets/peaks-night.svg`) are kept in the repo.
Fonts: Inter, DM Mono for labels, Georgia italic for accents. Since 12 Dec 2026 Inter and DM Mono are served from `assets/fonts/` (the same files Google Fonts served, under the SIL Open Font License; the licences are in that folder), declared at the top of `assets/site.css`, so the fonts load without a request to Google. (YouTube stills and the Gemini Live Avatar picture still come from Google servers.) Strand colours come from the ranranli.net research strands.

## Adding an AI advance

The page has five strands, each a row of cards that scrolls sideways, newest first:

| `kind` | Strand |
|---|---|
| `video` | 01 Video models |
| `world` | 02 Real-time world models |
| `3d` | 03 3D worlds & objects |
| `people` | 04 Virtual people (empty for now; shows "Coming soon") |
| `device` | 05 Equipment: Headsets & glasses |

The strand names, colours and one-line descriptions sit at the top of `assets/advances.js` (`STRANDS`).
Add an object to `items` in `AI-advances/items.json`:

```json
{
  "id": "short-id",
  "name": "Model name",
  "org": "Who made it",
  "kind": "video | world | 3d | people | device",
  "status": "optional label, e.g. Preview, Early access, Announced (leave out once it is released)",
  "date": "YYYY-MM-DD (release; the card shows the maker and month, e.g. \"Google DeepMind, released Oct 2026\")",
  "dateNote": "optional, replaces the word released, e.g. announced, on sale since, in Germany since",
  "added": "YYYY-MM-DD (shows a New tag for 14 days)",
  "summary": "Two or three lines on what it does.",
  "why": "One line on why it matters for research.",
  "link": "https://official announcement",
  "linkLabel": "Announcement",
  "links": [{ "label": "Model page", "url": "https://…", "icon": "page | code | play | paper | github | form | world" }],
  "img": "img/short-id.webp (16:9, about 800×450), or an official https picture such as a frame of the official YouTube video (https://i.ytimg.com/vi/<video id>/maxres1.jpg); leave out for a colour tile with the name",
  "imgAlt": "What the picture shows",
  "credit": "Where the picture comes from"
}
```

Update `"updated"` at the top of the file. Pictures from other sites are linked, not copied; a heavy one (over about 500 KB) is better saved here as `img/short-id.webp` at 800×450.

## Ongoing research cards

The section opens with the perspective paper (`article.paper`, a TBC stamp until the preprint is out) and closes with the link to the journal outlets (`a.outlets`). Since 2 Dec 2026 the paper card carries the title "Generative Immersion for Behavioral Sciences: A Scoping Review and Frameworks for Design and Validity", the authors (Ranran Li & Botao Amber Hu), an italic note inviting more authors, the outline of the paper (`ol.outline`, five numbered sections; the dimensional framework carries a Highlight tag) and the italic "Paper coming soon, stay tuned". The locked position paper page shows the same title and authors.
Each project in between is an `article.project`: the figure on the left (`figure.project-fig`, `--fig` sets the colour around it), then label, title, subtitle, description and a `Related publications` list. Scalable Immersion uses `assets/figures/scalable-immersion.webp`; the Generative Enactments diagram is an inline SVG. On phones the figure moves above the text.

## Videos and lists on the main page

Each strand is one glass column of fixed height that scrolls on its own: a featured model with its video or picture, a fold with more (`details.more`, closed by default) and a Latest list; at the foot, outside the scrolling part, a link to that strand on the AI advances page. On smaller screens the strands scroll sideways; on phones each keeps its full height.

- **Latest lists** (since 12 Dec 2026) are filled by `assets/site.js` from `AI-advances/items.json`: the three newest entries of the kinds in `data-latest` (`video`; `world 3d`; `people`), leaving out the ids in `data-skip` (the featured models), with a New tag for 14 days after `added`. The same script fills the dates in `data-when`, the counts in the strand links (`data-count`) and the "updated" stamp. The lists written into `index.html` are a copy for visitors without JavaScript; they need no hand updates, since the page replaces them as soon as it loads. So adding an AI advance (below) also updates the main page.
- **01 Video generation:** Seedance 2.5 (ByteDance Seed), with two more clips from the same release in the fold. The clips play straight from ByteDance Seed's official announcement (their CDN, `preload="none"` until the strand is near). If a clip ever stops loading, a link to the announcement replaces it. Seedance Space, which had its own box until 12 Dec 2026, now appears under Latest.
- **02 Interactive environments:** Genie 4 (Google DeepMind, `sFfPkUJd_Jk`, in Project Genie since Nov 2026). The fold holds Marble (World Labs, `UslQB4LUueI`) and ByteDance's world model, which has been shown on stage but not released, in a dashed "not released yet" box (`.pending`) with links to the reports. Swap in a video once ByteDance publishes one. YouTube videos come from the official channels: the page shows a still and loads the player (youtube-nocookie.com) only when clicked. To swap one, change `href`, `data-yt` and the `img` in `index.html`.
- **03 Virtual humans and conversational agents:** Gemini 3.8 Live with Live Avatar (Google; picture: the Google Cloud announcement's hero image, hotlinked from storage.googleapis.com at 700 px). The fold "Three more to watch" lists Avatar 6 (HeyGen), Wan-Streamer v0.1 (Alibaba Wan) and Tavus CVI, which are not in AI advances.

## People & connect

Promoters, then Collaborators, then Get involved (`#join`, since 12 Dec 2026): three ways in (join the perspective paper, tell us about a study for the scoping review, collaborate or invite us), in plain text without links: the e-mail addresses are on the promoters' cards just above. The paper card's note ("More authors to follow, you are welcome to join us") links there.
The Future Partners block (three groups of names) has been hidden since 12 Dec 2026, at Ranran's request; its text is in commit `ac06f59` and earlier, in `index.html` (the Future Partners heading and `dl.partners`; the styles are still in `site.css`).

## Search engines and link previews

`sitemap.xml` lists the main page and AI advances; `robots.txt` points to it. The position paper, the journals forward and the 404 page carry `noindex`. `index.html` describes the site and the initiative to search engines in JSON-LD (`WebSite` and `ResearchProject` with the two promoters; no e-mail addresses). `assets/og.jpg` (1200×630, renewed 12 Dec 2026 on the Last light background) is the picture shown when the address is shared.

## Domain

DNS at Namecheap (Advanced DNS):

| Type | Host | Value |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | catherineranran.github.io. |

GitHub Pages serves from `main`, root folder, with the custom domain `generative-immersion.com` (the `CNAME` file); www redirects to it. Change the domain by editing `CNAME`, not by re-saving the field in Settings → Pages. Pages can take up to 10 minutes to show a change.
