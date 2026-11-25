"""Step 6: the numbers behind the README.

Growth is measured as a topic's share of each period's papers, not raw counts, because the
whole field grew about 25-fold between 2020 and 2025. Writes outputs/summary.json and one figure.
"""
import json

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import normalized_mutual_info_score

from config import DATA_CLEAN, FIGURES, OUTPUTS
from topic_labels import TOPIC_LABELS

EARLY, LATE = (2020, 2023), (2025, 2025)
MIN_PAPERS = 30                      # ignore very small topics when ranking growth

df = pd.read_pickle(DATA_CLEAN / "papers_final.pkl")
stats = json.load(open(OUTPUTS / "network_stats.json"))
clean_log = json.load(open(OUTPUTS / "cleaning_log.json"))
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})


def share(period):
    sub = df[df["year"].between(*period)]
    return sub["topic"].value_counts(normalize=True), len(sub)


early, n_early = share(EARLY)
late, n_late = share(LATE)
size = df["topic"].value_counts()
growth = pd.DataFrame({"papers": size, "early_share": early, "late_share": late}).fillna(0)
growth = growth[(growth.index != -1) & (growth["papers"] >= MIN_PAPERS)]
growth["change_pp"] = (growth["late_share"] - growth["early_share"]) * 100
growth["label"] = growth.index.map(TOPIC_LABELS)
growth = growth.sort_values("change_pp", ascending=False)

# Do citation communities and text topics describe the same structure?
in_both = df[(df["community"] >= 0) & (df["topic"] >= 0)]
nmi = normalized_mutual_info_score(in_both["community"], in_both["topic"])
dominant = (in_both.groupby("community")["topic"]
            .agg(lambda s: (TOPIC_LABELS[s.mode()[0]], round((s == s.mode()[0]).mean(), 2), len(s))))

central = df.nlargest(10, "cited_in_set")[["title", "year", "cited_in_set", "topic"]]
central["topic"] = central["topic"].map(TOPIC_LABELS)

summary = {
    "cleaning": clean_log,
    "network": stats,
    "years": [int(df["year"].min()), int(df["year"].max())],
    "papers_per_year": {int(k): int(v) for k, v in df["year"].value_counts().sort_index().items()},
    "topics": int((df["topic"].unique() >= 0).sum()),
    "unassigned_share": round(float((df["topic"] == -1).mean()), 3),
    "largest_topics": [{"label": TOPIC_LABELS[t], "papers": int(n)}
                       for t, n in size.drop(-1).head(8).items()],
    "growth_periods": {"early": f"{EARLY[0]}-{EARLY[1]} ({n_early} papers)",
                       "late": f"{LATE[0]} ({n_late} papers)"},
    "fastest_growing": growth.head(5)[["label", "papers", "early_share", "late_share", "change_pp"]]
                       .round(3).to_dict("records"),
    "fastest_shrinking": growth.tail(5)[["label", "papers", "early_share", "late_share", "change_pp"]]
                         .round(3).to_dict("records"),
    "community_topic_nmi": round(nmi, 3),
    "largest_communities": [{"community": int(c), "papers": n, "dominant_topic": lab, "dominant_share": s}
                            for c, (lab, s, n) in dominant.items()][:6],
    "most_cited_in_set": central.to_dict("records"),
}
with open(OUTPUTS / "summary.json", "w") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

# Figure 4: change in share between the two periods
show = pd.concat([growth.head(8), growth.tail(6)]).sort_values("change_pp")
fig, ax = plt.subplots(figsize=(8.5, 5.2))
ax.barh(show["label"], show["change_pp"], color=["#c0504d" if v < 0 else "#2f6ea5" for v in show["change_pp"]])
ax.axvline(0, color="black", lw=0.8)
for y, v in enumerate(show["change_pp"]):
    ax.text(v + (0.3 if v >= 0 else -0.3), y, f"{v:+.1f}", va="center", ha="left" if v >= 0 else "right", fontsize=8)
ax.set_xlabel(f"change in share of papers, {EARLY[0]}–{EARLY[1]} → {LATE[0]} (percentage points)")
ax.set_title("Which topics gained and lost ground")
lo, hi = show["change_pp"].min(), show["change_pp"].max()
ax.set_xlim(lo - 3, hi + 3)
plt.tight_layout(); plt.savefig(FIGURES / "topic_share_change.png", dpi=150); plt.close()

print(json.dumps({k: summary[k] for k in ["network", "topics", "unassigned_share", "growth_periods",
                                           "fastest_growing", "fastest_shrinking", "community_topic_nmi",
                                           "largest_communities"]}, indent=1, ensure_ascii=False))
print(central.to_string(index=False))
