"""Step 2: clean and de-duplicate the records with pandas.

Every decision is counted and written to outputs/cleaning_log.json,
so the methods note can say exactly what was removed and why.
"""
import json

import pandas as pd

from config import DATA_CLEAN, DATA_RAW, OUTPUTS


def rebuild_abstract(inv_index):
    """OpenAlex stores abstracts as {word: [positions]}; put the words back in order."""
    if not inv_index:
        return ""
    pos_word = [(p, w) for w, positions in inv_index.items() for p in positions]
    return " ".join(w for _, w in sorted(pos_word))


rows = []
with open(DATA_RAW / "openalex_works.jsonl", encoding="utf-8") as f:
    for line in f:
        w = json.loads(line)
        source = ((w.get("primary_location") or {}).get("source") or {})
        rows.append({
            "id": w["id"].rsplit("/", 1)[-1],                   # e.g. W2741809807
            "doi": w.get("doi"),
            "title": (w.get("display_name") or "").strip(),
            "year": w.get("publication_year"),
            "language": w.get("language"),
            "venue": source.get("display_name"),
            "abstract": rebuild_abstract(w.get("abstract_inverted_index")),
            "authors": "; ".join(a["author"]["display_name"]
                                 for a in w.get("authorships", []) if a.get("author")),
            "n_authors": len(w.get("authorships", [])),
            "cited_by_count": w.get("cited_by_count", 0),
            "references": [r.rsplit("/", 1)[-1] for r in w.get("referenced_works", [])],
        })

df = pd.DataFrame(rows)
log = {"raw_records": len(df)}

# 1. exact duplicate OpenAlex IDs
df = df.drop_duplicates(subset="id")
log["after_drop_duplicate_ids"] = len(df)

# 2. same paper listed twice (e.g. preprint + journal): same normalised title + year
df["title_key"] = df["title"].str.lower().str.replace(r"[^a-z0-9 ]", "", regex=True).str.strip()
df = df.sort_values("cited_by_count", ascending=False).drop_duplicates(subset=["title_key", "year"])
log["after_drop_duplicate_titles"] = len(df)

# 3. English only, so one embedding model fits all texts
df = df[df["language"].fillna("en") == "en"]
log["after_english_only"] = len(df)

# 4. abstracts too short to say anything (under 50 words)
df["abstract_words"] = df["abstract"].str.split().str.len()
df = df[df["abstract_words"] >= 50]
log["after_min_50_word_abstracts"] = len(df)

# 5. missing year
df = df.dropna(subset=["year"])
df["year"] = df["year"].astype(int)
log["final_papers"] = len(df)

df = df.drop(columns=["title_key"]).reset_index(drop=True)
df.to_pickle(DATA_CLEAN / "papers.pkl")
with open(OUTPUTS / "cleaning_log.json", "w") as f:
    json.dump(log, f, indent=2)
print(json.dumps(log, indent=2))
