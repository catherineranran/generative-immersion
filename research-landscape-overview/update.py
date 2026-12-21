#!/usr/bin/env python3
"""Weekly search for new papers for the generative immersion overview.

    python3 research-landscape-overview/update.py                    # search since the last complete run
    python3 research-landscape-overview/update.py --since 2026-11-01 # explicit start date
    python3 research-landscape-overview/update.py --enrich           # after review: check accepted papers
    OPENALEX_API_KEY=... python3 research-landscape-overview/update.py   # optional, larger daily budget

Search: runs the 21 topic searches (QUERIES in collect.py) on OpenAlex, on titles and abstracts, for
works published since the last complete run minus 30 days (new papers are indexed late). It drops what is
already in papers.json, excluded.txt or candidates.json (by ID, DOI or title), applies the relevance
rules in extract.py and writes the rest to candidates.json and candidates.md for review. A topic
OpenAlex cannot run is tried once on Semantic Scholar; if that is refused too, it is listed in
update_state.json (searches_not_run) and last_run does not move.

Enrich: checks every accepted candidate (status "accept") against Crossref (DOI, title, first author,
year), completes authors, year, venue, date and citation links from it, and looks for a missing abstract
in Crossref and Semantic Scholar. Papers without a Crossref record keep their OpenAlex data and are named.

It never edits papers.json; build.py does that. Standard library only; no name or e-mail address is sent
with any request. One search run costs about $0.02 of OpenAlex's $0.10 free daily budget, which everyone
on the same network address shares.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract as E  # noqa: E402
import collect as C  # noqa: E402

PAPERS = os.path.join(HERE, "papers.json")
EXCLUDED = os.path.join(HERE, "excluded.txt")
CAND_JSON = os.path.join(HERE, "candidates.json")
CAND_MD = os.path.join(HERE, "candidates.md")
STATE = os.path.join(HERE, "update_state.json")
FIRST_BUILD = "2026-12-18"
OA = "https://api.openalex.org/works"
OA_SELECT = ("id,doi,title,publication_year,publication_date,cited_by_count,authorships,primary_location,type,"
             "abstract_inverted_index,referenced_works,topics,language")
PAUSE = 4       # seconds between OpenAlex requests: it refuses bursts
MAX_PAGES = 5   # pages of 200 per topic
BUDGET = {"left": None}  # OpenAlex daily budget left, in USD, from the last response

if os.environ.get("S2_API_KEY"):
    C.UA["x-api-key"] = os.environ["S2_API_KEY"]


def norm_title(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())[:80]


def oa_query(q):
    """A Semantic Scholar bulk query (+ and |) as an OpenAlex search (AND, OR; hyphenated words quoted)."""
    parts = re.split(r'("[^"]*")', q)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"\w+(?:-\w+)+", r'"\g<0>"', parts[i].replace(" + ", " AND ").replace(" | ", " OR "))
    return "".join(parts)


def oa_get(params, tries=4):
    """One OpenAlex request; None when it cannot run (daily budget used up, or still refused)."""
    params = dict(params)
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    for n in range(tries):
        time.sleep(PAUSE)
        try:
            req = urllib.request.Request(OA + "?" + urllib.parse.urlencode(params), headers={"User-Agent": C.UA["User-Agent"]})
            with urllib.request.urlopen(req, timeout=60) as r:
                BUDGET["left"] = r.headers.get("x-ratelimit-remaining-usd") or BUDGET["left"]
                return json.load(r)
        except urllib.error.HTTPError as e:
            BUDGET["left"] = e.headers.get("x-ratelimit-remaining-usd") or BUDGET["left"]
            if e.code not in (429, 500, 502, 503, 504):
                print(f"  OpenAlex error {e.code}: {e.read().decode()[:200]}", file=sys.stderr)
                return None
            wait = e.headers.get("Retry-After") or ""
            wait = int(wait) if wait.isdigit() else 15 * (n + 1)
            if wait > 120:  # the daily budget is used up: do not work around it
                print(f"  OpenAlex refuses for {wait} s (daily budget)", file=sys.stderr)
                return None
        except Exception:
            wait = 15
        time.sleep(wait)
    return None


def oa_search(q, since):
    """(works, complete) for a topic published on or after `since`; (None, False) when it could not run."""
    out = []
    for page in range(1, MAX_PAGES + 1):
        d = oa_get({"filter": f"title_and_abstract.search:{oa_query(q)},from_publication_date:{since}",
                    "select": OA_SELECT, "per_page": 200, "page": page, "sort": "publication_date:desc"})
        if d is None:
            return (out, False) if out else (None, False)
        out += d["results"]
        if not d["results"] or len(out) >= d["meta"]["count"]:
            return out, True
    return out, False


def s2_search(q, since):
    """Fallback: the same topic on Semantic Scholar, a few tries only."""
    d = C.http(C.S2 + "/paper/search/bulk?" + urllib.parse.urlencode(
        {"query": q, "fields": C.FIELDS, "publicationDateOrYear": since + ":"}), tries=4)
    return None if d is None or d.get("token") else d.get("data") or []


def oa_record(w):
    """An OpenAlex work as a candidate. Its ID is the OpenAlex ID (W...), which cannot clash with the S... IDs."""
    names = [{"name": (a.get("author") or {}).get("display_name") or a.get("raw_author_name")}
             for a in w.get("authorships") or []]
    src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
    wid = w["id"].split("/")[-1]
    doi = (w.get("doi") or "").lower().replace("https://doi.org/", "")
    a = E.clean_abstract(E.abstract_text(w.get("abstract_inverted_index")))
    # the fields extract.record() reads, in Semantic Scholar's shape
    rec = E.record({"title": w.get("title"), "abstract": a, "year": w.get("publication_year"), "venue": src or "",
                    "publicationDate": w.get("publication_date"), "authors": names, "citationCount": w.get("cited_by_count"),
                    "externalIds": {"CorpusId": 0, "DOI": doi or None}, "paperId": "",
                    "publicationTypes": ["Review"] if w.get("type") == "review" else [],
                    "s2FieldsOfStudy": [{"category": (t.get("field") or {}).get("display_name") or ""}
                                        for t in (w.get("topics") or [])[:1]]})
    rec["id"] = wid
    if not doi:
        rec["url"] = "https://openalex.org/" + wid
    rec["refs"] = [r.split("/")[-1] for r in w.get("referenced_works") or []]
    rec["abstract"] = a
    return rec


def load_excluded():
    """IDs and DOIs in excluded.txt, plus the titles build.py writes after the #."""
    keys, titles = set(), set()
    if os.path.exists(EXCLUDED):
        for line in open(EXCLUDED, encoding="utf-8"):
            k, _, note = line.partition("#")
            if k.strip():
                keys.add(k.strip().lower())
                titles.add(norm_title(note))
    return keys, titles - {""}


def save(cands):
    json.dump(cands, open(CAND_JSON, "w"), ensure_ascii=False, indent=1)
    write_md(cands)


def search_all(since_arg):
    today = dt.date.today().isoformat()
    state = json.load(open(STATE)) if os.path.exists(STATE) else {"last_run": FIRST_BUILD}
    since = since_arg or (dt.date.fromisoformat(state["last_run"]) - dt.timedelta(days=30)).isoformat()
    papers = json.load(open(PAPERS))["papers"]
    cands = json.load(open(CAND_JSON)) if os.path.exists(CAND_JSON) else []
    skip, titles = load_excluded()
    for p in papers + cands:
        skip.update(x.lower() for x in (p["id"], p.get("doi")) if x)
        titles.add(norm_title(p["title"]))

    found, new, failed, fallback = 0, 0, [], []
    for label, q, _years in C.QUERIES:
        works, complete = oa_search(q, since)
        rows = []
        for w in works or []:
            if E.relevant(w.get("title") or "", E.abstract_text(w.get("abstract_inverted_index")), w.get("type"),
                          w.get("language")) and (w.get("publication_date") or "") <= today:
                rows.append(oa_record(w))
        n = len(works or [])
        if not complete:
            res = s2_search(q, since)
            if res is None:
                failed.append(label)
            else:
                fallback.append(label)
                n += len(res)
                for s in res:
                    if (s.get("externalIds") or {}).get("CorpusId") and \
                            E.relevant(s.get("title") or "", s.get("abstract") or "", E.s2_wtype(s)):
                        rows.append({**E.record(s), "refs": [], "abstract": s.get("abstract") or ""})
        found += n
        for rec in rows:
            keys = {x.lower() for x in (rec["id"], rec.get("doi")) if x}
            nt = norm_title(rec["title"])
            if keys & skip or nt in titles:
                continue
            skip |= keys
            titles.add(nt)
            rec.update({"status": "pending", "query": label, "found": today, "key": False})
            cands.append(rec)
            new += 1
        save(cands)  # after every topic, so an interrupted run keeps what it found
        how = "not run" if label in failed else "Semantic Scholar" if label in fallback else "OpenAlex"
        print(f"{label}: {how}, {n} works", file=sys.stderr)

    # last_run moves only when every topic ran, so the next run covers what is missing
    json.dump({"last_run": state["last_run"] if failed else today, "last_attempt": today, "last_since": since,
               "searches_not_run": failed, "searches_on_semantic_scholar": fallback}, open(STATE, "w"), indent=1)
    pending = sum(c["status"] == "pending" for c in cands)
    print(f"{found} works returned since {since}; {new} new candidates; {pending} pending review in candidates.json / "
          f"candidates.md; OpenAlex budget left today: ${BUDGET['left']}"
          + (f"; searches not run: {', '.join(failed)}" if failed else ""))


def enrich():
    cands = json.load(open(CAND_JSON))
    papers = json.load(open(PAPERS))["papers"]
    by_doi = {p["doi"].lower(): p["id"] for p in papers if p.get("doi")}
    ids = {p["id"] for p in papers}
    todo = [c for c in cands if c["status"] == "accept" and not c.get("checked")]
    no_abs = ["DOI:" + c["doi"] for c in todo if c.get("doi") and not c.get("abstract")]
    s2 = {}
    if no_abs:  # one batch request, a few tries
        res = C.http(C.S2 + "/paper/batch?fields=abstract", {"ids": no_abs}, tries=4)
        s2 = {i: (r or {}).get("abstract") for i, r in zip(no_abs, res or [])}
        if res is None:
            print("Semantic Scholar did not answer: missing abstracts not looked up there")
    for c in todo:
        cr = C.crossref(c["doi"]) if c.get("doi") else None
        if not cr or cr.get("_missing"):
            c["checked"] = "OpenAlex only" if c["id"].startswith("W") else "Semantic Scholar only"
            print(f"{c['id']}: no Crossref record, {c['checked']}: {c['title'][:80]}")
        else:
            title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", (cr.get("title") or [""])[0])).strip()
            short, full, sortkey = E.authors_from(cr.get("author"), None)
            year = E.citation_year(cr, c["year"])
            a, b = norm_title(title), norm_title(c["title"])
            bad = []
            if not a or not (a.startswith(b[:40]) or b.startswith(a[:40])):
                bad.append(f"title {title!r}")
            fam = set(E._plain(short.split(" & ")[0].replace(" et al.", "")).replace("-", " ").split()) - E.PARTICLES
            if short != E.NA and not fam & set(re.split(r"[ ,-]+", E._plain(c["authors_full"]))):
                bad.append(f"first author {short!r}, not {c['authors']!r}")
            if abs((year or 0) - (c["year"] or 0)) > 1:
                bad.append(f"year {year}, not {c['year']}")
            if bad:
                print(f"{c['id']}: CROSSREF DIFFERS ({'; '.join(bad)}): {c['title'][:80]}. Check by hand; "
                      f'set "checked": "by hand" or reject it')
                continue
            c["title"], c["year"], c["date"] = title, year, E.first_date(cr, c["date"])
            if short != E.NA:
                c["authors"], c["authors_full"], c["author_sort"] = short, full, sortkey
            if cr.get("container-title"):
                c["journal"] = re.sub(r"\s+", " ", cr["container-title"][0].replace("&amp;", "&")).strip()
            elif c["journal"] == E.NA:  # preprint servers are not a container title in Crossref
                c["journal"] = "JMIR Preprints" if "/preprints." in c["doi"] else \
                    ((cr.get("institution") or [{}])[0].get("name") or E.NA)
            c["refs"] = sorted(set(c["refs"]) | {by_doi[r["DOI"].lower()] for r in cr.get("reference", [])
                                                 if (r.get("DOI") or "").lower() in by_doi})
            c["checked"] = "Crossref"
        if not c.get("abstract"):
            c["abstract"] = s2.get("DOI:" + (c.get("doi") or "")) or E.clean_abstract((cr or {}).get("abstract"))
            if c["abstract"]:
                t, a = c["title"], c["abstract"]
                c.update(type=E.paper_type(t, a, None), method=E.methods(t, a), sample=E.sample(a),
                         findings=E.findings(a), summary=E.summary(a))
                print(f"{c['id']}: abstract found, check its fields: {c['title'][:80]}")
        c["refs"] = sorted(set(c["refs"]) & ids)
    save(cands)
    print(f"{sum(bool(c.get('checked')) for c in cands if c['status'] == 'accept')} of "
          f"{sum(c['status'] == 'accept' for c in cands)} accepted papers checked")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--since", help="YYYY-MM-DD; default: last complete run minus 30 days")
    ap.add_argument("--enrich", action="store_true", help="check and complete the accepted candidates")
    args = ap.parse_args()
    enrich() if args.enrich else search_all(args.since)


def write_md(cands):
    themes = {t[0]: t[1] for t in E.THEMES}
    lines = ["# Candidates for the overview research landscape", "",
             "Set `status` in candidates.json to `accept` or `reject` (optionally change `theme` or set "
             "`key: true`), then run `python3 research-landscape-overview/update.py --enrich` and "
             "`python3 research-landscape-overview/build.py`.", ""]
    for c in sorted(cands, key=lambda c: (c["status"] != "pending", c["theme"], -(c.get("cites") or 0))):
        lines.append(f"- [{c['status']}] **{c['title']}** - {c['authors']} ({c['year']}), *{c['journal']}*. "
                     f"Theme: {themes.get(c['theme'], c['theme'])}. {c['url']} `{c['id']}`")
        if c.get("findings") and c["findings"] != E.NA:
            lines.append(f"  - {c['findings']}")
    open(CAND_MD, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
