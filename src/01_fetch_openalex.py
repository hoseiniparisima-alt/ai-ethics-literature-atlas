"""Step 1: download paper records from the OpenAlex API (free).

Output: data/raw/openalex_works.jsonl (one paper per line, untouched).

Without an API key, OpenAlex allows plain page-number paging up to 10,000 results per
query, so the search is split into year windows that each stay below that limit.
With OPENALEX_API_KEY set, the same loop simply runs with the key attached.
"""
import json
import os
import time

import requests

from config import DATA_RAW, MAILTO, MAX_PAPERS, SEARCH_FILTER, YEAR_FROM, YEAR_TO

URL = "https://api.openalex.org/works"
FIELDS = ",".join([
    "id", "doi", "display_name", "publication_year", "type", "language",
    "abstract_inverted_index", "authorships", "referenced_works",
    "cited_by_count", "primary_location",
])
PER_PAGE = 200
API_KEY = os.environ.get("OPENALEX_API_KEY")

# Year windows, each well under the 10,000-result paging limit
WINDOWS = [(YEAR_FROM, 2019), (2020, 2021), (2022, 2022), (2023, 2023), (2024, 2024), (2025, YEAR_TO)]
WINDOWS = [(a, min(b, YEAR_TO)) for a, b in WINDOWS if a <= YEAR_TO]


def get(params):
    for attempt in range(5):                      # retry politely on rate limits / hiccups
        r = requests.get(URL, params=params, timeout=60)
        if r.status_code not in (429, 500, 502, 503):
            break
        time.sleep(2 ** attempt)
    r.raise_for_status()
    return r.json()


out_path = DATA_RAW / "openalex_works.jsonl"
n = 0
with open(out_path, "w", encoding="utf-8") as f:
    for y0, y1 in WINDOWS:
        params = {
            "filter": f"{SEARCH_FILTER},publication_year:{y0}-{y1},has_abstract:true,type:article",
            "select": FIELDS,
            "per-page": PER_PAGE,
            "sort": "publication_date:asc",       # stable order while paging
        }
        if MAILTO:
            params["mailto"] = MAILTO
        if API_KEY:
            params["api_key"] = API_KEY
        page, got = 1, 0
        while True:
            params["page"] = page
            data = get(params)
            total = data["meta"]["count"]
            assert total <= 10_000, f"window {y0}-{y1} has {total} results; split it further"
            for work in data["results"]:
                f.write(json.dumps(work) + "\n")
                n += 1
                got += 1
                if MAX_PAPERS is not None and n >= MAX_PAPERS:
                    break
            if not data["results"] or got >= total or (MAX_PAPERS is not None and n >= MAX_PAPERS):
                break
            page += 1
            time.sleep(0.2)                       # be polite to the API
        print(f"{y0}-{y1}: {got} of {total} papers")
        if MAX_PAPERS is not None and n >= MAX_PAPERS:
            break

print(f"Saved {n} records to {out_path}")
