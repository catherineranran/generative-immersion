#!/usr/bin/env python3
"""First-build data collection for the generative immersion overview research landscape.

OpenAlex's free daily budget was used up on the day of the first build (18 Dec 2026), so this
script works from Semantic Scholar (searches, abstracts, citation counts, references) and Crossref
(authors, years, venues, abstracts and reference lists). It caches every raw response in
$GIOV_CACHE (default /tmp/gi-ov-cache), outside the repo, so reruns are cheap.

Steps
  1. seeds: the DOIs of the 547 coded application studies in ../research-landscape/studies.json
  2. searches: the Semantic Scholar bulk searches in QUERIES (most cited first)
  3. named works (named.txt): foundational works added by DOI or arXiv ID
  4. the works most often cited by seeds and relevant search hits (fetched in step 5 of make_papers.py)

Standard library only; no e-mail address is sent with any request.

    python3 research-landscape-overview/collect.py
"""
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("GIOV_CACHE", "/tmp/gi-ov-cache")
UA = {"User-Agent": "research-landscape-overview/1.0"}
S2 = "https://api.semanticscholar.org/graph/v1"
FIELDS = ("paperId,corpusId,externalIds,title,abstract,year,venue,journal,publicationDate,publicationTypes,"
          "citationCount,authors,s2FieldsOfStudy")
BATCH_FIELDS = FIELDS + ",references.corpusId"

# label, Semantic Scholar bulk query (+ = and, | = or, "..." = phrase), year filter
QUERIES = [
    ("VR ecological validity", '"virtual reality" + ("ecological validity" | "experimental control") + (psychology | behavior | behaviour)', None),
    ("IVET social psychology", '("immersive virtual environment" | "virtual reality") + ("social psychology" | "behavioral science" | "behavioural science") + (method | tool)', None),
    ("presence", '("sense of presence" | "place illusion" | "plausibility illusion") + ("virtual reality" | "virtual environment")', None),
    ("embodiment", '("body ownership" | embodiment | "proteus effect") + ("virtual reality" | avatar)', None),
    ("virtual humans", '("virtual human" | "virtual humans" | "virtual agent" | "embodied agent") + ("social presence" | "social influence" | realism)', None),
    ("VR crime and law", '("virtual reality" | "immersive virtual") + (crime | criminology | offender | eyewitness | jury | police | bystander)', None),
    ("VR exposure therapy", '"virtual reality exposure" | ("virtual reality" + therapy + (anxiety | phobia | psychosis))', None),
    ("VR social and moral", '"virtual reality" + ("moral dilemma" | empathy | prejudice | "prosocial" | obedience)', None),
    ("generative agents", '("generative agents" | "LLM-based agents" | "language agents") + (simulation | "human behavior" | social)', "2022-"),
    ("LLM virtual humans", '("large language model" | LLM | ChatGPT | GPT-4) + ("virtual reality" | "virtual human" | "embodied conversational agent" | avatar | "virtual character" | "mixed reality")', "2022-"),
    ("LLM simulated patients", '("large language model" | ChatGPT | GPT-4 | "generative AI") + ("simulated patient" | "standardized patient" | "virtual patient" | "communication skills")', "2022-"),
    ("generated voices", '("synthetic voice" | "speech synthesis" | "voice cloning" | "text-to-speech" | "synthesized speech") + (perception | trust | participants | listeners)', None),
    ("synthetic faces", '("AI-generated faces" | "synthetic faces" | "GAN faces" | StyleGAN | "AI-synthesized") + (perception | trust | participants | realism)', None),
    ("deepfakes and people", '(deepfake | deepfakes) + (perception | memory | persuasion | experiment | participants)', None),
    ("generated 3D worlds", '("generative AI" | "text-to-3D" | "diffusion model" | "scene generation" | "large language model") + ("virtual reality" | metaverse | "extended reality" | "3D environment")', "2021-"),
    ("silicon samples", '("large language model" | GPT-3 | GPT-4 | LLM) + ("silicon sample" | "simulate human" | "human participants" | "replicate" ) + (psychology | survey | experiment)', "2022-"),
    ("AI-generated stimuli", '("AI-generated" | "generative AI" | "text-to-image") + (stimuli | stimulus) + (psychology | experiment | research)', "2021-"),
    ("ethics of generated media", '("generative AI" | deepfake | "virtual reality") + (ethics | ethical) + (research | participants | deception | consent)', None),
    ("conversation practice", '("virtual reality" | "virtual agent" | "conversational agent" | "virtual human") + ("public speaking" | "job interview" | negotiation | "communication training" | "difficult conversations")', None),
    ("AI immersive learning", '("generative AI" | "large language model" | ChatGPT) + ("virtual reality" | immersive | metaverse) + (learning | education | students)', "2022-"),
    ("avatar therapy", '"avatar therapy" | (("virtual reality" | avatar) + ("artificial intelligence" | "generative") + (psychosis | "social anxiety" | therapy))', None),
]


def cache_path(kind, key):
    d = os.path.join(CACHE, kind)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, hashlib.sha1(key.encode()).hexdigest() + ".json")


def http(url, data=None, tries=12):
    wait = 4
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                         headers={**UA, **({"Content-Type": "application/json"} if data else {})})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(wait)
                wait = min(wait * 1.6, 60)
                continue
            raise
        except Exception:
            time.sleep(wait)
            wait = min(wait * 1.6, 60)
    print("  gave up on " + url[:120], file=sys.stderr)
    return None


def cached(kind, key, fn):
    p = cache_path(kind, key)
    if os.path.exists(p):
        return json.load(open(p))
    v = fn()
    if v is not None:
        json.dump(v, open(p, "w"))
    return v


def s2_batch(ids, fields=BATCH_FIELDS):
    """Semantic Scholar records for IDs such as DOI:10.x/y, ARXIV:2304.03442 or CorpusId:123 (cached per ID)."""
    out, todo = {}, []
    for i in ids:
        p = cache_path("s2", i)
        if os.path.exists(p):
            out[i] = json.load(open(p))
        else:
            todo.append(i)
    for k in range(0, len(todo), 200):
        chunk = todo[k:k + 200]
        res = http(S2 + "/paper/batch?fields=" + fields, {"ids": chunk})
        if res is None:  # one malformed ID makes the whole batch fail: fetch one by one
            res = [http(S2 + "/paper/" + urllib.parse.quote(i, safe=":") + "?fields=" + fields) for i in chunk]
        for i, r in zip(chunk, res):
            out[i] = r
            json.dump(r, open(cache_path("s2", i), "w"))
        time.sleep(1.2)
    return out


def s2_bulk(q, years=None, limit=1000):
    """Up to `limit` works for a bulk query, most cited first."""
    def run():
        params = {"query": q, "sort": "citationCount:desc", "fields": FIELDS}
        if years:
            params["year"] = years
        d = http(S2 + "/paper/search/bulk?" + urllib.parse.urlencode(params))
        time.sleep(1.2)
        return (d or {}).get("data", [])[:limit] if d else None
    return cached("s2q", q + "|" + str(years), run)


def crossref(doi):
    def run():
        d = http("https://api.crossref.org/works/" + urllib.parse.quote(doi), tries=4)
        return (d or {}).get("message") or {"_missing": True}
    return cached("cr", doi.lower(), run)


def csl(doi):
    """CSL JSON for a DOI from doi.org (works for DataCite, KISTI, mEDRA and other registration agencies)."""
    def run():
        try:
            req = urllib.request.Request("https://doi.org/" + urllib.parse.quote(doi, safe="/()"),
                                         headers={**UA, "Accept": "application/vnd.citationstyles.csl+json"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception:
            return {"_missing": True}
    return cached("csl", doi.lower(), run)


def crossref_search(title):
    def run():
        d = http("https://api.crossref.org/works?rows=3&query.bibliographic=" + urllib.parse.quote(title), tries=4)
        return (d or {}).get("message", {}).get("items", [])
    return cached("crq", title.lower(), run)


def seed_dois():
    st = json.load(open(os.path.join(HERE, "..", "research-landscape", "studies.json")))["studies"]
    out = [(s["doi"].lower(), s) for s in st if s.get("doi")]
    # studies included in the review's second round (19 Dec 2026) that studies.json does not list yet
    have = {d for d, _ in out}
    extra = os.path.join(HERE, "seeds_round2.tsv")
    if os.path.exists(extra):
        for line in open(extra, encoding="utf-8"):
            if line.strip() and not line.startswith("#"):
                doi, area, rid = line.rstrip("\n").split("\t")[:3]
                if doi.lower() not in have:
                    out.append((doi.lower(), {"id": rid, "doi": doi.lower(), "area": area}))
    return out


def named_ids():
    out = []
    for line in open(os.path.join(HERE, "named.txt")):
        x = line.split("#")[0].strip()
        if x:
            out.append(x if ":" in x and not x.startswith("10.") else "DOI:" + x)
    return out


def main():
    seeds = seed_dois()
    print(f"{len(seeds)} seed DOIs", file=sys.stderr)
    s2_batch(["DOI:" + d for d, _ in seeds])
    for label, q, years in QUERIES:
        res = s2_bulk(q, years)
        print(f"{label}: {'not run' if res is None else len(res)}", file=sys.stderr)
    s2_batch(named_ids())
    print("done; cache in " + CACHE, file=sys.stderr)



def prefetch_crossref(dois, threads=3):
    """Fill the Crossref cache for many DOIs at once."""
    from concurrent.futures import ThreadPoolExecutor
    todo = [d for d in dict.fromkeys(dois) if d and not os.path.exists(cache_path("cr", d.lower()))]
    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(crossref, todo))
    return len(todo)


if __name__ == "__main__":
    main()
