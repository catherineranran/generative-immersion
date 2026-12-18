#!/usr/bin/env python3
"""Weekly search for new papers for the generative immersion overview.

Reruns the Semantic Scholar searches that built papers.json (QUERIES in collect.py), keeps works
published since the last run (with a 30-day overlap, because new papers are indexed late), drops
anything already in papers.json, in excluded.txt or already in candidates.json, applies the
relevance rules in extract.py, completes each record from Crossref and writes the rest to
candidates.json and candidates.md for review. It never edits papers.json; build.py does that
after review.

Standard library only; no e-mail address is sent with any request.

    python3 research-landscape-overview/update.py                    # since the last run
    python3 research-landscape-overview/update.py --since 2026-11-01 # explicit start date
    S2_API_KEY=... python3 research-landscape-overview/update.py     # optional Semantic Scholar key

Without a key Semantic Scholar shares one rate limit among all anonymous users; the script waits
and retries when it is refused (one run makes about 25 requests).
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.parse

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

if os.environ.get("S2_API_KEY"):
    C.UA["x-api-key"] = os.environ["S2_API_KEY"]


def norm_title(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())[:80]


def search(q, since):
    """All works for a query published on or after `since` (newest records are few, so no citation sort)."""
    out, token = [], None
    while True:
        params = {"query": q, "fields": C.FIELDS, "publicationDateOrYear": since + ":"}
        if token:
            params["token"] = token
        d = C.http(C.S2 + "/paper/search/bulk?" + urllib.parse.urlencode(params))
        time.sleep(1.2)
        if d is None:
            return None
        out += d.get("data") or []
        token = d.get("token")
        if not token or len(out) >= 3000:
            return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--since", help="YYYY-MM-DD; default: last run minus 30 days")
    args = ap.parse_args()
    today = dt.date.today().isoformat()
    state = json.load(open(STATE)) if os.path.exists(STATE) else {"last_run": FIRST_BUILD}
    since = args.since or (dt.date.fromisoformat(state["last_run"]) - dt.timedelta(days=30)).isoformat()

    data = json.load(open(PAPERS))
    have_ids = {p["id"] for p in data["papers"]}
    have_doi = {(p.get("doi") or "").lower() for p in data["papers"] if p.get("doi")}
    have_title = {norm_title(p["title"]) for p in data["papers"]}
    by_doi = {(p.get("doi") or "").lower(): p["id"] for p in data["papers"] if p.get("doi")}
    excluded = {l.split("#")[0].strip() for l in open(EXCLUDED) if l.split("#")[0].strip()} \
        if os.path.exists(EXCLUDED) else set()
    cands = json.load(open(CAND_JSON)) if os.path.exists(CAND_JSON) else []
    cand_ids = {c["id"] for c in cands}

    found, kept, failed = 0, [], []
    for label, q, _years in C.QUERIES:
        res = search(q, since)
        if res is None:
            failed.append(label)
            print(f"{label}: could not run", file=sys.stderr)
            continue
        found += len(res)
        for s2 in res:
            if not (s2.get("externalIds") or {}).get("CorpusId"):
                continue
            wid = E.pid(s2)
            doi = ((s2.get("externalIds") or {}).get("DOI") or "").lower()
            nt = norm_title(s2.get("title"))
            if wid in have_ids or wid in excluded or wid in cand_ids or (doi and (doi in have_doi or doi in excluded)) \
                    or nt in have_title:
                continue
            if not E.relevant(s2.get("title") or "", s2.get("abstract") or "", E.s2_wtype(s2)):
                continue
            cr = C.crossref(doi) if doi else None
            if cr and cr.get("_missing"):
                cr = None
            rec = E.record(s2, cr)
            full = C.s2_batch(["CorpusId:%s" % s2["externalIds"]["CorpusId"]]).get(
                "CorpusId:%s" % s2["externalIds"]["CorpusId"]) or {}
            refs = {"S%s" % r["corpusId"] for r in (full.get("references") or []) if r and r.get("corpusId")}
            refs |= {by_doi[(r.get("DOI") or "").lower()] for r in (cr or {}).get("reference", [])
                     if (r.get("DOI") or "").lower() in by_doi}
            rec["refs"] = sorted(refs & have_ids)
            rec.update({"status": "pending", "query": label, "found": today, "key": False})
            kept.append(rec)
            cand_ids.add(wid)
            have_title.add(nt)
        print(f"{label}: searched", file=sys.stderr)

    cands.extend(kept)
    json.dump(cands, open(CAND_JSON, "w"), ensure_ascii=False, indent=1)
    write_md(cands)
    json.dump({"last_run": today, "last_since": since, "searches_not_run": failed}, open(STATE, "w"), indent=1)
    pending = sum(c["status"] == "pending" for c in cands)
    print(f"{found} works returned since {since}; {len(kept)} new candidates; {pending} pending review "
          f"in candidates.json / candidates.md" + (f"; searches not run: {', '.join(failed)}" if failed else ""))


def write_md(cands):
    themes = {t[0]: t[1] for t in E.THEMES}
    lines = ["# Candidates for the overview research landscape", "",
             "Set `status` in candidates.json to `accept` or `reject` (optionally change `theme` or set "
             "`key: true`), then run `python3 research-landscape-overview/build.py`.", ""]
    for c in sorted(cands, key=lambda c: (c["status"] != "pending", c["theme"], -(c.get("cites") or 0))):
        lines.append(f"- [{c['status']}] **{c['title']}** - {c['authors']} ({c['year']}), *{c['journal']}*. "
                     f"Theme: {themes.get(c['theme'], c['theme'])}. {c['url']} `{c['id']}`")
        if c.get("findings") and c["findings"] != E.NA:
            lines.append(f"  - {c['findings']}")
    open(CAND_MD, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
