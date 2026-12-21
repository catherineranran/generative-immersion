# Overview research landscape (generative immersion literature map)

Live at <https://generative-immersion.com/research-landscape-overview/>. A standalone page on the Generative Immersion site that maps the research behind AI-generated immersive situations as research instruments in the behavioural sciences:

- **Immersive VR as a research tool** (psychology, behavioural sciences, communication): presence, immersion and embodiment; immersive virtual environments as a method (ecological validity, experimental control); virtual humans, avatars and social presence.
- **Generative AI that builds situations** (computing, HCI, AI): LLM-driven and generative agents; embodied conversational agents and LLM-driven virtual humans; generated voices; generated images, scenes and 3D worlds; generated video, faces and deepfakes.
- **Applications**: conversation practice; therapy and mental health; education and language learning; health care and professional training; social and moral psychology; criminology and legal research; culture, heritage, games and places.

Three bridge themes connect them: the validity of generated stimuli, LLMs as simulated participants and research assistants, and ethics, disclosure and trust.

The page is built from one file, `papers.json`. To update the page, update that file and push it to `main`. It uses the site's shared look (`/assets/site.css`, `/assets/site.js`, the site's header nav) and adds its own `light.css` (white background: overrides the site's dark-glass tokens, no sky image; the same layer is in `research-landscape/assets/light.css`), `style.css` and `app.js`.

| File | What it is |
|---|---|
| `index.html`, `style.css`, `app.js` | The page. Loads D3 v7 from jsDelivr; there is no build step. |
| `papers.json` | Every piece of data the page shows. |
| `extract.py` | Relevance rules, theme rules (`THEMES`) and field extraction (type, method, sample, findings, authors, citation year). Adapted from the extraction code of Ranran's other literature maps. |
| `collect.py` | First-build collection: the seed DOIs from `../research-landscape/studies.json`, the Semantic Scholar searches (`QUERIES`) and the works in `named.txt`. Caches raw records in `/tmp/gi-ov-cache`, outside the repo. |
| `named.txt` | Foundational works added by DOI or arXiv ID; each is checked against Crossref or Semantic Scholar before it is used. |
| `make_papers.py` | Builds `papers.json` from the cached records: inclusion rules, Crossref completion, citation links, hand theme fixes (`THEME_FIX`) and key papers (`KEY`). |
| `update.py` | Weekly search on OpenAlex (Semantic Scholar only as fallback). Writes `candidates.json` and `candidates.md` for review; `--enrich` then checks the accepted papers against Crossref. Never touches `papers.json`. |
| `build.py` | Merges reviewed and checked candidates into `papers.json`, then deletes the candidate files when nothing is pending. |
| `excluded.txt` | IDs and DOIs reviewed and rejected, with the title after `#`. All scripts skip them; `update.py` also matches the titles. |
| `update_state.json` | `last_run`: date of the last run in which all 21 searches ran; the next run starts from it. Also the last attempt and any searches that did not run. Commit it with every update. |

All scripts use only the Python standard library and send no e-mail address with any request. Run them from the repository root, for example `python3 research-landscape-overview/update.py`.

**Page rules.** The page has no "About this map" section. Nothing on it (page text, Bridges note, nav, text rendered by `app.js`, `papers.json` meta) may link to or mention Ranran's literature maps on ranranli.net, or ranranli.net at all; the site's own nav therefore leaves out the "Journal outlets" link that other GI pages carry. The page is not in the site menu, so its nav shows Technology and Research as plain items with no hanging submenu tags (they covered the filter bar on scroll). Links to the site's own pages (`/research-landscape/`, `/AI-advances/`) are fine. Ranran's own Generative Immersion scoping review is a manuscript in preparation; add it only once a public record (for example a preprint DOI) exists, and check it against Crossref.

## Select and export papers for AI agents

Readers can tick papers (a checkbox in the first column of the summary table, or "Select for export" in the detail panel; the map and timeline mark selected papers with a pink check ring). "Select all shown" adds every paper that passes the current filters and scope; "Clear selection" empties it. The selection is kept in the browser's `localStorage` (`gi-ov-selection-v1`, a list of paper `id`s), so it survives reloads and weekly updates; ids no longer in `papers.json` are dropped silently. While papers are selected, a bar at the bottom offers **Copy for AI** (Markdown to the clipboard), **Download .md**, **Download .json** (a `meta` block plus the selected papers with their `papers.json` fields) and **Download .bib** (BibTeX with keys of first-author surname + year + first title word, made unique over the whole map by id). Everything is built in the browser from `papers.json`: nothing is fetched at export time and no text is added beyond the stored fields and field labels. The code is the "selection" section of `app.js` (plus the `.selbar`/`.seltools` markup in `index.html` and styles at the end of `style.css`). No script writes these page files, so the weekly `update.py`/`build.py` run keeps the feature; keep paper `id`s stable so saved selections still match.

## Weekly procedure

Written for a weekly automated worker that starts on a fresh checkout of `main`. Touch nothing outside `research-landscape-overview/`.

1. **Start.** `git checkout main && git pull --rebase`.
2. **Search.** `python3 research-landscape-overview/update.py` (about 3 minutes).
   - It runs the 21 topic searches in `collect.QUERIES` on **OpenAlex**, in titles and abstracts, for works published since `last_run` in `update_state.json` minus 30 days. The queries are stored in Semantic Scholar's syntax; `oa_query()` turns `+` and `|` into `AND` and `OR`. Use `--since YYYY-MM-DD` for another start date.
   - **Budget.** OpenAlex gives $0.10 a day without a key, shared by everyone on the same network address. One search costs $0.001, so a run costs about $0.02 to $0.03. The script waits 4 seconds between requests (OpenAlex refuses bursts) and prints what is left. `OPENALEX_API_KEY` raises the budget. Do not work around the limit.
   - **Fallback.** A topic OpenAlex cannot run is tried on Semantic Scholar, a few times only. If that is refused too, the topic is listed under `searches_not_run` and `last_run` does not move, so the next run covers it: name it in the report. Candidates are saved after every topic, so an interrupted run can be started again.
   - Never add a personal e-mail address or name to any request.
   - Already handled: a work is dropped when its ID, DOI or normalised title is in `papers.json`, `excluded.txt` or `candidates.json`.
3. **Review** `candidates.json` (read `candidates.md`).
   - **Accept** (`status: "accept"`) papers that study immersive or generated situations with people, or as instruments for research on people: immersive VR, XR or virtual humans in psychology and the behavioural sciences; generative AI (language, image, video, speech, 3D or world models) that builds or adapts situations, characters, voices, scenes or videos that people experience; their applications in conversation practice, training, therapy, education, social and moral psychology, criminology and law; and the methods, validity and ethics of generated stimuli, including LLMs as simulated participants.
   - **Reject** (`status: "reject"`): purely technical papers without people or a research use (benchmarks, rendering, compression, detection algorithms), medical imaging and other senses of "virtual" or "generative", text-only chatbots without a situation, errata, front matter, and duplicates (another version of a listed paper). Rejected IDs go to `excluded.txt` and never come back.
   - **Fields.** `type`, `method`, `sample`, `findings` and `summary` come from the abstract by rule. Check `findings`, `method` and `sample` against the abstract; if one is wrong, replace it with `"n/a"`. Never write a finding the abstract does not contain, and never guess a sample size. Each candidate carries its `abstract` for this check; `build.py` drops it. Authors, year and date come from Crossref in step 4; do not retype them.
   - **Theme.** Check `theme` against the table in `extract.THEMES` and correct it by hand when needed.
   - **Key papers.** Set `key: true` only for a founding work of a theme, a meta-analysis or major review, or a field-defining study in a core journal, and only after checking its DOI, authors, year, title and venue against Crossref. When in doubt, leave it false and name the paper in the report.
4. **Check the accepted papers.** `python3 research-landscape-overview/update.py --enrich`. It compares DOI, title, first author and year with Crossref, completes authors, year, venue, date and citation links from it, and looks for missing abstracts in Crossref and Semantic Scholar.
   - A paper that differs from Crossref is reported and not marked as checked: correct or reject it by hand. For a paper you checked yourself, set `"checked": "by hand"`.
   - A paper without a Crossref record (arXiv DOIs are not in Crossref) keeps its OpenAlex data and is named; check it on its own page, for arXiv through the arXiv API.
   - When an abstract was found only now, check the new `findings`, `method` and `sample` as in step 3.
5. **Merge.** `python3 research-landscape-overview/build.py`. It refuses accepted papers that were not checked. It sets `added` and `meta.updated` to today. The page's "New this week" lists the papers whose `added` equals `meta.updated`; while `meta.updated` equals `meta.baseline` (18 Dec 2026, the first build) it shows the 12 most recently published papers.
6. **Check** the page locally (`python3 -m http.server` from the repository root, open `/research-landscape-overview/`): no console errors; map, filters, timeline, table and detail panel work.
7. **Commit** only `research-landscape-overview/` with the message `Overview research landscape: weekly update <YYYY-MM-DD> (<n> new papers)`, then `git fetch origin && git rebase origin/main && git push origin main`. Never force-push.

## Paper ids

Readers' saved selections are stored by paper `id`, so **never change or reuse an id**. The first letter names the source, so ids from different sources cannot clash:

- `S` + Semantic Scholar CorpusId (`S267412455`): all papers up to 19 Dec 2026, and later papers found only through the Semantic Scholar fallback;
- `W` + number, the OpenAlex work id (`W7250340430`): papers found on OpenAlex, from 21 Dec 2026.

The same paper has a different id in each source, so papers are matched by DOI first and by normalised title when there is no DOI. A paper already in the map keeps the id it has.

## Update of 21 Dec 2026: first weekly run, on OpenAlex

Semantic Scholar's shared anonymous rate limit stopped the first attempt, so the weekly search moved to OpenAlex. All 21 searches ran on OpenAlex for works since 18 Nov 2026. The 59 candidates from the first attempt were reviewed in the same round; OpenAlex had found 56 of them itself.

## Update of 19 Dec 2026: second round of the scoping review

The review's second search round (19 Dec 2026: Scopus, Web of Science, APA PsycInfo and the ACM Digital Library) included 36 more studies. They are listed in `seeds_round2.tsv`, which `collect.seed_dois()` reads alongside `../research-landscape/studies.json`, so a rebuild keeps them. One was already in the map (from a search); the other 35 were added as seeds with the first build's code (Semantic Scholar and Crossref records, `extract.record()` with the review's application area) and merged with `build.py`, so "New this week" lists them. Their `type`, `method`, `sample` and `findings` were checked against the abstracts: wrong values were corrected from the abstract or set to "n/a", and one theme was corrected (`THEME_FIX`). Existing papers that cite a new study (Semantic Scholar citations) were linked to it. The authors of one conference paper without authors in Crossref or Semantic Scholar come from the review's Scopus/Web of Science record.

## How the first build was made (18 Dec 2026)

- **Sources.** OpenAlex's free daily budget, shared by every agent on the build machine, was used up that day, so the build used Semantic Scholar and Crossref instead:
  - seed: the DOIs of the 547 coded studies in `../research-landscape/studies.json` (545 have a DOI), each resolved in Semantic Scholar or Crossref;
  - the 21 Semantic Scholar bulk searches in `collect.QUERIES`, most cited first, at most 70 relevant works per search above a citation floor (before 2018: 40; 2018–2022: 15; 2023: 5; 2024 on: 2);
  - the works in `named.txt`, each checked against Crossref (title) or Semantic Scholar (arXiv);
  - works cited by at least 6 papers of the above, when they pass `extract.relevant()`.
- **Fields.** Abstracts from Semantic Scholar, otherwise Crossref; authors, citation years and venues from Crossref; citation counts from Semantic Scholar; citation links from Semantic Scholar and Crossref reference lists. Some publishers withhold abstracts or reference lists from both services: those papers show "n/a" findings or fewer links.
- **Checks.** Key papers were checked against Crossref (DOI, title, year); themes of key papers were corrected by hand (`THEME_FIX` in `make_papers.py`).
