#!/usr/bin/env python3
"""Build papers.json for the generative immersion overview from the records collect.py cached.

Inclusion
  - seeds: every coded study in ../research-landscape/studies.json whose DOI resolves (no citation floor);
    the theme follows the study's application area;
  - search hits: pass extract.relevant() and the citation floor (before 2018: 40 citations; 2018-2022: 15;
    2023: 5; 2024 and later: 2), at most PER_QUERY per search (most cited first);
  - named works (named.txt), each checked against Crossref (title and year) or Semantic Scholar (arXiv);
  - works cited by at least REF_MIN of the papers above, if relevant or in REF_KEEP.
  IDs in excluded.txt are dropped.
Each record is completed from Crossref (authors with particles, citation year, venue, abstract when
Semantic Scholar has none, reference DOIs). Citation links are the union of Semantic Scholar and
Crossref reference lists, kept when both ends are in the map. Themes come from extract.theme_for(),
with the hand corrections in THEME_FIX; key papers are the IDs in KEY, each checked against Crossref.

    python3 research-landscape-overview/make_papers.py
"""
import collections
import difflib
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract as E  # noqa: E402
import collect as C  # noqa: E402

BUILD_DATE = "2026-12-18"
PER_QUERY = 40
REF_MIN = 6
REF_KEEP = set()  # CorpusIds of often-cited works kept although extract.relevant() rejects them

THEME_FIX = {   # id -> theme, hand corrections of the keyword themes
    "S276303176": "healthtrain",   # mining safety and well-being e-learning (seed of 19 Dec 2026), not therapy
    "S51626741": "eca", "S270822686": "eca",
    "S53230184": "presence", "S16049112": "presence", "S6521266": "presence", "S250101977": "presence",
    "S35492084": "presence", "S42377181": "presence", "S2465123": "presence",
    "S12434650": "vhuman", "S21235038": "vhuman", "S3446957": "vhuman", "S237524668": "vhuman", "S216033776": "vhuman",
    "S7925951": "vhuman", "S15851410": "vhuman", "S39190841": "vhuman",
    "S12419030": "vrtool", "S535091": "vrtool", "S236342374": "vrtool", "S9400778": "vrtool", "S200039359": "vrtool",
    "S73450824": "vrtool", "S73449688": "vrtool", "S205615194": "vrtool", "S13359680": "vrtool", "S33564343": "vrtool",
    "S245723446": "vrtool", "S11352123": "vrtool", "S13343372": "vrtool", "S3709983": "vrtool", "S5776006": "vrtool",
    "S224804909": "edu",
    "S278501440": "silicon", "S282912559": "silicon",
    "S288163287": "stimval", "S246827447": "stimval", "S265148334": "stimval", "S254046502": "stimval",
    "S259097186": "stimval",
    "S262084413": "scene", "S219955663": "scene", "S248986576": "scene", "S248097655": "scene",
    "S279571572": "convo",
    "S6769374": "therapy", "S198982304": "therapy",
    "S245238974": "video", "S283596196": "video",
    "S237091588": "llmagent", "S257532815": "llmagent", "S218971783": "llmagent", "S271334773": "llmagent",
    "S278355123": "llmagent", "S265150405": "llmagent",
    "S264146527": "silicon", "S258947115": "silicon", "S268856775": "silicon", "S263831233": "silicon",
    "S288651871": "silicon", "S273345289": "silicon", "S249674779": "stimval",
    "S270371391": "ethics", "S231879731": "social", "S8920648": "eca", "S201888719": "edu",
    "S247302230": "crimlegal", "S15356615": "ethics", "S278347837": "eca", "S54482423": "video",
}
KEY = {          # key papers: founding works, major reviews and meta-analyses, most-cited work per theme
    # presence, immersion, embodiment
    "S2825590", "S58000326", "S205024516", "S19909625", "S9437981", "S6521266", "S7480416", "S34210666", "S13893029",
    "S207605019", "S110828232", "S36314033", "S2465123", "S15531941",
    # VR as a research tool; virtual humans
    "S11352123", "S13343372", "S6794675", "S3709983", "S5226949", "S5776006", "S1964207",
    "S15851410", "S39190841", "S10375863", "S7649204", "S21235038", "S3245795", "S245859496",
    # embodied conversational agents, LLM agents, voices, scenes, video
    "S8920648", "S11087454", "S11000318", "S235383369", "S269745421", "S278347837",
    "S258040990", "S261064713", "S258947657", "S251403008", "S268042527",
    "S12867351", "S273186127", "S255440307",
    "S245335280", "S259267917", "S54482423", "S271903516",
    "S214265502", "S232356146", "S235401004", "S225401162", "S233446519", "S245238974",
    # bridges
    "S246827447", "S265148334", "S249674779", "S272707550", "S254046502", "S281521080", "S285466550",
    "S252280474", "S250113371", "S258569852", "S264107446", "S259166062", "S255152420",
    "S8823921", "S211723992", "S15356615", "S226196422",
    # applications
    "S35829502", "S195787263", "S46260178", "S270812417", "S10896389", "S15251646", "S273950162", "S267190973",
    "S3161349", "S10654906", "S52922417", "S6688068", "S19546992", "S273660739", "S3778642", "S3388758", "S16254101",
    "S271097353",
    "S211073617", "S149414879", "S231638303", "S26833407", "S15593809", "S273098256",
    "S58947061", "S274369479", "S52889950", "S259309271",
    "S11773776", "S9363366", "S52985843", "S1470267", "S272596747", "S237790827", "S270371456",
    "S29253783", "S6295425", "S205644820", "S8152025", "S249741586", "S260754192", "S246749905", "S251630063",
    "S49258788", "S207610120", "S15185506", "S267068388",
}


def floor(year):
    y = year or 0
    return 40 if y < 2018 else 15 if y <= 2022 else 5 if y == 2023 else 2


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def cr_title_ok(cr, title):
    """Crossref record matches a title (Crossref sometimes splits a title into title and subtitle)."""
    t = (cr.get("title") or [""])[0]
    sub = (cr.get("subtitle") or [""])[0]
    return any(same_title(c, title) for c in (t, sub, t + " " + sub, t + ": " + sub) if c.strip())


def same_title(a, b):
    if len(norm(a)) > 40 and len(norm(b)) > 40 and (norm(a) in norm(b) or norm(b) in norm(a)):
        return True
    a, b = norm(a)[:90], norm(b)[:90]
    return bool(a) and (a == b or a.startswith(b[:40]) or b.startswith(a[:40]) or
                        difflib.SequenceMatcher(None, a, b).ratio() > 0.85)


def excluded():
    p = os.path.join(HERE, "excluded.txt")
    return {l.split("#")[0].strip() for l in open(p) if l.split("#")[0].strip()} if os.path.exists(p) else set()


def pseudo_s2(cr, doi):
    """A Semantic Scholar-shaped record from Crossref, for a seed that Semantic Scholar does not know."""
    return {"paperId": None, "externalIds": {"CorpusId": "X" + hashlib.sha1(doi.encode()).hexdigest()[:9], "DOI": doi},
            "title": (cr.get("title") or [""])[0], "abstract": None, "year": (E._dp(cr.get("issued")) or [None])[0],
            "publicationDate": None, "citationCount": cr.get("is-referenced-by-count", 0), "authors": [],
            "venue": (cr.get("container-title") or [""])[0], "references": []}


def main():
    excl = excluded()
    papers, s2rec, why = {}, {}, {}

    def add(s2, reason, theme=None, area=None):
        if not s2 or not s2.get("externalIds") or not s2["externalIds"].get("CorpusId"):
            return None
        i = E.pid(s2)
        if i in excl or i in papers:
            return i if i in papers else None
        doi = (s2["externalIds"].get("DOI") or "").lower()
        cr = C.crossref(doi) if doi else None
        if cr and cr.get("_missing"):
            cr = None
        if cr and not cr_title_ok(cr, s2.get("title")):
            cr = None  # DOI points elsewhere: do not mix records
        rec = E.record(s2, cr, theme=THEME_FIX.get(i, theme), area=area)
        if rec["doi"] and rec["doi"] in excl:
            return None
        rec["refs_cr"] = sorted({(r.get("DOI") or "").lower() for r in (cr or {}).get("reference", []) if r.get("DOI")})
        papers[i], s2rec[i], why[i] = rec, s2, reason
        return i

    # 1. seeds
    seeds = C.seed_dois()
    got = C.s2_batch(["DOI:" + d for d, _ in seeds])
    missing_seeds = []
    for doi, st in seeds:
        s2 = got.get("DOI:" + doi)
        if not s2:
            cr = C.crossref(doi)
            if not cr or cr.get("_missing"):
                j = C.csl(doi)  # DOIs registered outside Crossref (DataCite, KISTI, ...)
                if not j or j.get("_missing") or not j.get("title"):
                    missing_seeds.append(doi)
                    continue
                cr = {"DOI": doi, "title": [j["title"]], "container-title": [j.get("container-title") or j.get("publisher") or ""],
                      "author": j.get("author") or [], "issued": j.get("issued") or {}, "abstract": j.get("abstract") or "",
                      "reference": [], "_csl": True}
                C.cached("cr", doi.lower(), lambda: cr)
                import json as _j; _j.dump(cr, open(C.cache_path("cr", doi.lower()), "w"))
            s2 = pseudo_s2(cr, doi)
        add(s2, "seed", area=st.get("area"))

    # 2. searches
    not_run = []
    for label, q, years in C.QUERIES:
        res = C.s2_bulk(q, years)
        if res is None:
            not_run.append(label)
            continue
        n = 0
        for s2 in res:
            if n >= PER_QUERY:
                break
            if (s2.get("citationCount") or 0) < floor(s2.get("year")):
                continue
            if not E.relevant(s2.get("title") or "", s2.get("abstract") or "", E.s2_wtype(s2)):
                continue
            n += 1  # excluded hits count too, so a hand exclusion does not pull in the next hit
            add(s2, "search: " + label)

    # 3. named works, verified
    named = C.named_ids()
    got = C.s2_batch(named)
    named_bad = []
    for nid in named:
        s2 = got.get(nid)
        if not s2:
            named_bad.append(nid + " (not found)")
            continue
        if nid.startswith("DOI:"):
            cr = C.crossref(nid[4:])
            if not cr or cr.get("_missing") or not cr_title_ok(cr, s2.get("title")):
                named_bad.append(nid + " (Crossref title does not match)")
                continue
        i = add(s2, "named")
        if i:
            papers[i]["named"] = True

    # 4. often-cited references (need references: refetch hits that came from searches)
    need = ["CorpusId:%s" % s2rec[i]["externalIds"]["CorpusId"] for i in papers
            if "references" not in s2rec[i] and not str(s2rec[i]["externalIds"]["CorpusId"]).startswith("X")]
    full = C.s2_batch(need)
    for k, v in full.items():
        if v:
            i = "S" + k.split(":")[1]
            if i in s2rec:
                s2rec[i]["references"] = v.get("references")
    cnt = collections.Counter()
    for i in papers:
        for r in s2rec[i].get("references") or []:
            if r and r.get("corpusId"):
                cnt["S%s" % r["corpusId"]] += 1
    cand = [c for c, n in cnt.most_common(400) if n >= REF_MIN and c not in papers and c not in excl]
    got = C.s2_batch(["CorpusId:" + c[1:] for c in cand])
    for c in cand:
        s2 = got.get("CorpusId:" + c[1:])
        if not s2:
            continue
        if E.relevant(s2.get("title") or "", s2.get("abstract") or "", E.s2_wtype(s2)) or c[1:] in REF_KEEP:
            i = add(s2, "cited by %d" % cnt[c])

    # 5. citation links
    by_doi = {p["doi"]: i for i, p in papers.items() if p["doi"]}
    for i, p in papers.items():
        refs = {"S%s" % r["corpusId"] for r in (s2rec[i].get("references") or []) if r and r.get("corpusId")}
        refs |= {by_doi[d] for d in p.pop("refs_cr") if d in by_doi}
        p["refs"] = sorted((refs & papers.keys()) - {i})

    # 6. key papers, checked against Crossref
    key_bad = []
    for i in KEY:
        p = papers.get(i)
        if not p:
            key_bad.append(i + " (not in map)")
            continue
        cr = C.crossref(p["doi"]) if p["doi"] else None
        if not cr or cr.get("_missing") or not cr_title_ok(cr, p["title"]):
            key_bad.append(i + " (no Crossref match)")
            continue
        cy = (E._dp(cr.get("published-print")) or E._dp(cr.get("issued")) or [None])[0]
        fam = E._plain(((cr.get("author") or [{}])[0].get("family") or "").split()[-1]) if cr.get("author") else ""
        if cy and p["year"] and abs(cy - p["year"]) > 1:
            key_bad.append(i + f" (year {p['year']} vs Crossref {cy})")
            continue
        if fam and fam not in E._plain(p["authors"]):
            key_bad.append(i + f" (first author does not match Crossref: {fam})")
            continue
        p["key"] = True

    out = []
    for i, p in papers.items():
        p.update({"zotero": None, "findings_source": "abstract" if p["findings"] != E.NA else E.NA,
                  "added": BUILD_DATE, "source": why[i]})
        out.append(p)
    out.sort(key=lambda p: (-(p.get("year") or 0), p["title"]))
    meta = {
        "updated": BUILD_DATE, "baseline": BUILD_DATE,
        "source": "Semantic Scholar (searches, abstracts, citation counts, references), Crossref (authors, years, "
                  "venues, abstracts, references); seed: the coded studies of the Generative Immersion research landscape",
        "themes": [{"id": t[0], "label": t[1], "strand": t[2], "desc": t[3]} for t in E.THEMES],
        "strands": {"vr": "Immersive VR as a research tool", "gen": "Generative AI that builds situations",
                    "app": "Applications", "bridge": "Methods, validity & ethics"},
    }
    json.dump({"meta": meta, "papers": out}, open(os.path.join(HERE, "papers.json"), "w"),
              ensure_ascii=False, separators=(",", ":"))
    report = {"papers": len(out), "key": sum(p["key"] for p in out),
              "by_source": collections.Counter(w.split(":")[0].split(" by")[0] for w in why.values()),
              "by_theme": collections.Counter(p["theme"] for p in out),
              "missing_seeds": missing_seeds, "searches_not_run": not_run, "named_dropped": named_bad,
              "key_dropped": key_bad}
    json.dump(report, open(os.path.join(C.CACHE, "report.json"), "w"), indent=1, default=str)
    print(json.dumps(report, indent=1, default=str))


if __name__ == "__main__":
    main()
