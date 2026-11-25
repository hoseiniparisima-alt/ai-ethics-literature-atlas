"""Step 5: export files a visualisation team can use, plus the figures."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import DATA_CLEAN, FIGURES, OUTPUTS
from topic_labels import TOPIC_LABELS

df = pd.read_pickle(DATA_CLEAN / "papers_final.pkl")
info = pd.read_csv(OUTPUTS / "topic_info.csv")
keywords = dict(zip(info["Topic"], info["Name"]))
assert set(info["Topic"]) == set(TOPIC_LABELS), "topic_labels.py does not match this topic model"
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})

# nodes.csv: one row per paper
nodes = df[["id", "title", "year", "venue", "authors", "cited_by_count", "cited_in_set",
            "pagerank", "betweenness", "community", "topic", "x", "y"]].copy()
nodes["topic_label"] = nodes["topic"].map(TOPIC_LABELS)
nodes.to_csv(OUTPUTS / "nodes.csv", index=False)

# edges.csv: citing paper -> cited paper (both in the set)
ids = set(df["id"])
edges = [(r.id, ref) for r in df.itertuples() for ref in r.references if ref in ids and ref != r.id]
pd.DataFrame(edges, columns=["source", "target"]).to_csv(OUTPUTS / "edges.csv", index=False)

# topics.json: label, size, top words, papers per year (counted from the assignments)
per_year = pd.crosstab(df["topic"], df["year"])
topics = []
for t in info.itertuples():
    if t.Topic == -1:
        continue
    topics.append({
        "topic": int(t.Topic), "label": TOPIC_LABELS[t.Topic], "keywords": keywords[t.Topic],
        "size": int(t.Count),
        "papers_per_year": {str(y): int(v) for y, v in per_year.loc[t.Topic].items() if v},
    })
with open(OUTPUTS / "topics.json", "w") as f:
    json.dump(topics, f, indent=2)

# Figure 1: papers per year
counts = df.groupby("year").size()
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.bar(counts.index, counts.values, color="#2f6ea5")
for x, v in counts.items():
    if v >= 100:
        ax.text(x, v + 40, f"{v:,}", ha="center", fontsize=8)
ax.set_xticks(counts.index, counts.index, rotation=45)
ax.set_ylabel("papers")
ax.set_title("AI ethics papers per year (OpenAlex, after cleaning)")
plt.tight_layout(); plt.savefig(FIGURES / "papers_per_year.png", dpi=150); plt.close()

# Figure 2: share of each year's papers for the 6 largest topics (2019 onwards; earlier years are tiny)
share = per_year.div(per_year.sum(axis=0), axis=1)
recent = [y for y in share.columns if y >= 2019]
top6 = info[info["Topic"] != -1].nlargest(6, "Count")["Topic"]
fig, ax = plt.subplots(figsize=(9, 4.8))
for t in top6:
    ax.plot(recent, share.loc[t, recent] * 100, marker="o", label=TOPIC_LABELS[t])
ax.set_ylabel("share of that year's papers (%)")
ax.set_title("How the six largest topics changed (share of each year's papers)")
ax.legend(fontsize=8, frameon=False)
plt.tight_layout(); plt.savefig(FIGURES / "topic_growth.png", dpi=150); plt.close()

# Figure 3: the map, coloured by topic, with the 10 largest topics labelled
fig, ax = plt.subplots(figsize=(9, 9))
noise = df["topic"] == -1
ax.scatter(df.loc[noise, "x"], df.loc[noise, "y"], s=3, c="#d9d9d9", lw=0)
cmap = plt.get_cmap("tab20")
ax.scatter(df.loc[~noise, "x"], df.loc[~noise, "y"], s=5, lw=0,
           c=[cmap(t % 20) for t in df.loc[~noise, "topic"]])
for t in info[info["Topic"] != -1].nlargest(10, "Count")["Topic"]:
    pts = df.loc[df["topic"] == t, ["x", "y"]]
    cx, cy = pts.median()
    ax.text(cx, cy, TOPIC_LABELS[t], fontsize=9, ha="center", weight="bold",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
ax.set_title("AI ethics papers, positioned by abstract similarity\n(colour = topic; grey = no clear topic)")
ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)
plt.tight_layout(); plt.savefig(FIGURES / "topic_map.png", dpi=150); plt.close()

print(f"Exported nodes.csv ({len(nodes):,}), edges.csv ({len(edges):,}), topics.json ({len(topics)}) "
      "and 3 figures to outputs/")
