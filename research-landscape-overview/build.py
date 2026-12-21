#!/usr/bin/env python3
"""Merge reviewed candidates into papers.json.

    python3 research-landscape-overview/build.py   # merge status "accept", log "reject" in excluded.txt

Accepted papers get added = today, and meta.updated is set to today, so the page's
"New this week" section lists them. Papers already in the map that an accepted paper cites,
or that cite it, are linked both ways through the accepted paper's refs. Standard library only.
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract  # noqa: E402

PAPERS = os.path.join(HERE, "papers.json")
CAND_JSON = os.path.join(HERE, "candidates.json")
EXCLUDED = os.path.join(HERE, "excluded.txt")


def main():
    today = dt.date.today().isoformat()
    data = json.load(open(PAPERS))
    cands = json.load(open(CAND_JSON)) if os.path.exists(CAND_JSON) else []
    ids = {p["id"] for p in data["papers"]}
    accepted = [c for c in cands if c["status"] == "accept" and c["id"] not in ids]
    rejected = [c for c in cands if c["status"] == "reject"]
    unchecked = [c["id"] for c in accepted if not c.get("checked")]
    if unchecked:
        raise SystemExit("not checked yet, run update.py --enrich first: " + ", ".join(unchecked))
    remaining = [c for c in cands if c["status"] == "pending"]

    for c in accepted:
        for k in ("status", "query", "found", "abstract", "checked"):
            c.pop(k, None)
        if c["theme"] not in extract.THEME_STRAND:
            raise SystemExit(f"{c['id']}: unknown theme {c['theme']!r}; use an id from extract.THEMES")
        c["strand"] = extract.THEME_STRAND[c["theme"]]
        c["era"] = "classic" if (c.get("year") or 0) < 2018 else "recent"
        c["added"] = today
        c.setdefault("zotero", None)
        c.setdefault("source", "weekly update")
        c["findings_source"] = "abstract" if c.get("findings") != extract.NA else extract.NA
        c["refs"] = sorted(set(c.get("refs") or []) & ids)
        data["papers"].append(c)
    if accepted:
        data["meta"]["updated"] = today

    data["papers"].sort(key=lambda p: (-(p.get("year") or 0), p["title"]))
    json.dump(data, open(PAPERS, "w"), ensure_ascii=False, separators=(",", ":"))

    if rejected:
        old = open(EXCLUDED).read() if os.path.exists(EXCLUDED) else ""
        have = {l.split("#")[0].strip() for l in old.splitlines()}
        with open(EXCLUDED, "a") as f:
            for c in rejected:  # ID and DOI, so the paper stays out whichever source finds it again
                for r in (c["id"], c.get("doi")):
                    if r and r not in have:
                        f.write(f"{r}  # {c['title']}\n")
    if remaining:
        json.dump(remaining, open(CAND_JSON, "w"), ensure_ascii=False, indent=1)
    else:
        for f in (CAND_JSON, CAND_JSON[:-4] + "md"):
            if os.path.exists(f):
                os.remove(f)
    print(f"merged {len(accepted)}, rejected {len(rejected)}, {len(remaining)} still pending; "
          f"papers.json has {len(data['papers'])} papers")


if __name__ == "__main__":
    main()
